import time
from pathlib import Path
from typing import Any, Dict, List

import requests

from src.file_manager import load_from_file

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR.parent / "data"
JSON_FILE = DATA_DIR / "hh_vacancies.json"


def get_employers(employers_ids: List[int]) -> List[Dict[str, Any]]:
    """Получить данные о работодателях."""
    employers = []
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    for emp_id in employers_ids:
        url = f"https://api.hh.ru/employers/{emp_id}"
        resp = requests.get(url, headers=headers)
        print(f"ID {emp_id}: статус {resp.status_code}")
        if resp.status_code == 200:
            data = resp.json()
            employers.append({"id": data["id"], "name": data["name"], "url": data.get("site_url", "")})
        else:
            print(f"  Ошибка {resp.status_code}, пробуем загрузить из файла...")

        time.sleep(0.5)
    if not employers:
        print("  Загружаем работодателей из файла вакансий...")
        data = load_from_file(JSON_FILE)
        if data and "items" in data:
            # Собираем уникальных работодателей
            employers_dict = {}
            for item in data["items"]:
                emp = item["employer"]
                emp_id = emp["id"]
                if emp_id not in employers_dict:
                    employers_dict[emp_id] = {"id": emp_id, "name": emp["name"], "url": emp.get("alternate_url", "")}
            employers = list(employers_dict.values())
            print(f"  Найдено {len(employers)} работодателей")
    return employers


def get_vacancies(employers_ids: List[int]) -> List[Dict[str, Any]]:
    """Получить вакансии для всех работодателей."""
    vacancies = []
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    for emp_id in employers_ids:
        url = "https://api.hh.ru/vacancies"
        params = {"employer_id": emp_id, "per_page": 50}
        resp = requests.get(url, params=params, headers=headers)
        print(f"ID {emp_id}: статус {resp.status_code}")

        if resp.status_code == 200:
            data = resp.json()
            for item in data["items"]:
                salary = item.get("salary")
                vacancies.append(
                    {
                        "hh_id": item["id"],
                        "employer_hh_id": emp_id,
                        "name": item["name"],
                        "salary_from": salary.get("from") if salary else 0,
                        "salary_to": salary.get("to") if salary else 0,
                        "currency": salary.get("currency") if salary else "",
                        "url": item["alternate_url"],
                    }
                )
        else:
            print(f"  Ошибка {resp.status_code}, пробуем загрузить из файла...")
        time.sleep(0.5)
    if not vacancies:
        print("  Загружаем вакансии из файла...")
        data = load_from_file(JSON_FILE)
        if data and "items" in data:
            for item in data["items"]:
                salary = item.get("salary", {})
                vacancies.append(
                    {
                        "hh_id": item["id"],
                        "employer_hh_id": item["employer"]["id"],
                        "name": item["name"],
                        "salary_from": salary.get("from", 0),
                        "salary_to": salary.get("to", 0),
                        "currency": salary.get("currency", ""),
                        "url": item["alternate_url"],
                    }
                )
            print(f"  Загружено {len(vacancies)} вакансий")

    return vacancies
