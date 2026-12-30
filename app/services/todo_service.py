from fastapi import HTTPException, status

from app.models.todo import Todo
from app.repositories.todo_repo import TodoRepository
from app.schemas.todo import TodoCreate, TodoStatus, TodoUpdate


class TodoService:
    def __init__(self, repo: TodoRepository):
        self.repo = repo

    async def create_todo(self, user_id: int, payload: TodoCreate) -> Todo:
        data = payload.model_dump(exclude={"reminder"})
        if payload.reminder is not None:
            data["reminder"] = payload.reminder.model_dump(mode="json")
        return await self.repo.create(user_id=user_id, data=data)

    async def list_todos(
        self,
        user_id: int,
        *,
        status_filter: TodoStatus | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[Todo]:
        return await self.repo.list_for_user(
            user_id,
            status=str(status_filter) if status_filter else None,
            limit=limit,
            offset=offset,
        )

    async def get_owned_todo(self, todo_id: int, user_id: int) -> Todo:
        todo = await self.repo.get_by_id(todo_id)
        if not todo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Todo {todo_id} not found",
            )
        if todo.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not own this todo",
            )
        return todo

    async def update_todo(self, todo_id: int, user_id: int, payload: TodoUpdate) -> Todo:
        todo = await self.get_owned_todo(todo_id, user_id)
        data = payload.model_dump(exclude_unset=True, exclude={"reminder"})

        if "reminder" in payload.model_fields_set:
            data["reminder"] = (
                payload.reminder.model_dump(mode="json") if payload.reminder else None
            )
        if not data:
            return todo
        return await self.repo.update(todo, data)

    async def delete_todo(self, todo_id: int, user_id: int) -> None:
        todo = await self.get_owned_todo(todo_id, user_id)
        await self.repo.delete(todo)