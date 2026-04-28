"""
EvoResearch Authentication
HTTP Basic Auth with hashed passwords.
"""
import hashlib
import secrets
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from sqlalchemy.orm import Session

from database import get_db, User
from config import AUTH_ENABLED

security = HTTPBasic(auto_error=False)


def hash_password(password: str) -> str:
    """SHA-256 hash with salt prefix."""
    salt = "evoresearch_salt_"
    return hashlib.sha256(f"{salt}{password}".encode()).hexdigest()


def verify_password(plain: str, hashed: str) -> bool:
    return hash_password(plain) == hashed


def get_current_user(
    credentials: HTTPBasicCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> User:
    """
    Dependency: extract and validate the current user.
    If AUTH_ENABLED is False, return the demo user.
    """
    if not AUTH_ENABLED:
        user = db.query(User).filter(User.username == "demo").first()
        if user:
            return user

    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Basic"},
        )

    user = db.query(User).filter(User.username == credentials.username).first()
    if not user or not verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
            headers={"WWW-Authenticate": "Basic"},
        )
    return user


def get_optional_user(
    credentials: HTTPBasicCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> User | None:
    """Dependency: returns user if authenticated, else None (for public endpoints)."""
    try:
        return get_current_user(credentials, db)
    except HTTPException:
        return None
