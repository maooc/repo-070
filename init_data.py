from datetime import datetime
from sqlalchemy import create_engine, text
from app.config import settings
from app.database import Base


def init_default_data():
    engine = create_engine(
        settings.DATABASE_URL,
        connect_args={"check_same_thread": False}
    )
    
    Base.metadata.create_all(bind=engine)
    
    now = datetime.utcnow()
    
    with engine.connect() as conn:
        result = conn.execute(text("SELECT id FROM tenants WHERE id = 1"))
        tenant_exists = result.fetchone() is not None
        
        if not tenant_exists:
            conn.execute(
                text("INSERT INTO tenants (id, name, created_at, updated_at) VALUES (1, 'Default Tenant', :now, :now)"),
                {"now": now}
            )
            print("Created default Tenant (id=1)")
        else:
            print("Default Tenant already exists")
        
        result = conn.execute(text("SELECT id FROM users WHERE id = 1"))
        user_exists = result.fetchone() is not None
        
        if not user_exists:
            conn.execute(
                text("INSERT INTO users (id, tenant_id, name, email, created_at, updated_at) VALUES (1, 1, 'Default User', 'user@example.com', :now, :now)"),
                {"now": now}
            )
            print("Created default User (id=1, tenant_id=1)")
        else:
            print("Default User already exists")
        
        conn.commit()
    
    print("\nDefault data initialized successfully!")
    print("  - X-Tenant-Id: 1 (Default Tenant)")
    print("  - X-User-Id: 1 (Default User)")


if __name__ == "__main__":
    init_default_data()
