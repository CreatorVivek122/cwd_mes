from abc import ABC, abstractmethod
import datetime
import uuid
from typing import Dict, Any, Optional

class MachineDataSource(ABC):
    """
    Mandatory Abstract Base Class for all machine data adapters.
    Both the virtual simulator and future physical adapters (OPC UA, Modbus, IPC-CFX)
    MUST implement this exact interface to ensure zero-code-change cutover.
    """

    @abstractmethod
    def connect(self) -> bool:
        """Establish connection to data source or physical PLC."""
        pass

    @abstractmethod
    def read_events(self) -> list[Dict[str, Any]]:
        """Read pending events conforming strictly to v1.0 schema."""
        pass

    @abstractmethod
    def health(self) -> Dict[str, Any]:
        """Return connectivity, latency, and operational health metrics."""
        pass

    @abstractmethod
    def close(self) -> None:
        """Gracefully terminate connection."""
        pass


class BaseVirtualMachine:
    """
    Simulated Virtual Machine tracking state, production counters,
    measurements, alarms, downtime, and work context.
    """

    def __init__(
        self,
        machine_id: str,
        name: str,
        machine_type: str,
        manufacturer: str,
        model: str,
        target_count: int = 500,
        nominal_cycle_time: float = 5.0,
        initial_status: str = "RUNNING",
        site_id: str = "cwdin_demo"
    ):
        self.machine_id = machine_id
        self.name = name
        self.machine_type = machine_type
        self.manufacturer = manufacturer
        self.model = model
        self.site_id = site_id

        # Operational state
        self.status = initial_status  # RUNNING, IDLE, STOPPED, ALARM, OFFLINE, MAINTENANCE
        self.target_count = target_count
        self.nominal_cycle_time = nominal_cycle_time
        self.actual_cycle_time = nominal_cycle_time

        # Production counters
        self.cumulative_count = 0
        self.good_count = 0
        self.reject_count = 0
        self.last_reported_cumulative = 0

        # Alarms & Downtime
        self.alarm_active = False
        self.alarm_code: Optional[str] = None
        self.alarm_message: Optional[str] = None
        self.alarm_severity: Optional[str] = None
        self.alarm_cleared_time: Optional[str] = None

        self.downtime_active = False
        self.downtime_start: Optional[datetime.datetime] = None
        self.downtime_reason: Optional[str] = None
        self.total_downtime_seconds = 0.0

        # Work Context
        self.work_order = "MFG-WO-2026-0001"
        self.job_card: Optional[str] = None
        self.item_code = "CWD-SOUNDBOX-MAIN-PCB"
        self.operation = "SMT Assembly"
        self.shift = "Shift-A"

        # Quality metrics (for inspection machines)
        self.inspected_count = 0
        self.passed_count = 0
        self.failed_count = 0
        self.defect_categories: Dict[str, int] = {}

        # Measurements
        self.measurements: Dict[str, Any] = {}

    def set_work_context(self, work_order: str, item_code: str, operation: str, shift: str):
        self.work_order = work_order
        self.item_code = item_code
        self.operation = operation
        self.shift = shift

    def set_status(self, new_status: str):
        valid_statuses = ["RUNNING", "IDLE", "STOPPED", "ALARM", "OFFLINE", "MAINTENANCE"]
        if new_status in valid_statuses:
            self.status = new_status

    def raise_alarm(self, code: str, message: str, severity: str = "CRITICAL"):
        self.alarm_active = True
        self.alarm_code = code
        self.alarm_message = message
        self.alarm_severity = severity
        self.alarm_cleared_time = None
        self.set_status("ALARM")
        self.start_downtime(f"ALARM_{code}: {message}")

    def clear_alarm(self):
        if self.alarm_active:
            self.alarm_active = False
            self.alarm_cleared_time = datetime.datetime.now(datetime.timezone.utc).isoformat()
            self.stop_downtime()
            self.set_status("RUNNING")

    def start_downtime(self, reason: str):
        if not self.downtime_active:
            self.downtime_active = True
            self.downtime_start = datetime.datetime.now(datetime.timezone.utc)
            self.downtime_reason = reason

    def stop_downtime(self) -> float:
        duration = 0.0
        if self.downtime_active and self.downtime_start:
            now = datetime.datetime.now(datetime.timezone.utc)
            duration = (now - self.downtime_start).total_seconds()
            self.total_downtime_seconds += duration
            self.downtime_active = False
            self.downtime_start = None
            self.downtime_reason = None
        return duration

    def reset_counters(self):
        """Explicit counter reset event handler."""
        self.cumulative_count = 0
        self.good_count = 0
        self.reject_count = 0
        self.last_reported_cumulative = 0
        self.inspected_count = 0
        self.passed_count = 0
        self.failed_count = 0
        self.defect_categories.clear()

    def step_simulation(self, elapsed_seconds: float):
        """Simulate single cycle time progression."""
        pass  # Overridden in concrete machine subclasses

    def build_event(self, event_type: str = "machine_telemetry", deltas: Optional[Dict[str, int]] = None) -> Dict[str, Any]:
        """Construct normalized v1.0 payload."""
        now_utc = datetime.datetime.now(datetime.timezone.utc).isoformat()
        
        delta_good = deltas.get("good", 0) if deltas else 0
        delta_reject = deltas.get("reject", 0) if deltas else 0

        downtime_duration = None
        if self.downtime_active and self.downtime_start:
            downtime_duration = round((datetime.datetime.now(datetime.timezone.utc) - self.downtime_start).total_seconds(), 1)

        payload = {
            "schema_version": "1.0",
            "event_id": str(uuid.uuid4()),
            "event_type": event_type,
            "source_mode": "simulation",
            "machine_id": self.machine_id,
            "machine_type": self.machine_type,
            "manufacturer": self.manufacturer,
            "model": self.model,
            "event_time": now_utc,
            "received_time": now_utc,
            "status": self.status,
            "production": {
                "cumulative_count": self.cumulative_count,
                "good_count": self.good_count,
                "reject_count": self.reject_count,
                "delta_good_count": delta_good,
                "delta_reject_count": delta_reject,
                "target_count": self.target_count,
                "cycle_time_seconds": round(self.actual_cycle_time, 2)
            },
            "measurements": self.measurements.copy(),
            "alarm": {
                "active": self.alarm_active,
                "code": self.alarm_code if self.alarm_active else None,
                "message": self.alarm_message if self.alarm_active else None,
                "severity": self.alarm_severity if self.alarm_active else None,
                "cleared_time": self.alarm_cleared_time
            },
            "downtime": {
                "active": self.downtime_active,
                "reason": self.downtime_reason,
                "start_time": self.downtime_start.isoformat() if self.downtime_start else None,
                "duration_seconds": downtime_duration
            },
            "work_context": {
                "work_order": self.work_order,
                "job_card": self.job_card,
                "item_code": self.item_code,
                "operation": self.operation,
                "shift": self.shift
            },
            "quality": {
                "inspected_count": self.inspected_count,
                "passed_count": self.passed_count,
                "failed_count": self.failed_count,
                "defect_categories": self.defect_categories.copy()
            },
            "metadata": {
                "simulator_name": "cwdin-machine-simulator",
                "simulator_version": "1.0.0",
                "site_id": self.site_id
            }
        }
        return payload

