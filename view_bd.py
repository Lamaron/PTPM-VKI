import sqlite3

# Укажите имя файла вашей базы данных (посмотрите, как он называется после запуска main.py)
DB_PATH = "habr.db"

def view_all_comments():
    try:
        # Подключаемся к БД
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row  # Чтобы обращаться по именам колонок
        cursor = conn.cursor()

        # Выполняем запрос
        cursor.execute("SELECT id, name, message FROM comments")
        rows = cursor.fetchall()

        if not rows:
            print("База данных пуста.")
            return

        print(f"--- Найдено записей: {len(rows)} ---\n")
        for row in rows:
            print(f"ID: {row['id']}")
            print(f"Автор: {row['name']}")
            # Обрезаем длинный текст для красоты вывода
            msg = row['message'][:100].replace('\n', ' ')
            print(f"Текст: {msg}...")
            print("-" * 40)

    except sqlite3.OperationalError:
        print(f"Ошибка: Файл '{DB_PATH}' не найден или таблица не создана.")
        print("Убедитесь, что вы запустили парсер (main.py) перед просмотром.")
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    view_all_comments()