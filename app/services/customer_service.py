from datetime import datetime
from typing import List, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.models import Customer, CustomerStatus
from app.schemas.schemas import (
    CustomerCreate, CustomerUpdate, CustomerResponse,
    CustomerDetailResponse, PaginatedResponse, ActivityResponse,
    CustomerSummary, CustomerSortField, SortDirection
)
from app.repositories.customer_repository import CustomerRepository


class CustomerService:
    def __init__(self):
        self.repository = CustomerRepository()

    def create_customer(
        self, db: Session, customer_in: CustomerCreate, tenant_id: int, user_id: int
    ) -> CustomerResponse:
        customer_data = customer_in.model_dump()
        customer_data["creator_id"] = user_id
        
        db_customer = Customer(
            name=customer_data["name"],
            phone=customer_data.get("phone"),
            email=customer_data.get("email"),
            address=customer_data.get("address"),
            industry=customer_data.get("industry"),
            website=customer_data.get("website"),
            description=customer_data.get("description"),
            responsible_id=customer_data.get("responsible_id"),
            creator_id=user_id,
            tenant_id=tenant_id,
            status=CustomerStatus.ACTIVE
        )
        
        db.add(db_customer)
        db.commit()
        db.refresh(db_customer)
        
        return CustomerResponse.model_validate(db_customer)

    def get_customer_by_id(
        self, db: Session, customer_id: int, tenant_id: int
    ) -> CustomerResponse:
        customer = self.repository.get_by_id(db, customer_id, tenant_id)
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")
        return CustomerResponse.model_validate(customer)

    def get_customer_detail(
        self, db: Session, customer_id: int, tenant_id: int
    ) -> CustomerDetailResponse:
        customer = self.repository.get_by_id(db, customer_id, tenant_id)
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")
        
        contact_count = self.repository.get_contact_count(db, customer_id, tenant_id)
        last_activity_at = self.repository.get_last_activity_time(db, customer_id, tenant_id)
        recent_activities = self.repository.get_recent_activities(db, customer_id, tenant_id, limit=5)
        
        activity_responses = [
            ActivityResponse.model_validate(activity) for activity in recent_activities
        ]
        
        return CustomerDetailResponse(
            id=customer.id,
            name=customer.name,
            phone=customer.phone,
            email=customer.email,
            address=customer.address,
            industry=customer.industry,
            website=customer.website,
            description=customer.description,
            responsible_id=customer.responsible_id,
            creator_id=customer.creator_id,
            status=customer.status,
            created_at=customer.created_at,
            updated_at=customer.updated_at,
            contact_count=contact_count,
            last_activity_at=last_activity_at,
            recent_activities=activity_responses
        )

    def search_customers(
        self,
        db: Session,
        tenant_id: int,
        keyword: Optional[str] = None,
        status: Optional[CustomerStatus] = None,
        responsible_id: Optional[int] = None,
        created_at_start: Optional[datetime] = None,
        created_at_end: Optional[datetime] = None,
        sort_by: Optional[CustomerSortField] = None,
        sort_dir: Optional[SortDirection] = None,
        page: int = 1,
        page_size: int = 10,
    ) -> PaginatedResponse:
        customers, total = self.repository.search_customers(
            db=db,
            tenant_id=tenant_id,
            keyword=keyword,
            status=status,
            responsible_id=responsible_id,
            created_at_start=created_at_start,
            created_at_end=created_at_end,
            sort_by=sort_by,
            sort_dir=sort_dir,
            page=page,
            page_size=page_size
        )
        
        summary_data = self.repository.get_customers_summary(
            db=db,
            tenant_id=tenant_id,
            keyword=keyword,
            status=status,
            responsible_id=responsible_id,
            created_at_start=created_at_start,
            created_at_end=created_at_end,
        )
        
        total_pages = (total + page_size - 1) // page_size
        
        customer_responses = [
            CustomerResponse.model_validate(customer) for customer in customers
        ]
        
        summary = CustomerSummary(
            total=summary_data["total"],
            active_count=summary_data["active_count"],
            archived_count=summary_data["archived_count"],
        )
        
        return PaginatedResponse(
            items=customer_responses,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
            summary=summary
        )

    def update_customer(
        self, db: Session, customer_id: int, customer_in: CustomerUpdate, tenant_id: int
    ) -> CustomerResponse:
        customer = self.repository.get_by_id(db, customer_id, tenant_id)
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")
        
        update_data = customer_in.model_dump(exclude_unset=True)
        
        for field, value in update_data.items():
            if value is not None:
                setattr(customer, field, value)
        
        db.commit()
        db.refresh(customer)
        
        return CustomerResponse.model_validate(customer)

    def archive_customer(
        self, db: Session, customer_id: int, tenant_id: int
    ) -> CustomerResponse:
        customer = self.repository.archive(db, customer_id, tenant_id)
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")
        return CustomerResponse.model_validate(customer)
