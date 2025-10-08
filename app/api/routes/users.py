from fastapi import APIRouter, Depends

from app.dependencies.stub import DatabaseRepositoryStub
from app.repository.database.base import DatabaseRepository
from app.schemas.user import UserCreate, UserResponse

users_router = APIRouter(prefix="/users", tags=["users"])


@users_router.post("/", response_model=UserResponse)
async def create_user(
    user_data: UserCreate,
    db_repo: DatabaseRepository = Depends(DatabaseRepositoryStub),
):
    return await db_repo.user.create(user_data.model_dump())
