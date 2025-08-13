from fastapi import FastAPI, Depends, HTTPException
from app.db.databases import db, Base
from sqlalchemy.orm import Session
from app.deps import get_api_key
from app.router import users, ioc
from app.crud import read_bob_info
import logging
from app.db.schema import BoBInfoReq

app = FastAPI()

app.include_router(users.router)
app.include_router(ioc.router)

@app.get("/")
async def root():
    logging.info("root api run")
    return {"message": "Hello World"}

Base.metadata.create_all(bind=db.engine)

def get_db():
    yield from db.get_session()

@app.get('/api/test')
async def test_api(
    api_key: str = Depends(get_api_key)
    ):
    return {"message": "API is working"}

@app.post('/bob/info')
async def test_api(
    req: BoBInfoReq,
    dbsession: Session = Depends(db.get_session),
    api_key: str = Depends(get_api_key)
    ):
    info = read_bob_info(req.name, dbsession)
    return info