import unittest
from src.parser import ForumParser
from src.database import DatabaseRepository

# Указываем реальный URL хаба
HABR_URL = "https://habr.com/ru/hubs/it_testing/articles/"


class ParserIntegrationTestCase(unittest.TestCase):
    """Интеграционные тесты: проверяют работу парсера на реальном сайте Хабра."""

    @classmethod
    def setUpClass(cls):
        cls.parser = ForumParser()

        # Делаем один реальный запрос к сайту для всех тестов класса
        try:
            cls.html = cls.parser.fetch_html(HABR_URL)
        except Exception as e:
            raise unittest.SkipTest(f"Не удалось подключиться к Хабру: {e}")

    def test_fetch_html_returns_content(self):
        """Проверяем, что запрос к Хабру возвращает HTML-код."""
        self.assertIsInstance(self.html, str)
        self.assertGreater(len(self.html), 1000, "HTML слишком короткий, возможно, Хабр заблокировал запрос")
        self.assertIn("habr", self.html.lower())

    def test_parse_real_habr_page(self):
        """Проверяем, что парсер извлекает статьи с реальной страницы."""
        data = self.parser.parse_html(self.html)

        # На первой странице хаба обычно около 20 статей.
        # Проверяем, что мы нашли хотя бы 5 (чтобы тест не упал, если Хабр изменит верстку).
        self.assertGreaterEqual(len(data), 5, "Найдено слишком мало статей, возможно, Хабр изменил верстку")

        # Проверяем структуру первой статьи
        first_article = data[0]
        self.assertIn("id", first_article)
        self.assertIn("name", first_article)
        self.assertIn("message", first_article)

        # ID должен быть числом
        self.assertIsInstance(first_article["id"], int)

        # Автор не должен быть пустым (и не должен быть заглушкой, если на странице есть авторы)
        self.assertNotEqual(first_article["name"], "")

        # Текст статьи не должен быть пустым
        self.assertGreater(len(first_article["message"]), 10)

    def test_save_real_data_to_db(self):
        """Проверяем связку реального парсера с базой данных."""
        repo = DatabaseRepository(":memory:")
        self.addCleanup(repo.close)

        data = self.parser.parse_html(self.html)
        saved = self.parser.save_to_db(data, repo)

        self.assertGreater(saved, 0, "Не удалось сохранить ни одной статьи в БД")

        # Проверяем, что данные реально в базе
        first_id = data[0]["id"]
        db_item = repo.get_by_id(first_id)
        self.assertIsNotNone(db_item)
        self.assertEqual(db_item["name"], data[0]["name"])


if __name__ == "__main__":
    unittest.main()