"""
Basic tests for the validation lab.

Run:
    pytest
"""

from src.handlers import handle_client_request, process_batch_payloads


VALID_PAYLOAD = {
    "name": "Bamboo Desk Organizer",
    "price": 24.99,
    "currency": "USD",
    "category": "home",
    "condition": "new",
    "quantity": 50,
    "description": "A compact bamboo organizer for pens, notes, charging cables, and small office accessories.",
    "features": ["Made from sustainable bamboo", "Five compartments"],
    "target_audience": "remote workers",
    "tone": "friendly",
    "tags": ["desk", "organizer"],
}


def test_valid_payload_returns_success():
    response = handle_client_request(VALID_PAYLOAD)
    assert response["ok"] is True
    assert response["status"] == "success"
    assert response["data"]["title"]


def test_invalid_price_returns_validation_error():
    payload = VALID_PAYLOAD | {"price": -1}
    response = handle_client_request(payload)
    assert response["ok"] is False
    assert response["phase"] == "input_validation"
    assert any(error["field"] == "price" for error in response["errors"])


def test_batch_continues_after_invalid_item():
    invalid_payload = VALID_PAYLOAD | {"price": -1}
    response = process_batch_payloads([VALID_PAYLOAD, invalid_payload])
    assert response["summary"]["total"] == 2
    assert response["summary"]["successes"] == 1
    assert response["summary"]["failures"] == 1
