import unittest
from src.analyzer import summarize_subscriptions


class TestSubGuardAnalyzer(unittest.TestCase):
    def test_empty_subscriptions(self):
        result = summarize_subscriptions([])
        self.assertEqual(result["count"], 0)
        self.assertEqual(result["monthly_total"], 0.0)
        self.assertIsNone(result["highest"])

    def test_multiple_subscriptions(self):
        sample = [
            {"service": "Spotify", "cost": 11.99},
            {"service": "Netflix", "cost": 15.49},
        ]
        result = summarize_subscriptions(sample)
        self.assertEqual(result["count"], 2)
        self.assertEqual(result["monthly_total"], 27.48)
        self.assertEqual(result["annual_total"], 329.76)
        self.assertEqual(result["average_cost"], 13.74)
        self.assertEqual(result["highest"], "Netflix")


if __name__ == "__main__":
    unittest.main()