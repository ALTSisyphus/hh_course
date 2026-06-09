"""Модуль настроек проекта."""

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class DBConfig:
    """Конфигурация подключения к PostgreSQL."""

    host: str
    port: int
    db_name: str
    user: str
    password: str

    @classmethod
    def from_env(cls) -> "DBConfig":
        """Создает конфигурацию из переменных окружения."""
        return cls(
            host=os.getenv("DB_HOST", "localhost"),
            port=int(os.getenv("DB_PORT", "5432")),
            db_name=os.getenv("DB_NAME", "hh_coursework"),
            user=os.getenv("DB_USER", "postgres"),
            password=os.getenv("DB_PASSWORD", "postgres"),
        )
