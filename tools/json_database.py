"""Инструменты безопасного управления JSON-базами."""
import json
import re
from pathlib import Path
from typing import Any
from langchain_core.tools import tool

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
NAME_RE = re.compile(r"^[A-Za-zА-Яа-яЁё0-9_-]{1,60}$")


def _path(name: str) -> Path:
    name = name.strip()
    if not NAME_RE.fullmatch(name):
        raise ValueError("Имя базы: 1–60 букв, цифр, дефисов или подчёркиваний.")
    return DATA_DIR / f"{name}.json"


def _read(name: str) -> dict:
    path = _path(name)
    if not path.exists():
        raise FileNotFoundError(f'База "{name}" не найдена.')
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("fields"), list) or not isinstance(data.get("records"), list):
        raise ValueError("Неверная структура JSON-базы.")
    return data


def _write(name: str, data: dict) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    path = _path(name)
    temp = path.with_suffix(".json.tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(path)


@tool
def create_database(name: str, fields: list[str], description: str = "") -> str:
    """Создать базу. name — имя файла; fields — список полей; description — описание."""
    try:
        path = _path(name)
        if path.exists(): return f'База "{name}" уже существует.'
        fields = [str(x).strip() for x in fields if str(x).strip()]
        if not fields: return "Нужно указать хотя бы одно поле."
        if len(set(fields)) != len(fields): return "Поля не должны повторяться."
        _write(name, {"database": name, "description": description, "fields": fields, "next_id": 1, "records": []})
        return f'База "{name}" создана. Поля: {", ".join(fields)}. Файл: data/{name}.json'
    except Exception as e: return f"Ошибка создания базы: {e}"


@tool
def list_databases() -> str:
    """Показать список созданных баз данных."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    names = sorted(p.stem for p in DATA_DIR.glob("*.json"))
    return "Базы: " + (", ".join(names) if names else "пока не созданы")


@tool
def add_record(name: str, record: dict[str, Any]) -> str:
    """Добавить запись. record должен содержать все поля базы."""
    try:
        data = _read(name)
        unknown, missing = set(record) - set(data["fields"]), set(data["fields"]) - set(record)
        if unknown: return "Неизвестные поля: " + ", ".join(sorted(unknown))
        if missing: return "Не хватает полей: " + ", ".join(sorted(missing))
        rid = data.get("next_id", 1)
        row = {"id": rid, **record}
        data["records"].append(row); data["next_id"] = rid + 1
        _write(name, data)
        return "Запись добавлена: " + json.dumps(row, ensure_ascii=False)
    except Exception as e: return f"Ошибка добавления: {e}"


@tool
def list_records(name: str) -> str:
    """Показать все записи указанной базы."""
    try: return json.dumps(_read(name)["records"], ensure_ascii=False, indent=2)
    except Exception as e: return f"Ошибка чтения: {e}"


@tool
def search_records(name: str, field: str, value: str) -> str:
    """Найти записи, где значение поля содержит value (без учёта регистра)."""
    try:
        data = _read(name)
        if field != "id" and field not in data["fields"]: return f"Нет поля {field}."
        found = [r for r in data["records"] if str(r.get(field, "")).casefold().find(str(value).casefold()) >= 0]
        return json.dumps(found, ensure_ascii=False, indent=2)
    except Exception as e: return f"Ошибка поиска: {e}"


@tool
def update_record(name: str, record_id: int, updates: dict[str, Any]) -> str:
    """Изменить указанные поля записи по её ID."""
    try:
        data = _read(name)
        unknown = set(updates) - set(data["fields"])
        if unknown: return "Неизвестные поля: " + ", ".join(sorted(unknown))
        for row in data["records"]:
            if row["id"] == record_id:
                row.update(updates); _write(name, data)
                return "Запись обновлена: " + json.dumps(row, ensure_ascii=False)
        return f"Запись ID={record_id} не найдена."
    except Exception as e: return f"Ошибка изменения: {e}"


@tool
def delete_record(name: str, record_id: int) -> str:
    """Удалить запись по ID. Вызывай только после явного подтверждения пользователя."""
    try:
        data = _read(name)
        old = len(data["records"])
        data["records"] = [r for r in data["records"] if r["id"] != record_id]
        if len(data["records"]) == old: return f"Запись ID={record_id} не найдена."
        _write(name, data)
        return f"Запись ID={record_id} удалена из базы {name}."
    except Exception as e: return f"Ошибка удаления: {e}"
