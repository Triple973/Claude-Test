"""Tests for the storage utility."""

import os
import shutil
import tempfile
import unittest

from chro_program.utils.storage import Storage


class TestStorage(unittest.TestCase):
    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        self.storage = Storage(self.test_dir)

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_add_and_load(self):
        self.storage.add("test", {"id": "1", "name": "Alice"})
        self.storage.add("test", {"id": "2", "name": "Bob"})
        data = self.storage.load("test")
        self.assertEqual(len(data), 2)

    def test_find(self):
        self.storage.add("test", {"id": "1", "name": "Alice"})
        self.storage.add("test", {"id": "2", "name": "Bob"})
        result = self.storage.find("test", "id", "1")
        self.assertIsNotNone(result)
        self.assertEqual(result["name"], "Alice")

    def test_find_not_found(self):
        result = self.storage.find("test", "id", "999")
        self.assertIsNone(result)

    def test_update(self):
        self.storage.add("test", {"id": "1", "name": "Alice"})
        success = self.storage.update("test", "id", "1", {"name": "Alicia"})
        self.assertTrue(success)
        result = self.storage.find("test", "id", "1")
        self.assertEqual(result["name"], "Alicia")

    def test_update_not_found(self):
        success = self.storage.update("test", "id", "999", {"name": "Nobody"})
        self.assertFalse(success)

    def test_delete(self):
        self.storage.add("test", {"id": "1", "name": "Alice"})
        self.storage.add("test", {"id": "2", "name": "Bob"})
        success = self.storage.delete("test", "id", "1")
        self.assertTrue(success)
        data = self.storage.load("test")
        self.assertEqual(len(data), 1)

    def test_delete_not_found(self):
        success = self.storage.delete("test", "id", "999")
        self.assertFalse(success)

    def test_find_all_with_filters(self):
        self.storage.add("test", {"id": "1", "dept": "eng", "status": "active"})
        self.storage.add("test", {"id": "2", "dept": "hr", "status": "active"})
        self.storage.add("test", {"id": "3", "dept": "eng", "status": "inactive"})
        results = self.storage.find_all("test", dept="eng")
        self.assertEqual(len(results), 2)
        results = self.storage.find_all("test", dept="eng", status="active")
        self.assertEqual(len(results), 1)

    def test_load_empty_collection(self):
        data = self.storage.load("nonexistent")
        self.assertEqual(data, [])


if __name__ == "__main__":
    unittest.main()
