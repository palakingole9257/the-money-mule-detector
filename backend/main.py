import json, os, secrets
from pathlib import Path
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import APIKeyHeader

app = FastAPI(title="Money Mule Detector API")
header = APIKeyHeader(name="X-API-Key")
RINGS = json.loads((Path(__file__).parent / "rings.json").read_text())

def check_key(key: str = Depends(header)):
    expected = os.environ.get("API_KEY")
    if not expected or not secrets.compare_digest(key.encode(), expected.encode()):
        raise HTTPException(401, "Invalid API key")

@app.get("/")
def health():
    return {"status": "ok"}

@app.get("/rings", dependencies=[Depends(check_key)])
def list_rings():
    return [{k: r[k] for k in ("id", "accounts", "risk")} for r in RINGS]

@app.get("/rings/{ring_id}", dependencies=[Depends(check_key)])
def get_ring(ring_id: int):
    for r in RINGS:
        if r["id"] == ring_id:
            return r
    raise HTTPException(404, "Group not found")
