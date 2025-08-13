from fastapi import APIRouter, Depends
import logging
from sqlalchemy.orm import Session
from app.db.databases import db
from app.deps import get_api_key
from app import crud
from app.db.schema import UserCreate, AccessData

router = APIRouter(
    prefix="/users",
    tags=["users"],
    dependencies=[Depends(get_api_key)]
)

@router.post("/", response_model=AccessData)
def post_create_user(
    user: UserCreate,
    dbsession: Session = Depends(db.get_session),
    api_key: str = Depends(get_api_key)
    ):
    new_user = crud.create_user(user, dbsession)
    return new_user

@router.get("/{username}")
async def get_user(
    username,
    dbsession: Session = Depends(db.get_session),
    api_key: str = Depends(get_api_key)
    ):
    logging.info(f'Hello, ${username}')
    user = crud.read_user(username, dbsession)
    crud.update_access_log(user.id, dbsession)
    return user
