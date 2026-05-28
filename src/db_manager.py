from typing import Any, Dict, List, Optional, Tuple

import psycopg2


class DBManager:
    """Класс для управления базой данных вакансий."""

    def __init__(self, db_config: Dict[str, str]) -> None:
        self.db_config: Dict[str, str] = db_config
        self.conn = psycopg2.connect(**db_config)

    def _execute(self, query: str, params: Optional[Tuple] = None) -> Optional[List[Tuple]]:
        """Выполнить SQL запрос."""
        with self.conn.cursor() as cur:
            cur.execute(query, params)
            if query.strip().upper().startswith("SELECT"):
                return cur.fetchall()
            self.conn.commit()

    def create_tables(self) -> None:
        """Создать таблицы в БД."""
        self._execute("""
               CREATE TABLE IF NOT EXISTS employers (
                   id SERIAL PRIMARY KEY,
                   hh_id INTEGER UNIQUE,
                   name VARCHAR(255),
                   url VARCHAR(255)
               )
           """)
        self._execute("""
               CREATE TABLE IF NOT EXISTS vacancies (
                   id SERIAL PRIMARY KEY,
                   hh_id INTEGER UNIQUE,
                   employer_id INTEGER REFERENCES employers(id),
                   name VARCHAR(255),
                   salary_from INTEGER,
                   salary_to INTEGER,
                   currency VARCHAR(3),
                   url VARCHAR(255)
               )
           """)
        print("Таблицы созданы")

    def save_employers(self, employers: List[Dict[str, Any]]) -> None:
        """Сохранить работодателей в БД."""
        for emp in employers:
            self._execute(
                "INSERT INTO employers (hh_id, name, url) VALUES (%s, %s, %s) ON CONFLICT (hh_id) DO NOTHING",
                (emp["id"], emp["name"], emp["url"]),
            )
        print(f"Сохранено {len(employers)} работодателей")

    def save_vacancies(self, vacancies: List[Dict[str, Any]]) -> None:
        """Сохранить вакансии в БД."""
        count = 0
        for vac in vacancies:
            res = self._execute("SELECT id FROM employers WHERE hh_id = %s", (vac["employer_hh_id"],))
            if res:
                self._execute(
                    """
                    INSERT INTO vacancies (hh_id, employer_id, name, salary_from, salary_to, currency, url)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (hh_id) DO NOTHING
                """,
                    (
                        vac["hh_id"],
                        res[0][0],
                        vac["name"],
                        vac["salary_from"],
                        vac["salary_to"],
                        vac["currency"],
                        vac["url"],
                    ),
                )
                count += 1
        print(f"Сохранено {count} вакансий")

    def get_companies_and_vacancies_count(self) -> Optional[List[Tuple[str, int]]]:
        """Список компаний и количество вакансий."""
        return self._execute("""
            SELECT e.name, COUNT(v.id)
            FROM employers e
            LEFT JOIN vacancies v ON e.id = v.employer_id
            GROUP BY e.name
            ORDER BY COUNT(v.id) DESC
        """)

    def get_all_vacancies(self) -> Optional[List[Tuple]]:
        """Список всех вакансий."""
        return self._execute("""
            SELECT e.name, v.name, v.salary_from, v.salary_to, v.currency, v.url
            FROM vacancies v
            JOIN employers e ON v.employer_id = e.id
        """)

    def get_avg_salary(self) -> float:
        """Средняя зарплата по всем вакансиям."""
        res = self._execute("""
            SELECT AVG(
                CASE
                    WHEN salary_from > 0 AND salary_to > 0 THEN (salary_from + salary_to) / 2.0
                    WHEN salary_from > 0 THEN salary_from
                    WHEN salary_to > 0 THEN salary_to
                END
            ) FROM vacancies
            WHERE salary_from > 0 OR salary_to > 0
        """)
        return round(res[0][0], 2) if res and res[0][0] else 0

    def get_vacancies_with_higher_salary(self) -> Optional[List[Tuple]]:
        """Вакансии с зарплатой выше средней."""
        avg = self.get_avg_salary()
        return self._execute(
            """
            SELECT e.name, v.name, v.salary_from, v.salary_to, v.currency, v.url
            FROM vacancies v
            JOIN employers e ON v.employer_id = e.id
            WHERE (COALESCE(v.salary_from, 0) + COALESCE(v.salary_to, 0)) / 2.0 > %s
        """,
            (avg,),
        )

    def get_vacancies_with_keyword(self, keyword: str) -> Optional[List[Tuple]]:
        """Поиск вакансий по ключевому слову."""
        return self._execute(
            """
            SELECT e.name, v.name, v.salary_from, v.salary_to, v.currency, v.url
            FROM vacancies v
            JOIN employers e ON v.employer_id = e.id
            WHERE v.name ILIKE %s
        """,
            (f"%{keyword}%",),
        )

    def close(self) -> None:
        """Закрыть соединение."""
        if self.conn:
            self.conn.close()
