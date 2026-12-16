import json
import unittest
from handoff import pack

class HandoffTests(unittest.TestCase):
    def test_round_trip_and_bound(self):
        records = [{"zh": f"术语{i}", "preferred": f"term {i}"} for i in range(15)]
        chunks = pack(records, 150)
        self.assertGreater(len(chunks), 1)
        self.assertTrue(all(len(c) <= 150 for c in chunks))
        self.assertEqual([json.loads(s) for c in chunks for s in c.splitlines()], records)
    def test_oversize_rejected(self):
        with self.assertRaises(ValueError):
            pack([{"term": "large"}], 2)
    def test_empty(self):
        self.assertEqual(pack([]), [])

if __name__ == "__main__":
    unittest.main()
