import copy

import pytest
from fastapi.testclient import TestClient

from src.app import app, activities


@pytest.fixture(autouse=True)
def reset_activities():
    """Deepcopy and restore the activities dict around each test to keep isolation."""
    snapshot = copy.deepcopy(activities)
    yield
    activities.clear()
    activities.update(snapshot)


@pytest.fixture()
def client():
    return TestClient(app)


def test_get_activities(client):
    # Arrange
    # no setup needed

    # Act
    res = client.get("/activities")

    # Assert
    assert res.status_code == 200
    data = res.json()
    assert isinstance(data, dict)
    assert "Chess Club" in data


def test_signup_adds_participant(client):
    # Arrange
    email = "tester1@mergington.edu"
    activity = "Chess Club"

    # Act
    res = client.post(f"/activities/{activity}/signup", params={"email": email})

    # Assert
    assert res.status_code == 200
    assert email in activities[activity]["participants"]


def test_signup_rejects_duplicate(client):
    # Arrange
    email = "tester2@mergington.edu"
    activity = "Chess Club"

    # Act
    res1 = client.post(f"/activities/{activity}/signup", params={"email": email})
    res2 = client.post(f"/activities/{activity}/signup", params={"email": email})

    # Assert
    assert res1.status_code == 200
    assert res2.status_code == 400


def test_remove_participant(client):
    # Arrange
    email = "to.remove@mergington.edu"
    activity = "Chess Club"
    client.post(f"/activities/{activity}/signup", params={"email": email})
    assert email in activities[activity]["participants"]

    # Act
    res = client.delete(f"/activities/{activity}/participants", params={"email": email})

    # Assert
    assert res.status_code == 200
    assert email not in activities[activity]["participants"]


def test_remove_nonexistent_returns_404(client):
    # Arrange
    email = "noone@mergington.edu"
    activity = "Chess Club"

    # Act
    res = client.delete(f"/activities/{activity}/participants", params={"email": email})

    # Assert
    assert res.status_code == 404
