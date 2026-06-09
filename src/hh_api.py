"""Модуль для работы с публичным API hh.ru."""

from time import sleep
from typing import Any

import requests


class HeadHunterAPI:
    """Класс для получения работодателей и вакансий через API hh.ru."""

    BASE_URL = "https://api.hh.ru"

    def __init__(self) -> None:
        """Инициализирует HTTP-сессию с обязательным User-Agent."""
        self.__session = requests.Session()
        self.__session.headers.update(
            {
                "User-Agent": (
                    "hh-coursework-student-project/1.0 " "(atlsisyphus@gmail.com)"
                ),
                "Accept": "application/json",
            }
        )

    def _get(
        self,
        endpoint: str,
        params: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Отправляет GET-запрос к API hh.ru и возвращает JSON-ответ."""
        response = self.__session.get(
            f"{self.BASE_URL}{endpoint}",
            params=params,
            timeout=15,
        )

        if response.status_code >= 400:
            print("\nОшибка API hh.ru")
            print("Статус:", response.status_code)
            print("URL:", response.url)
            print("Ответ:", response.text)
            print()

        response.raise_for_status()
        return response.json()

    def search_employer(self, employer_name: str) -> dict[str, Any] | None:
        """Ищет работодателя по названию."""
        data = self._get(
            "/employers",
            {
                "text": employer_name,
                "per_page": 1,
            },
        )
        employers = data.get("items", [])
        return employers[0] if employers else None

    def get_employer(self, employer_id: int | str) -> dict[str, Any]:
        """Получает подробную информацию о работодателе по ID."""
        return self._get(f"/employers/{employer_id}")

    def get_vacancies_by_employer(
        self,
        employer_id: int | str,
        per_page: int = 100,
        pages: int = 1,
    ) -> list[dict[str, Any]]:
        """Получает список вакансий работодателя."""
        vacancies: list[dict[str, Any]] = []

        for page in range(pages):
            data = self._get(
                "/vacancies",
                {
                    "employer_id": employer_id,
                    "per_page": per_page,
                    "page": page,
                    "only_with_salary": False,
                },
            )

            vacancies.extend(data.get("items", []))

            if page >= data.get("pages", 1) - 1:
                break

            sleep(0.25)

        return vacancies

    @staticmethod
    def normalize_salary(
        salary: dict[str, Any] | None,
    ) -> tuple[int | None, int | None, str | None, int | None]:
        """Приводит зарплату вакансии к удобному формату."""
        if not salary:
            return None, None, None, None

        salary_from = salary.get("from")
        salary_to = salary.get("to")
        currency = salary.get("currency")

        if salary_from is not None and salary_to is not None:
            salary_avg = int((salary_from + salary_to) / 2)
        else:
            salary_avg = salary_from or salary_to

        return salary_from, salary_to, currency, salary_avg
