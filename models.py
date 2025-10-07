from pydantic import BaseModel
from typing import Optional, Dict, Any

class BotRequest(BaseModel):
    transcript: str
    metadata: Optional[Dict[str, Any]] = None

class CRMCallInfo(BaseModel):
    endpoint: str
    method: str
    status_code: Optional[int] = None

class BotResponseSuccess(BaseModel):
    intent: str
    entities: Dict[str, Optional[str]]
    crm_call: Optional[CRMCallInfo]
    result: Dict[str, str]

class ErrorInfo(BaseModel):
    type: str  # VALIDATION_ERROR | CRM_ERROR | PARSING_ERROR
    details: str

class BotResponseError(BaseModel):
    intent: Optional[str]
    error: ErrorInfo
