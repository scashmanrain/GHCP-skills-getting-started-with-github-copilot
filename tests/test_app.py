from fastapi.testclient import TestClient

from src.app import activities, app

client = TestClient(app)


def test_unregister_removes_participant_entries(monkeypatch):
    activity_name = "Soccer Team"
    email = "student@mergington.edu"
    monkeypatch.setitem(activities[activity_name], "participants", [email, email])

    response = client.delete(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": f"Unregistered {email} from {activity_name}"
    }
    assert activities[activity_name]["participants"] == []


def test_unregister_rejects_unknown_activity_or_participant():
    missing_activity = client.delete(
        "/activities/Unknown%20Activity/signup",
        params={"email": "student@mergington.edu"},
    )
    missing_participant = client.delete(
        "/activities/Soccer%20Team/signup",
        params={"email": "not-signed-up@mergington.edu"},
    )

    assert missing_activity.status_code == 404
    assert missing_participant.status_code == 404
