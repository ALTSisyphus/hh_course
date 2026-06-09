"""Точка входа в курсовой проект по базе данных вакансий hh.ru."""

from src.config import DBConfig
from src.db import DatabaseCreator
from src.db_manager import DBManager
from src.user_interaction import user_interaction


def main() -> None:
    """Создает БД, таблицы, загружает данные и запускает интерфейс."""
    config = DBConfig.from_env()
    database_creator = DatabaseCreator(config)

    print("Создаю базу данных...")
    database_creator.create_database()

    print("Создаю таблицы...")
    database_creator.create_tables()

    print("Очищаю таблицы и загружаю свежие данные с hh.ru...")
    database_creator.clear_tables()
    database_creator.load_data_from_hh()

    print("Данные загружены. Запускаю меню.")
    user_interaction(DBManager(config))


if __name__ == "__main__":
    main()
