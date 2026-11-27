import argparse
import sys
import uvicorn
from fastapi import FastAPI, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional

from .simulator import SimulatorDataSource

app = FastAPI(
    title="CWDIN MES Simulator & Scenario Controller",
    description="Virtual factory simulator generating normalized v1.0 machine telemetry and scenario controls.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

simulator_instance: Optional[SimulatorDataSource] = None

class ScenarioBreakdownRequest(BaseModel):
    machine_id: str = "FUJI_NXT_M6III_01"
    reason: str = "SERVO_POSITIONING_ERROR"

class ScenarioTempSpikeRequest(BaseModel):
    machine_id: str = "HELLER_1910_MKV_01"
    temperature: float = 275.0

class ScenarioQualitySpikeRequest(BaseModel):
    machine_id: str = "MAGICRAY_ICON_D_01"
    defect_type: str = "bridging"
    count: int = 5

class SpeedRequest(BaseModel):
    speed: float = 2.0

class ResetCounterRequest(BaseModel):
    machine_id: str = "FUJI_NXT_M6III_01"

@app.on_event("startup")
def startup_event():
    global simulator_instance
    if simulator_instance is None:
        simulator_instance = SimulatorDataSource()
    simulator_instance.connect()
    simulator_instance.start_simulation()

@app.on_event("shutdown")
def shutdown_event():
    global simulator_instance
    if simulator_instance:
        simulator_instance.close()

@app.get("/health")
def get_health():
    if simulator_instance:
        return simulator_instance.health()
    return {"status": "uninitialized"}

@app.get("/machines")
def get_machines():
    if not simulator_instance:
        return []
    result = []
    for m in simulator_instance.machines.values():
        result.append(m.build_event(event_type="machine_telemetry"))
    return result

@app.get("/events/recent")
def get_recent_events(limit: int = 50):
    if not simulator_instance:
        return []
    return simulator_instance.recent_events[-limit:]

@app.post("/control/start")
def start_simulation():
    if simulator_instance:
        simulator_instance.start_simulation()
        return {"status": "started"}
    return {"status": "error"}

@app.post("/control/stop")
def stop_simulation():
    if simulator_instance:
        simulator_instance.stop_simulation()
        return {"status": "stopped"}
    return {"status": "error"}

@app.post("/control/speed")
def set_speed(req: SpeedRequest):
    if simulator_instance:
        simulator_instance.simulation_speed = max(0.1, min(20.0, req.speed))
        return {"status": "updated", "speed": simulator_instance.simulation_speed}
    return {"status": "error"}

@app.api_route("/scenarios/breakdown", methods=["GET", "POST"])
def trigger_breakdown(req: Optional[ScenarioBreakdownRequest] = None):
    if req is None:
        req = ScenarioBreakdownRequest()
    if simulator_instance:
        simulator_instance.trigger_breakdown(req.machine_id, req.reason)
        return {"status": "triggered", "scenario": "breakdown", "machine_id": req.machine_id}
    return {"status": "error"}

@app.api_route("/scenarios/clear-breakdown", methods=["GET", "POST"])
def clear_breakdown(req: Optional[ScenarioBreakdownRequest] = None):
    if req is None:
        req = ScenarioBreakdownRequest()
    if simulator_instance:
        simulator_instance.clear_breakdown(req.machine_id)
        return {"status": "cleared", "scenario": "breakdown", "machine_id": req.machine_id}
    return {"status": "error"}

@app.api_route("/scenarios/temp-spike", methods=["GET", "POST"])
def trigger_temp_spike(req: Optional[ScenarioTempSpikeRequest] = None):
    if req is None:
        req = ScenarioTempSpikeRequest()
    if simulator_instance:
        simulator_instance.trigger_temperature_spike(req.machine_id, req.temperature)
        return {"status": "triggered", "scenario": "temperature_spike", "machine_id": req.machine_id}
    return {"status": "error"}

@app.api_route("/scenarios/clear-temp-spike", methods=["GET", "POST"])
def clear_temp_spike(req: Optional[ScenarioTempSpikeRequest] = None):
    if req is None:
        req = ScenarioTempSpikeRequest()
    if simulator_instance:
        simulator_instance.clear_breakdown(req.machine_id)
        return {"status": "cleared", "scenario": "temperature_spike", "machine_id": req.machine_id}
    return {"status": "error"}

@app.api_route("/scenarios/quality-spike", methods=["GET", "POST"])
def trigger_quality_spike(req: Optional[ScenarioQualitySpikeRequest] = None):
    if req is None:
        req = ScenarioQualitySpikeRequest()
    if simulator_instance:
        simulator_instance.trigger_quality_spike(req.machine_id, req.defect_type, req.count)
        return {"status": "triggered", "scenario": "quality_spike", "machine_id": req.machine_id}
    return {"status": "error"}

@app.api_route("/scenarios/reset-counter", methods=["GET", "POST"])
def reset_counter(req: Optional[ResetCounterRequest] = None):
    if req is None:
        req = ResetCounterRequest()
    if simulator_instance:
        simulator_instance.trigger_counter_reset(req.machine_id)
        return {"status": "reset", "machine_id": req.machine_id}
    return {"status": "error"}

def run_cli():
    parser = argparse.ArgumentParser(description="CWDIN MES Simulator Service")
    parser.add_argument("--host", default="127.0.0.1", help="REST server bind host")
    parser.add_argument("--port", type=int, default=8085, help="REST server bind port")
    parser.add_argument("--broker-host", default="localhost", help="MQTT broker host")
    parser.add_argument("--broker-port", type=int, default=1883, help="MQTT broker port")
    parser.add_argument("--speed", type=float, default=1.0, help="Simulation speed multiplier")
    args = parser.parse_args()

    global simulator_instance
    simulator_instance = SimulatorDataSource(
        broker_host=args.broker_host,
        broker_port=args.broker_port,
        simulation_speed=args.speed
    )

    uvicorn.run(app, host=args.host, port=args.port, log_level="info")

if __name__ == "__main__":
    run_cli()

