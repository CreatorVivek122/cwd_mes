import random
from .base import BaseVirtualMachine

class FujiNXTPlacer(BaseVirtualMachine):
    """
    Fuji NXT M6III Pick-and-Place machine simulator.
    Simulates high-speed component placements on PCB boards.
    """

    def __init__(self, machine_id="FUJI_NXT_M6III_01", name="Fuji NXT M6III Pick-and-Place", **kwargs):
        super().__init__(
            machine_id=machine_id,
            name=name,
            machine_type="pick_and_place",
            manufacturer="Fuji",
            model="NXT M6III",
            nominal_cycle_time=4.2,
            **kwargs
        )
        self.placements_per_board = 48
        self.measurements = {
            "vacuum_pressure_kpa": -85.2,
            "head_temperature_c": 34.5,
            "placements_per_board": self.placements_per_board,
            "feeder_pitch_errors": 0
        }
        self.partial_cycle_time = 0.0

    def step_simulation(self, elapsed_seconds: float):
        if self.status != "RUNNING":
            return None

        # Add jitter to cycle time
        self.actual_cycle_time = max(3.5, self.nominal_cycle_time + random.uniform(-0.3, 0.4))
        self.partial_cycle_time += elapsed_seconds

        # Continuous telemetry jitter
        self.measurements["vacuum_pressure_kpa"] = round(-85.0 + random.uniform(-1.5, 1.5), 1)
        self.measurements["head_temperature_c"] = round(34.0 + random.uniform(-0.5, 1.2), 1)

        # Check if one PCB cycle is completed
        if self.partial_cycle_time >= self.actual_cycle_time:
            self.partial_cycle_time = 0.0
            self.cumulative_count += 1
            
            # Minor random reject rate (0.5%)
            is_reject = random.random() < 0.005
            if is_reject:
                self.reject_count += 1
                self.measurements["feeder_pitch_errors"] += 1
                return {"good": 0, "reject": 1}
            else:
                self.good_count += 1
                return {"good": 1, "reject": 0}
        return None

