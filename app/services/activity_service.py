from typing import List, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.schemas.schemas import ActivityCreate, ActivityResponse
from app.repositories.activity_repository import ActivityRepository
from app.repositories.customer_repository import CustomerRepository
from app.repositories.contact_repository import ContactRepository


class ActivityService:
    def __init__(self):
        self.activity_repository = ActivityRepository()
        self.customer_repository = CustomerRepository()
        self.contact_repository = ContactRepository()

    def create_activity(
        self, db: Session, activity_in: ActivityCreate, tenant_id: int, user_id: int
    ) -> ActivityResponse:
        customer = self.customer_repository.get_by_id(db, activity_in.customer_id, tenant_id)
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")
        
        if activity_in.contact_id:
            contact = self.contact_repository.get_by_id(db, activity_in.contact_id, tenant_id)
            if not contact:
                raise HTTPException(status_code=404, detail="Contact not found")
        
        activity = self.activity_repository.create_with_user(
            db=db,
            obj_in=activity_in,
            tenant_id=tenant_id,
            user_id=user_id
        )
        
        return ActivityResponse.model_validate(activity)

    def get_activities_by_customer(
        self, db: Session, customer_id: int, tenant_id: int, limit: int = 50
    ) -> List[ActivityResponse]:
        customer = self.customer_repository.get_by_id(db, customer_id, tenant_id)
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")
        
        activities = self.activity_repository.get_by_customer_id(db, customer_id, tenant_id, limit)
        
        return [ActivityResponse.model_validate(activity) for activity in activities]

    def get_activity_by_id(
        self, db: Session, activity_id: int, tenant_id: int
    ) -> ActivityResponse:
        activity = self.activity_repository.get_by_id(db, activity_id, tenant_id)
        if not activity:
            raise HTTPException(status_code=404, detail="Activity not found")
        return ActivityResponse.model_validate(activity)
