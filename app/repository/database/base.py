from sqlalchemy.ext.asyncio import async_sessionmaker

from app.repository.user.user_repo import UserRepository


class DatabaseRepository:
    def __init__(
        self,
        user: UserRepository,
    ) -> None:
        self.user = user

    @classmethod
    def create(
        cls, session_maker: async_sessionmaker | None = None
    ) -> "DatabaseRepository":
        if session_maker:
            return cls(
                user=UserRepository(session_maker=session_maker),
            )
        return None
