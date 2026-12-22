import uuid

import pytest
from rest_framework.test import APIClient

from checker.models import Check

pytestmark = pytest.mark.django_db
URL = "/api/v1/checks/"
SCAM = "I sent 15,000 RWF to your MoMo by mistake. Send it back quickly."


@pytest.fixture
def client():
    return APIClient()


def test_checks_a_message(client):
    response = client.post(URL, {"message": SCAM}, format="json")
    assert response.status_code == 201
    assert response.data["level"] == "high"
    assert response.data["signals"]
    assert response.data["advice"]


def test_message_text_is_not_stored(client):
    client.post(URL, {"message": SCAM}, format="json")
    assert SCAM not in str(Check.objects.values().get())


@pytest.mark.parametrize("message", ["", "hi", "x" * 1001])
def test_rejects_bad_input(client, message):
    assert client.post(URL, {"message": message}, format="json").status_code == 400
    assert Check.objects.count() == 0


def test_saves_feedback(client):
    check_id = client.post(URL, {"message": SCAM}, format="json").data["id"]
    response = client.post(f"{URL}{check_id}/feedback/", {"feedback": "correct"}, format="json")
    assert response.status_code == 204
    assert Check.objects.get(pk=check_id).feedback == "correct"


def test_feedback_errors(client):
    missing = f"{URL}{uuid.uuid4()}/feedback/"
    assert client.post(missing, {"feedback": "wrong"}, format="json").status_code == 404
    assert client.post(missing, {"feedback": "maybe"}, format="json").status_code == 400


def test_rate_limit(client):
    statuses = [client.post(URL, {"message": SCAM}, format="json").status_code for _ in range(31)]
    assert statuses[-1] == 429


def test_health_and_schema(client):
    assert client.get("/api/v1/health/").json() == {"status": "ok"}
    assert client.get("/api/schema/").status_code == 200
