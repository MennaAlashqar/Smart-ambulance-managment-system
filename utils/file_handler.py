import json
from pathlib import Path


def load_data(file_path):
    path = Path(file_path)

    if not path.exists():
        return []

    try:
        with path.open("r", encoding="utf-8") as file:
            return json.load(file)

    except json.JSONDecodeError as error:
        raise ValueError(f"Invalid JSON file: {file_path}") from error


def save_data(file_path, data):
    path = Path(file_path)

    with path.open("w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False
        )