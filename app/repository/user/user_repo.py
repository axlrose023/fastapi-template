from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.models import User


class UserRepository:
    def __init__(self, session_maker):
        self.session_maker = session_maker

    async def create(self, user_data: dict) -> User:
        async with self.session_maker() as session:
            user = User(**user_data)
            session.add(user)
            await session.commit()
            return user
