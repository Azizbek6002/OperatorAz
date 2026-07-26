"""
Super Admin autentifikatsiyasi (hozircha oddiy token + basic).
"""

from fastapi import Depends, HTTPException, status, Header
from fastapi.security import HTTPBasic, HTTPBasicCredentials
import secrets

from app.core.config import settings

security = HTTPBasic(auto_error=False)


def verify_super_admin(
    credentials: HTTPBasicCredentials | None = Depends(security),
    x_admin_token: str | None = Header(None, alias="X-Admin-Token"),
) -> str:
    """
    Super Admin ekanligini tekshiradi.
    Ikki usul:
    1. Header: X-Admin-Token: <token>
    2. Basic Auth: username + password
    """
    # 1. Token orqali
    if x_admin_token and secrets.compare_digest(x_admin_token, settings.SUPER_ADMIN_TOKEN):
        return "superadmin"

    # 2. Basic Auth orqali
    if credentials:
        correct_username = secrets.compare_digest(credentials.username, settings.SUPER_ADMIN_USERNAME)
        correct_password = secrets.compare_digest(credentials.password, settings.SUPER_ADMIN_PASSWORD)
        if correct_username and correct_password:
            return credentials.username

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Super Admin ruxsati kerak",
        headers={"WWW-Authenticate": "Basic"},
    )
