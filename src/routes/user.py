from typing import Optional

from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, status
from fastapi.responses import Response
from sqlalchemy.orm import Session

from src.database.config import get_db
from src.models.sesions import SessionDB
from src.models.users import User
from src.schemas.user import UserCreate, UserLogin, UserResponse
from src.utils.helpers import (
    create_session,
    get_current_user,
    hash_password,
    verify_password,
)

router = APIRouter(tags=["user router"], prefix="/user/auth")


@router.post("/sign-up", response_model=UserResponse)
def user_signup(payload: UserCreate, db: Session = Depends(get_db)):
    existing_user = (
        db.query(User)
        .filter((User.email == payload.email) | (User.username == payload.username))
        .first()
    )

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email or username already registered",
        )

    hashed_password = hash_password(payload.password)
    db_user = User(
        email=payload.email, username=payload.username, hashed_password=hashed_password
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    return db_user


@router.post("/login")
def user_login(
    payload: UserLogin,
    response: Response,
    request: Request,
    db: Session = Depends(get_db),
):
    db_user = db.query(User).filter(User.username == payload.username).first()

    if not db_user or not verify_password(payload.password, db_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
        )

    session_token = create_session(db, request, db_user.id)

    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        max_age=7 * 24 * 60 * 60,  # 7 days
        samesite="lax",
    )

    return {"message": "Login successful", "user": UserResponse.model_validate(db_user)}


@router.post("/logout")
def logout(
    response: Response,
    session_token: Optional[str] = Cookie(None, alias="session_token"),
    db: Session = Depends(get_db),
):
    if session_token:
        session = (
            db.query(SessionDB).filter(SessionDB.session_token == session_token).first()
        )
        if session:
            db.delete(session)
            db.commit()

    # Clear cookie
    response.delete_cookie(key="session_token")

    return {"message": "Logout successful"}


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user
