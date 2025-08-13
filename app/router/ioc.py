from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.databases import db
from app.deps import get_api_key
from app.db.models import CTI_Search
from app.db.schema import CtiCreate, CtiRequest, CtiRead
from app.cti_analysis.cti_analysis import search_cti

router = APIRouter(
    prefix="/ioc",
    tags=["ioc"],
    dependencies=[Depends(get_api_key)]
)

@router.post("/", response_model=CtiRead)
def get_or_fetch_ioc(
    req: CtiRequest,
    dbsession: Session = Depends(db.get_session),
):
    obj = (
        dbsession.query(CTI_Search)
        .filter(
            CTI_Search.search_item == req.domain
        )
        .first()
    )

    if obj:
        return obj

    try:
        return search_cti(req.domain, dbsession)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))