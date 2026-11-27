import time
import pytest
from simulator.src.simulator import SimulatorDataSource

def test_scenario_normal_production():
    sim = SimulatorDataSource()
    fuji = sim.machines["FUJI_NXT_M6III_01"]
    initial_count = fuji.cumulative_count

    # Step simulation through one full cycle
    for _ in range(10):
        fuji.step_simulation(1.0)

    assert fuji.cumulative_count > initial_count
    assert fuji.status == "RUNNING"
    assert fuji.alarm_active is False

def test_scenario_breakdown_and_downtime():
    sim = SimulatorDataSource()
    fuji = sim.machines["FUJI_NXT_M6III_01"]
    
    # Trigger breakdown
    sim.trigger_breakdown("FUJI_NXT_M6III_01", reason="SERVO_OVERHEAT")
    assert fuji.status == "ALARM"
    assert fuji.alarm_active is True
    assert fuji.downtime_active is True
    assert fuji.downtime_start is not None

    time.sleep(0.5)

    # Clear breakdown
    sim.clear_breakdown("FUJI_NXT_M6III_01")
    assert fuji.status == "RUNNING"
    assert fuji.alarm_active is False
    assert fuji.downtime_active is False
    assert fuji.total_downtime_seconds > 0.4

def test_scenario_temperature_spike():
    sim = SimulatorDataSource()
    heller = sim.machines["HELLER_1910_MKV_01"]

    sim.trigger_temperature_spike("HELLER_1910_MKV_01", temp=278.0)
    assert heller.status == "ALARM"
    assert heller.alarm_active is True
    assert heller.alarm_code == "TEMP_ZONE_OVERHEAT"
    assert heller.measurements["zone_temperatures"]["zone_5"] == 278.0

    sim.clear_breakdown("HELLER_1910_MKV_01")
    assert heller.status == "RUNNING"
    assert heller.alarm_active is False

def test_scenario_quality_spike():
    sim = SimulatorDataSource()
    aoi = sim.machines["MAGICRAY_ICON_D_01"]
    initial_failed = aoi.failed_count

    sim.trigger_quality_spike("MAGICRAY_ICON_D_01", defect="bridging", count=7)
    assert aoi.failed_count == initial_failed + 7
    assert aoi.defect_categories["bridging"] >= 7

def test_counter_reset():
    sim = SimulatorDataSource()
    fuji = sim.machines["FUJI_NXT_M6III_01"]
    fuji.cumulative_count = 150
    fuji.good_count = 148
    fuji.reject_count = 2

    sim.trigger_counter_reset("FUJI_NXT_M6III_01")
    assert fuji.cumulative_count == 0
    assert fuji.good_count == 0
    assert fuji.reject_count == 0

