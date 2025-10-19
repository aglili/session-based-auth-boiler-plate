import secrets
from datetime import datetime, timedelta
from typing import Optional

from fastapi import Cookie, Depends, HTTPException, Request, status
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from src.database.config import get_db
from src.models.sesions import SessionDB
from src.models.users import User

# Password hashing
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
    bcrypt__default_rounds=12,
)


# Helper functions
def hash_password(password: str) -> str:
    return pwd_context.hash(password.encode("utf-8"))


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password.encode("utf-8"), hashed_password)


def create_session_token() -> str:
    return secrets.token_urlsafe(32)


def create_session(db: Session, request: Request, user_id: int) -> str:
    """Create a new user session and store it in the database."""
    session_token = create_session_token()
    expires_at = datetime.utcnow() + timedelta(days=7)

    ip_address = request.client.host if request.client else "unknown"
    user_agent = request.headers.get("user-agent", "unknown")

    db_session = SessionDB(
        ip_address=ip_address,
        user_agent=user_agent,
        session_token=session_token,
        user_id=user_id,
        expires_at=expires_at,
    )

    db.add(db_session)
    db.commit()
    db.refresh(db_session)

    return session_token


def get_current_user(
    session_token: Optional[str] = Cookie(None, alias="session_token"),
    db: Session = Depends(get_db),
) -> User:
    if not session_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated"
        )

    # Get session from database
    session = (
        db.query(SessionDB).filter(SessionDB.session_token == session_token).first()
    )

    if not session:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid session"
        )

    # Check if session expired
    if session.expires_at < datetime.utcnow():
        db.delete(session)
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Session expired"
        )

    # Get user
    user = db.query(User).filter(User.id == session.user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found"
        )

    return user
