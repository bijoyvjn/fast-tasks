from fastapi import APIRouter, Depends, Query, status

from app.core.deps import get_current_user, get_todo_service
from app.models.user import User
from app.schemas.todo import TodoCreate, TodoRead, TodoStatus, TodoUpdate
from app.services.todo_service import TodoService

router = APIRouter(prefix="/todos", tags=["Todos"])


@router.post("", response_model=TodoRead, status_code=status.HTTP_201_CREATED)
async def create_todo(
    payload: TodoCreate,
    current_user: User = Depends(get_current_user),
    service: TodoService = Depends(get_todo_service),
):
    return await service.create_todo(current_user.id, payload)


@router.get("", response_model=list[TodoRead])
async def list_todos(
    status_filter: TodoStatus | None = Query(default=None, alias="status"),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
    service: TodoService = Depends(get_todo_service),
):
    return await service.list_todos(
        current_user.id,
        status_filter=status_filter,
        limit=limit,
        offset=offset,
    )


@router.get("/{todo_id}", response_model=TodoRead)
async def get_todo(
    todo_id: int,
    current_user: User = Depends(get_current_user),
    service: TodoService = Depends(get_todo_service),
):
    return await service.get_owned_todo(todo_id, current_user.id)


@router.patch("/{todo_id}", response_model=TodoRead)
async def update_todo(
    todo_id: int,
    payload: TodoUpdate,
    current_user: User = Depends(get_current_user),
    service: TodoService = Depends(get_todo_service),
):
    return await service.update_todo(todo_id, current_user.id, payload)


@router.delete("/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo(
    todo_id: int,
    current_user: User = Depends(get_current_user),
    service: TodoService = Depends(get_todo_service),
):
    await service.delete_todo(todo_id, current_user.id)