from sqlalchemy import Column, DateTime, Integer, Text, String, JSON, Boolean
from app.db.databases import Base

from datetime import datetime, timezone

class User_Table(Base):
    __tablename__="UserTable"
    
    id = Column(Integer, primary_key = True)
    username = Column(String(50), nullable=False)
    email = Column(String(100), nullable=False)
    hashed_password = Column(String(128), nullable=False)
    salt = Column(String(128), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    orm_mode = True
    
class Access_Log_Table(Base):
    __tablename__="AccessTable"
    
    user_id = Column(Integer, primary_key = True)
    create_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    accessed_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    message = Column(String(1000))

class CTI_Search(Base):
    __tablename__ = 'CTISearch'

    id = Column(Integer, primary_key=True, autoincrement=True)
    search_item = Column(String(255), nullable=False)
    detect = Column(Boolean, nullable=False, default=False)
    malicious_score = Column(Integer, default=0, nullable=False)
    detect_count = Column(Integer, default=0, nullable=False)
    detect_vendor = Column(JSON, nullable=True) 
    tag = Column(JSON, nullable=True)
    country = Column(String(10), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

class BoB_Info(Base):
    __tablename__ = 'BoBInfo'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), nullable=False)
    intro = Column(String(255), nullable=False)