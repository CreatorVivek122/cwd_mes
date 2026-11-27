import json
import pytest
from jsonschema import validate
from simulator.src.simulator import SimulatorDataSource

def get_schema():
    # Load schema definition
    return {
        "type": "object",
        "required": [
            "schema_version",
            "event_id",
            "event_type",
            "source_mode",
            "machine_id",
            "machine_type",
            "manufacturer",
            "model",
            "event_time",
            "status"
        ],
        "properties": {
            "schema_version": {"type": "string"},
            "event_id": {"type": "string"},
            "event_type": {"type": "string"},
            "source_mode": {"type": "string", "enum": ["simulation", "physical"]},
            "machine_id": {"type": "string"},
            "machine_type": {"type": "string"},
            "manufacturer": {"type": "string"},
            "model": {"type": "string"},
            "event_time": {"type": "string"},
            "status": {"type": "string"},
            "production": {
                "type": "object",
                "required": ["cumulative_count", "good_count", "reject_count"]
            },
            "measurements": {"type": "object"},
            "alarm": {
                "type": "object",
                "required": ["active"]
            },
            "downtime": {
                "type": "object",
                "required": ["active"]
            },
            "work_context": {"type": "object"},
            "quality": {"type": "object"},
            "metadata": {"type": "object"}
        }
    }

def test_all_machines_generate_valid_schema():
    sim = SimulatorDataSource()
    schema = get_schema()

    for m_id, machine in sim.machines.items():
        event = machine.build_event(event_type="machine_telemetry")
        # Validate against schema
        validate(instance=event, schema=schema)
        assert event["source_mode"] == "simulation"
        assert event["schema_version"] == "1.0"
        assert event["machine_id"] == m_id

