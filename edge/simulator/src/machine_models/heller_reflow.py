import random
from .base import BaseVirtualMachine

class HellerReflowOven(BaseVirtualMachine):
    """
    Heller 1910 MKV Reflow Oven simulator.
    Simulates multi-zone thermal profile, conveyor speed, and thermal alerts.
    """

    def __init__(self, machine_id="HELLER_1910_MKV_01", name="Heller 1910 MKV Reflow Oven", **kwargs):
        super().__init__(
            machine_id=machine_id,
            name=name,
            machine_type="reflow_oven",
            manufacturer="Heller",
            model="1910 MKV",
            nominal_cycle_time=15.0,
            **kwargs
        )
        self.target_zones = {
            "zone_1": 155.0,
            "zone_2": 170.0,
            "zone_3": 185.0,
            "zone_4": 210.0,
            "zone_5": 245.0,
            "zone_6": 250.0,
            "zone_7": 230.0,
            "zone_8": 190.0
        }
        self.measurements = {
            "conveyor_speed_m_min": 0.95,
            "oxygen_ppm": 24.8,
            "zone_temperatures": self.target_zones.copy()
        }
        self.partial_cycle_time = 0.0

    def step_simulation(self, elapsed_seconds: float):
        if self.status != "RUNNING" and self.status != "ALARM":
            return None

        self.actual_cycle_time = max(12.0, self.nominal_cycle_time + random.uniform(-0.5, 0.5))
        self.partial_cycle_time += elapsed_seconds

        # Continuous telemetry updates
        self.measurements["conveyor_speed_m_min"] = round(0.95 + random.uniform(-0.02, 0.02), 2)
        self.measurements["oxygen_ppm"] = round(24.5 + random.uniform(-1.0, 1.2), 1)

        # Update zone temperatures with realistic micro-fluctuations
        current_zones = self.measurements["zone_temperatures"]
        for zone, target_temp in self.target_zones.items():
            if not self.alarm_active:
                current_zones[zone] = round(target_temp + random.uniform(-1.2, 1.2), 1)

        if self.status == "RUNNING" and self.partial_cycle_time >= self.actual_cycle_time:
            self.partial_cycle_time = 0.0
            self.cumulative_count += 1
            self.good_count += 1
            return {"good": 1, "reject": 0}
        return None

    def trigger_temperature_spike(self, zone="zone_5", spike_temp=272.5):
        """Simulate thermal breach for Scenario D."""
        self.measurements["zone_temperatures"][zone] = spike_temp
        self.raise_alarm(
            code="TEMP_ZONE_OVERHEAT",
            message=f"Critical thermal breach on {zone}: {spike_temp}°C exceeds max limit (260°C)",
            severity="CRITICAL"
        )

