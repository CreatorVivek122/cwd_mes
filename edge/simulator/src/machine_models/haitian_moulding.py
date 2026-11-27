import random
from .base import BaseVirtualMachine

class HaitianMouldingMachine(BaseVirtualMachine):
    """
    Haitian MA860/280G II Injection Moulding machine simulator.
    Simulates enclosure plastic injection cycles, clamping force, melt temperature, and injection pressure.
    """

    def __init__(self, machine_id="HAITIAN_MA860_01", name="Haitian MA860/280G II Moulding", **kwargs):
        super().__init__(
            machine_id=machine_id,
            name=name,
            machine_type="injection_moulding",
            manufacturer="Haitian",
            model="MA860/280G II",
            nominal_cycle_time=22.0,
            target_count=200,
            **kwargs
        )
        self.item_code = "CWD-SOUNDBOX-ENCLOSURE-TOP"
        self.operation = "Plastic Injection Moulding"
        self.measurements = {
            "melt_temperature_c": 215.0,
            "injection_pressure_bar": 135.0,
            "clamping_force_kn": 2800.0,
            "oil_temperature_c": 42.0,
            "cushion_position_mm": 8.5
        }
        self.partial_cycle_time = 0.0

    def step_simulation(self, elapsed_seconds: float):
        if self.status != "RUNNING":
            return None

        self.actual_cycle_time = max(19.0, self.nominal_cycle_time + random.uniform(-0.8, 1.2))
        self.partial_cycle_time += elapsed_seconds

        self.measurements["melt_temperature_c"] = round(215.0 + random.uniform(-1.5, 1.5), 1)
        self.measurements["injection_pressure_bar"] = round(135.0 + random.uniform(-2.5, 2.5), 1)
        self.measurements["oil_temperature_c"] = round(42.0 + random.uniform(-0.3, 0.4), 1)

        if self.partial_cycle_time >= self.actual_cycle_time:
            self.partial_cycle_time = 0.0
            self.cumulative_count += 1
            
            # Injection moulding flash/short shot defect ~ 1.0%
            is_reject = random.random() < 0.010
            if is_reject:
                self.reject_count += 1
                return {"good": 0, "reject": 1}
            else:
                self.good_count += 1
                return {"good": 1, "reject": 0}
        return None

