import os
from fastapi import HTTPException


def verify_api_key(x_api_key: str) -> None:
	expected = os.getenv("API_KEY", "")
	if not expected:
		return  # no key configured -> allow (dev mode)
	if x_api_key != expected:
		raise HTTPException(status_code=401, detail="Unauthorized")

