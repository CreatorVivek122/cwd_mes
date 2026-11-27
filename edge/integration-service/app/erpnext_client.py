import time
import requests
import logging
from typing import Dict, Any, Tuple
try:
    from .config import settings
except ImportError:
    from config import settings

logger = logging.getLogger("ERPNextClient")

class ERPNextClient:
    def __init__(
        self,
        endpoint_url: str = settings.ERPNEXT_INGEST_ENDPOINT,
        api_token: str = settings.ERPNEXT_API_TOKEN,
        api_key: str = settings.ERPNEXT_API_KEY,
        api_secret: str = settings.ERPNEXT_API_SECRET,
    ):
        self.endpoint_url = endpoint_url
        self.session = requests.Session()
        token = api_token.strip() or (f"{api_key.strip()}:{api_secret.strip()}" if api_key.strip() and api_secret.strip() else "")
        if token:
            self.session.headers.update({"Authorization": f"token {token}"})

    def send_event(self, payload: Dict[str, Any]) -> Tuple[bool, Dict[str, Any]]:
        """
        Deliver validated event payload to ERPNext REST API with bounded retries.
        """
        retries = 0
        backoff = settings.RETRY_BACKOFF_FACTOR

        while retries <= settings.MAX_RETRIES:
            try:
                response = self.session.post(
                    self.endpoint_url,
                    json=payload,
                    timeout=settings.REQUEST_TIMEOUT
                )
                if response.status_code == 200:
                    data = response.json()
                    msg = data.get("message", {})
                    return True, msg
                if response.status_code in (401, 403):
                    logger.error("ERPNext authentication failed (HTTP %d): set ERPNEXT_API_TOKEN or ERPNEXT_API_KEY/ERPNEXT_API_SECRET", response.status_code)
                    return False, {"error": f"HTTP {response.status_code} authentication failure"}
                logger.warning("ERPNext returned HTTP %d: %s", response.status_code, response.text[:200])
            except requests.RequestException as e:
                logger.warning("Network attempt %d failed: %s", retries + 1, e)

            retries += 1
            if retries <= settings.MAX_RETRIES:
                time.sleep(backoff)
                backoff *= 2

        return False, {"error": "Max retries exceeded while reaching ERPNext"}

