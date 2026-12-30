from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.todo import Todo


class TodoRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, todo_id: int) -> Todo | None:
        stmt = select(Todo).where(Todo.id == todo_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_for_user(
        self,
        user_id: int,
        *,
        status: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[Todo]:
        stmt = select(Todo).where(Todo.user_id == user_id)

        if status is not None:
            stmt = stmt.where(Todo.status == status)

        stmt = (
            stmt.order_by(Todo.due_date.asc().nulls_last(), Todo.id.desc())
            .limit(limit)
            .offset(offset)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def create(self, *, user_id: int, data: dict) -> Todo:
        todo = Todo(user_id=user_id, **data)
        self.db.add(todo)
        await self.db.commit()
        await self.db.refresh(todo)
        return todo

    async def update(self, todo: Todo, data: dict) -> Todo:
        for field, value in data.items():
            setattr(todo, field, value)
        await self.db.commit()
        await self.db.refresh(todo)
        return todo

    async def delete(self, todo: Todo) -> None:
        await self.db.delete(todo)
        await self.db.commit()