# deps.py
# API 인증을 처리함
from fastapi import Security, HTTPException
from fastapi.security.api_key import APIKeyHeader

API_KEY = "secret-key"
API_KEY_NAME = "access_token"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)

async def get_api_key(api_key: str = Security(api_key_header)):
    if api_key == API_KEY:
        return api_key
    raise HTTPException(status_code=403, detail="Invalid or missing API Key")
