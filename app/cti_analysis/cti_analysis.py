# Example script for manual testing; not used by the FastAPI application.
from typing import Dict, Any, Optional
from sqlalchemy.orm import Session
import requests
import json
from app.config import VT_API_KEY, HYBRID_API_KEY
from app.db.models import CTI_Search

# Virus_total을 사용하여 도메인 분석 결과 조회
def virus_total(domain: str) -> Dict[str, Any] | None:
    url = f'https://www.virustotal.com/api/v3/domains/{domain}'
    headers = {"x-apikey": VT_API_KEY}
    response = requests.get(url, headers=headers)

    if(response.status_code != 200):
        return None
    data = response.json()

    return data

# VT 결과 파싱
def parse_vt(vt: dict):
    if not vt:
        return {
            "search_item": None,
            "detect": False,
            "detect_count": 0,
            "detect_vendor": None,
            "tag": None,
            "country": None
        }

    data = vt.get("data", {}) or {}
    attr = data.get("attributes", {}) or {}
    stats = attr.get("last_analysis_stats", {}) or {}
    results = attr.get("last_analysis_results", {}) or {}
    
    malicious = int(stats.get("malicious") or 0)
    suspicious = int(stats.get("suspicious") or 0)
    detect_count = malicious + suspicious
    
    detect = detect_count > 0
    
    detect_vendor = [
        vendor for vendor, v in results.items()
        if (v or {}).get("category") in ("malicious", "suspicious")
    ]

    # tags → list 그대로
    tags = attr.get("tags") or []
    if isinstance(tags, str):
        tags = [tags]
    elif not isinstance(tags, list):
        tags = []
        
    return {
        "detect": detect,
        "detect_count": detect_count,
        "detect_vendor": detect_vendor,
        "tag": tags,
        "country": attr.get("country")
    }

# Hybrid Analysis API를 사용하여 도메인 분석 결과 조회
def get_hybrid_analysis(domain: str):
    headers = {
        'api-key': HYBRID_API_KEY,
        'accept': 'application/json',
        'Content-Type': 'application/x-www-form-urlencoded'
    }
    search_url = 'https://hybrid-analysis.com/api/v2/search/terms'
    data = {'domain': domain}
    resp = requests.post(search_url, headers=headers, data=data)

    if resp.status_code == 200:
        result = resp.json()
        return result
    else:
        return None

def parse_hybrid_analysis(ha: dict) -> Dict[str, Any]:
    """
    Hybrid Analysis 응답에서 가장 높은 threat_score를 가진 분석 결과를 추출.
    CTI_Search 모델 스키마(JSON 필드 포함)에 맞춘 반환값.
    """
    if not ha:
        return {
            "detect": False,
            "malicious_score": 0,
            "detect_count": 0,
            "country": None
        }
    
    data = ha["result"]
        
    max_score = 0
    detect_count = 0

    for entry in data:
        score = int(entry.get("threat_score") or 0)
        av_detect = int(entry.get("av_detect") or 0)

        if score > max_score:
            max_score = score

        detect_count += av_detect  # AV 탐지 수 누적

    detect_flag = detect_count > 0

    return {
        "detect": detect_flag,
        "malicious_score": max_score,
        "detect_count": detect_count,
        "country": None
    }

# VT + HA 통합
def search_cti(domain: str, db:Session):
    if isinstance(domain, bytes):
        domain = domain.decode("utf-8", errors="ignore").strip()
    vt_data = parse_vt(virus_total(domain))
    ha_data = parse_hybrid_analysis(get_hybrid_analysis(domain))

    detect_count = (vt_data["detect_count"] or 0) + (ha_data["detect_count"] or 0)

    result = {
        "search_item": domain,
        "detect": vt_data["detect"] or ha_data["detect"],
        "malicious_score": ha_data["malicious_score"],
        "detect_count": detect_count,
        "detect_vendor": vt_data["detect_vendor"],
        "tag": vt_data["tag"],
        "country": vt_data["country"]
    }

    db_obj = CTI_Search(**result)
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    return db_obj