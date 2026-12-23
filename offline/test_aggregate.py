import unittest

from aggregate import summarize


class Checks(unittest.TestCase):
    def test_completed_requires_positive_confirmation(self):
        rows = [{"group":"a", "http_status":200, "completed":v} for v in [True, False, None, "true"]]
        result, = summarize(rows)
        self.assertEqual((result["http_2xx"],result["completed"]), (4,1))
        self.assertEqual(result["completion_rate"], 0.25)
        self.assertIsNone(result["median_s"])

    def test_drop_extra_fields(self):
        result = summarize([dict(group="a", http_status=200, completed=True,
                                 prompt="private-text", error="private-detail")])
        self.assertEqual(result[0]["completed"], 0)
        self.assertNotIn("private", str(result))

    def test_missing_is_distinct_from_zero(self):
        rows = [dict(group="a", http_status=200, completed=True, latency_s=n)
                for n in [0, None, 2]]
        result, = summarize(rows)
        self.assertEqual((result["completed"],result["timed_completions"],result["median_s"]), (3,2,1))

    def test_failed_or_disconnected_rows_are_not_timed_completions(self):
        rows = [dict(group="a",http_status=s,completed=True,latency_s=2) for s in [None, 503]]
        result, = summarize(rows)
        self.assertEqual(result["completion_rate"], 0)
        self.assertIsNone(result["median_s"])

    def test_groups_and_order(self):
        self.assertEqual(summarize([]), [])
        result = summarize([dict(group=g,http_status=200,completed=True) for g in ["b","a","b"]])
        self.assertEqual([(r["group"],r["requests"]) for r in result], [("a",1),("b",2)])

    def test_invalid_measurements(self):
        for value in [False,-1,float("inf"),float("nan"),"1.0"]:
            with self.assertRaises(ValueError):
                summarize([dict(group="a",http_status=200,latency_s=value)])
        for status in [True, 20, 600, "200"]:
            with self.assertRaises(ValueError):
                summarize([dict(group="a",http_status=status)])


if __name__ == "__main__":
    unittest.main()
