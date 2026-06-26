import os

from fastapi import Header, HTTPException, status

API_KEY = os.getenv("API_KEY", "tajny_klucz")


def require_api_key(x_api_key: str = Header(default=None, alias="X-API-KEY")):
    if x_api_key != API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Brak lub nieprawidłowy nagłówek X-API-KEY",
        )
