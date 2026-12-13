import secrets
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db import get_db
from app.mailer import send_email
from app.models import AuthToken, User
from app.schemas import SignupRequest, UserOut, VerifyEmailRequest
from app.security import generate_code, hash_password, hash_token

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/signup", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def signup(data: SignupRequest, db: Session = Depends(get_db)):
    user = User(email=data.email.lower(), password_hash=hash_password(data.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status.HTTP_409_CONFLICT, "An account with this email already exists"
        )
    db.refresh(user)
        
    code = generate_code()
    db.add(
        AuthToken(
            user_id=user.id,
            type="verify",
            token_hash=hash_token(code),
            expires_at=datetime.now(timezone.utc) + timedelta(minutes=15),
        )
    )
    db.commit()
    send_email(
        user.email,
        "Confirm your email",
        f"Your confirmation code is {code}. It expires in 15 minutes.",
    )
    return user

@router.post("/verify-email", response_model=UserOut)
def verify_email(data: VerifyEmailRequest, db: Session = Depends(get_db)):
    invalid = HTTPException(status.HTTP_400_BAD_REQUEST, "Invalid or expired code")

    user = db.scalar(select(User).where(User.email == data.email.lower()))
    if user is None:
        raise invalid

    token = db.scalar(
        select(AuthToken)
        .where(
            AuthToken.user_id == user.id,
            AuthToken.type == "verify",
            AuthToken.used_at.is_(None),
            AuthToken.expires_at > func.now(),
        )
        .order_by(AuthToken.created_at.desc())
    )
    if token is None or not secrets.compare_digest(
        token.token_hash, hash_token(data.code)
    ):
        raise invalid

    token.used_at = datetime.now(timezone.utc)
    user.email_verified = True
    db.commit()
    db.refresh(user)
    return user