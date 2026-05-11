import pytest


class TestActivityCreate:
    def test_create_phone_activity_success(self, client, setup_test_data):
        tenant1_header = {"X-Tenant-Id": "1", "X-User-Id": "1"}
        customer_id = setup_test_data["customer1"].id
        
        activity_data = {
            "customer_id": customer_id,
            "type": "phone",
            "content": "Follow-up phone call with client"
        }
        
        response = client.post(
            "/api/activities/",
            json=activity_data,
            headers=tenant1_header
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["type"] == "phone"
        assert data["content"] == "Follow-up phone call with client"
        assert data["customer_id"] == customer_id
        assert data["user_id"] == 1

    def test_create_email_activity_success(self, client, setup_test_data):
        tenant1_header = {"X-Tenant-Id": "1", "X-User-Id": "1"}
        customer_id = setup_test_data["customer1"].id
        
        activity_data = {
            "customer_id": customer_id,
            "type": "email",
            "content": "Sent product catalog via email"
        }
        
        response = client.post(
            "/api/activities/",
            json=activity_data,
            headers=tenant1_header
        )
        
        assert response.status_code == 201
        assert response.json()["type"] == "email"

    def test_create_meeting_activity_success(self, client, setup_test_data):
        tenant1_header = {"X-Tenant-Id": "1", "X-User-Id": "1"}
        customer_id = setup_test_data["customer1"].id
        
        activity_data = {
            "customer_id": customer_id,
            "type": "meeting",
            "content": "On-site meeting at customer office"
        }
        
        response = client.post(
            "/api/activities/",
            json=activity_data,
            headers=tenant1_header
        )
        
        assert response.status_code == 201
        assert response.json()["type"] == "meeting"

    def test_create_note_activity_success(self, client, setup_test_data):
        tenant1_header = {"X-Tenant-Id": "1", "X-User-Id": "1"}
        customer_id = setup_test_data["customer1"].id
        
        activity_data = {
            "customer_id": customer_id,
            "type": "note",
            "content": "Customer mentioned expansion plans next quarter"
        }
        
        response = client.post(
            "/api/activities/",
            json=activity_data,
            headers=tenant1_header
        )
        
        assert response.status_code == 201
        assert response.json()["type"] == "note"

    def test_create_activity_for_other_tenant_customer_fails(self, client, setup_test_data):
        tenant2_header = {"X-Tenant-Id": "2", "X-User-Id": "2"}
        tenant1_customer_id = setup_test_data["customer1"].id
        
        activity_data = {
            "customer_id": tenant1_customer_id,
            "type": "phone",
            "content": "Should not work"
        }
        
        response = client.post(
            "/api/activities/",
            json=activity_data,
            headers=tenant2_header
        )
        
        assert response.status_code == 404
        assert response.json()["error"]["message"] == "Customer not found"

    def test_create_activity_with_nonexistent_customer_fails(self, client, setup_test_data):
        tenant1_header = {"X-Tenant-Id": "1", "X-User-Id": "1"}
        
        activity_data = {
            "customer_id": 9999,
            "type": "phone",
            "content": "Should not work"
        }
        
        response = client.post(
            "/api/activities/",
            json=activity_data,
            headers=tenant1_header
        )
        
        assert response.status_code == 404
        assert response.json()["error"]["message"] == "Customer not found"

    def test_create_activity_with_invalid_type_fails(self, client, setup_test_data):
        tenant1_header = {"X-Tenant-Id": "1", "X-User-Id": "1"}
        customer_id = setup_test_data["customer1"].id
        
        activity_data = {
            "customer_id": customer_id,
            "type": "invalid_type",
            "content": "Should not work"
        }
        
        response = client.post(
            "/api/activities/",
            json=activity_data,
            headers=tenant1_header
        )
        
        assert response.status_code == 422

    def test_create_activity_with_contact_id(self, client, setup_test_data):
        tenant1_header = {"X-Tenant-Id": "1", "X-User-Id": "1"}
        customer_id = setup_test_data["customer1"].id
        contact_id = setup_test_data["contact1"].id
        
        activity_data = {
            "customer_id": customer_id,
            "contact_id": contact_id,
            "type": "phone",
            "content": "Follow-up with John Smith"
        }
        
        response = client.post(
            "/api/activities/",
            json=activity_data,
            headers=tenant1_header
        )
        
        assert response.status_code == 201
        assert response.json()["contact_id"] == contact_id

    def test_activity_appears_in_customer_detail(self, client, setup_test_data):
        tenant1_header = {"X-Tenant-Id": "1", "X-User-Id": "1"}
        customer_id = setup_test_data["customer1"].id
        
        activity_data = {
            "customer_id": customer_id,
            "type": "phone",
            "content": "New activity for testing"
        }
        
        client.post(
            "/api/activities/",
            json=activity_data,
            headers=tenant1_header
        )
        
        response = client.get(
            f"/api/customers/{customer_id}",
            headers=tenant1_header
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["last_activity_at"] is not None
        assert len(data["recent_activities"]) > 0
        
        activity_contents = [a["content"] for a in data["recent_activities"]]
        assert "New activity for testing" in activity_contents
