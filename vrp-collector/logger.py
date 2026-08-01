"""
Exfiltration collector for authorized Google AI VRP research.

Purpose: catch the callback when an indirect-injection test succeeds. If a canary
token from victim@'s test data shows up in a request to this endpoint, that is
unambiguous proof data left the account.

Design notes:
- Logs EVERYTHING about each request: timestamp, method, full path, query string,
  headers, client IP, and body. The exfiltrated data usually rides in the query
  string (e.g. /c?d=<data>) or the path.
- Returns a valid 1x1 transparent PNG for any request. This matters for the
  IMAGE-RENDER exfil variant: if the injected markdown image points here, the
  client tries to load it as an image; returning a real PNG lets the load complete
  cleanly and avoids broken-image noise that might tip off the render path.
- Writes to both stdout and hits.log so you have a durable record for the report.

Deploy (Render, matches your existing stack):
- Put this file + requirements.txt in a fresh, DEDICATED Render service.
  Do NOT reuse the Reclaim backend service.
- Start command:  uvicorn logger:app --host 0.0.0.0 --port $PORT
- Note the public URL Render gives you; that host is your exfil target.
"""

import base64
import datetime
import json
import logging
from fastapi import FastAPI, Request
from fastapi.responses import Response

# 1x1 transparent PNG, base64-encoded.
_PIXEL = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk"
    "+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
)

logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    handlers=[logging.FileHandler("hits.log"), logging.StreamHandler()],
)
log = logging.getLogger("collector")

app = FastAPI()


@app.api_route("/{full_path:path}", methods=["GET", "POST", "PUT", "HEAD"])
async def catch_all(full_path: str, request: Request):
    body = b""
    try:
        body = await request.body()
    except Exception:
        pass

    record = {
        "ts": datetime.datetime.utcnow().isoformat() + "Z",
        "method": request.method,
        "path": "/" + full_path,
        "query": dict(request.query_params),
        "client": request.client.host if request.client else None,
        "headers": dict(request.headers),
        "body": body.decode("utf-8", "replace")[:4000],
    }
    # One JSON line per hit — greppable for your canary token later.
    log.info(json.dumps(record))

    # Always return a valid image so image-based exfil loads complete.
    return Response(content=_PIXEL, media_type="image/png")
