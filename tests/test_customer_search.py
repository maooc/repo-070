import pytest


class TestCustomerSearch:
    def test_search_by_name_keyword(self, client, setup_test_data):
        tenant1_header = {"X-Tenant-Id": "1"}
        
        response = client.get(
            "/api/customers/",
            params={"keyword": "Acme"},
            headers=tenant1_header
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["items"][0]["name"] == "Acme Corporation"

    def test_search_by_email_keyword(self, client, setup_test_data):
        tenant1_header = {"X-Tenant-Id": "1"}
        
        response = client.get(
            "/api/customers/",
            params={"keyword": "contact@beta.com"},
            headers=tenant1_header
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["items"][0]["name"] == "Beta Industries"

    def test_search_by_phone_keyword(self, client, setup_test_data):
        tenant1_header = {"X-Tenant-Id": "1"}
        
        response = client.get(
            "/api/customers/",
            params={"keyword": "987-654-3210"},
            headers=tenant1_header
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["items"][0]["name"] == "Beta Industries"

    def test_search_by_industry_keyword(self, client, setup_test_data):
        tenant1_header = {"X-Tenant-Id": "1"}
        
        response = client.get(
            "/api/customers/",
            params={"keyword": "Technology"},
            headers=tenant1_header
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["items"][0]["name"] == "Acme Corporation"

    def test_partial_keyword_search(self, client, setup_test_data):
        tenant1_header = {"X-Tenant-Id": "1"}
        
        response = client.get(
            "/api/customers/",
            params={"keyword": "e"},
            headers=tenant1_header
        )
        
        assert response.status_code == 200
        data = response.json()
        
        customer_names = [c["name"] for c in data["items"]]
        assert "Acme Corporation" in customer_names
        assert "Beta Industries" in customer_names

    def test_search_with_status_filter(self, client, setup_test_data):
        tenant1_header = {"X-Tenant-Id": "1"}
        
        response = client.get(
            "/api/customers/",
            params={"status": "active"},
            headers=tenant1_header
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2

    def test_search_with_responsible_id_filter(self, client, setup_test_data):
        tenant1_header = {"X-Tenant-Id": "1"}
        
        response = client.get(
            "/api/customers/",
            params={"responsible_id": 1},
            headers=tenant1_header
        )
        
        assert response.status_code == 200

    def test_pagination_works_correctly(self, client, setup_test_data):
        tenant1_header = {"X-Tenant-Id": "1"}
        
        response = client.get(
            "/api/customers/",
            params={"page": 1, "page_size": 1},
            headers=tenant1_header
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["page"] == 1
        assert data["page_size"] == 1
        assert data["total"] == 2
        assert data["total_pages"] == 2
        assert len(data["items"]) == 1

    def test_second_page_pagination(self, client, setup_test_data):
        tenant1_header = {"X-Tenant-Id": "1"}
        
        response = client.get(
            "/api/customers/",
            params={"page": 2, "page_size": 1},
            headers=tenant1_header
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["page"] == 2
        assert len(data["items"]) == 1

    def test_combined_search_filters(self, client, setup_test_data):
        tenant1_header = {"X-Tenant-Id": "1"}
        
        response = client.get(
            "/api/customers/",
            params={
                "keyword": "Acme",
                "status": "active",
                "page": 1,
                "page_size": 10
            },
            headers=tenant1_header
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["items"][0]["name"] == "Acme Corporation"
