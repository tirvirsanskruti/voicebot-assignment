from fastapi import FastAPI, HTTPException, Request
from models import BotRequest
from nlu import parse, ALLOWED_STATUS
from crm_client import CRMClient, CRMError
from logger import get_logger
from settings import MAX_TRANSCRIPT_CHARS

app = FastAPI(title="Voice-style Bot Service")
logger = get_logger("app")
crm = CRMClient()

@app.post("/bot/handle")
async def handle(request: Request):
    try:
        payload = await request.json()
        req = BotRequest(**payload)
    except Exception:
        logger.exception("Invalid request")
        raise HTTPException(status_code=400, detail="Invalid JSON body")

    transcript = req.transcript.strip()
    logger.info("Received transcript: %s", transcript)

    # Input guard
    if not transcript:
        return {"intent": None, "error": {"type": "VALIDATION_ERROR", "details": "Transcript is empty"}}

    if len(transcript) > MAX_TRANSCRIPT_CHARS:
        return {"intent": None, "error": {"type": "VALIDATION_ERROR", "details": f"Transcript exceeds max length {MAX_TRANSCRIPT_CHARS}"}}

    # Parse
    try:
        intent, entities = parse(transcript)
        logger.info("Parsed intent=%s entities=%s", intent, entities)
    except Exception as e:
        return {"intent": None, "error": {"type": "PARSING_ERROR", "details": str(e)}}

    crm_call_info = None

    try:
        if intent == "LEAD_CREATE":
            if not entities.get("name") or not entities.get("phone") or not entities.get("city"):
                missing = [k for k in ["name","phone","city"] if not entities.get(k)]
                return {"intent": intent, "error": {"type": "VALIDATION_ERROR", "details": f"Missing {missing} for LEAD_CREATE"}}
            resp = crm.create_lead(entities["name"], entities["phone"], entities["city"], entities.get("source"))
            crm_call_info = {"endpoint": "/crm/leads", "method": "POST", "status_code": 200}
            entities["lead_id"] = resp.get("lead_id")
            return {"intent": intent, "entities": entities, "crm_call": crm_call_info, "result": {"message": f"Lead created with id {resp.get('lead_id')}" }}

        elif intent == "VISIT_SCHEDULE":
            if not entities.get("lead_id") or not entities.get("visit_time"):
                return {"intent": intent, "error": {"type": "VALIDATION_ERROR", "details": "Missing 'lead_id' or 'visit_time' for VISIT_SCHEDULE"}}
            resp = crm.create_visit(entities["lead_id"], entities["visit_time"], entities.get("notes"))
            crm_call_info = {"endpoint": "/crm/visits", "method": "POST", "status_code": 200}
            return {"intent": intent, "entities": entities, "crm_call": crm_call_info, "result": {"message": f"Visit scheduled id {resp.get('visit_id')}" }}

        elif intent == "LEAD_UPDATE":
            if not entities.get("lead_id") or not entities.get("status"):
                return {"intent": intent, "error": {"type": "VALIDATION_ERROR", "details": "Missing 'lead_id' or 'status' for LEAD_UPDATE"}}
            if entities.get("status") not in ALLOWED_STATUS:
                return {"intent": intent, "error": {"type": "VALIDATION_ERROR", "details": f"Status must be one of {ALLOWED_STATUS}"}}
            resp = crm.update_lead_status(entities["lead_id"], entities["status"], entities.get("notes"))
            crm_call_info = {"endpoint": f"/crm/leads/{entities['lead_id']}/status", "method": "POST", "status_code": 200}
            return {"intent": intent, "entities": entities, "crm_call": crm_call_info, "result": {"message": f"Lead {resp.get('lead_id')} status updated to {resp.get('status')}" }}

        else:
            return {"intent": "UNKNOWN", "entities": {}, "crm_call": None, "result": {"message": "Could not understand the request."}}
    except CRMError as ce:
        return {"intent": intent, "error": {"type": "CRM_ERROR", "details": f"CRM error {ce.status_code}: {ce.detail}"}}
    except Exception as e:
        return {"intent": intent, "error": {"type": "CRM_ERROR", "details": str(e)}}
