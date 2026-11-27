import random
from .base import BaseVirtualMachine

class MagicrayAOIInspector(BaseVirtualMachine):
    """
    MAGICRAY ICON D Automated Optical Inspection (AOI) machine simulator.
    Simulates PCB optical inspection, pass/fail defect classification, and quality yields.
    """

    def __init__(self, machine_id="MAGICRAY_ICON_D_01", name="MAGICRAY ICON D AOI Inspector", **kwargs):
        super().__init__(
            machine_id=machine_id,
            name=name,
            machine_type="aoi_inspection",
            manufacturer="MAGICRAY",
            model="ICON D",
            nominal_cycle_time=6.5,
            **kwargs
        )
        self.measurements = {
            "camera_resolution_um": 15.0,
            "light_intensity_pct": 88.5,
            "inspection_time_ms": 6450
        }
        self.defect_categories = {
            "bridging": 0,
            "misalignment": 0,
            "insufficient_solder": 0,
            "missing_component": 0
        }
        self.partial_cycle_time = 0.0

    def step_simulation(self, elapsed_seconds: float):
        if self.status != "RUNNING":
            return None

        self.actual_cycle_time = max(5.5, self.nominal_cycle_time + random.uniform(-0.2, 0.4))
        self.partial_cycle_time += elapsed_seconds

        self.measurements["inspection_time_ms"] = int(self.actual_cycle_time * 1000)

        if self.partial_cycle_time >= self.actual_cycle_time:
            self.partial_cycle_time = 0.0
            self.cumulative_count += 1
            self.inspected_count += 1

            # Quality yield simulation (98.5% pass rate under normal operation)
            is_defective = random.random() < 0.015
            if is_defective:
                self.reject_count += 1
                self.failed_count += 1
                chosen_defect = random.choice(list(self.defect_categories.keys()))
                self.defect_categories[chosen_defect] += 1
                return {"good": 0, "reject": 1, "quality_event": True}
            else:
                self.good_count += 1
                self.passed_count += 1
                return {"good": 1, "reject": 0, "quality_event": True}
        return None

    def trigger_quality_spike(self, defect_type="bridging", count=5):
        """Simulate quality rejection burst for Scenario C."""
        for _ in range(count):
            self.cumulative_count += 1
            self.inspected_count += 1
            self.reject_count += 1
            self.failed_count += 1
            self.defect_categories[defect_type] = self.defect_categories.get(defect_type, 0) + 1

