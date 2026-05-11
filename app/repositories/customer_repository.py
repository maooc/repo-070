from datetime import datetime
from typing import List, Optional, Tuple
from sqlalchemy import or_
from sqlalchemy.orm import Session
from app.models.models import Customer, CustomerStatus
from app.schemas.schemas import CustomerCreate, CustomerUpdate, CustomerSortField, SortDirection
from app.repositories.base_repository import BaseRepository
from sqlalchemy import func


class CustomerRepository(BaseRepository[Customer, CustomerCreate, CustomerUpdate]):
    def __init__(self):
        super().__init__(Customer)

    def _build_search_query(
        self,
        db: Session,
        tenant_id: int,
        keyword: Optional[str] = None,
        status: Optional[CustomerStatus] = None,
        responsible_id: Optional[int] = None,
        created_at_start: Optional[datetime] = None,
        created_at_end: Optional[datetime] = None,
    ):
        query = db.query(Customer).filter(Customer.tenant_id == tenant_id)

        if keyword:
            keyword = f"%{keyword}%"
            query = query.filter(
                or_(
                    Customer.name.ilike(keyword),
                    Customer.email.ilike(keyword),
                    Customer.phone.ilike(keyword),
                    Customer.industry.ilike(keyword),
                )
            )

        if status:
            query = query.filter(Customer.status == status)

        if responsible_id:
            query = query.filter(Customer.responsible_id == responsible_id)

        if created_at_start:
            query = query.filter(Customer.created_at >= created_at_start)

        if created_at_end:
            query = query.filter(Customer.created_at <= created_at_end)

        return query

    def _apply_sorting(
        self,
        query,
        sort_by: Optional[CustomerSortField] = None,
        sort_dir: Optional[SortDirection] = None,
    ):
        sort_field = sort_by if sort_by else CustomerSortField.CREATED_AT
        direction = sort_dir if sort_dir else SortDirection.DESC

        sort_column = {
            CustomerSortField.CREATED_AT: Customer.created_at,
            CustomerSortField.UPDATED_AT: Customer.updated_at,
        }.get(sort_field, Customer.created_at)

        if direction == SortDirection.ASC:
            return query.order_by(sort_column.asc())
        else:
            return query.order_by(sort_column.desc())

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
    ) -> Tuple[List[Customer], int]:
        query = self._build_search_query(
            db=db,
            tenant_id=tenant_id,
            keyword=keyword,
            status=status,
            responsible_id=responsible_id,
            created_at_start=created_at_start,
            created_at_end=created_at_end,
        )

        total = query.count()

        query = self._apply_sorting(query, sort_by, sort_dir)

        offset = (page - 1) * page_size
        customers = query.offset(offset).limit(page_size).all()

        return customers, total

    def get_customers_summary(
        self,
        db: Session,
        tenant_id: int,
        keyword: Optional[str] = None,
        status: Optional[CustomerStatus] = None,
        responsible_id: Optional[int] = None,
        created_at_start: Optional[datetime] = None,
        created_at_end: Optional[datetime] = None,
    ) -> dict:
        query = self._build_search_query(
            db=db,
            tenant_id=tenant_id,
            keyword=keyword,
            status=status,
            responsible_id=responsible_id,
            created_at_start=created_at_start,
            created_at_end=created_at_end,
        )

        total = query.count()

        active_count = query.filter(Customer.status == CustomerStatus.ACTIVE).count()
        archived_count = query.filter(Customer.status == CustomerStatus.ARCHIVED).count()

        return {
            "total": total,
            "active_count": active_count,
            "archived_count": archived_count,
        }

    def get_with_details(self, db: Session, id: int, tenant_id: int) -> Optional[Customer]:
        from app.models.models import Contact, Activity

        customer = db.query(Customer).filter(
            Customer.id == id,
            Customer.tenant_id == tenant_id
        ).first()

        if not customer:
            return None

        return customer

    def get_contact_count(self, db: Session, customer_id: int, tenant_id: int) -> int:
        from app.models.models import Contact
        return db.query(Contact).filter(
            Contact.customer_id == customer_id,
            Contact.tenant_id == tenant_id
        ).count()

    def get_last_activity_time(self, db: Session, customer_id: int, tenant_id: int) -> Optional:
        from app.models.models import Activity
        from sqlalchemy import desc

        activity = db.query(Activity).filter(
            Activity.customer_id == customer_id,
            Activity.tenant_id == tenant_id
        ).order_by(desc(Activity.created_at)).first()

        if activity:
            return activity.created_at
        return None

    def get_recent_activities(self, db: Session, customer_id: int, tenant_id: int, limit: int = 5) -> List:
        from app.models.models import Activity
        from sqlalchemy import desc

        return db.query(Activity).filter(
            Activity.customer_id == customer_id,
            Activity.tenant_id == tenant_id
        ).order_by(desc(Activity.created_at)).limit(limit).all()

    def archive(self, db: Session, id: int, tenant_id: int) -> Optional[Customer]:
        customer = self.get_by_id(db, id, tenant_id)
        if customer:
            customer.status = CustomerStatus.ARCHIVED
            db.add(customer)
            db.commit()
            db.refresh(customer)
        return customer
