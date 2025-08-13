from typing import Optional, List
from pydantic import BaseModel, EmailStr, ConfigDict, Field
from datetime import datetime, timezone

def utc_now() -> datetime:
    return datetime.now(timezone.utc)

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str

class AccessData(BaseModel):
    userid: str
    access: str
    meaage: Optional[str] = "default"
    
class CtiRequest(BaseModel):
    domain: str

class CtiRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    search_item: str
    detect: bool
    malicious_score: int
    detect_count: int = 0
    detect_vendor: Optional[List[str]] = None 
    tag: Optional[List[str]] = None 
    country: Optional[str] = None
    created_at: datetime = Field(default_factory=utc_now)
    
class CtiCreate(CtiRead):
    pass

class BoBInfoRead(BaseModel):
    id: int
    name: str
    intro: str
    
class BoBInfoReq(BaseModel):
    name: str