import re
from typing import Dict, Optional, Tuple
from uuid import UUID
from dateutil import parser as dateutil_parser
import datetime

# Keywords for intents
INTENT_KEYWORDS = {
    "LEAD_CREATE": ["add a new lead", "create lead", "add lead", "new lead", "create a lead", "register lead"],
    "VISIT_SCHEDULE": ["schedule", "site visit", "visit", "fix a site visit", "book a visit"],
    "LEAD_UPDATE": ["update lead", "mark lead", "change status", "set status", "mark"]
}

PHONE_RE = re.compile(r"(?:\+91[\-\s]?|0)?([6-9]\d{9})")
UUID_RE = re.compile(r"\b[0-9a-fA-F]{8}\b-[0-9a-fA-F]{4}\b-[0-9a-fA-F]{4}\b-[0-9a-fA-F]{4}\b-[0-9a-fA-F]{12}\b")
SHORT_ID_RE = re.compile(r"\b[a-f0-9]{6,12}\b")
ALLOWED_STATUS = {"NEW", "IN_PROGRESS", "FOLLOW_UP", "WON", "LOST"}

def detect_intent(transcript: str) -> str:
    t = transcript.lower()
    for intent, keys in INTENT_KEYWORDS.items():
        for k in keys:
            if k in t:
                return intent
    if re.search(r"\b(won|lost|in progress|follow up|follow-up)\b", t):
        return "LEAD_UPDATE"
    if "visit" in t:
        return "VISIT_SCHEDULE"
    return "UNKNOWN"

def extract_phone(transcript: str) -> Optional[str]:
    m = PHONE_RE.search(transcript)
    if m:
        return m.group(1)
    return None

def extract_name(transcript: str) -> Optional[str]:
    m = re.search(r"(?:name|lead:)\s*([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)", transcript)
    if m:
        return m.group(1).strip()
    m2 = re.search(r"(?:add a new lead:?|create lead:?|create a lead:?)(.*?)(?:from|phone|contact|city|source|$)", transcript, re.I)
    if m2:
        maybe = m2.group(1).strip(",. ")
        if maybe and len(maybe.split()) <= 4:
            return maybe.strip()
    return None

def extract_city(transcript: str) -> Optional[str]:
    m = re.search(r"(?:from|city)\s+([A-Z][\w\- ]+)", transcript)
    if m:
        return m.group(1).strip()
    return None

def extract_uuid_or_id(transcript: str) -> Optional[str]:
    m = UUID_RE.search(transcript)
    if m:
        return m.group(0)
    m2 = SHORT_ID_RE.search(transcript)
    if m2:
        return m2.group(0)
    return None

def extract_status(transcript: str) -> Optional[str]:
    for s in ALLOWED_STATUS:
        if re.search(rf"\b{re.escape(s.lower())}\b", transcript.lower()):
            return s
    if re.search(r"\bwon\b", transcript.lower()):
        return "WON"
    if re.search(r"\blost\b", transcript.lower()):
        return "LOST"
    if re.search(r"\bin progress\b", transcript.lower()) or re.search(r"\bstarted\b", transcript.lower()):
        return "IN_PROGRESS"
    if re.search(r"\bfollow up\b|\bfollow-up\b", transcript.lower()):
        return "FOLLOW_UP"
    return None

def parse_visit_time(transcript: str, base_dt: Optional[datetime.datetime]=None) -> Optional[str]:
    iso_match = re.search(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(:\d{2})?([+\-]\d{2}:\d{2})?", transcript)
    if iso_match:
        try:
            dt = dateutil_parser.isoparse(iso_match.group(0))
            return dt.isoformat()
        except Exception:
            pass
    try:
        import dateparser
        settings = {"RELATIVE_BASE": base_dt} if base_dt else {}
        dp = dateparser.parse(transcript, settings=settings)
        if dp:
            return dp.isoformat()
    except Exception:
        try:
            dt = dateutil_parser.parse(transcript, fuzzy=True, default=base_dt or datetime.datetime.now())
            return dt.isoformat()
        except Exception:
            return None
    return None

def extract_source(transcript: str) -> Optional[str]:
    m = re.search(r"source\s*[:\-]?\s*([A-Za-z0-9 ]+)", transcript, re.I)
    if m:
        return m.group(1).strip()
    return None

def parse(transcript: str) -> Tuple[str, Dict[str, Optional[str]]]:
    intent = detect_intent(transcript)
    entities: Dict[str, Optional[str]] = {
        "name": extract_name(transcript),
        "phone": extract_phone(transcript),
        "city": extract_city(transcript),
        "source": extract_source(transcript),
        "lead_id": extract_uuid_or_id(transcript),
        "visit_time": parse_visit_time(transcript) if intent=="VISIT_SCHEDULE" else None,
        "status": extract_status(transcript),
        "notes": None
    }
    mnotes = re.search(r"notes?\s*[:\-]\s*(.+)$", transcript, re.I)
    if mnotes:
        entities["notes"] = mnotes.group(1).strip()
    return intent, entities
