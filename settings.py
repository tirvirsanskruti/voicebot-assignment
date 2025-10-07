import os

CRM_BASE_URL = os.getenv("CRM_BASE_URL", "http://localhost:8001")
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
MAX_TRANSCRIPT_CHARS = int(os.getenv("MAX_TRANSCRIPT_CHARS", "1000"))
REQUEST_TIMEOUT = float(os.getenv("REQUEST_TIMEOUT", "5.0"))
RETRY_COUNT = int(os.getenv("RETRY_COUNT", "2"))
