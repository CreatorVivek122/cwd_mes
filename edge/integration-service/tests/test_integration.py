import pytest
from unittest.mock import MagicMock
from app.event_validator import EventValidator
from app.erpnext_client import ERPNextClient
from app.mqtt_consumer import MESMQTTConsumer

def test_event_validator_valid():
    valid_event = {
        "schema_version": "1.0",
        "event_id": "test-123",
        "event_type": "machine_telemetry",
        "source_mode": "simulation",
        "machine_id": "FUJI_NXT_M6III_01",
        "event_time": "2026-11-19T10:00:00Z"
    }
    is_valid, msg = EventValidator.validate(valid_event)
    assert is_valid is True
    assert msg == "Valid"

def test_event_validator_missing_required():
    invalid_event = {
        "schema_version": "1.0",
        # missing event_id
        "event_type": "machine_telemetry",
        "source_mode": "simulation",
        "machine_id": "FUJI_NXT_M6III_01"
    }
    is_valid, msg = EventValidator.validate(invalid_event)
    assert is_valid is False
    assert "event_id" in msg

def test_erpnext_client_success():
    client = ERPNextClient("http://mock-erpnext/api/test")
    client.session.post = MagicMock(return_value=MagicMock(
        status_code=200,
        json=lambda: {"message": {"status": "success", "event_id": "e1"}}
    ))
    ok, res = client.send_event({"event_id": "e1"})
    assert ok is True
    assert res.get("status") == "success"

def test_mqtt_consumer_processes_message():
    mock_erp = MagicMock()
    mock_erp.send_event.return_value = (True, {"status": "success"})

    consumer = MESMQTTConsumer(erp_client=mock_erp)
    
    # Simulate valid MQTT message
    msg = MagicMock()
    msg.topic = "cwdin/factory/cwdin_demo/FUJI_NXT_M6III_01/telemetry"
    msg.payload = b'{"schema_version": "1.0", "event_id": "e1", "event_type": "telemetry", "source_mode": "simulation", "machine_id": "FUJI_NXT_M6III_01", "event_time": "2026-11-19T10:00:00Z"}'

    consumer._on_message(None, None, msg)
    assert consumer.stats["received"] == 1
    assert consumer.stats["forwarded"] == 1
    assert consumer.stats["validation_failures"] == 0

