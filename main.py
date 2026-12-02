"""Демонстрация: парсинг страницы и сохранение в БД."""
import sys

from src.database import DatabaseRepository
from src.parser import ForumParser


def main(url: str, db_path: str = "comments.db") -> None:
    parser = ForumParser()
    repo = DatabaseRepository(db_path)
    try:
        data = parser.parse_page(url)
        print(f"Найдено комментариев: {len(data)}")
        saved = parser.save_to_db(data, repo)
        print(f"Сохранено: {saved}")
    finally:
        repo.close()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python main.py <url> [db_path]")
        sys.exit(1)
    main(*sys.argv[1:])