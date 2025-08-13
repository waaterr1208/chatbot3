import hashlib
from sqlalchemy.orm import Session
import os
import hashlib
import base64
from datetime import datetime, timezone
from typing import Optional

import app.db.schema as schema
import app.db.models as models
from app.db.models import CTI_Search
from app.cti_analysis.cti_analysis import search_cti


# from config import conf

def hash_password(password: str) -> tuple:
    # 솔트 생성 (16바이트)
    salt = os.urandom(16)
    # PBKDF2 해싱 (SHA256, 100,000회 반복)
    hashed = hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 100000)
    # Base64 인코딩 (저장 용이하게)
    salt_b64 = base64.b64encode(salt).decode('utf-8')
    hashed_b64 = base64.b64encode(hashed).decode('utf-8')
    return salt_b64, hashed_b64

def verify_password(password: str, salt_b64: str, hashed_b64: str) -> bool:
    salt = base64.b64decode(salt_b64)
    hashed_original = base64.b64decode(hashed_b64)
    
    hashed_check = hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 100000)
    
    return hashed_check == hashed_original

def create_user(user: schema.UserCreate, db: Session):
    hashed_password, salt = hash_password(user.password)
    new_user = models.User_Table(
        username=user.name,
        email=user.email,
        hashed_password=hashed_password,
        salt=salt
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

def read_user(username: str, db: Session):
    user = db.query(models.User_Table).filter(models.User_Table.username == username).first()
    return user

def read_bob_info(name: str, db: Session):
    user = db.query(models.BoB_Info).filter(models.BoB_Info.name == name).first()
    return user

def update_access_log(access_id: str, db: Session):
    user = db.query(models.Access_Log_Table).filter(models.Access_Log_Table.user_id == access_id).first()

    if user:
        db.query(models.Access_Log_Table).filter_by(user_id=access_id).update({
            "accessed_at": datetime.now(timezone.utc)
        })
        db.commit()
    else:
        new_access = models.Access_Log_Table(
            user_id=access_id,
            accessed_at = datetime.now(timezone.utc),
            message="new access"
        )
        db.add(new_access)
        db.commit()

    return True

def conv_date(ts: Optional[int]):
    if ts is None:
        return None
    try:
        return datetime.fromtimestamp(ts, tz=timezone.utc)
    except Exception:
        return None