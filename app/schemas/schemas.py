from datetime import datetime
from typing import Optional, List
from enum import Enum
from pydantic import BaseModel, Field
from app.models.models import ActivityType, CustomerStatus


class SortDirection(str, Enum):
    ASC = "asc"
    DESC = "desc"


class CustomerSortField(str, Enum):
    CREATED_AT = "created_at"
    UPDATED_AT = "updated_at"


class UserBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: str = Field(..., min_length=1, max_length=255)


class UserCreate(UserBase):
    pass


class UserResponse(UserBase):
    id: int
    tenant_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TenantBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)


class TenantCreate(TenantBase):
    pass


class TenantResponse(TenantBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ContactBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    phone: Optional[str] = Field(None, max_length=50)
    email: Optional[str] = Field(None, max_length=255)
    position: Optional[str] = Field(None, max_length=100)
    department: Optional[str] = Field(None, max_length=100)
    is_primary: bool = False


class ContactCreate(ContactBase):
    pass


class ContactResponse(ContactBase):
    id: int
    customer_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ActivityBase(BaseModel):
    type: ActivityType
    content: str = Field(..., min_length=1)
    contact_id: Optional[int] = None
    scheduled_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


class ActivityCreate(ActivityBase):
    customer_id: int


class ActivityResponse(ActivityBase):
    id: int
    customer_id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CustomerBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    phone: Optional[str] = Field(None, max_length=50)
    email: Optional[str] = Field(None, max_length=255)
    address: Optional[str] = None
    industry: Optional[str] = Field(None, max_length=100)
    website: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    responsible_id: Optional[int] = None


class CustomerCreate(CustomerBase):
    pass


class CustomerUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    phone: Optional[str] = Field(None, max_length=50)
    email: Optional[str] = Field(None, max_length=255)
    address: Optional[str] = None
    industry: Optional[str] = Field(None, max_length=100)
    website: Optional[str] = Field(None, max_length=255)
    description: Optional[str] = None
    responsible_id: Optional[int] = None
    status: Optional[CustomerStatus] = None


class CustomerResponse(CustomerBase):
    id: int
    creator_id: int
    status: CustomerStatus
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CustomerDetailResponse(CustomerBase):
    id: int
    creator_id: int
    responsible_id: Optional[int]
    status: CustomerStatus
    created_at: datetime
    updated_at: datetime
    contact_count: int
    last_activity_at: Optional[datetime] = None
    recent_activities: List[ActivityResponse] = []

    class Config:
        from_attributes = True


class CustomerSummary(BaseModel):
    total: int
    active_count: int
    archived_count: int


class PaginatedResponse(BaseModel):
    items: List[CustomerResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
    summary: Optional[CustomerSummary] = None


class ErrorResponse(BaseModel):
    error: dict


class ActivitySummary(BaseModel):
    id: int
    type: ActivityType
    content: str
    created_at: datetime
