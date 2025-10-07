import requests
from settings import CRM_BASE_URL, REQUEST_TIMEOUT, RETRY_COUNT
from logger import get_logger
from typing import Dict, Any, Optional

logger = get_logger("crm_client")

class CRMError(Exception):
    def __init__(self, status_code: int, detail: str):
        self.status_code = status_code
        self.detail = detail
        super().__init__(f"CRM Error {status_code}: {detail}")

class CRMClient:
    def __init__(self, base_url: str = CRM_BASE_URL, timeout: float = REQUEST_TIMEOUT, retries: int = RETRY_COUNT):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.retries = retries

    def _post(self, path: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        url = f"{self.base_url}{path}"
        last_exc = None
        for attempt in range(1, self.retries + 1):
            try:
                logger.info("CRM POST %s attempt %d payload=%s", url, attempt, payload)
                resp = requests.post(url, json=payload, timeout=self.timeout)
                if 200 <= resp.status_code < 300:
                    return resp.json()
                else:
                    raise CRMError(resp.status_code, resp.text)
            except CRMError:
                raise
            except Exception as e:
                last_exc = e
                logger.warning("CRM POST failed attempt %d: %s", attempt, e)
        raise last_exc or Exception("Unknown CRM failure")

    def create_lead(self, name: str, phone: str, city: str, source: Optional[str]=None) -> Dict[str, Any]:
        payload = {"name": name, "phone": phone, "city": city}
        if source:
            payload["source"] = source
        return self._post("/crm/leads", payload)

    def create_visit(self, lead_id: str, visit_time: str, notes: Optional[str]=None) -> Dict[str, Any]:
        payload = {"lead_id": lead_id, "visit_time": visit_time}
        if notes:
            payload["notes"] = notes
        return self._post("/crm/visits", payload)

    def update_lead_status(self, lead_id: str, status: str, notes: Optional[str]=None) -> Dict[str, Any]:
        payload = {"status": status}
        if notes:
            payload["notes"] = notes
        return self._post(f"/crm/leads/{lead_id}/status", payload)
