import os
from typing import Optional
from fastapi import FastAPI, Header, HTTPException, Query
from pydantic import BaseModel

app = FastAPI(title="UID Relay API")

# Render Environment Variables-এ API_KEY সেট করুন
API_KEY = os.getenv("API_KEY", "change-me-secret-key")

# মেমোরিতে সর্বশেষ UID রাখা (Render restart হলে রিসেট হবে; স্থায়ী চাইলে Redis/DB দিন)
STATE = {
    "uid": None,
    "updated_at": None,
}


class UidPayload(BaseModel):
    uid: str


def verify_key(x_api_key: Optional[str], api_key_query: Optional[str]):
    provided = x_api_key or api_key_query
    if not provided or provided != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")


@app.get("/riduu")
def set_uid_via_get(
    uid: str = Query(..., min_length=1),
    x_api_key: Optional[str] = Header(default=None, alias="X-API-Key"),
    api_key: Optional[str] = Query(default=None),
):
    """উদাহরণ: GET /riduu?uid=100012345&api_key=YOUR_KEY অথবা Header: X-API-Key"""
    verify_key(x_api_key, api_key)
    from datetime import datetime, timezone

    STATE["uid"] = uid.strip()
    STATE["updated_at"] = datetime.now(timezone.utc).isoformat()
    return {"status": "ok", "uid": STATE["uid"], "updated_at": STATE["updated_at"]}


@app.post("/riduu")
def set_uid_via_post(
    payload: UidPayload,
    x_api_key: Optional[str] = Header(default=None, alias="X-API-Key"),
):
    verify_key(x_api_key, None)
    from datetime import datetime, timezone

    STATE["uid"] = payload.uid.strip()
    STATE["updated_at"] = datetime.now(timezone.utc).isoformat()
    return {"status": "ok", "uid": STATE["uid"], "updated_at": STATE["updated_at"]}


@app.get("/target-uid")
def get_target_uid(
    x_api_key: Optional[str] = Header(default=None, alias="X-API-Key"),
    api_key: Optional[str] = Query(default=None),
):
    """main.py এই endpoint থেকে UID টেনে নেবে"""
    verify_key(x_api_key, api_key)
    return {"uid": STATE["uid"], "updated_at": STATE["updated_at"]}
