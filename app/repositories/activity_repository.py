from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.models import Activity
from app.schemas.schemas import ActivityCreate
from app.repositories.base_repository import BaseRepository


class ActivityRepository(BaseRepository[Activity, ActivityCreate, dict]):
    def __init__(self):
        super().__init__(Activity)

    def get_by_customer_id(
        self, db: Session, customer_id: int, tenant_id: int, limit: int = 50
    ) -> List[Activity]:
        from sqlalchemy import desc
        return db.query(Activity).filter(
            Activity.customer_id == customer_id,
            Activity.tenant_id == tenant_id
        ).order_by(desc(Activity.created_at)).limit(limit).all()

    def create_with_user(
        self, db: Session, obj_in: ActivityCreate, tenant_id: int, user_id: int
    ) -> Activity:
        obj_in_data = obj_in.model_dump()
        obj_in_data["tenant_id"] = tenant_id
        obj_in_data["user_id"] = user_id
        db_obj = Activity(**obj_in_data)
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def get_latest_by_customer(
        self, db: Session, customer_id: int, tenant_id: int
    ) -> Optional[Activity]:
        from sqlalchemy import desc
        return db.query(Activity).filter(
            Activity.customer_id == customer_id,
            Activity.tenant_id == tenant_id
        ).order_by(desc(Activity.created_at)).first()
