"""Модуль DBManager для выборок из базы данных PostgreSQL."""

from typing import Any

import psycopg2
from psycopg2.extras import RealDictCursor

from src.config import DBConfig


class DBManager:
    """Класс для работы с данными о работодателях и вакансиях в PostgreSQL."""

    def __init__(self, config: DBConfig) -> None:
        """Инициализирует менеджер базы данных."""
        self.__config = config

    def _execute_query(
        self, query: str, params: tuple[Any, ...] | None = None
    ) -> list[dict[str, Any]]:
        """Выполняет SQL-запрос и возвращает список словарей."""
        with psycopg2.connect(
            host=self.__config.host,
            port=self.__config.port,
            user=self.__config.user,
            password=self.__config.password,
            dbname=self.__config.db_name,
            cursor_factory=RealDictCursor,
        ) as conn:
            with conn.cursor() as cur:
                cur.execute(query, params)
                return [dict(row) for row in cur.fetchall()]

    def get_companies_and_vacancies_count(self) -> list[dict[str, Any]]:
        """Получает список компаний и количество вакансий у каждой компании."""
        query = """
            SELECT
                e.employer_name,
                COUNT(v.vacancy_id) AS vacancies_count
            FROM employers AS e
            LEFT JOIN vacancies AS v USING(employer_id)
            GROUP BY e.employer_id, e.employer_name
            ORDER BY vacancies_count DESC, e.employer_name;
        """
        return self._execute_query(query)

    def get_all_vacancies(self) -> list[dict[str, Any]]:
        """Получает все вакансии с компанией, зарплатой и ссылкой."""
        query = """
            SELECT
                e.employer_name,
                v.vacancy_name,
                v.city,
                v.salary_from,
                v.salary_to,
                v.salary_currency,
                v.vacancy_url
            FROM vacancies AS v
            JOIN employers AS e USING(employer_id)
            ORDER BY e.employer_name, v.vacancy_name;
        """
        return self._execute_query(query)

    def get_avg_salary(self) -> float:
        """Получает среднюю зарплату по вакансиям, где зарплата указана."""
        query = """
            SELECT ROUND(AVG(salary_avg), 2) AS avg_salary
            FROM vacancies
            WHERE salary_avg IS NOT NULL;
        """
        result = self._execute_query(query)
        return float(result[0]["avg_salary"] or 0)

    def get_vacancies_with_higher_salary(self) -> list[dict[str, Any]]:
        """Получает вакансии, у которых зарплата выше средней по всем вакансиям."""
        query = """
            SELECT
                e.employer_name,
                v.vacancy_name,
                v.city,
                v.salary_avg,
                v.salary_currency,
                v.vacancy_url
            FROM vacancies AS v
            JOIN employers AS e USING(employer_id)
            WHERE v.salary_avg > (
                SELECT AVG(salary_avg)
                FROM vacancies
                WHERE salary_avg IS NOT NULL
            )
            ORDER BY v.salary_avg DESC;
        """
        return self._execute_query(query)

    def get_vacancies_with_keyword(self, keyword: str) -> list[dict[str, Any]]:
        """Получает вакансии, в названии которых есть переданное ключевое слово."""
        query = """
            SELECT
                e.employer_name,
                v.vacancy_name,
                v.city,
                v.salary_avg,
                v.salary_currency,
                v.vacancy_url
            FROM vacancies AS v
            JOIN employers AS e USING(employer_id)
            WHERE LOWER(v.vacancy_name) LIKE LOWER(%s)
            ORDER BY e.employer_name, v.vacancy_name;
        """
        return self._execute_query(query, (f"%{keyword}%",))
