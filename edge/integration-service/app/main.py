import time
import signal
import sys
import logging
from .mqtt_consumer import MESMQTTConsumer

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] (%(name)s) %(message)s")
logger = logging.getLogger("CWDIN_MES_Connector_Main")

consumer = None

def signal_handler(sig, frame):
    logger.info("Termination signal received. Shutting down connector...")
    if consumer:
        consumer.stop()
    sys.exit(0)

def main():
    global consumer
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    consumer = MESMQTTConsumer()
    consumer.start()
    logger.info("CWDIN MES Connector is actively running. Press Ctrl+C to stop.")

    try:
        while True:
            time.sleep(10)
            logger.info("Connector Sync Stats: %s", consumer.stats)
    except KeyboardInterrupt:
        pass
    finally:
        consumer.stop()

if __name__ == "__main__":
    main()

