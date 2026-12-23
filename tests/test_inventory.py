import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path
from types import SimpleNamespace

from inventory import add_food, init_db, list_food, urgency, validate_usage, record_cooking, summary

class TestInventory(unittest.TestCase):
    def test_add_and_record(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / 'test.db'
            init_db(db)
            item_id = add_food('Tomato', 500, date.today(), db)
            self.assertEqual(list_food(db)[0]['grams'], 500)
            self.assertEqual(urgency(date.today()), 'Use soon')
            use = [SimpleNamespace(item_id=item_id, grams=200)]
            self.assertEqual(validate_usage(use, list_food(db)), {item_id: 200})
            record_cooking('Tomato stir-fry', use, db)
            self.assertEqual(list_food(db)[0]['grams'], 300)
            self.assertEqual(summary(db)['tracked_grams_used'], 200)

    def test_reject_overspend(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / 'test.db'
            init_db(db)
            item_id = add_food('Rice', 100, date.today()+timedelta(days=2), db)
            with self.assertRaises(ValueError):
                record_cooking('Rice', [SimpleNamespace(item_id=item_id, grams=200)], db)
            self.assertEqual(list_food(db)[0]['grams'], 100)

if __name__ == '__main__':
    unittest.main()
