import os
from fastapi import Header, HTTPException, status

API_TOKEN: str = os.getenv("API_TOKEN", "secret-token-123")


async def verify_token(
    x_token: str | None = Header(default=None, alias="X-Token")
) -> str:
    if not x_token or x_token != API_TOKEN:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing X-Token header",
        )
    return x_token