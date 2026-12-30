from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.db.session import get_db
from app.routers import todos, users


settings = get_settings()
app = FastAPI(title=settings.APP_NAME)

app.include_router(users.router, prefix="/api/v1")
app.include_router(todos.router, prefix="/api/v1")


@app.get("/health")
async def health_check(db: AsyncSession = Depends(get_db)):
    result = await db.execute(text("SELECT 1"))
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "database": "connected" if result.scalar() == 1 else "error",
    }