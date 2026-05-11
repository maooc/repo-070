from typing import List, Optional
from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.schemas import ContactCreate, ContactResponse
from app.services.contact_service import ContactService

router = APIRouter()
contact_service = ContactService()


def get_tenant_id(x_tenant_id: Optional[str] = Header(None)) -> int:
    if x_tenant_id is None:
        raise HTTPException(status_code=400, detail="X-Tenant-Id header is required")
    try:
        return int(x_tenant_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="X-Tenant-Id must be an integer")


@router.post("/", response_model=ContactResponse, status_code=201)
def create_contact(
    customer_id: int,
    contact: ContactCreate,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_tenant_id),
):
    return contact_service.create_contact(db, customer_id, contact, tenant_id)


@router.get("/", response_model=List[ContactResponse])
def list_contacts(
    customer_id: int,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_tenant_id),
):
    return contact_service.get_contacts_by_customer(db, customer_id, tenant_id)


@router.get("/{contact_id}", response_model=ContactResponse)
def get_contact(
    customer_id: int,
    contact_id: int,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_tenant_id),
):
    return contact_service.get_contact_by_id(db, contact_id, tenant_id)
