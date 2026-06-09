"""Модуль с функцией взаимодействия с пользователем."""

from typing import Any

from src.db_manager import DBManager


def print_rows(rows: list[dict[str, Any]]) -> None:
    """Печатает строки результата в человекочитаемом виде."""
    if not rows:
        print("Ничего не найдено.")
        return

    for number, row in enumerate(rows, start=1):
        print(f"\n{number}.")
        for key, value in row.items():
            print(f"{key}: {value if value is not None else 'не указано'}")


def user_interaction(db_manager: DBManager) -> None:
    """Запускает консольный интерфейс для работы с данными из БД."""
    menu = """
Выберите действие:
1 — Показать компании и количество вакансий
2 — Показать все вакансии
3 — Показать среднюю зарплату
4 — Показать вакансии с зарплатой выше средней
5 — Найти вакансии по ключевому слову
0 — Выйти
"""

    while True:
        print(menu)
        user_choice = input("Введите номер действия: ").strip()

        if user_choice == "1":
            print_rows(db_manager.get_companies_and_vacancies_count())
        elif user_choice == "2":
            print_rows(db_manager.get_all_vacancies())
        elif user_choice == "3":
            print(f"Средняя зарплата: {db_manager.get_avg_salary():.2f}")
        elif user_choice == "4":
            print_rows(db_manager.get_vacancies_with_higher_salary())
        elif user_choice == "5":
            keyword = input("Введите ключевое слово: ").strip()
            print_rows(db_manager.get_vacancies_with_keyword(keyword))
        elif user_choice == "0":
            print("Работа программы завершена.")
            break
        else:
            print("Такого действия нет. Попробуйте еще раз.")
