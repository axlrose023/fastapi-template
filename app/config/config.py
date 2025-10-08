import os
from typing import Literal, TypeAlias

from pydantic import BaseModel, Field

LogLevelType: TypeAlias = Literal[
    "CRITICAL",
    "FATAL",
    "ERROR",
    "WARNING",
    "WARN",
    "INFO",
    "DEBUG",
    "NOTSET",
]


class LoggingConfig(BaseModel):
    mode: Literal["generic", "json"] = Field("generic", description="Logging mode")
    level: LogLevelType = Field("DEBUG", description="Logging level")


class WebServerConfig(BaseModel):
    host: str = "0.0.0.0"
    port: int = 8000
    docs: bool = True
    ssl: bool = False


class TokenConfig(BaseModel):
    secret_key: str = "oBQBMeE_8FPxWrGbgHlqscsxp7lWA11wyO0OC-0q2lw"
    algorithm: str = "HS256"
    expire_minutes: int = 300
    refresh_expire_days: int = 7


class PostgresConfigDTO(BaseModel):
    dsn: str = Field(
        default_factory=lambda: f"postgresql+asyncpg://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}@{os.getenv('DB_HOST', 'localhost')}:{os.getenv('DB_PORT', '5432')}/{os.getenv('DB_NAME')}"
    )
    pool_size: int = 20
    pool_max_overflow: int = 20
    pool_recycle: int = 60
    pool_timeout: int = 3
    connection_timeout: int = 5
    echo: bool = False


class ConfigDTO(BaseModel):
    web_server: WebServerConfig = WebServerConfig()
    postgres: PostgresConfigDTO = PostgresConfigDTO()
    jwt_token: TokenConfig = TokenConfig()
    logging: LoggingConfig = LoggingConfig()


def create_application_config() -> ConfigDTO:
    return ConfigDTO()
