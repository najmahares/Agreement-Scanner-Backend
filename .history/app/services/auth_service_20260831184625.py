from datetime import datetime, timedelta
from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from uuid import uuid4


from app.core.security import (
    create_access_token,
    create_refresh_token,
    hash_password,
    verify_password,
)
from app.repositories.user_repository import UserRepository


class AuthService:
    def __init__(self, db: Session):
        self.users = UserRepository(db)

    def register(self, email: str, password: str):
        normalized_email = email.strip().lower()

        existing_user = self.users.get_by_email(normalized_email)

        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Unable to create account.",
            )

        password_hash = hash_password(password)
        verification_token = str(uuid4()) 

        try:
            user = self.users.create(
                email=normalized_email,
                password_hash=password_hash,
            )
            user.verification_token = verification_token
            self.users.db.commit()
            self.users.db.refresh(user)
            # TODO: Send email with verification link
            return user
        except IntegrityError:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Unable to create account.",
            )

    def authenticate(self, email: str, password: str):
        normalized_email = email.strip().lower()
        user = self.users.get_by_email(normalized_email)

       
        if user and user.locked_until and user.locked_until > datetime.utcnow():
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Account locked due to too many failed attempts. Try again in 15 minutes.",
            )

        if not user or not verify_password(password, user.password_hash):
            if user:
                self.users.increment_failed_attempts(user)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive.",
            )

        self.users.reset_failed_attempts(user)

        access_token = create_access_token(user.id)
        refresh_token = create_refresh_token(user.id)

        return user, access_token, refresh_token