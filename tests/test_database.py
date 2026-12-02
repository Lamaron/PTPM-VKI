import unittest

from src.database import DatabaseRepository


class DatabaseTestCase(unittest.TestCase):
    """По 2+ теста на каждый метод."""

    def setUp(self):
        self.repo = DatabaseRepository(":memory:")

    def tearDown(self):
        self.repo.close()

    # ---------- add ----------
    def test_add_success(self):
        self.assertTrue(self.repo.add(1, "alice", "Hello"))
        row = self.repo.get_by_id(1)
        self.assertEqual(row["name"], "alice")
        self.assertEqual(row["message"], "Hello")

    def test_add_duplicate_id_raises(self):
        self.repo.add(1, "alice", "Hello")
        with self.assertRaises(Exception):
            self.repo.add(1, "bob", "Hi")

    def test_add_invalid_type_raises(self):
        with self.assertRaises(TypeError):
            self.repo.add("1", "alice", "Hello")

    def test_add_too_long_message_raises(self):
        with self.assertRaises(ValueError):
            self.repo.add(2, "alice", "x" * 8097)

    # ---------- get_by_id ----------
    def test_get_by_id_returns_row(self):
        self.repo.add(5, "carol", "msg")
        self.assertEqual(self.repo.get_by_id(5)["name"], "carol")

    def test_get_by_id_missing_returns_none(self):
        self.assertIsNone(self.repo.get_by_id(404))

    # ---------- get_by_name ----------
    def test_get_by_name_returns_list(self):
        self.repo.add(1, "alice", "a")
        self.repo.add(2, "alice", "b")
        self.repo.add(3, "bob", "c")
        rows = self.repo.get_by_name("alice")
        self.assertEqual(len(rows), 2)
        self.assertEqual({r["id"] for r in rows}, {1, 2})

    def test_get_by_name_unknown_returns_empty(self):
        self.assertEqual(self.repo.get_by_name("ghost"), [])

    # ---------- update ----------
    def test_update_existing(self):
        self.repo.add(1, "alice", "old")
        self.assertTrue(self.repo.update(1, "new"))
        self.assertEqual(self.repo.get_by_id(1)["message"], "new")

    def test_update_missing_returns_false(self):
        self.assertFalse(self.repo.update(999, "new"))

    def test_update_too_long_raises(self):
        self.repo.add(1, "alice", "old")
        with self.assertRaises(ValueError):
            self.repo.update(1, "x" * 8097)

    # ---------- delete ----------
    def test_delete_existing(self):
        self.repo.add(1, "alice", "x")
        self.assertTrue(self.repo.delete(1))
        self.assertIsNone(self.repo.get_by_id(1))

    def test_delete_missing_returns_false(self):
        self.assertFalse(self.repo.delete(42))


if __name__ == "__main__":
    unittest.main()