import json
import logging
import time
import threading
from typing import Dict, Any, List, Optional
import paho.mqtt.client as mqtt

from .machine_models import (
    MachineDataSource,
    BaseVirtualMachine,
    FujiNXTPlacer,
    HellerReflowOven,
    YamahaPastePrinter,
    MagicrayAOIInspector,
    HaitianMouldingMachine
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] (%(name)s) %(message)s")
logger = logging.getLogger("CWDIN_Simulator")

class SimulatorDataSource(MachineDataSource):
    """
    Simulator implementation conforming to the unified MachineDataSource contract.
    """

    def __init__(
        self,
        broker_host: str = "localhost",
        broker_port: int = 1883,
        site_id: str = "cwdin_demo",
        update_interval: float = 2.0,
        simulation_speed: float = 1.0
    ):
        self.broker_host = broker_host
        self.broker_port = broker_port
        self.site_id = site_id
        self.update_interval = update_interval
        self.simulation_speed = simulation_speed

        self.machines: Dict[str, BaseVirtualMachine] = {}
        self._init_default_machines()

        # MQTT Client
        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="cwdin_virtual_simulator")
        self.connected = False
        self._running = False
        self._thread: Optional[threading.Thread] = None

        self.client.on_connect = self._on_connect
        self.client.on_disconnect = self._on_disconnect

        # Event queue buffer for inspection or offline fallback
        self.recent_events: List[Dict[str, Any]] = []
        self._max_buffer = 500

    def _init_default_machines(self):
        """Instantiate the 5 canonical machines."""
        self.machines["FUJI_NXT_M6III_01"] = FujiNXTPlacer(site_id=self.site_id)
        self.machines["HELLER_1910_MKV_01"] = HellerReflowOven(site_id=self.site_id)
        self.machines["YAMAHA_YCP10_01"] = YamahaPastePrinter(site_id=self.site_id)
        self.machines["MAGICRAY_ICON_D_01"] = MagicrayAOIInspector(site_id=self.site_id)
        self.machines["HAITIAN_MA860_01"] = HaitianMouldingMachine(site_id=self.site_id)

    def _on_connect(self, client, userdata, flags, rc, properties=None):
        if rc == 0:
            self.connected = True
            logger.info("Successfully connected to MQTT Broker at %s:%d", self.broker_host, self.broker_port)
        else:
            self.connected = False
            logger.warning("Failed to connect to MQTT Broker, return code: %d", rc)

    def _on_disconnect(self, client, userdata, flags, rc, properties=None):
        self.connected = False
        logger.warning("Disconnected from MQTT Broker (code %s)", rc)

    def connect(self) -> bool:
        try:
            self.client.connect(self.broker_host, self.broker_port, keepalive=60)
            self.client.loop_start()
            return True
        except Exception as e:
            logger.error("Error connecting to MQTT Broker: %s", e)
            return False

    def publish_event(self, topic: str, payload: Dict[str, Any], qos: int = 0):
        data = json.dumps(payload)
        if self.connected:
            self.client.publish(topic, data, qos=qos)
        
        # Buffer locally for diagnostics / testing
        self.recent_events.append(payload)
        if len(self.recent_events) > self._max_buffer:
            self.recent_events.pop(0)

    def read_events(self) -> List[Dict[str, Any]]:
        events = list(self.recent_events)
        return events

    def health(self) -> Dict[str, Any]:
        return {
            "source_mode": "simulation",
            "broker_host": self.broker_host,
            "broker_port": self.broker_port,
            "connected": self.connected,
            "running": self._running,
            "total_machines": len(self.machines),
            "simulation_speed": self.simulation_speed,
            "buffered_events_count": len(self.recent_events)
        }

    def start_simulation(self):
        if not self.connected:
            self.connect()
        if not self._running:
            self._running = True
            self._thread = threading.Thread(target=self._simulation_loop, daemon=True)
            self._thread.start()
            logger.info("Simulation loop started across %d machines.", len(self.machines))

    def stop_simulation(self):
        self._running = False
        if self._thread:
            self._thread.join(timeout=2.0)
        logger.info("Simulation loop stopped.")

    def close(self):
        self.stop_simulation()
        if self.connected:
            self.client.loop_stop()
            self.client.disconnect()
            self.connected = False

    def _simulation_loop(self):
        last_time = time.time()
        while self._running:
            current_time = time.time()
            dt = (current_time - last_time) * self.simulation_speed
            last_time = current_time

            for machine_id, machine in self.machines.items():
                result = machine.step_simulation(dt)

                # Base telemetry topic
                telemetry_topic = f"cwdin/factory/{self.site_id}/{machine_id}/telemetry"
                telemetry_event = machine.build_event(event_type="machine_telemetry")
                self.publish_event(telemetry_topic, telemetry_event, qos=0)

                # Production delta event
                if result:
                    deltas = {"good": result.get("good", 0), "reject": result.get("reject", 0)}
                    prod_topic = f"cwdin/factory/{self.site_id}/{machine_id}/production"
                    prod_event = machine.build_event(event_type="production_count", deltas=deltas)
                    self.publish_event(prod_topic, prod_event, qos=1)

                    if result.get("quality_event"):
                        quality_topic = f"cwdin/factory/{self.site_id}/{machine_id}/quality"
                        quality_event = machine.build_event(event_type="quality_inspection", deltas=deltas)
                        self.publish_event(quality_topic, quality_event, qos=1)

            time.sleep(self.update_interval)

    # Scenarios controls
    def trigger_breakdown(self, machine_id: str, reason: str = "SERVO_OVERHEAT"):
        if machine_id in self.machines:
            m = self.machines[machine_id]
            m.raise_alarm(code=reason, message=f"Automatic stop triggered: {reason}", severity="CRITICAL")
            alarm_topic = f"cwdin/factory/{self.site_id}/{machine_id}/alarm"
            downtime_topic = f"cwdin/factory/{self.site_id}/{machine_id}/downtime"
            self.publish_event(alarm_topic, m.build_event(event_type="alarm_raised"), qos=1)
            self.publish_event(downtime_topic, m.build_event(event_type="downtime_start"), qos=1)
            logger.info("Triggered breakdown on %s: %s", machine_id, reason)

    def clear_breakdown(self, machine_id: str):
        if machine_id in self.machines:
            m = self.machines[machine_id]
            m.clear_alarm()
            alarm_topic = f"cwdin/factory/{self.site_id}/{machine_id}/alarm"
            downtime_topic = f"cwdin/factory/{self.site_id}/{machine_id}/downtime"
            self.publish_event(alarm_topic, m.build_event(event_type="alarm_cleared"), qos=1)
            self.publish_event(downtime_topic, m.build_event(event_type="downtime_end"), qos=1)
            logger.info("Cleared breakdown on %s", machine_id)

    def trigger_temperature_spike(self, machine_id: str = "HELLER_1910_MKV_01", temp: float = 274.0):
        if machine_id in self.machines:
            m = self.machines[machine_id]
            if hasattr(m, "trigger_temperature_spike"):
                m.trigger_temperature_spike(zone="zone_5", spike_temp=temp)
                alarm_topic = f"cwdin/factory/{self.site_id}/{machine_id}/alarm"
                self.publish_event(alarm_topic, m.build_event(event_type="alarm_raised"), qos=1)
                logger.info("Triggered temperature spike on %s (%f C)", machine_id, temp)

    def trigger_quality_spike(self, machine_id: str = "MAGICRAY_ICON_D_01", defect: str = "bridging", count: int = 5):
        if machine_id in self.machines:
            m = self.machines[machine_id]
            if hasattr(m, "trigger_quality_spike"):
                m.trigger_quality_spike(defect_type=defect, count=count)
                quality_topic = f"cwdin/factory/{self.site_id}/{machine_id}/quality"
                self.publish_event(quality_topic, m.build_event(event_type="quality_inspection"), qos=1)
                logger.info("Triggered quality spike on %s (%d %s defects)", machine_id, count, defect)

    def trigger_counter_reset(self, machine_id: str):
        if machine_id in self.machines:
            m = self.machines[machine_id]
            m.reset_counters()
            reset_topic = f"cwdin/factory/{self.site_id}/{machine_id}/status"
            self.publish_event(reset_topic, m.build_event(event_type="counter_reset"), qos=1)
            logger.info("Triggered counter reset on %s", machine_id)

