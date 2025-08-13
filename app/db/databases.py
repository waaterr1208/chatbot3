import json
import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session, declarative_base
from app.config import DB_URL

engine = create_engine(DB_URL, echo=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class SQLAlchemy:
    def __init__(self):
        self.engine = create_engine(
            DB_URL, 
            pool_pre_ping=True, 
            pool_size=20, 
            max_overflow=0, 
            pool_recycle=2600, 
            connect_args={'connect_timeout': 10}
            )
        self.Session = scoped_session(sessionmaker(bind=self.engine, autoflush=False, autocommit=False))
        
    def get_session(self):
        db = self.Session()
        try:
            yield db
        finally:
            db.close()
    
db = SQLAlchemy()
Base = declarative_base()