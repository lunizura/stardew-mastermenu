"""
Verification Test Suite for Stardew Valley MasterMenu
Tests data extraction, item search, villager records, and save parsing against real save.
"""

import os
import sys
import unittest

# Ensure project root is in path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from core.save_manager import SaveManager
from core.item_database import ITEMS_MASTER, search_items
from core.villager_database import VILLAGERS_MASTER
from core.locations_database import WARP_LOCATIONS


class TestMasterMenu(unittest.TestCase):

    def setUp(self):
        self.mgr = SaveManager()

    def test_item_catalog_search(self):
        """Test item database keyword filtering and categories."""
        res_prism = search_items("prismatic")
        self.assertTrue(len(res_prism) >= 1)
        self.assertEqual(res_prism[0]["name"], "Prismatic Shard")
        self.assertEqual(res_prism[0]["id"], "(O)74")

        res_16 = search_items(category="1.6 Specials")
        self.assertTrue(len(res_16) >= 5)

        res_fairy = search_items("fairy box")
        self.assertTrue(len(res_fairy) >= 1)
        self.assertEqual(res_fairy[0]["id"], "(TR)FairyBox")

    def test_villagers_master(self):
        """Test villager master database."""
        names = [v["name"] for v in VILLAGERS_MASTER]
        self.assertIn("Abigail", names)
        self.assertIn("Sebastian", names)
        self.assertIn("Krobus", names)
        self.assertIn("Leo", names)
        self.assertTrue(len(VILLAGERS_MASTER) >= 30)

    def test_warp_locations(self):
        """Test warp destinations."""
        loc_names = [l["name"] for l in WARP_LOCATIONS]
        self.assertIn("Farm (Porch)", loc_names)
        self.assertIn("The Beach (Docks)", loc_names)
        self.assertIn("Skull Cavern Entrance", loc_names)

    def test_save_discovery_and_read(self):
        """Tests parsing real save file found in AppData."""
        saves = self.mgr.list_save_folders()
        print(f"\nDiscovered {len(saves)} save folders: {[s['id'] for s in saves]}")
        self.assertTrue(len(saves) >= 1, "At least one save folder should exist in AppData")

        target_save = saves[0]["path"]
        print(f"Testing parse on: {target_save}")
        success = self.mgr.load_save(target_save)
        self.assertTrue(success, "Save file must load and parse successfully")

        p_data = self.mgr.get_player_data()
        print(f"Extracted Farmer Name: {p_data.get('name')}, Farm: {p_data.get('farmName')}, Money: {p_data.get('money')}")
        self.assertEqual(p_data.get("name"), "izu")
        self.assertEqual(p_data.get("farmName"), "lyn")

        tw_data = self.mgr.get_time_and_weather()
        print(f"Date: Season {tw_data.get('season')}, Day {tw_data.get('dayOfMonth')}, Year {tw_data.get('year')}")
        self.assertTrue(tw_data.get("dayOfMonth") >= 1)
        self.assertEqual(tw_data.get("season"), "spring")


if __name__ == "__main__":
    unittest.main()
