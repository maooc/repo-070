from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from app.database import Base
import enum


class ActivityType(str, enum.Enum):
    PHONE = "phone"
    EMAIL = "email"
    MEETING = "meeting"
    NOTE = "note"


class CustomerStatus(str, enum.Enum):
    ACTIVE = "active"
    ARCHIVED = "archived"


class Tenant(Base):
    __tablename__ = "tenants"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    users = relationship("User", back_populates="tenant")
    customers = relationship("Customer", back_populates="tenant")
    contacts = relationship("Contact", back_populates="tenant")
    activities = relationship("Activity", back_populates="tenant")


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=False, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    tenant = relationship("Tenant", back_populates="users")
    customers_created = relationship(
        "Customer", 
        foreign_keys="Customer.creator_id",
        back_populates="creator"
    )
    customers_responsible = relationship(
        "Customer", 
        foreign_keys="Customer.responsible_id",
        back_populates="responsible_user"
    )
    activities = relationship("Activity", back_populates="user")


class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=False, index=True)
    name = Column(String(255), nullable=False, index=True)
    phone = Column(String(50))
    email = Column(String(255))
    address = Column(Text)
    industry = Column(String(100))
    website = Column(String(255))
    description = Column(Text)
    status = Column(String(20), default=CustomerStatus.ACTIVE, index=True)
    creator_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    responsible_id = Column(Integer, ForeignKey("users.id"), index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    tenant = relationship("Tenant", back_populates="customers")
    creator = relationship("User", foreign_keys=[creator_id], back_populates="customers_created")
    responsible_user = relationship("User", foreign_keys=[responsible_id], back_populates="customers_responsible")
    contacts = relationship("Contact", back_populates="customer", cascade="all, delete-orphan")
    activities = relationship("Activity", back_populates="customer", cascade="all, delete-orphan")


class Contact(Base):
    __tablename__ = "contacts"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=False, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False, index=True)
    name = Column(String(100), nullable=False)
    phone = Column(String(50))
    email = Column(String(255))
    position = Column(String(100))
    department = Column(String(100))
    is_primary = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    tenant = relationship("Tenant", back_populates="contacts")
    customer = relationship("Customer", back_populates="contacts")
    activities = relationship("Activity", back_populates="contact")


class Activity(Base):
    __tablename__ = "activities"

    id = Column(Integer, primary_key=True, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=False, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False, index=True)
    contact_id = Column(Integer, ForeignKey("contacts.id"), index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    type = Column(String(20), nullable=False, index=True)
    content = Column(Text, nullable=False)
    scheduled_at = Column(DateTime)
    completed_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    tenant = relationship("Tenant", back_populates="activities")
    customer = relationship("Customer", back_populates="activities")
    contact = relationship("Contact", back_populates="activities")
    user = relationship("User", back_populates="activities")
