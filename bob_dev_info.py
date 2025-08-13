import datetime
import ssl
import asyncio
import logging
import os
import json
import subprocess
from threading import Event
import requests
from slack_sdk.web import WebClient
from slack_sdk.socket_mode import SocketModeClient
from slack_sdk.socket_mode.response import SocketModeResponse
from slack_sdk.socket_mode.request import SocketModeRequest
requests.packages.urllib3.disable_warnings()
from datetime import datetime
from app.config import config

ssl_context = ssl.create_default_context()
ssl_context.check_hostname = False
ssl_context.verify_mode = ssl.CERT_NONE

BOT_TOKEN = config['bot_token']
SOCKET_TOKEN = config['socket_token']
BOTNAME = 'CTI_ChatBot'

# API 설정
API_URL = "http://127.0.0.1:8000/bob/info/"  # FastAPI 서버 주소
API_TIMEOUT = 8
API_HEADERS = {
    "Content-Type": "application/json",
    "access_token": "secret-key"
    }
ACCEPTED_USER = 'U09A79T7W1K'

SLACK_CLIENT = SocketModeClient(
    # This app-level token will be used only for establishing a connection
    app_token=SOCKET_TOKEN,  # xapp-A111-222-xyz
    # You will be using this AsyncWebClient for performing Web API calls in listeners
    web_client=WebClient(token=BOT_TOKEN, ssl=ssl_context)  # xoxb-111-222-xyz
)

from slack_sdk.socket_mode.response import SocketModeResponse
from slack_sdk.socket_mode.request import SocketModeRequest
accepted_user = 'U09A79T7W1K'

def format_json_to_kv(data: dict, indent: int = 0) -> str:
    lines = []
    prefix = "  " * indent
    order = {"id": 0, "name": 1, "intro": 2}
    sorted_keys = sorted(data.keys(), key=lambda k: (order.get(k, 99), k))
    
    for key in sorted_keys:
        value = data[key]
        # 문자열 안에 JSON이 들어있으면 파싱
        if isinstance(value, str):
            try:
                loaded = json.loads(value)
                if isinstance(loaded, (dict, list)):
                    value = loaded
            except json.JSONDecodeError:
                pass

        if isinstance(value, dict):
            lines.append(f"{prefix}{key}:")
            lines.append(format_json_to_kv(value, indent + 1))
        elif isinstance(value, list):
            lines.append(f"{prefix}{key}:")
            for idx, item in enumerate(value, 1):
                if isinstance(item, dict):
                    lines.append(f"{prefix}  [{idx}]")
                    lines.append(format_json_to_kv(item, indent + 2))
                else:
                    # 리스트 안의 문자열 JSON 처리
                    if isinstance(item, str):
                        try:
                            loaded_item = json.loads(item)
                            if isinstance(loaded_item, (dict, list)):
                                lines.append(format_json_to_kv(loaded_item, indent + 2))
                                continue
                        except json.JSONDecodeError:
                            pass
                    lines.append(f"{prefix}  - {item}")
        else:
            lines.append(f"{prefix}{key}: {value}")
    return "\n".join(lines)

def call_info_api(name: str) -> tuple[bool, str]:
    try:
        payload = {"name": name}
        print(payload)
        resp = requests.post(
            API_URL,
            headers=API_HEADERS,
            json=payload,
            timeout=API_TIMEOUT,
            verify=False
        )
        if resp.status_code >= 200 and resp.status_code < 300:
            try:
                return True, json.dumps(resp.json(), ensure_ascii=False, indent=2)
            except Exception:
                return True, resp.text
        else:
            return False, f"API {resp.status_code}: {resp.text}"
    except requests.RequestException as e:
        return False, f"API 요청 실패: {e}"

def process(client: SocketModeClient, req: SocketModeRequest):
    if req.type != "events_api":
        return

    # ACK 보내기
    client.send_socket_mode_response(SocketModeResponse(envelope_id=req.envelope_id))

    event = req.payload.get('event', {})
    user = event.get('user')
    text = (event.get('text') or "").strip()
    channel = event.get('channel')
    ts = event.get('ts')

    # 허용 사용자만 처리
    if user != ACCEPTED_USER:
        return

    logging.info(f"[SLACK EVENT] user={user}, text={text}, channel={channel}, ts={ts}")

    # API 호출
    ok, result = call_info_api(text)

    if ok:
        try:
            parsed = json.loads(result) 
            formatted = format_json_to_kv(parsed)
        except json.JSONDecodeError:
            formatted = result
    else:
        formatted = f":warning: {result}"

    # Slack으로 응답 보내기
    try:
        client.web_client.chat_postMessage(
            channel=channel,
            text=formatted,
            thread_ts=ts
        )
    except Exception as e:
        logging.error(f"Slack 메시지 전송 실패: {e}")
        
if __name__ == "__main__":
    SLACK_CLIENT.socket_mode_request_listeners.clear()
    try:
        #rtm.start()
        # Add a new listener to receive messages from Slack
        # You can add more listeners like this
        SLACK_CLIENT.socket_mode_request_listeners.append(process)
        # Establish a WebSocket connection to the Socket Mode servers
        SLACK_CLIENT.connect()
        # Just not to stop this process
        Event().wait()
    except Exception as main_e:
        error = str(main_e)
        logging.warning('main func: %s', error)