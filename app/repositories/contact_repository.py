from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.models import Contact
from app.schemas.schemas import ContactCreate
from app.repositories.base_repository import BaseRepository


class ContactRepository(BaseRepository[Contact, ContactCreate, dict]):
    def __init__(self):
        super().__init__(Contact)

    def get_by_customer_id(self, db: Session, customer_id: int, tenant_id: int) -> List[Contact]:
        return db.query(Contact).filter(
            Contact.customer_id == customer_id,
            Contact.tenant_id == tenant_id
        ).order_by(Contact.is_primary.desc(), Contact.created_at.asc()).all()

    def create_for_customer(
        self, db: Session, customer_id: int, obj_in: ContactCreate, tenant_id: int
    ) -> Contact:
        obj_in_data = obj_in.model_dump()
        obj_in_data["customer_id"] = customer_id
        obj_in_data["tenant_id"] = tenant_id
        db_obj = Contact(**obj_in_data)
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def get_primary_contact(self, db: Session, customer_id: int, tenant_id: int) -> Optional[Contact]:
        return db.query(Contact).filter(
            Contact.customer_id == customer_id,
            Contact.tenant_id == tenant_id,
            Contact.is_primary == 1
        ).first()
