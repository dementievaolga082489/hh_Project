from typing import List, Tuple


def format_salary(salary_from: int, salary_to: int, currency: str) -> str:
    """Форматировать вывод зарплаты."""
    if salary_from and salary_to and salary_from > 0 and salary_to > 0:
        return f"{salary_from} - {salary_to} {currency}"
    elif salary_from and salary_from > 0:
        return f"от {salary_from} {currency}"
    elif salary_to and salary_to > 0:
        return f"до {salary_to} {currency}"
    return "Не указана"


def print_vacancy(row: Tuple[str, str, int, int, str, str]) -> None:
    """Вывести одну вакансию в красивом формате."""
    company, name, salary_from, salary_to, currency, url = row
    salary = format_salary(salary_from, salary_to, currency)
    print(f"\n {company}")
    print(f" {name}")
    print(f" {salary}")
    print(f" {url}")
    print("-" * 50)


def print_companies(data: List[Tuple[str, int]]) -> None:
    """Вывести компании и количество вакансий."""
    print("\n" + "=" * 60)
    print("КОМПАНИИ И КОЛИЧЕСТВО ВАКАНСИЙ")
    print("=" * 60)
    for company, count in data:
        print(f" {company}: {count} вакансий")


def print_all_vacancies(data: List[Tuple]) -> None:
    """Вывести все вакансии."""
    print("\n" + "=" * 60)
    print("ВСЕ ВАКАНСИИ")
    print("=" * 60)
    for row in data[:15]:
        print_vacancy(row)
    if len(data) > 15:
        print(f"\n... и еще {len(data) - 15} вакансий")


def print_avg_salary(avg: float) -> None:
    """Вывести среднюю зарплату."""
    print(f"\n СРЕДНЯЯ ЗАРПЛАТА: {avg:,.0f} руб.".replace(",", " "))


def print_higher_salary_vacancies(data: List[Tuple], avg: float) -> None:
    """Вывести вакансии с зарплатой выше средней."""
    print(f"\n ВАКАНСИИ С ЗАРПЛАТОЙ ВЫШЕ СРЕДНЕЙ ({avg:,.0f} руб.)")
    print("=" * 60)
    for row in data[:10]:
        company, name, salary_from, salary_to, currency, url = row
        salary = format_salary(salary_from, salary_to, currency)
        print(f" {company}")
        print(f" {name}")
        print(f" {salary}")
        print(f" {url}")
        print("-" * 40)
    if len(data) > 10:
        print(f"\n... и еще {len(data) - 10} вакансий")


def print_keyword_vacancies(data: List[Tuple], keyword: str) -> None:
    """Вывести вакансии по ключевому слову."""
    print(f"\n НАЙДЕНО {len(data)} ВАКАНСИЙ ПО ЗАПРОСУ '{keyword}':")
    print("=" * 60)
    for row in data[:10]:
        print_vacancy(row)
    if len(data) > 10:
        print(f"\n... и еще {len(data) - 10} вакансий")
