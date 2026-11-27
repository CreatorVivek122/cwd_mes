import jsonschema
from typing import Dict, Any, Tuple

EVENT_SCHEMA = {
    "type": "object",
    "required": [
        "schema_version",
        "event_id",
        "event_type",
        "source_mode",
        "machine_id",
        "event_time"
    ],
    "properties": {
        "schema_version": {"type": "string"},
        "event_id": {"type": "string"},
        "event_type": {"type": "string"},
        "source_mode": {"type": "string"},
        "machine_id": {"type": "string"},
        "event_time": {"type": "string"},
        "status": {"type": "string"},
        "production": {"type": "object"},
        "alarm": {"type": "object"},
        "downtime": {"type": "object"}
    }
}

class EventValidator:
    @staticmethod
    def validate(payload: Dict[str, Any]) -> Tuple[bool, str]:
        try:
            jsonschema.validate(instance=payload, schema=EVENT_SCHEMA)
            return True, "Valid"
        except jsonschema.ValidationError as err:
            return False, f"Schema validation error: {err.message}"
        except Exception as e:
            return False, f"Unexpected validation error: {str(e)}"

