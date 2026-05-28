from config import DB_CONFIG, EMPLOYERS_IDS
from src.api_hh import get_employers, get_vacancies
from src.db_manager import DBManager
from src.file_manager import save_employers, save_vacancies
from src.functions_file import (
    print_all_vacancies,
    print_avg_salary,
    print_companies,
    print_higher_salary_vacancies,
    print_keyword_vacancies,
)


def main() -> None:
    """Главная функция."""
    print("\n" + "=" * 60)
    print("ПОИСК ВАКАНСИЙ - ПРОГРАММА ДЛЯ АНАЛИЗА")
    print("=" * 60)

    # 1. Загружаем данные из API
    print("\n Загрузка данных с hh.ru (это может занять минуту)...")
    employers = get_employers(EMPLOYERS_IDS)
    vacancies = get_vacancies(EMPLOYERS_IDS)

    if employers and vacancies:
        print(f" Найдено {len(employers)} компаний и {len(vacancies)} вакансий")

        # Сохраняем в файлы для возможного использования в будущем
        save_employers(employers)
        save_vacancies(vacancies)
        print(" Данные сохранены в файлы (кэш)")
    else:
        print(" Не удалось загрузить данные")
        return

    # 2. Сохраняем в БД
    print("\n Сохранение в базу данных PostgreSQL...")
    db = DBManager(DB_CONFIG)
    db.create_tables()
    db.save_employers(employers)
    db.save_vacancies(vacancies)

    # 3. Интерактивное меню
    while True:
        print("\n" + "-" * 60)
        print("МЕНЮ:")
        print("1 - Список компаний и количество вакансий")
        print("2 - Список всех вакансий")
        print("3 - Средняя зарплата по вакансиям")
        print("4 - Вакансии с зарплатой выше средней")
        print("5 - Поиск вакансий по ключевому слову")
        print("0 - Выход")
        print("-" * 60)

        choice = input("Выберите действие (0-5): ").strip()

        if choice == "1":
            result = db.get_companies_and_vacancies_count()
            if result:
                print_companies(result)
            else:
                print(" Данные не найдены")

        elif choice == "2":
            result = db.get_all_vacancies()
            if result:
                print_all_vacancies(result)
            else:
                print(" Данные не найдены")

        elif choice == "3":
            avg = db.get_avg_salary()
            if avg > 0:
                print_avg_salary(avg)
            else:
                print(" Нет данных о зарплатах")

        elif choice == "4":
            avg = db.get_avg_salary()
            result = db.get_vacancies_with_higher_salary()
            if result:
                print_higher_salary_vacancies(result, avg)
            else:
                print(" Вакансии с зарплатой выше средней не найдены")

        elif choice == "5":
            keyword = input("Введите ключевое слово для поиска: ").strip()
            if keyword:
                result = db.get_vacancies_with_keyword(keyword)
                if result:
                    print_keyword_vacancies(result, keyword)
                else:
                    print(f" Вакансии по ключевому слову '{keyword}' не найдены")
            else:
                print(" Ключевое слово не может быть пустым")

        elif choice == "0":
            print("\n До свидания!")
            db.close()
            break

        else:
            print(" Неверный ввод. Пожалуйста, выберите команду от 0 до 5")

        input("\nНажмите Enter для продолжения...")


if __name__ == "__main__":
    main()
