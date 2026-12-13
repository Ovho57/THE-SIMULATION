import unittest

from world.models import Terrain
from world.visual_demo import terrain_color


class VisualisationModelTests(unittest.TestCase):
    def test_every_terrain_has_an_rgb_color(self):
        for terrain in Terrain:
            with self.subTest(terrain=terrain):
                rgb = terrain_color(terrain)
                self.assertEqual(len(rgb), 3)
                self.assertTrue(all(0 <= channel <= 255 for channel in rgb))

    def test_terrain_types_have_distinct_colors(self):
        colors = [terrain_color(terrain) for terrain in Terrain]
        self.assertEqual(len(colors), len(set(colors)))


if __name__ == "__main__":
    unittest.main()
