"""The five threshold cases exercised in the original WSL lab."""
import unittest

from monitor import check_health


class TestAlertLogic(unittest.TestCase):
    def test_healthy_condition(self):
        self.assertEqual(check_health({"CPU": 20, "RAM": 30}), [])

    def test_threshold_boundary(self):
        self.assertEqual(check_health({"CPU": 80}), ["CPU"])

    def test_high_utilization(self):
        self.assertEqual(check_health({"CPU": 95}), ["CPU"])

    def test_multiple_alerts(self):
        self.assertEqual(check_health({"CPU": 90, "RAM": 85}), ["CPU", "RAM"])

    def test_just_below_threshold(self):
        self.assertEqual(check_health({"Disk": 79.9}), [])


if __name__ == "__main__":
    unittest.main()
