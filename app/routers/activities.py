from typing import List, Optional
from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.schemas import ActivityCreate, ActivityResponse
from app.services.activity_service import ActivityService

router = APIRouter()
activity_service = ActivityService()


def get_tenant_id(x_tenant_id: Optional[str] = Header(None)) -> int:
    if x_tenant_id is None:
        raise HTTPException(status_code=400, detail="X-Tenant-Id header is required")
    try:
        return int(x_tenant_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="X-Tenant-Id must be an integer")


def get_user_id(x_user_id: Optional[str] = Header("1")) -> int:
    try:
        return int(x_user_id)
    except ValueError:
        return 1


@router.post("/", response_model=ActivityResponse, status_code=201)
def create_activity(
    activity: ActivityCreate,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_tenant_id),
    user_id: int = Depends(get_user_id),
):
    return activity_service.create_activity(db, activity, tenant_id, user_id)


@router.get("/", response_model=List[ActivityResponse])
def list_activities(
    customer_id: Optional[int] = None,
    limit: int = 50,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_tenant_id),
):
    if customer_id is None:
        raise HTTPException(status_code=400, detail="customer_id query parameter is required")
    return activity_service.get_activities_by_customer(db, customer_id, tenant_id, limit)


@router.get("/{activity_id}", response_model=ActivityResponse)
def get_activity(
    activity_id: int,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_tenant_id),
):
    return activity_service.get_activity_by_id(db, activity_id, tenant_id)
