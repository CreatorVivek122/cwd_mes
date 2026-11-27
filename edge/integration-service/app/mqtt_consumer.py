import json
import logging
import paho.mqtt.client as mqtt
from typing import Dict, Any

from .config import settings
from .event_validator import EventValidator
from .erpnext_client import ERPNextClient

logger = logging.getLogger("MES_Connector")

class MESMQTTConsumer:
    def __init__(self, erp_client: ERPNextClient = None):
        self.erp_client = erp_client or ERPNextClient()
        self.validator = EventValidator()
        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=settings.MQTT_CLIENT_ID)
        
        self.client.on_connect = self._on_connect
        self.client.on_message = self._on_message
        self.client.on_disconnect = self._on_disconnect

        self.stats = {
            "received": 0,
            "forwarded": 0,
            "duplicates": 0,
            "validation_failures": 0,
            "network_errors": 0
        }

    def _on_connect(self, client, userdata, flags, rc, properties=None):
        if rc == 0:
            logger.info("MES Connector connected to MQTT broker. Subscribing to %s", settings.MQTT_TOPIC_SUB)
            self.client.subscribe(settings.MQTT_TOPIC_SUB, qos=1)
        else:
            logger.error("Failed to connect to broker (rc=%d)", rc)

    def _on_disconnect(self, client, userdata, flags, rc, properties=None):
        logger.warning("MES Connector disconnected from broker (rc=%s)", rc)

    def _on_message(self, client, userdata, msg):
        self.stats["received"] += 1
        topic = msg.topic
        try:
            payload = json.loads(msg.payload.decode("utf-8"))
        except Exception as e:
            logger.warning("Invalid JSON payload received on %s: %s", topic, e)
            self.stats["validation_failures"] += 1
            return

        # 1. Validate Schema
        is_valid, reason = self.validator.validate(payload)
        if not is_valid:
            logger.warning("Rejected invalid event on %s: %s", topic, reason)
            self.stats["validation_failures"] += 1
            # Forward to dead-letter topic
            dead_letter_topic = f"{settings.MQTT_DEAD_LETTER_TOPIC}/{payload.get('machine_id', 'unknown')}"
            self.client.publish(dead_letter_topic, json.dumps({"reason": reason, "raw": payload}), qos=1)
            return

        # 2. Forward to ERPNext
        success, response = self.erp_client.send_event(payload)
        if success:
            if response.get("status") == "duplicate_ignored":
                self.stats["duplicates"] += 1
            else:
                self.stats["forwarded"] += 1
        else:
            self.stats["network_errors"] += 1
            logger.error("Failed to forward event %s to ERPNext: %s", payload.get("event_id"), response)

    def start(self):
        self.client.connect(settings.MQTT_BROKER_HOST, settings.MQTT_BROKER_PORT, keepalive=60)
        self.client.loop_start()

    def stop(self):
        self.client.loop_stop()
        self.client.disconnect()

