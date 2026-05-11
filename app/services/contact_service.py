from typing import List
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.schemas.schemas import ContactCreate, ContactResponse
from app.repositories.contact_repository import ContactRepository
from app.repositories.customer_repository import CustomerRepository


class ContactService:
    def __init__(self):
        self.contact_repository = ContactRepository()
        self.customer_repository = CustomerRepository()

    def create_contact(
        self, db: Session, customer_id: int, contact_in: ContactCreate, tenant_id: int
    ) -> ContactResponse:
        customer = self.customer_repository.get_by_id(db, customer_id, tenant_id)
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")
        
        contact = self.contact_repository.create_for_customer(
            db=db,
            customer_id=customer_id,
            obj_in=contact_in,
            tenant_id=tenant_id
        )
        
        return ContactResponse.model_validate(contact)

    def get_contacts_by_customer(
        self, db: Session, customer_id: int, tenant_id: int
    ) -> List[ContactResponse]:
        customer = self.customer_repository.get_by_id(db, customer_id, tenant_id)
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")
        
        contacts = self.contact_repository.get_by_customer_id(db, customer_id, tenant_id)
        
        return [ContactResponse.model_validate(contact) for contact in contacts]

    def get_contact_by_id(
        self, db: Session, contact_id: int, tenant_id: int
    ) -> ContactResponse:
        contact = self.contact_repository.get_by_id(db, contact_id, tenant_id)
        if not contact:
            raise HTTPException(status_code=404, detail="Contact not found")
        return ContactResponse.model_validate(contact)
