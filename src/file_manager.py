import json
from pathlib import Path
from typing import Any, Dict, List, Optional

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR.parent / "data"


def save_to_file(data: Any, filename: Path) -> None:
    """Сохранить данные в JSON файл."""
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"Сохранено в {filename}")


def load_from_file(file_path: Path) -> Optional[Any]:
    """Загрузить данные из JSON файла."""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return None


def save_employers(employers: List[Dict]) -> None:
    """Сохранить работодателей в файл."""
    save_to_file(employers, DATA_DIR / "employers.json")


def save_vacancies(vacancies: List[Dict]) -> None:
    """Сохранить вакансии в файл."""
    save_to_file(vacancies, DATA_DIR / "vacancies.json")
