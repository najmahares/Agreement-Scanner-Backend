from datetime import timedelta
from datetime import datetime
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User


class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_email(self, email: str) -> User | None:
        statement = select(User).where(User.email == email)
        return self.db.scalar(statement)

    def get_by_id(self, user_id):
        statement = select(User).where(User.id == user_id)
        return self.db.scalar(statement)

    def create(self, email: str, password_hash: str) -> User:
        user = User(
            email=email,
            password_hash=password_hash,
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def update_verification(self, user: User, is_verified: bool):
        user.is_verified = is_verified
        self.db.commit()
        self.db.refresh(user)
        return user

    def increment_failed_attempts(self, user: User):
        user.failed_login_attempts += 1
        if user.failed_login_attempts >= 5:
            user.locked_until = datetime.utcnow() + timedelta(minutes=15)
        self.db.commit()
        self.db.refresh(user)
        return user

    def reset_failed_attempts(self, user: User):
        user.failed_login_attempts = 0
        user.locked_until = None
        self.db.commit()
        self.db.refresh(user)
        return user