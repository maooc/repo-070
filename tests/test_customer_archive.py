import pytest


class TestCustomerArchive:
    def test_archive_customer_success(self, client, setup_test_data):
        tenant1_header = {"X-Tenant-Id": "1"}
        customer_id = setup_test_data["customer1"].id
        
        response = client.post(
            f"/api/customers/{customer_id}/archive",
            headers=tenant1_header
        )
        
        assert response.status_code == 200
        assert response.json()["status"] == "archived"

    def test_archive_other_tenant_customer_fails(self, client, setup_test_data):
        tenant1_customer_id = setup_test_data["customer1"].id
        tenant2_header = {"X-Tenant-Id": "2"}
        
        response = client.post(
            f"/api/customers/{tenant1_customer_id}/archive",
            headers=tenant2_header
        )
        
        assert response.status_code == 404
        assert response.json()["error"]["message"] == "Customer not found"

    def test_archived_customer_in_list_with_status_filter(self, client, setup_test_data):
        tenant1_header = {"X-Tenant-Id": "1"}
        customer_id = setup_test_data["customer1"].id
        
        client.post(
            f"/api/customers/{customer_id}/archive",
            headers=tenant1_header
        )
        
        response = client.get(
            "/api/customers/",
            params={"status": "archived"},
            headers=tenant1_header
        )
        
        assert response.status_code == 200
        data = response.json()
        
        archived_names = [c["name"] for c in data["items"]]
        assert "Acme Corporation" in archived_names

    def test_update_archived_customer_status(self, client, setup_test_data):
        tenant1_header = {"X-Tenant-Id": "1"}
        customer_id = setup_test_data["customer1"].id
        
        client.post(
            f"/api/customers/{customer_id}/archive",
            headers=tenant1_header
        )
        
        response = client.put(
            f"/api/customers/{customer_id}",
            json={"status": "active"},
            headers=tenant1_header
        )
        
        assert response.status_code == 200
        assert response.json()["status"] == "active"

    def test_archive_nonexistent_customer_fails(self, client, setup_test_data):
        tenant1_header = {"X-Tenant-Id": "1"}
        
        response = client.post(
            "/api/customers/9999/archive",
            headers=tenant1_header
        )
        
        assert response.status_code == 404
        assert response.json()["error"]["message"] == "Customer not found"

    def test_customer_detail_shows_archived_status(self, client, setup_test_data):
        tenant1_header = {"X-Tenant-Id": "1"}
        customer_id = setup_test_data["customer1"].id
        
        client.post(
            f"/api/customers/{customer_id}/archive",
            headers=tenant1_header
        )
        
        response = client.get(
            f"/api/customers/{customer_id}",
            headers=tenant1_header
        )
        
        assert response.status_code == 200
        assert response.json()["status"] == "archived"
