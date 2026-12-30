import hashlib
import secrets
from fastapi import HTTPException, status

from app.models.user import User
from app.repositories.user_repo import UserRepository
from app.schemas.user import UserCreate, UserUpdate


def hash_password(raw_password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", raw_password.encode(), salt.encode(), 100_000).hex()
    return f"{salt}${digest}"


class UserService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

    async def register_user(self, payload: UserCreate) -> User:
        existing = await self.repo.get_by_email(payload.email)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already registered",
            )
        return await self.repo.create(
            email=payload.email,
            full_name=payload.full_name,
            hashed_password=hash_password(payload.password),
        )

    async def get_user_or_404(self, user_id: int) -> User:
        user = await self.repo.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User {user_id} not found",
            )
        return user

    async def update_user(self, user_id: int, payload: UserUpdate) -> User:
        user = await self.get_user_or_404(user_id)
        patch_data = payload.model_dump(exclude_unset=True)
        if not patch_data:
            return user
        return await self.repo.update(user, patch_data)