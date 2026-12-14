import unittest

from world.climate import WEATHER_TYPES, natural_weather


class NaturalWeatherTests(unittest.TestCase):
    def test_weather_cycle_is_deterministic(self):
        self.assertEqual(natural_weather("spring", 3), natural_weather("spring", 3))

    def test_seasons_have_distinct_characteristic_weather(self):
        self.assertEqual(natural_weather("winter", 1), "harmattan")
        self.assertEqual(natural_weather("summer", 3), "drought")
        self.assertEqual(natural_weather("spring", 3), "rain")

    def test_all_natural_weather_values_are_supported(self):
        for season in ("spring", "summer", "autumn", "winter"):
            for day in range(1, 13):
                self.assertIn(natural_weather(season, day), WEATHER_TYPES)

    def test_invalid_day_is_rejected(self):
        with self.assertRaises(ValueError):
            natural_weather("spring", 0)


if __name__ == "__main__":
    unittest.main()
