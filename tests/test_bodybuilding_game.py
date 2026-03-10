import unittest

from bodybuilding_game import Player, weekly_update, estimate_tdee


class GameMathTests(unittest.TestCase):
    def test_tdee_increases_with_training(self):
        low = estimate_tdee(72, 3, 20)
        high = estimate_tdee(72, 6, 20)
        self.assertGreater(high, low)

    def test_update_keeps_values_in_bounds(self):
        p = Player()
        for _ in range(12):
            weekly_update(p, training_days=6, intensity=10, surplus_kcal_per_day=500, sleep_hours=8.5)
        self.assertGreaterEqual(p.body_fat_pct, 5.0)
        self.assertLessEqual(p.body_fat_pct, 35.0)
        self.assertGreaterEqual(p.fatigue, 5.0)
        self.assertLessEqual(p.fatigue, 95.0)
        self.assertGreater(p.weight_kg, 0)

    def test_cutting_phase_reduces_weight(self):
        p = Player()
        start = p.weight_kg
        for _ in range(4):
            weekly_update(p, training_days=4, intensity=6, surplus_kcal_per_day=-450, sleep_hours=7.0)
        self.assertLess(p.weight_kg, start)


if __name__ == "__main__":
    unittest.main()
