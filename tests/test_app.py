from fastapi.testclient import TestClient

from src.app import activities, app

client = TestClient(app)


def test_get_activities_returns_activity_data(monkeypatch):
    # Arrange
    activity_name = "Soccer Team"
    email = "student@mergington.edu"
    monkeypatch.setitem(activities[activity_name], "participants", [email])

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json()[activity_name]["participants"] == [email]


def test_signup_adds_participant(monkeypatch):
    # Arrange
    activity_name = "Soccer Team"
    email = "student@mergington.edu"
    monkeypatch.setitem(activities[activity_name], "participants", [])

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Signed up {email} for {activity_name}"
    }
    assert activities[activity_name]["participants"] == [email]


def test_signup_rejects_duplicate_participant(monkeypatch):
    # Arrange
    activity_name = "Soccer Team"
    email = "student@mergington.edu"
    monkeypatch.setitem(activities[activity_name], "participants", [email])

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 400
    assert response.json()["detail"] == "Student is already signed up for this activity"
    assert activities[activity_name]["participants"] == [email]


def test_signup_rejects_unknown_activity():
    # Arrange
    activity_name = "Unknown Activity"
    email = "student@mergington.edu"

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_removes_participant_entries(monkeypatch):
    # Arrange
    activity_name = "Soccer Team"
    email = "student@mergington.edu"
    monkeypatch.setitem(activities[activity_name], "participants", [email, email])

    # Act
    response = client.delete(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Unregistered {email} from {activity_name}"
    }
    assert activities[activity_name]["participants"] == []


def test_unregister_rejects_unknown_activity():
    # Arrange
    email = "student@mergington.edu"

    # Act
    response = client.delete(
        "/activities/Unknown%20Activity/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_unregister_rejects_unknown_participant(monkeypatch):
    # Arrange
    activity_name = "Soccer Team"
    email = "not-signed-up@mergington.edu"
    monkeypatch.setitem(activities[activity_name], "participants", [])

    # Act
    response = client.delete(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json()["detail"] == "Student is not signed up for this activity"
