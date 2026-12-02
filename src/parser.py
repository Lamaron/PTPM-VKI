
import re
from typing import Optional

import requests
from bs4 import BeautifulSoup

from .database import DatabaseRepository


class ForumParser:
    """Парсер статей/постов с Habr.com."""

    HEADERS = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/122.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "ru-RU,ru;q=0.9,en;q=0.8",
    }
    TIMEOUT = 10
    ID_REGEX = re.compile(r"(\d+)")

    def __init__(self, headers: Optional[dict] = None):
        self.headers = headers or self.HEADERS

    # ---------- загрузка ----------
    def fetch_html(self, url: str) -> str:
        response = requests.get(url, headers=self.headers, timeout=self.TIMEOUT)
        response.raise_for_status()
        response.encoding = response.apparent_encoding or "utf-8"
        return response.text

    # ---------- разбор ----------
    def parse_html(self, html: str) -> list[dict]:
        soup = BeautifulSoup(html, "lxml")
        result: list[dict] = []

        # На Хабре каждая статья обернута в тег <article>
        for block in soup.select("article.tm-articles-list__item"):

            # 1. Берем ID из атрибута тега
            raw_id = block.get("id")
            if not raw_id:
                link = block.select_one("a.tm-title__link")
                if link and "href" in link.attrs:
                    raw_id = self._extract_id_from_href(link["href"])

            if not raw_id:
                continue

            try:
                comment_id = int(raw_id)
            except (TypeError, ValueError):
                continue

            # 2. Ищем автора
            # Ищем ссылку именно с классом tm-user-info__username
            author_link = block.select_one("a.tm-user-info__username")

            if author_link:
                username = author_link.get_text(strip=True)
            else:
                # Запасной вариант: ищем любую ссылку, ведущую в профиль пользователя (href содержит /users/)
                author_link = block.select_one("a[href*='/users/']")
                if author_link:
                    username = author_link.get_text(strip=True)
                else:
                    username = "unknown_author"

            if not username:
                continue

            # 3. Ищем текст
            body_tag = block.select_one(".article-formatted-body")
            if body_tag is None:
                continue

            message = body_tag.decode_contents().strip()
            if not message:
                continue

            if len(message) > 8000:
                message = message[:8000] + "..."

            result.append(
                {"id": comment_id, "name": username, "message": message}
            )

        return result

    @classmethod
    def _extract_id_from_href(cls, href: str) -> Optional[str]:
        """Извлекает цифры из ссылки на статью."""
        m = cls.ID_REGEX.search(href)
        return m.group(1) if m else None

    # ---------- публичный API ----------
    def parse_page(self, url: str) -> list[dict]:
        """Скачивает страницу и возвращает список данных."""
        return self.parse_html(self.fetch_html(url))

    def save_to_db(
        self,
        parsed_data: list[dict],
        repository: DatabaseRepository,
    ) -> int:
        """Сохраняет данные в БД. Возвращает число успешно добавленных записей."""
        saved = 0
        for item in parsed_data:
            try:
                repository.add(item["id"], item["name"], item["message"])
                saved += 1
            except Exception as exc:
                print(f"[skip] id={item.get('id')}: {exc}")
        return saved