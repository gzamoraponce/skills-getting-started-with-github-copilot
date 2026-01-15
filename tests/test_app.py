import pytest
from fastapi.testclient import TestClient
from src.app import app

client = TestClient(app)

def test_get_activities():
    response = client.get("/activities")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, dict)
    assert "Soccer Team" in data

def test_signup_for_activity():
    email = "testuser@mergington.edu"
    activity = "Soccer Team"
    # Remove if already present
    client.delete(f"/activities/{activity}/unregister?email={email}")
    response = client.post(f"/activities/{activity}/signup?email={email}")
    assert response.status_code == 200
    assert f"Signed up {email} for {activity}" in response.json()["message"]
    # Try duplicate signup
    response2 = client.post(f"/activities/{activity}/signup?email={email}")
    assert response2.status_code == 400
    # Clean up
    client.delete(f"/activities/{activity}/unregister?email={email}")

def test_unregister_participant():
    email = "testremove@mergington.edu"
    activity = "Art Club"
    # Ensure participant is present
    signup_response = client.post(f"/activities/{activity}/signup?email={email}")
    # If already present, that's fine
    assert signup_response.status_code in (200, 400)
    response = client.delete(f"/activities/{activity}/unregister?email={email}")
    # Should succeed if participant was present, or 404 if not
    assert response.status_code in (200, 404)
    if response.status_code == 200:
        assert f"Unregistered {email} from {activity}" in response.json()["message"]
    # Try removing again, should always be 404
    response2 = client.delete(f"/activities/{activity}/unregister?email={email}")
    assert response2.status_code == 404

def test_activity_not_found():
    response = client.post("/activities/Nonexistent/signup?email=foo@bar.com")
    assert response.status_code == 404
    response2 = client.delete("/activities/Nonexistent/unregister?email=foo@bar.com")
    assert response2.status_code == 404
