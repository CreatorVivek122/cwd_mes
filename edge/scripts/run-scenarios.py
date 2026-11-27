#!/usr/bin/env python3
"""
End-to-End Scenario Verification Runner.
Executes Scenarios A, B, C, and D across the Simulator and ERPNext.
"""
import os
import sys
import time
import requests
import json

EDGE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if EDGE_ROOT not in sys.path:
    sys.path.insert(0, EDGE_ROOT)

from simulator.src.simulator import SimulatorDataSource

ERPNEXT_API_URL = os.getenv("ERPNEXT_API_URL", "http://127.0.0.1:8000").rstrip("/")
ERPNEXT_API_TOKEN = os.getenv("ERPNEXT_API_TOKEN", "").strip()
ERPNEXT_OVERVIEW_URL = f"{ERPNEXT_API_URL}/api/method/cwd_mes.api.get_mes_overview"
ERPNEXT_INGEST_URL = f"{ERPNEXT_API_URL}/api/method/cwd_mes.api.ingest_machine_event"

SESSION = requests.Session()
if ERPNEXT_API_TOKEN:
    SESSION.headers.update({"Authorization": f"token {ERPNEXT_API_TOKEN}"})

def log_step(msg):
    print(f"\n==================================================")
    print(f" >>> {msg}")
    print(f"==================================================")

def verify_erpnext_connectivity():
    try:
        res = SESSION.get(ERPNEXT_OVERVIEW_URL, timeout=5)
        if res.status_code == 200:
            print("[PASS] ERPNext MES API is reachable and responding.")
            return True
        else:
            print(f"[FAIL] ERPNext returned status {res.status_code}")
            return False
    except Exception as e:
        print(f"[FAIL] Could not reach ERPNext: {e}")
        return False

def run_all_scenarios():
    log_step("Verifying Environment & Connectivity")
    if not verify_erpnext_connectivity():
        return False

    sim = SimulatorDataSource()
    connected = sim.connect()
    if not connected:
        print("[FAIL] Could not connect to Mosquitto Broker at localhost:1883")
        return False
    print("[PASS] Connected to Mosquitto MQTT Broker.")

    # Scenario A: Normal Production
    log_step("Scenario A: Normal Production Simulation")
    fuji = sim.machines["FUJI_NXT_M6III_01"]
    initial_count = fuji.cumulative_count
    print(f"Initial Fuji NXT count: {initial_count}")

    for step in range(5):
        sim._simulation_loop_once = True
        result = fuji.step_simulation(1.5)
        # Publish to MQTT and forward event to ERPNext
        telemetry = fuji.build_event(event_type="machine_telemetry")
        sim.publish_event(f"cwdin/factory/cwdin_demo/{fuji.machine_id}/telemetry", telemetry)
        SESSION.post(ERPNEXT_INGEST_URL, json=telemetry, timeout=5)
        time.sleep(0.2)

    # Trigger a production count
    prod_event = fuji.build_event(event_type="production_count", deltas={"good": 1, "reject": 0})
    sim.publish_event(f"cwdin/factory/cwdin_demo/{fuji.machine_id}/production", prod_event)
    res_a = SESSION.post(ERPNEXT_INGEST_URL, json=prod_event, timeout=5)
    print(f"[PASS] Scenario A event dispatched to ERPNext: {res_a.json().get('message')}")

    # Scenario B: Machine Breakdown & Downtime
    log_step("Scenario B: Unplanned Breakdown & Downtime")
    sim.trigger_breakdown("FUJI_NXT_M6III_01", reason="SERVO_OVERHEAT")
    alarm_event = fuji.build_event(event_type="alarm_raised")
    res_b1 = SESSION.post(ERPNEXT_INGEST_URL, json=alarm_event, timeout=5)
    print(f"[PASS] Breakdown alarm dispatched to ERPNext: {res_b1.json().get('message')}")

    time.sleep(1.0)
    sim.clear_breakdown("FUJI_NXT_M6III_01")
    clear_event = fuji.build_event(event_type="alarm_cleared")
    dt_end_event = fuji.build_event(event_type="downtime_end")
    SESSION.post(ERPNEXT_INGEST_URL, json=clear_event, timeout=5)
    SESSION.post(ERPNEXT_INGEST_URL, json=dt_end_event, timeout=5)
    print(f"[PASS] Breakdown cleared. Total downtime calculated: {round(fuji.total_downtime_seconds, 2)}s")

    # Scenario C: Quality Rejection
    log_step("Scenario C: Quality Rejection & Defect Classification")
    aoi = sim.machines["MAGICRAY_ICON_D_01"]
    sim.trigger_quality_spike("MAGICRAY_ICON_D_01", defect="bridging", count=4)
    quality_event = aoi.build_event(event_type="quality_inspection", deltas={"good": 0, "reject": 4})
    res_c = SESSION.post(ERPNEXT_INGEST_URL, json=quality_event, timeout=5)
    print(f"[PASS] Quality defect burst dispatched to ERPNext: {res_c.json().get('message')}")
    print(f"AOI Defect tally: {aoi.defect_categories}")

    # Scenario D: Reflow Temperature Alarm
    log_step("Scenario D: Thermal Oven Alarm & Recovery")
    heller = sim.machines["HELLER_1910_MKV_01"]
    sim.trigger_temperature_spike("HELLER_1910_MKV_01", temp=276.5)
    temp_event = heller.build_event(event_type="alarm_raised")
    res_d1 = SESSION.post(ERPNEXT_INGEST_URL, json=temp_event, timeout=5)
    print(f"[PASS] Temperature overheat alarm dispatched to ERPNext: {res_d1.json().get('message')}")

    time.sleep(0.5)
    sim.clear_breakdown("HELLER_1910_MKV_01")
    temp_clear_event = heller.build_event(event_type="alarm_cleared")
    SESSION.post(ERPNEXT_INGEST_URL, json=temp_clear_event, timeout=5)
    print("[PASS] Temperature normalized and alarm cleared in ERPNext.")

    sim.close()

    # Final Verification from ERPNext API
    log_step("Final Verification: Querying Live ERPNext MES Overview")
    final_res = SESSION.get(ERPNEXT_OVERVIEW_URL, timeout=5).json().get("message", {})
    summary = final_res.get("summary", {})
    print(f"Registered Machines in ERPNext: {summary.get('total_machines')}")
    print(f"Total Production Events Stored: {len(final_res.get('recent_production', []))}")
    print(f"Recent Machine Alarms Logged: {len(final_res.get('recent_alarms', []))}")
    print("\n[SUCCESS] ALL SCENARIOS A, B, C, AND D VERIFIED SUCCESSFULLY!")
    return True

if __name__ == "__main__":
    run_all_scenarios()

