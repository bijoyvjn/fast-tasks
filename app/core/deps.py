from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.user import User
from app.repositories.todo_repo import TodoRepository
from app.repositories.user_repo import UserRepository
from app.services.todo_service import TodoService
from app.services.user_service import UserService


def get_user_repo(db: AsyncSession = Depends(get_db)) -> UserRepository:
    return UserRepository(db)


def get_todo_repo(db: AsyncSession = Depends(get_db)) -> TodoRepository:
    return TodoRepository(db)


def get_user_service(repo: UserRepository = Depends(get_user_repo)) -> UserService:
    return UserService(repo)


def get_todo_service(repo: TodoRepository = Depends(get_todo_repo)) -> TodoService:
    return TodoService(repo)


# Simulates JWT Auth via X-User-ID header so we can test ownership cleanly
async def get_current_user(
    x_user_id: int = Header(..., description="User ID acting as authenticated caller"),
    user_service: UserService = Depends(get_user_service),
) -> User:
    user = await user_service.get_user_or_404(x_user_id)
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Inactive user",
        )
    return user