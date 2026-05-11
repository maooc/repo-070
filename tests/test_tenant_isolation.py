import pytest


class TestTenantIsolation:
    def test_cannot_access_other_tenant_customer(self, client, setup_test_data):
        tenant1_customer_id = setup_test_data["customer1"].id
        tenant2_header = {"X-Tenant-Id": "2"}
        
        response = client.get(
            f"/api/customers/{tenant1_customer_id}",
            headers=tenant2_header
        )
        
        assert response.status_code == 404
        assert response.json()["error"]["message"] == "Customer not found"

    def test_tenant_can_access_own_customer(self, client, setup_test_data):
        tenant1_customer_id = setup_test_data["customer1"].id
        tenant1_header = {"X-Tenant-Id": "1"}
        
        response = client.get(
            f"/api/customers/{tenant1_customer_id}",
            headers=tenant1_header
        )
        
        assert response.status_code == 200
        assert response.json()["name"] == "Acme Corporation"

    def test_list_only_returns_own_tenants_customers(self, client, setup_test_data):
        tenant1_header = {"X-Tenant-Id": "1"}
        
        response = client.get(
            "/api/customers/",
            headers=tenant1_header
        )
        
        assert response.status_code == 200
        data = response.json()
        
        customer_names = [c["name"] for c in data["items"]]
        assert "Acme Corporation" in customer_names
        assert "Beta Industries" in customer_names
        assert "Another Company" not in customer_names

    def test_create_customer_belongs_to_correct_tenant(self, client, setup_test_data):
        tenant1_header = {"X-Tenant-Id": "1", "X-User-Id": "1"}
        
        customer_data = {
            "name": "New Customer",
            "email": "new@example.com",
            "phone": "555-9999"
        }
        
        response = client.post(
            "/api/customers/",
            json=customer_data,
            headers=tenant1_header
        )
        
        assert response.status_code == 201
        new_customer_id = response.json()["id"]
        
        tenant2_header = {"X-Tenant-Id": "2"}
        response2 = client.get(
            f"/api/customers/{new_customer_id}",
            headers=tenant2_header
        )
        
        assert response2.status_code == 404

    def test_missing_tenant_header_returns_error(self, client):
        response = client.get("/api/customers/")
        
        assert response.status_code == 400
        assert response.json()["error"]["message"] == "X-Tenant-Id header is required"

    def test_invalid_tenant_header_returns_error(self, client):
        headers = {"X-Tenant-Id": "invalid"}
        response = client.get("/api/customers/", headers=headers)
        
        assert response.status_code == 400
        assert response.json()["error"]["message"] == "X-Tenant-Id must be an integer"
