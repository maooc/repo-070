import pytest
from datetime import datetime, timedelta


class TestCustomerAdvancedSearch:
    def test_sort_by_created_at_asc(self, client, setup_test_data):
        tenant1_header = {"X-Tenant-Id": "1"}
        
        response = client.get(
            "/api/customers/",
            params={"sort_by": "created_at", "sort_dir": "asc"},
            headers=tenant1_header
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["total"] == 2
        assert "summary" in data
        assert data["summary"]["total"] == 2
        assert data["summary"]["active_count"] == 2
        assert data["summary"]["archived_count"] == 0

    def test_sort_by_created_at_desc(self, client, setup_test_data):
        tenant1_header = {"X-Tenant-Id": "1"}
        
        response = client.get(
            "/api/customers/",
            params={"sort_by": "created_at", "sort_dir": "desc"},
            headers=tenant1_header
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2

    def test_sort_by_updated_at(self, client, setup_test_data):
        tenant1_header = {"X-Tenant-Id": "1"}
        
        response = client.get(
            "/api/customers/",
            params={"sort_by": "updated_at", "sort_dir": "asc"},
            headers=tenant1_header
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2

    def test_invalid_sort_by_returns_error(self, client, setup_test_data):
        tenant1_header = {"X-Tenant-Id": "1"}
        
        response = client.get(
            "/api/customers/",
            params={"sort_by": "invalid_field"},
            headers=tenant1_header
        )
        
        assert response.status_code == 422

    def test_invalid_sort_dir_returns_error(self, client, setup_test_data):
        tenant1_header = {"X-Tenant-Id": "1"}
        
        response = client.get(
            "/api/customers/",
            params={"sort_dir": "invalid"},
            headers=tenant1_header
        )
        
        assert response.status_code == 422

    def test_default_sorting_is_created_at_desc(self, client, setup_test_data):
        tenant1_header = {"X-Tenant-Id": "1"}
        
        response = client.get(
            "/api/customers/",
            headers=tenant1_header
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2
        assert "summary" in data

    def test_combined_filters_with_keyword_and_status(self, client, setup_test_data):
        tenant1_header = {"X-Tenant-Id": "1"}
        
        response = client.get(
            "/api/customers/",
            params={
                "keyword": "Acme",
                "status": "active",
                "sort_by": "created_at",
                "sort_dir": "desc"
            },
            headers=tenant1_header
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["items"][0]["name"] == "Acme Corporation"
        assert data["summary"]["total"] == 1
        assert data["summary"]["active_count"] == 1
        assert data["summary"]["archived_count"] == 0

    def test_combined_filters_with_responsible_id_and_sort(self, client, setup_test_data):
        tenant1_header = {"X-Tenant-Id": "1"}
        
        response = client.get(
            "/api/customers/",
            params={
                "responsible_id": 1,
                "sort_by": "updated_at",
                "sort_dir": "asc"
            },
            headers=tenant1_header
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "summary" in data

    def test_created_at_start_filter(self, client, test_db):
        from app.models.models import Tenant, User, Customer, CustomerStatus
        
        tenant = Tenant(id=1, name="Test Tenant")
        test_db.add(tenant)
        test_db.commit()
        
        user = User(id=1, tenant_id=1, name="Test User", email="test@example.com")
        test_db.add(user)
        test_db.commit()
        
        now = datetime.utcnow()
        yesterday = now - timedelta(days=1)
        two_days_ago = now - timedelta(days=2)
        
        customer_old = Customer(
            id=1,
            tenant_id=1,
            name="Old Customer",
            status=CustomerStatus.ACTIVE,
            creator_id=1,
            created_at=two_days_ago
        )
        customer_new = Customer(
            id=2,
            tenant_id=1,
            name="New Customer",
            status=CustomerStatus.ACTIVE,
            creator_id=1,
            created_at=now
        )
        test_db.add_all([customer_old, customer_new])
        test_db.commit()
        
        tenant_header = {"X-Tenant-Id": "1"}
        
        response = client.get(
            "/api/customers/",
            params={"created_at_start": yesterday.isoformat()},
            headers=tenant_header
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["items"][0]["name"] == "New Customer"
        assert data["summary"]["total"] == 1

    def test_created_at_end_filter(self, client, test_db):
        from app.models.models import Tenant, User, Customer, CustomerStatus
        
        tenant = Tenant(id=1, name="Test Tenant")
        test_db.add(tenant)
        test_db.commit()
        
        user = User(id=1, tenant_id=1, name="Test User", email="test@example.com")
        test_db.add(user)
        test_db.commit()
        
        now = datetime.utcnow()
        yesterday = now - timedelta(days=1)
        two_days_ago = now - timedelta(days=2)
        
        customer_old = Customer(
            id=1,
            tenant_id=1,
            name="Old Customer",
            status=CustomerStatus.ACTIVE,
            creator_id=1,
            created_at=two_days_ago
        )
        customer_new = Customer(
            id=2,
            tenant_id=1,
            name="New Customer",
            status=CustomerStatus.ACTIVE,
            creator_id=1,
            created_at=now
        )
        test_db.add_all([customer_old, customer_new])
        test_db.commit()
        
        tenant_header = {"X-Tenant-Id": "1"}
        
        response = client.get(
            "/api/customers/",
            params={"created_at_end": yesterday.isoformat()},
            headers=tenant_header
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["items"][0]["name"] == "Old Customer"

    def test_created_at_range_filter(self, client, test_db):
        from app.models.models import Tenant, User, Customer, CustomerStatus
        
        tenant = Tenant(id=1, name="Test Tenant")
        test_db.add(tenant)
        test_db.commit()
        
        user = User(id=1, tenant_id=1, name="Test User", email="test@example.com")
        test_db.add(user)
        test_db.commit()
        
        now = datetime.utcnow()
        yesterday = now - timedelta(days=1)
        two_days_ago = now - timedelta(days=2)
        three_days_ago = now - timedelta(days=3)
        
        customer_very_old = Customer(
            id=1,
            tenant_id=1,
            name="Very Old Customer",
            status=CustomerStatus.ACTIVE,
            creator_id=1,
            created_at=three_days_ago
        )
        customer_mid = Customer(
            id=2,
            tenant_id=1,
            name="Mid Customer",
            status=CustomerStatus.ACTIVE,
            creator_id=1,
            created_at=two_days_ago
        )
        customer_new = Customer(
            id=3,
            tenant_id=1,
            name="New Customer",
            status=CustomerStatus.ACTIVE,
            creator_id=1,
            created_at=now
        )
        test_db.add_all([customer_very_old, customer_mid, customer_new])
        test_db.commit()
        
        tenant_header = {"X-Tenant-Id": "1"}
        
        response = client.get(
            "/api/customers/",
            params={
                "created_at_start": (yesterday - timedelta(hours=1)).isoformat(),
                "created_at_end": (yesterday + timedelta(hours=1)).isoformat()
            },
            headers=tenant_header
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 0

    def test_created_at_start_exact_boundary(self, client, test_db):
        from app.models.models import Tenant, User, Customer, CustomerStatus
        
        tenant = Tenant(id=1, name="Test Tenant")
        test_db.add(tenant)
        test_db.commit()
        
        user = User(id=1, tenant_id=1, name="Test User", email="test@example.com")
        test_db.add(user)
        test_db.commit()
        
        now = datetime.utcnow()
        boundary_time = datetime(2024, 1, 15, 10, 30, 0)
        
        customer_before = Customer(
            id=1,
            tenant_id=1,
            name="Before Boundary",
            status=CustomerStatus.ACTIVE,
            creator_id=1,
            created_at=datetime(2024, 1, 15, 10, 0, 0)
        )
        customer_exact = Customer(
            id=2,
            tenant_id=1,
            name="Exact Boundary",
            status=CustomerStatus.ACTIVE,
            creator_id=1,
            created_at=boundary_time
        )
        customer_after = Customer(
            id=3,
            tenant_id=1,
            name="After Boundary",
            status=CustomerStatus.ACTIVE,
            creator_id=1,
            created_at=datetime(2024, 1, 15, 11, 0, 0)
        )
        test_db.add_all([customer_before, customer_exact, customer_after])
        test_db.commit()
        
        tenant_header = {"X-Tenant-Id": "1"}
        
        response = client.get(
            "/api/customers/",
            params={"created_at_start": boundary_time.isoformat()},
            headers=tenant_header
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2
        
        customer_names = [c["name"] for c in data["items"]]
        assert "Exact Boundary" in customer_names
        assert "After Boundary" in customer_names
        assert "Before Boundary" not in customer_names
        
        assert data["summary"]["total"] == 2

    def test_created_at_end_exact_boundary(self, client, test_db):
        from app.models.models import Tenant, User, Customer, CustomerStatus
        
        tenant = Tenant(id=1, name="Test Tenant")
        test_db.add(tenant)
        test_db.commit()
        
        user = User(id=1, tenant_id=1, name="Test User", email="test@example.com")
        test_db.add(user)
        test_db.commit()
        
        boundary_time = datetime(2024, 1, 15, 10, 30, 0)
        
        customer_before = Customer(
            id=1,
            tenant_id=1,
            name="Before Boundary",
            status=CustomerStatus.ACTIVE,
            creator_id=1,
            created_at=datetime(2024, 1, 15, 10, 0, 0)
        )
        customer_exact = Customer(
            id=2,
            tenant_id=1,
            name="Exact Boundary",
            status=CustomerStatus.ACTIVE,
            creator_id=1,
            created_at=boundary_time
        )
        customer_after = Customer(
            id=3,
            tenant_id=1,
            name="After Boundary",
            status=CustomerStatus.ACTIVE,
            creator_id=1,
            created_at=datetime(2024, 1, 15, 11, 0, 0)
        )
        test_db.add_all([customer_before, customer_exact, customer_after])
        test_db.commit()
        
        tenant_header = {"X-Tenant-Id": "1"}
        
        response = client.get(
            "/api/customers/",
            params={"created_at_end": boundary_time.isoformat()},
            headers=tenant_header
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2
        
        customer_names = [c["name"] for c in data["items"]]
        assert "Before Boundary" in customer_names
        assert "Exact Boundary" in customer_names
        assert "After Boundary" not in customer_names
        
        assert data["summary"]["total"] == 2

    def test_created_at_range_both_boundaries_exact(self, client, test_db):
        from app.models.models import Tenant, User, Customer, CustomerStatus
        
        tenant = Tenant(id=1, name="Test Tenant")
        test_db.add(tenant)
        test_db.commit()
        
        user = User(id=1, tenant_id=1, name="Test User", email="test@example.com")
        test_db.add(user)
        test_db.commit()
        
        start_time = datetime(2024, 1, 15, 10, 0, 0)
        end_time = datetime(2024, 1, 15, 12, 0, 0)
        
        customer_before = Customer(
            id=1,
            tenant_id=1,
            name="Before Range",
            status=CustomerStatus.ACTIVE,
            creator_id=1,
            created_at=datetime(2024, 1, 15, 9, 0, 0)
        )
        customer_at_start = Customer(
            id=2,
            tenant_id=1,
            name="At Start Boundary",
            status=CustomerStatus.ACTIVE,
            creator_id=1,
            created_at=start_time
        )
        customer_in_range = Customer(
            id=3,
            tenant_id=1,
            name="In Range",
            status=CustomerStatus.ACTIVE,
            creator_id=1,
            created_at=datetime(2024, 1, 15, 11, 0, 0)
        )
        customer_at_end = Customer(
            id=4,
            tenant_id=1,
            name="At End Boundary",
            status=CustomerStatus.ACTIVE,
            creator_id=1,
            created_at=end_time
        )
        customer_after = Customer(
            id=5,
            tenant_id=1,
            name="After Range",
            status=CustomerStatus.ACTIVE,
            creator_id=1,
            created_at=datetime(2024, 1, 15, 13, 0, 0)
        )
        test_db.add_all([
            customer_before, customer_at_start, customer_in_range, 
            customer_at_end, customer_after
        ])
        test_db.commit()
        
        tenant_header = {"X-Tenant-Id": "1"}
        
        response = client.get(
            "/api/customers/",
            params={
                "created_at_start": start_time.isoformat(),
                "created_at_end": end_time.isoformat()
            },
            headers=tenant_header
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 3
        
        customer_names = [c["name"] for c in data["items"]]
        assert "At Start Boundary" in customer_names
        assert "In Range" in customer_names
        assert "At End Boundary" in customer_names
        assert "Before Range" not in customer_names
        assert "After Range" not in customer_names
        
        assert data["summary"]["total"] == 3

    def test_archive_status_summary(self, client, test_db):
        from app.models.models import Tenant, User, Customer, CustomerStatus
        
        tenant = Tenant(id=1, name="Test Tenant")
        test_db.add(tenant)
        test_db.commit()
        
        user = User(id=1, tenant_id=1, name="Test User", email="test@example.com")
        test_db.add(user)
        test_db.commit()
        
        active1 = Customer(
            id=1,
            tenant_id=1,
            name="Active Customer 1",
            status=CustomerStatus.ACTIVE,
            creator_id=1
        )
        active2 = Customer(
            id=2,
            tenant_id=1,
            name="Active Customer 2",
            status=CustomerStatus.ACTIVE,
            creator_id=1
        )
        archived = Customer(
            id=3,
            tenant_id=1,
            name="Archived Customer",
            status=CustomerStatus.ARCHIVED,
            creator_id=1
        )
        test_db.add_all([active1, active2, archived])
        test_db.commit()
        
        tenant_header = {"X-Tenant-Id": "1"}
        
        response = client.get(
            "/api/customers/",
            headers=tenant_header
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["summary"]["total"] == 3
        assert data["summary"]["active_count"] == 2
        assert data["summary"]["archived_count"] == 1

    def test_archive_status_filter_with_summary(self, client, test_db):
        from app.models.models import Tenant, User, Customer, CustomerStatus
        
        tenant = Tenant(id=1, name="Test Tenant")
        test_db.add(tenant)
        test_db.commit()
        
        user = User(id=1, tenant_id=1, name="Test User", email="test@example.com")
        test_db.add(user)
        test_db.commit()
        
        active1 = Customer(
            id=1,
            tenant_id=1,
            name="Active Customer 1",
            status=CustomerStatus.ACTIVE,
            creator_id=1
        )
        active2 = Customer(
            id=2,
            tenant_id=1,
            name="Active Customer 2",
            status=CustomerStatus.ACTIVE,
            creator_id=1
        )
        archived = Customer(
            id=3,
            tenant_id=1,
            name="Archived Customer",
            status=CustomerStatus.ARCHIVED,
            creator_id=1
        )
        test_db.add_all([active1, active2, archived])
        test_db.commit()
        
        tenant_header = {"X-Tenant-Id": "1"}
        
        response = client.get(
            "/api/customers/",
            params={"status": "archived"},
            headers=tenant_header
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["summary"]["total"] == 1
        assert data["summary"]["active_count"] == 0
        assert data["summary"]["archived_count"] == 1

    def test_tenant_isolation_with_summary(self, client, test_db):
        from app.models.models import Tenant, User, Customer, CustomerStatus
        
        tenant1 = Tenant(id=1, name="Tenant 1")
        tenant2 = Tenant(id=2, name="Tenant 2")
        test_db.add_all([tenant1, tenant2])
        test_db.commit()
        
        user1 = User(id=1, tenant_id=1, name="User 1", email="user1@example.com")
        user2 = User(id=2, tenant_id=2, name="User 2", email="user2@example.com")
        test_db.add_all([user1, user2])
        test_db.commit()
        
        customer_t1 = Customer(
            id=1,
            tenant_id=1,
            name="Tenant 1 Customer",
            status=CustomerStatus.ACTIVE,
            creator_id=1
        )
        customer_t2_1 = Customer(
            id=2,
            tenant_id=2,
            name="Tenant 2 Active",
            status=CustomerStatus.ACTIVE,
            creator_id=2
        )
        customer_t2_2 = Customer(
            id=3,
            tenant_id=2,
            name="Tenant 2 Archived",
            status=CustomerStatus.ARCHIVED,
            creator_id=2
        )
        test_db.add_all([customer_t1, customer_t2_1, customer_t2_2])
        test_db.commit()
        
        tenant1_header = {"X-Tenant-Id": "1"}
        tenant2_header = {"X-Tenant-Id": "2"}
        
        response1 = client.get("/api/customers/", headers=tenant1_header)
        assert response1.status_code == 200
        data1 = response1.json()
        assert data1["summary"]["total"] == 1
        assert data1["summary"]["active_count"] == 1
        assert data1["summary"]["archived_count"] == 0
        
        response2 = client.get("/api/customers/", headers=tenant2_header)
        assert response2.status_code == 200
        data2 = response2.json()
        assert data2["summary"]["total"] == 2
        assert data2["summary"]["active_count"] == 1
        assert data2["summary"]["archived_count"] == 1

    def test_combined_all_filters(self, client, test_db):
        from app.models.models import Tenant, User, Customer, CustomerStatus
        
        tenant = Tenant(id=1, name="Test Tenant")
        test_db.add(tenant)
        test_db.commit()
        
        user = User(id=1, tenant_id=1, name="Test User", email="test@example.com")
        test_db.add(user)
        test_db.commit()
        
        now = datetime.utcnow()
        yesterday = now - timedelta(days=1)
        
        customer1 = Customer(
            id=1,
            tenant_id=1,
            name="Alpha Corp",
            status=CustomerStatus.ACTIVE,
            creator_id=1,
            responsible_id=1,
            created_at=now
        )
        customer2 = Customer(
            id=2,
            tenant_id=1,
            name="Beta Industries",
            status=CustomerStatus.ACTIVE,
            creator_id=1,
            responsible_id=1,
            created_at=yesterday
        )
        customer3 = Customer(
            id=3,
            tenant_id=1,
            name="Gamma Archived",
            status=CustomerStatus.ARCHIVED,
            creator_id=1,
            created_at=yesterday
        )
        test_db.add_all([customer1, customer2, customer3])
        test_db.commit()
        
        tenant_header = {"X-Tenant-Id": "1"}
        
        response = client.get(
            "/api/customers/",
            params={
                "keyword": "Alpha",
                "status": "active",
                "responsible_id": 1,
                "created_at_start": (now - timedelta(hours=1)).isoformat(),
                "created_at_end": (now + timedelta(hours=1)).isoformat(),
                "sort_by": "created_at",
                "sort_dir": "desc",
                "page": 1,
                "page_size": 10
            },
            headers=tenant_header
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["items"][0]["name"] == "Alpha Corp"
        assert data["summary"]["total"] == 1
        assert data["summary"]["active_count"] == 1
        assert data["summary"]["archived_count"] == 0
