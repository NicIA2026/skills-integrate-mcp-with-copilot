from copy import deepcopy

from fastapi.testclient import TestClient

from src.app import activities, admin_tokens, app


client = TestClient(app)
original_activities = deepcopy(activities)


def setup_function():
    activities.clear()
    activities.update(deepcopy(original_activities))
    admin_tokens.clear()


def login():
    response = client.post(
        "/auth/login",
        json={"username": "admin", "password": "admin"},
    )
    assert response.status_code == 200
    return response.json()["token"]


def test_unregister_requires_admin_authentication():
    activity = "Chess Club"
    email = activities[activity]["participants"][0]

    response = client.delete(
        f"/activities/{activity}/unregister",
        params={"email": email},
    )

    assert response.status_code == 401
    assert email in activities[activity]["participants"]


def test_admin_can_unregister_participant():
    token = login()
    activity = "Chess Club"
    email = activities[activity]["participants"][0]

    response = client.delete(
        f"/activities/{activity}/unregister",
        params={"email": email},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert email not in activities[activity]["participants"]


def test_invalid_credentials_are_rejected():
    response = client.post(
        "/auth/login",
        json={"username": "admin", "password": "wrong-password"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid username or password"


def test_logout_invalidates_admin_session():
    token = login()

    logout = client.post(
        "/auth/logout",
        headers={"Authorization": f"Bearer {token}"},
    )
    status = client.get(
        "/auth/status",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert logout.status_code == 200
    assert status.status_code == 401
