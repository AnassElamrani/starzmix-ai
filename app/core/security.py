import os
import secrets

from dotenv import load_dotenv
from fastapi import HTTPException, Security
from fastapi.security import APIKeyHeader

load_dotenv()

# Spring sends the shared key in this header. It also vouches for the userId in the body,
# so it is an authorization secret: if it's wrong, nothing in the request can be trusted.
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def verify_api_key(api_key: str | None = Security(api_key_header)):
    expected = os.environ.get("STARZ_MIX_AI_API_KEY")
    if not expected:
        # fail closed: a missing config must never mean "no check"
        raise HTTPException(status_code=500, detail="Server misconfigured")
    # compare_digest takes the same time for any wrong key, so the key can't be guessed by timing
    if not api_key or not secrets.compare_digest(api_key, expected):
        raise HTTPException(status_code=401, detail="Invalid or missing API key")
