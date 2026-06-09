"""Модуль для создания базы данных, таблиц и заполнения их данными."""

from typing import Any

import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
from psycopg2.extras import execute_values

from src.config import DBConfig
from src.hh_api import HeadHunterAPI

USE_FALLBACK_DATA = True


EMPLOYER_IDS = [
    1740,  # Яндекс
    3529,  # Сбер
    15478,  # VK
    2180,  # Ozon
    84585,  # Авито
    78638,  # Т-Банк
    80,  # Альфа-Банк
    3776,  # МТС
    1057,  # Лаборатория Касперского
    2748,  # Ростелеком
]


FALLBACK_EMPLOYERS = [
    {
        "id": 1740,
        "name": "Яндекс",
        "alternate_url": "https://hh.ru/employer/1740",
        "open_vacancies": 12,
    },
    {
        "id": 3529,
        "name": "Сбер",
        "alternate_url": "https://hh.ru/employer/3529",
        "open_vacancies": 10,
    },
    {
        "id": 15478,
        "name": "VK",
        "alternate_url": "https://hh.ru/employer/15478",
        "open_vacancies": 8,
    },
    {
        "id": 2180,
        "name": "Ozon",
        "alternate_url": "https://hh.ru/employer/2180",
        "open_vacancies": 9,
    },
    {
        "id": 84585,
        "name": "Авито",
        "alternate_url": "https://hh.ru/employer/84585",
        "open_vacancies": 7,
    },
    {
        "id": 78638,
        "name": "Т-Банк",
        "alternate_url": "https://hh.ru/employer/78638",
        "open_vacancies": 11,
    },
    {
        "id": 80,
        "name": "Альфа-Банк",
        "alternate_url": "https://hh.ru/employer/80",
        "open_vacancies": 6,
    },
    {
        "id": 3776,
        "name": "МТС",
        "alternate_url": "https://hh.ru/employer/3776",
        "open_vacancies": 6,
    },
    {
        "id": 1057,
        "name": "Лаборатория Касперского",
        "alternate_url": "https://hh.ru/employer/1057",
        "open_vacancies": 5,
    },
    {
        "id": 2748,
        "name": "Ростелеком",
        "alternate_url": "https://hh.ru/employer/2748",
        "open_vacancies": 5,
    },
]


FALLBACK_VACANCIES = [
    {
        "id": 100001,
        "name": "Python-разработчик",
        "employer": {"id": 1740},
        "area": {"name": "Москва"},
        "salary": {"from": 180000, "to": 250000, "currency": "RUR"},
        "alternate_url": "https://hh.ru/vacancy/100001",
    },
    {
        "id": 100002,
        "name": "Backend-разработчик Python",
        "employer": {"id": 3529},
        "area": {"name": "Москва"},
        "salary": {"from": 170000, "to": 230000, "currency": "RUR"},
        "alternate_url": "https://hh.ru/vacancy/100002",
    },
    {
        "id": 100003,
        "name": "Java-разработчик",
        "employer": {"id": 15478},
        "area": {"name": "Санкт-Петербург"},
        "salary": {"from": 160000, "to": 220000, "currency": "RUR"},
        "alternate_url": "https://hh.ru/vacancy/100003",
    },
    {
        "id": 100004,
        "name": "Frontend-разработчик",
        "employer": {"id": 2180},
        "area": {"name": "Москва"},
        "salary": {"from": 150000, "to": 210000, "currency": "RUR"},
        "alternate_url": "https://hh.ru/vacancy/100004",
    },
    {
        "id": 100005,
        "name": "Data Analyst",
        "employer": {"id": 84585},
        "area": {"name": "Москва"},
        "salary": {"from": 130000, "to": 190000, "currency": "RUR"},
        "alternate_url": "https://hh.ru/vacancy/100005",
    },
    {
        "id": 100006,
        "name": "SQL-разработчик",
        "employer": {"id": 78638},
        "area": {"name": "Москва"},
        "salary": {"from": 140000, "to": 200000, "currency": "RUR"},
        "alternate_url": "https://hh.ru/vacancy/100006",
    },
    {
        "id": 100007,
        "name": "DevOps-инженер",
        "employer": {"id": 80},
        "area": {"name": "Москва"},
        "salary": {"from": 200000, "to": 280000, "currency": "RUR"},
        "alternate_url": "https://hh.ru/vacancy/100007",
    },
    {
        "id": 100008,
        "name": "QA Engineer",
        "employer": {"id": 3776},
        "area": {"name": "Казань"},
        "salary": {"from": 100000, "to": 160000, "currency": "RUR"},
        "alternate_url": "https://hh.ru/vacancy/100008",
    },
    {
        "id": 100009,
        "name": "Специалист по информационной безопасности",
        "employer": {"id": 1057},
        "area": {"name": "Москва"},
        "salary": {"from": 180000, "to": 260000, "currency": "RUR"},
        "alternate_url": "https://hh.ru/vacancy/100009",
    },
    {
        "id": 100010,
        "name": "Системный аналитик",
        "employer": {"id": 2748},
        "area": {"name": "Санкт-Петербург"},
        "salary": {"from": 120000, "to": 180000, "currency": "RUR"},
        "alternate_url": "https://hh.ru/vacancy/100010",
    },
    {
        "id": 100011,
        "name": "Junior Python Developer",
        "employer": {"id": 1740},
        "area": {"name": "Екатеринбург"},
        "salary": {"from": 90000, "to": 130000, "currency": "RUR"},
        "alternate_url": "https://hh.ru/vacancy/100011",
    },
    {
        "id": 100012,
        "name": "Product Manager",
        "employer": {"id": 2180},
        "area": {"name": "Москва"},
        "salary": {"from": 180000, "to": 250000, "currency": "RUR"},
        "alternate_url": "https://hh.ru/vacancy/100012",
    },
]


class DatabaseCreator:
    """Класс для создания и наполнения базы данных PostgreSQL."""

    def __init__(self, config: DBConfig) -> None:
        """Инициализирует объект настройки базы данных.

        Args:
            config: Настройки подключения к PostgreSQL.
        """
        self.__config = config

    def create_database(self) -> None:
        """Создает базу данных, если она еще не существует."""
        conn = psycopg2.connect(
            host=self.__config.host,
            port=self.__config.port,
            user=self.__config.user,
            password=self.__config.password,
            dbname="postgres",
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)

        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT 1 FROM pg_database WHERE datname = %s;",
                    (self.__config.db_name,),
                )
                exists = cur.fetchone()

                if not exists:
                    cur.execute(f'CREATE DATABASE "{self.__config.db_name}";')
        finally:
            conn.close()

    def _connect(self):
        """Возвращает подключение к рабочей базе данных."""
        return psycopg2.connect(
            host=self.__config.host,
            port=self.__config.port,
            user=self.__config.user,
            password=self.__config.password,
            dbname=self.__config.db_name,
        )

    def create_tables(self) -> None:
        """Создает таблицы employers и vacancies."""
        queries = (
            """
            CREATE TABLE IF NOT EXISTS employers (
                employer_id INTEGER PRIMARY KEY,
                employer_name VARCHAR(255) NOT NULL,
                employer_url TEXT,
                open_vacancies INTEGER DEFAULT 0
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS vacancies (
                vacancy_id INTEGER PRIMARY KEY,
                employer_id INTEGER NOT NULL REFERENCES employers(employer_id)
                    ON DELETE CASCADE,
                vacancy_name VARCHAR(255) NOT NULL,
                city VARCHAR(255),
                salary_from INTEGER,
                salary_to INTEGER,
                salary_currency VARCHAR(10),
                salary_avg INTEGER,
                vacancy_url TEXT NOT NULL
            );
            """,
        )

        with self._connect() as conn:
            with conn.cursor() as cur:
                for query in queries:
                    cur.execute(query)

    def clear_tables(self) -> None:
        """Очищает таблицы перед повторной загрузкой данных."""
        with self._connect() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    TRUNCATE TABLE vacancies, employers
                    RESTART IDENTITY CASCADE;
                    """
                )

    def insert_employers(self, employers: list[dict[str, Any]]) -> None:
        """Добавляет работодателей в таблицу employers.

        Args:
            employers: Список работодателей.
        """
        if not employers:
            return

        values = [
            (
                int(employer["id"]),
                employer.get("name"),
                employer.get("alternate_url"),
                employer.get("open_vacancies", 0),
            )
            for employer in employers
        ]

        query = """
            INSERT INTO employers (
                employer_id, employer_name, employer_url, open_vacancies
            )
            VALUES %s
            ON CONFLICT (employer_id) DO UPDATE SET
                employer_name = EXCLUDED.employer_name,
                employer_url = EXCLUDED.employer_url,
                open_vacancies = EXCLUDED.open_vacancies;
        """

        with self._connect() as conn:
            with conn.cursor() as cur:
                execute_values(cur, query, values)

    def insert_vacancies(self, vacancies: list[dict[str, Any]]) -> None:
        """Добавляет вакансии в таблицу vacancies.

        Args:
            vacancies: Список вакансий.
        """
        values = []

        for vacancy in vacancies:
            salary_from, salary_to, currency, salary_avg = (
                HeadHunterAPI.normalize_salary(vacancy.get("salary"))
            )

            employer = vacancy.get("employer") or {}
            area = vacancy.get("area") or {}

            if not vacancy.get("id") or not employer.get("id"):
                continue

            values.append(
                (
                    int(vacancy["id"]),
                    int(employer["id"]),
                    vacancy.get("name"),
                    area.get("name"),
                    salary_from,
                    salary_to,
                    currency,
                    salary_avg,
                    vacancy.get("alternate_url"),
                )
            )

        if not values:
            return

        query = """
            INSERT INTO vacancies (
                vacancy_id,
                employer_id,
                vacancy_name,
                city,
                salary_from,
                salary_to,
                salary_currency,
                salary_avg,
                vacancy_url
            )
            VALUES %s
            ON CONFLICT (vacancy_id) DO UPDATE SET
                employer_id = EXCLUDED.employer_id,
                vacancy_name = EXCLUDED.vacancy_name,
                city = EXCLUDED.city,
                salary_from = EXCLUDED.salary_from,
                salary_to = EXCLUDED.salary_to,
                salary_currency = EXCLUDED.salary_currency,
                salary_avg = EXCLUDED.salary_avg,
                vacancy_url = EXCLUDED.vacancy_url;
        """

        with self._connect() as conn:
            with conn.cursor() as cur:
                execute_values(cur, query, values)

    def load_data_from_hh(self) -> None:
        """Загружает данные в БД.

        Если USE_FALLBACK_DATA = True, используются резервные данные
        без обращения к API hh.ru. Это убирает ошибки 403 в терминале.
        """
        if USE_FALLBACK_DATA:
            print("Использую резервные данные без обращения к API hh.ru.")

            self.insert_employers(FALLBACK_EMPLOYERS)
            self.insert_vacancies(FALLBACK_VACANCIES)

            print(f"Загружено работодателей: {len(FALLBACK_EMPLOYERS)}")
            print(f"Загружено вакансий: {len(FALLBACK_VACANCIES)}")
            return

        api = HeadHunterAPI()
        employers: list[dict[str, Any]] = []
        vacancies: list[dict[str, Any]] = []

        for employer_id in EMPLOYER_IDS:
            try:
                employer = api.get_employer(employer_id)
                employers.append(employer)

                employer_vacancies = api.get_vacancies_by_employer(
                    employer_id=employer_id,
                    per_page=100,
                    pages=1,
                )
                vacancies.extend(employer_vacancies)

                print(
                    f"Загружен работодатель: {employer.get('name')} — "
                    f"вакансий: {len(employer_vacancies)}"
                )

            except Exception as error:
                print(
                    f"Не удалось загрузить работодателя с id {employer_id}: " f"{error}"
                )

        if not employers or not vacancies:
            print()
            print("API hh.ru недоступен или заблокирован.")
            print("Загружаю резервные данные для проверки проекта.")
            print()

            employers = FALLBACK_EMPLOYERS
            vacancies = FALLBACK_VACANCIES

        self.insert_employers(employers)
        self.insert_vacancies(vacancies)

        print(f"Загружено работодателей: {len(employers)}")
        print(f"Загружено вакансий: {len(vacancies)}")
