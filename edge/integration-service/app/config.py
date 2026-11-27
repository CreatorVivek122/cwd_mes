import os

class Settings:
    MQTT_BROKER_HOST = os.getenv("MQTT_BROKER_HOST", "localhost")
    MQTT_BROKER_PORT = int(os.getenv("MQTT_BROKER_PORT", "1883"))
    MQTT_CLIENT_ID = os.getenv("MQTT_CLIENT_ID", "cwdin_mes_connector")
    MQTT_TOPIC_SUB = os.getenv("MQTT_TOPIC_SUB", "cwdin/factory/cwdin_demo/#")
    MQTT_DEAD_LETTER_TOPIC = "cwdin/mes/dead-letter"

    ERPNEXT_API_URL = os.getenv("ERPNEXT_API_URL", "http://127.0.0.1:8000").rstrip("/")
    ERPNEXT_API_KEY = os.getenv("ERPNEXT_API_KEY", "")
    ERPNEXT_API_SECRET = os.getenv("ERPNEXT_API_SECRET", "")
    ERPNEXT_API_TOKEN = os.getenv("ERPNEXT_API_TOKEN", "")
    ERPNEXT_INGEST_ENDPOINT = f"{ERPNEXT_API_URL}/api/method/cwd_mes.api.ingest_machine_event"
    
    # Retry policy
    MAX_RETRIES = 3
    RETRY_BACKOFF_FACTOR = 0.5
    REQUEST_TIMEOUT = 5.0

settings = Settings()

