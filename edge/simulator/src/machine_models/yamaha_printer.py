import random
from .base import BaseVirtualMachine

class YamahaPastePrinter(BaseVirtualMachine):
    """
    Yamaha YCP10 Solder Paste Printer simulator.
    Simulates stencil printing cycle, squeegee pressure, and cleaning intervals.
    """

    def __init__(self, machine_id="YAMAHA_YCP10_01", name="Yamaha YCP10 Solder Paste Printer", **kwargs):
        super().__init__(
            machine_id=machine_id,
            name=name,
            machine_type="solder_printer",
            manufacturer="Yamaha",
            model="YCP10",
            nominal_cycle_time=12.0,
            **kwargs
        )
        self.measurements = {
            "squeegee_pressure_n": 110.0,
            "printing_speed_mm_s": 45.0,
            "cycles_since_cleaning": 0,
            "paste_height_um": 125.0
        }
        self.partial_cycle_time = 0.0

    def step_simulation(self, elapsed_seconds: float):
        if self.status != "RUNNING":
            return None

        self.actual_cycle_time = max(10.0, self.nominal_cycle_time + random.uniform(-0.4, 0.6))
        self.partial_cycle_time += elapsed_seconds

        self.measurements["squeegee_pressure_n"] = round(110.0 + random.uniform(-2.0, 2.0), 1)
        self.measurements["printing_speed_mm_s"] = round(45.0 + random.uniform(-1.0, 1.0), 1)
        self.measurements["paste_height_um"] = round(125.0 + random.uniform(-3.0, 3.0), 1)

        if self.partial_cycle_time >= self.actual_cycle_time:
            self.partial_cycle_time = 0.0
            self.cumulative_count += 1
            self.measurements["cycles_since_cleaning"] += 1

            # Solder paste print defect rate ~ 0.8%
            is_reject = random.random() < 0.008
            if is_reject:
                self.reject_count += 1
                return {"good": 0, "reject": 1}
            else:
                self.good_count += 1
                return {"good": 1, "reject": 0}
        return None

