"""
Verification Test Suite for Stardew Valley MasterMenu
Tests data extraction, item search, villager records, and save parsing against real save.
"""

import os
import re
import sys
import shutil
import tempfile
import unittest
import time
from collections import Counter
import xml.etree.ElementTree as ET

# Ensure project root is in path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from core.save_manager import SaveManager
from core.item_database import ITEMS_MASTER, search_items
from core.villager_database import VILLAGERS_MASTER
from core.locations_database import WARP_LOCATIONS


def setUpModule():
    """Ensure a save fixture exists in AppData for headless/CI test environments."""
    mgr = SaveManager()
    if not mgr.list_save_folders():
        fixture_dir = os.path.join(os.path.dirname(__file__), "tests", "fixtures", "lyn_452080892")
        if os.path.exists(fixture_dir):
            target_dir = os.path.join(mgr.saves_dir, "lyn_452080892")
            os.makedirs(target_dir, exist_ok=True)
            for fname in os.listdir(fixture_dir):
                shutil.copy2(os.path.join(fixture_dir, fname), os.path.join(target_dir, fname))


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


class TestSaveSerializationAndSafety(unittest.TestCase):
    """
    Unit and integration tests covering:
    - R1: XML namespace serialization safety (zero duplicate attributes on root tags)
    - R2: Pre-commit verification & safe fallback (in-memory validation & backup retention)
    - R3: Dual target consistency (synchronized Steam & Xbox Game Pass writes)
    """

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        default_mgr = SaveManager()
        saves = default_mgr.list_save_folders()
        self.assertTrue(len(saves) >= 1, "Real save folder needed for testing")
        self.real_save_folder = saves[0]["dir"]
        self.save_name = saves[0]["id"]

        self.test_save_dir = os.path.join(self.temp_dir, self.save_name)
        shutil.copytree(self.real_save_folder, self.test_save_dir)
        self.test_save_file = os.path.join(self.test_save_dir, self.save_name)
        self.test_info_file = os.path.join(self.test_save_dir, "SaveGameInfo")

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def _check_root_attributes(self, file_path: str, expected_tag: str):
        with open(file_path, "rb") as f:
            content = f.read()

        # 1. UTF-8 BOM must be present
        self.assertTrue(content.startswith(b"\xef\xbb\xbf"), f"{file_path} missing UTF-8 BOM")

        # 2. Must parse cleanly with ET.parse without ParseError
        tree = ET.parse(file_path)
        root = tree.getroot()
        self.assertEqual(root.tag, expected_tag)

        # 3. Match opening root tag and count all attribute occurrences
        root_tag_bytes = expected_tag.encode("utf-8")
        tag_pattern = re.compile(
            rb'(<!--[\s\S]*?-->)|<' + re.escape(root_tag_bytes) +
            rb'((?:\s+[a-zA-Z_:][a-zA-Z0-9._:-]*(?:\s*=\s*(?:"[^"]*"|\'[^\']*\'))?)*)\s*(/?)>'
        )
        m = None
        for match_item in tag_pattern.finditer(content):
            if not match_item.group(1):  # Not a comment
                m = match_item
                break

        self.assertIsNotNone(m, f"Could not match root tag in {file_path}")
        raw_attrs = m.group(2) or b""
        attr_pattern = re.compile(rb'([a-zA-Z_:][a-zA-Z0-9._:-]*)\s*=')
        attr_names = [attr_m.group(1).decode("utf-8") for attr_m in attr_pattern.finditer(raw_attrs)]
        counts = Counter(attr_names)

        # 4. Zero duplicate attributes
        duplicates = [name for name, c in counts.items() if c > 1]
        self.assertEqual(duplicates, [], f"Duplicate attributes found in {file_path}: {duplicates}")

        # 5. Exactly one xmlns:xsi and one xmlns:xsd
        self.assertEqual(counts.get("xmlns:xsi"), 1, f"xmlns:xsi missing or duplicated in {file_path}")
        self.assertEqual(counts.get("xmlns:xsd"), 1, f"xmlns:xsd missing or duplicated in {file_path}")

    def test_end_to_end_modify_and_write_cycle_no_duplicate_attributes(self):
        """R1: Test full load -> modify -> write cycle produces clean XML with zero duplicate attributes."""
        mgr = SaveManager(saves_dir=self.temp_dir)
        mgr.xbox_wgs_targets = []  # Isolate from live system Xbox files

        loaded = mgr.load_save(self.test_save_file)
        self.assertTrue(loaded, "Save should load successfully")

        # Modify stat
        player = mgr.get_player_data()
        orig_money = player.get("money", 500)
        mgr.set_player_data({"money": orig_money + 12345})

        # Commit save
        success, msg = mgr.write_save()
        self.assertTrue(success, f"write_save failed: {msg}")

        # Verify SaveGame and SaveGameInfo on disk
        self._check_root_attributes(self.test_save_file, "SaveGame")
        self._check_root_attributes(self.test_info_file, "Farmer")

        # Reload modified save with a fresh SaveManager instance
        mgr2 = SaveManager(saves_dir=self.temp_dir)
        mgr2.xbox_wgs_targets = []
        loaded2 = mgr2.load_save(self.test_save_file)
        self.assertTrue(loaded2)
        p2 = mgr2.get_player_data()
        self.assertEqual(p2.get("money"), orig_money + 12345)

        # Modify and save again to ensure multiple cycles never accumulate duplicate attributes
        mgr2.set_player_data({"money": orig_money + 99999})
        success2, msg2 = mgr2.write_save()
        self.assertTrue(success2, f"second write_save failed: {msg2}")

        self._check_root_attributes(self.test_save_file, "SaveGame")
        self._check_root_attributes(self.test_info_file, "Farmer")

    def test_pre_commit_verification_and_safe_fallback(self):
        """R2: Test pre-commit in-memory validation catches bad XML, aborts write, and retains backups."""
        mgr = SaveManager(saves_dir=self.temp_dir)
        mgr.xbox_wgs_targets = []
        self.assertTrue(mgr.load_save(self.test_save_file))

        with open(self.test_save_file, "rb") as f:
            original_content = f.read()

        # Monkey-patch _serialize_xml to simulate XML serialization output with duplicate attributes
        def faulty_serialize(root_elem):
            return b'\xef\xbb\xbf<?xml version="1.0" encoding="utf-8"?>\n<SaveGame xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><player/></SaveGame>'

        mgr._serialize_xml = faulty_serialize

        # Attempt write
        success, msg = mgr.write_save()
        self.assertFalse(success, "write_save must fail when pre-commit validation fails")
        self.assertIn("Pre-commit XML validation failed", msg)

        # Verify disk file was NOT overwritten
        with open(self.test_save_file, "rb") as f:
            current_content = f.read()
        self.assertEqual(current_content, original_content, "Save file on disk must remain untouched after validation failure")

        # Verify backup was created and retained
        backup_dir = os.path.join(self.test_save_dir, "MasterMenu_Backups")
        self.assertTrue(os.path.exists(backup_dir), "Backup directory must exist")
        backups = [f for f in os.listdir(backup_dir) if f.endswith(".bak")]
        self.assertTrue(len(backups) >= 1, "Backup files must be retained")

    def test_dual_target_consistency(self):
        """R3: Test synchronized writes across local save and Xbox WGS container produce identical files."""
        wgs_container_dir = os.path.join(self.temp_dir, "MockWGS", "container_xyz")
        os.makedirs(wgs_container_dir, exist_ok=True)
        mock_wgs_save = os.path.join(wgs_container_dir, "WGS_SaveData")
        mock_wgs_info = os.path.join(wgs_container_dir, "WGS_SaveGameInfo")

        idx_path = os.path.join(os.path.dirname(wgs_container_dir), "containers.index")
        with open(idx_path, "wb") as f:
            f.write(b"\x00" * 64)

        mgr = SaveManager(saves_dir=self.temp_dir)
        self.assertTrue(mgr.load_save(self.test_save_file))
        current_farmer = mgr.get_player_data().get("name", "izu")

        mgr.xbox_wgs_targets = [{
            "save_path": mock_wgs_save,
            "info_path": mock_wgs_info,
            "container_dir": wgs_container_dir,
            "farmer_name": current_farmer
        }]

        mgr.set_player_data({"money": 777777})
        success, msg = mgr.write_save()
        self.assertTrue(success, f"write_save failed: {msg}")

        # Verify SaveGame local and WGS are byte-for-byte identical
        with open(self.test_save_file, "rb") as f1, open(mock_wgs_save, "rb") as f2:
            local_save_bytes = f1.read()
            wgs_save_bytes = f2.read()
        self.assertTrue(len(local_save_bytes) > 0)
        self.assertEqual(local_save_bytes, wgs_save_bytes, "Local save and WGS save must be byte-for-byte identical")

        # Verify SaveGameInfo local and WGS are byte-for-byte identical
        with open(self.test_info_file, "rb") as f1, open(mock_wgs_info, "rb") as f2:
            local_info_bytes = f1.read()
            wgs_info_bytes = f2.read()
        self.assertTrue(len(local_info_bytes) > 0)
        self.assertEqual(local_info_bytes, wgs_info_bytes, "Local info and WGS info must be byte-for-byte identical")

        # Verify both WGS files parse cleanly
        t_wgs = ET.parse(mock_wgs_save)
        self.assertEqual(t_wgs.getroot().tag, "SaveGame")
        t_wgs_info = ET.parse(mock_wgs_info)
        self.assertEqual(t_wgs_info.getroot().tag, "Farmer")

    def test_empty_and_leaf_root_elements_serialization(self):
        """Edge case: Ensure empty and leaf root elements serialize and parse cleanly with zero duplicate attributes."""
        mgr = SaveManager(saves_dir=self.temp_dir)

        # 1. Empty root element without children
        r1 = ET.Element("Farmer")
        s1 = mgr._serialize_xml(r1)
        valid1, err1 = mgr._validate_xml_bytes(s1)
        self.assertTrue(valid1, f"Empty Farmer failed validation: {err1}")
        parsed1 = ET.fromstring(s1)
        self.assertEqual(parsed1.tag, "Farmer")

        # 2. Leaf root element with attributes
        r2 = ET.Element("SaveGame", {"isDebris": "false"})
        s2 = mgr._serialize_xml(r2)
        valid2, err2 = mgr._validate_xml_bytes(s2)
        self.assertTrue(valid2, f"SaveGame with attributes failed validation: {err2}")
        parsed2 = ET.fromstring(s2)
        self.assertEqual(parsed2.tag, "SaveGame")
        self.assertEqual(parsed2.attrib.get("isDebris"), "false")

    def test_recover_and_repair_corrupted_save_with_duplicate_attributes(self):
        """Repair test: Ensure load_save can read already-corrupted saves with duplicate attributes and repair them."""
        corrupt_dir = os.path.join(self.temp_dir, "CorruptSave_123")
        os.makedirs(corrupt_dir, exist_ok=True)
        corrupt_save_file = os.path.join(corrupt_dir, "CorruptSave_123")
        corrupt_info_file = os.path.join(corrupt_dir, "SaveGameInfo")

        # Corrupted XML with duplicate xmlns:xsi and xmlns:xsd
        corrupt_save_content = (
            b'\xef\xbb\xbf<?xml version="1.0" encoding="utf-8"?>\n'
            b'<SaveGame xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
            b'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
            b'xmlns:xsd="http://www.w3.org/2001/XMLSchema" '
            b'xmlns:xsd="http://www.w3.org/2001/XMLSchema">\n'
            b'  <player><name>RepairedHero</name><money>1000</money></player>\n'
            b'</SaveGame>'
        )
        corrupt_info_content = (
            b'\xef\xbb\xbf<?xml version="1.0" encoding="utf-8"?>\n'
            b'<Farmer xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
            b'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
            b'xmlns:xsd="http://www.w3.org/2001/XMLSchema">\n'
            b'  <name>RepairedHero</name><money>1000</money>\n'
            b'</Farmer>'
        )

        with open(corrupt_save_file, "wb") as f:
            f.write(corrupt_save_content)
        with open(corrupt_info_file, "wb") as f:
            f.write(corrupt_info_content)

        # Standard ET.parse must fail initially due to duplicate attribute
        with self.assertRaises(ET.ParseError):
            ET.parse(corrupt_save_file)

        # Load with SaveManager - must recover and load successfully
        mgr = SaveManager(saves_dir=self.temp_dir)
        mgr.xbox_wgs_targets = []
        loaded = mgr.load_save(corrupt_save_file)
        self.assertTrue(loaded, "SaveManager must successfully load and recover corrupted save file")
        self.assertEqual(mgr.get_player_data().get("name"), "RepairedHero")

        # Modify and write back
        mgr.set_player_data({"money": 99999})
        success, msg = mgr.write_save()
        self.assertTrue(success, f"write_save failed to repair: {msg}")

        # Now ET.parse must succeed cleanly with 0 duplicate attributes
        self._check_root_attributes(corrupt_save_file, "SaveGame")
        self._check_root_attributes(corrupt_info_file, "Farmer")

    def test_cross_character_wgs_isolation(self):
        """Safety test: load_save must never overwrite an unrelated local character with an Xbox save."""
        char_dir = os.path.join(self.temp_dir, "Bob_888888888")
        os.makedirs(char_dir, exist_ok=True)
        char_save = os.path.join(char_dir, "Bob_888888888")
        char_info = os.path.join(char_dir, "SaveGameInfo")

        with open(char_save, "wb") as f:
            f.write(b'\xef\xbb\xbf<?xml version="1.0" encoding="utf-8"?>\n<SaveGame xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:xsd="http://www.w3.org/2001/XMLSchema"><player><name>Bob</name></player></SaveGame>')
        with open(char_info, "wb") as f:
            f.write(b'\xef\xbb\xbf<?xml version="1.0" encoding="utf-8"?>\n<Farmer xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:xsd="http://www.w3.org/2001/XMLSchema"><name>Bob</name></Farmer>')

        # Mock Xbox WGS container belonging to character 'izu' with a newer timestamp
        wgs_dir = os.path.join(self.temp_dir, "MockWGS_Izu")
        os.makedirs(wgs_dir, exist_ok=True)
        wgs_save = os.path.join(wgs_dir, "WGS_Save")
        wgs_info = os.path.join(wgs_dir, "WGS_Info")
        with open(wgs_save, "wb") as f:
            f.write(b'\xef\xbb\xbf<?xml version="1.0" encoding="utf-8"?>\n<SaveGame xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:xsd="http://www.w3.org/2001/XMLSchema"><player><name>izu</name></player></SaveGame>')
        with open(wgs_info, "wb") as f:
            f.write(b'\xef\xbb\xbf<?xml version="1.0" encoding="utf-8"?>\n<Farmer xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:xsd="http://www.w3.org/2001/XMLSchema"><name>izu</name></Farmer>')

        # Make WGS save appear newer than Bob's save
        past = time.time() - 1000
        os.utime(char_save, (past, past))
        os.utime(char_info, (past, past))

        mgr = SaveManager(saves_dir=self.temp_dir)
        mgr.xbox_wgs_targets = [{
            "save_path": wgs_save,
            "info_path": wgs_info,
            "container_dir": wgs_dir,
            "farmer_name": "izu"
        }]

        # Load Bob's save
        loaded = mgr.load_save(char_save)
        self.assertTrue(loaded)
        self.assertEqual(mgr.get_player_data().get("name"), "Bob")

        # Verify Bob's save on disk was NOT overwritten by izu's WGS save
        disk_tree = ET.parse(char_save)
        self.assertEqual(disk_tree.getroot().find("player/name").text, "Bob")

    def test_modded_save_third_party_namespace_preservation(self):
        """Modding test: Ensure third-party XML namespaces on child elements are preserved alongside standard Stardew namespaces."""
        mgr = SaveManager(saves_dir=self.temp_dir)
        modded_xml = (
            b'\xef\xbb\xbf<?xml version="1.0" encoding="utf-8"?>\n'
            b'<SaveGame xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
            b'xmlns:xsd="http://www.w3.org/2001/XMLSchema" '
            b'xmlns:smapi="http://smapi.io/mods">\n'
            b'  <player><name>ModdedFarmer</name><smapi:ModData>smapi_value_123</smapi:ModData></player>\n'
            b'</SaveGame>'
        )

        modded_dir = os.path.join(self.temp_dir, "Modded_Save")
        os.makedirs(modded_dir, exist_ok=True)
        mod_save_file = os.path.join(modded_dir, "Modded_Save")
        mod_info_file = os.path.join(modded_dir, "SaveGameInfo")

        with open(mod_save_file, "wb") as f:
            f.write(modded_xml)
        with open(mod_info_file, "wb") as f:
            f.write(b'\xef\xbb\xbf<?xml version="1.0" encoding="utf-8"?>\n<Farmer xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:xsd="http://www.w3.org/2001/XMLSchema"><name>ModdedFarmer</name></Farmer>')

        mgr.xbox_wgs_targets = []
        self.assertTrue(mgr.load_save(mod_save_file))
        self.assertEqual(mgr.get_player_data().get("name"), "ModdedFarmer")

        success, msg = mgr.write_save()
        self.assertTrue(success, f"write_save failed for modded save: {msg}")

        # Check that output parses cleanly and retains the mod data node
        parsed = ET.parse(mod_save_file).getroot()
        mod_node = parsed.find("player/{http://smapi.io/mods}ModData")
        self.assertIsNotNone(mod_node, "Modded namespace element {http://smapi.io/mods}ModData must be preserved")
        self.assertEqual(mod_node.text, "smapi_value_123")

    def test_multi_container_wgs_isolation_in_index(self):
        """Xbox WGS test: Ensure updating container A in containers.index does NOT corrupt adjacent container B."""
        import struct
        import uuid

        wgs_base = os.path.join(self.temp_dir, "MockWGS_Multi")
        os.makedirs(wgs_base, exist_ok=True)

        # Setup 2 distinct container UUIDs
        guid_a = "11111111-2222-3333-4444-555555555555"
        guid_b = "99999999-8888-7777-6666-555555555555"
        dir_a_name = uuid.UUID(guid_a).hex.upper()
        dir_b_name = uuid.UUID(guid_b).hex.upper()

        dir_a = os.path.join(wgs_base, dir_a_name)
        dir_b = os.path.join(wgs_base, dir_b_name)
        os.makedirs(dir_a, exist_ok=True)
        os.makedirs(dir_b, exist_ok=True)

        # Create dummy save files in container A and B
        with open(os.path.join(dir_a, "SaveA"), "wb") as f:
            f.write(b"AAA" * 100)
        with open(os.path.join(dir_b, "SaveB"), "wb") as f:
            f.write(b"BBB" * 200)

        # Build containers.index containing entries for both A and B
        u_a_le = uuid.UUID(guid_a).bytes_le
        u_b_le = uuid.UUID(guid_b).bytes_le

        original_b_ft = 1234567890
        original_b_size = 600

        # Layout: [header 32 bytes] + [u_a_le (16)] + [ft (8)] + [0 (8)] + [sz (8)] + [u_b_le (16)] + [ft (8)] + [0 (8)] + [sz (8)]
        idx_data = bytearray(b"\x00" * 32)
        idx_data += u_a_le + struct.pack("<QQQ", 100, 0, 300)
        idx_data += u_b_le + struct.pack("<QQQ", original_b_ft, 0, original_b_size)

        idx_path = os.path.join(wgs_base, "containers.index")
        with open(idx_path, "wb") as f:
            f.write(idx_data)

        # Load and write for character in container A
        mgr = SaveManager(saves_dir=self.temp_dir)
        self.assertTrue(mgr.load_save(self.test_save_file))
        pname = mgr.get_player_data().get("name")

        mgr.xbox_wgs_targets = [{
            "save_path": os.path.join(dir_a, "SaveA"),
            "info_path": None,
            "container_dir": dir_a,
            "farmer_name": pname
        }]

        success, msg = mgr.write_save()
        self.assertTrue(success, f"write_save failed: {msg}")

        # Verify containers.index: container B's record must be completely untouched!
        with open(idx_path, "rb") as f:
            updated_idx = f.read()

        pos_b = updated_idx.find(u_b_le)
        self.assertNotEqual(pos_b, -1, "Container B GUID must still be in containers.index")
        b_ft = struct.unpack("<Q", updated_idx[pos_b + 16 : pos_b + 24])[0]
        b_sz = struct.unpack("<Q", updated_idx[pos_b + 32 : pos_b + 40])[0]
        self.assertEqual(b_ft, original_b_ft, "Container B timestamp must NOT be modified when writing Container A")
        self.assertEqual(b_sz, original_b_size, "Container B file size must NOT be modified when writing Container A")

    def test_wgs_pull_safety_backup_creation(self):
        """Safety test: Ensure pulling a newer WGS container creates a pre-overwrite backup of local save."""
        # Setup local character save
        char_dir = os.path.join(self.temp_dir, "Alice_12345")
        os.makedirs(char_dir, exist_ok=True)
        local_save = os.path.join(char_dir, "Alice_12345")
        with open(local_save, "wb") as f:
            f.write(b'\xef\xbb\xbf<?xml version="1.0" encoding="utf-8"?>\n<SaveGame xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:xsd="http://www.w3.org/2001/XMLSchema"><player><name>Alice</name><money>100</money></player></SaveGame>')

        # Make local save older
        past = time.time() - 500
        os.utime(local_save, (past, past))

        # Setup newer WGS container for Alice
        wgs_dir = os.path.join(self.temp_dir, "WGS_Alice")
        os.makedirs(wgs_dir, exist_ok=True)
        wgs_save = os.path.join(wgs_dir, "Save")
        with open(wgs_save, "wb") as f:
            f.write(b'\xef\xbb\xbf<?xml version="1.0" encoding="utf-8"?>\n<SaveGame xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:xsd="http://www.w3.org/2001/XMLSchema"><player><name>Alice</name><money>999</money></player></SaveGame>')

        mgr = SaveManager(saves_dir=self.temp_dir)
        mgr.xbox_wgs_targets = [{
            "save_path": wgs_save,
            "info_path": None,
            "container_dir": wgs_dir,
            "farmer_name": "Alice"
        }]

        # Loading Alice's save triggers WGS pull
        loaded = mgr.load_save(local_save)
        self.assertTrue(loaded)
        self.assertEqual(mgr.get_player_data().get("money"), 999)

        # Confirm safety backup of original local save exists in MasterMenu_Backups
        backup_dir = os.path.join(char_dir, "MasterMenu_Backups")
        self.assertTrue(os.path.exists(backup_dir), "Safety backup dir must be created before WGS overwrite")
        backups = [f for f in os.listdir(backup_dir) if f.endswith(".bak")]
        self.assertTrue(len(backups) >= 1, "At least one backup file must be created")
        # Verify backup contains the original money (100)
        with open(os.path.join(backup_dir, backups[0]), "rb") as f:
            backup_content = f.read()
        self.assertIn(b"<money>100</money>", backup_content, "Backup must retain pre-overwrite state")

    def test_xml_prolog_comments_and_doctype_tolerance(self):
        """Tolerance test: Ensure XML with comments, processing instructions, and DOCTYPE validates and serializes cleanly."""
        xml_with_prolog = (
            b'\xef\xbb\xbf<?xml version="1.0" encoding="utf-8"?>\n'
            b'<!-- Generated by SMAPI Modding Toolkit -->\n'
            b'<?xml-stylesheet type="text/xsl" href="save.xsl"?>\n'
            b'<!DOCTYPE SaveGame>\n'
            b'<SaveGame xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:xsd="http://www.w3.org/2001/XMLSchema">\n'
            b'  <player><name>PrologHero</name></player>\n'
            b'</SaveGame>'
        )

        mgr = SaveManager(saves_dir=self.temp_dir)
        valid, err = mgr._validate_xml_bytes(xml_with_prolog)
        self.assertTrue(valid, f"Validation failed on valid XML prolog: {err}")

        parsed_root = ET.fromstring(xml_with_prolog)
        serialized = mgr._serialize_xml(parsed_root)
        valid_ser, err_ser = mgr._validate_xml_bytes(serialized)
        self.assertTrue(valid_ser, f"Serialized XML failed validation: {err_ser}")

    def test_corrupt_namespace_uri_normalization(self):
        """Normalization test: Ensure malformed or incorrect xmlns:xsi and xmlns:xsd URIs are normalized to standard W3C URIs."""
        mgr = SaveManager(saves_dir=self.temp_dir)
        corrupt_uri_xml = (
            b'<SaveGame xmlns:xsi="http://wrong.domain/schema" xmlns:xsd="http://bad.domain/xsd">\n'
            b'  <player><name>NormalHero</name></player>\n'
            b'</SaveGame>'
        )

        root = ET.fromstring(corrupt_uri_xml)
        serialized = mgr._serialize_xml(root)
        valid, err = mgr._validate_xml_bytes(serialized)
        self.assertTrue(valid, f"Normalized XML failed validation: {err}")
        self.assertIn(b'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"', serialized)
        self.assertIn(b'xmlns:xsd="http://www.w3.org/2001/XMLSchema"', serialized)
        self.assertNotIn(b'http://wrong.domain', serialized)
        self.assertNotIn(b'http://bad.domain', serialized)

    def test_missing_savegame_info_creation_and_synchronization(self):
        """Resilience test: If SaveGameInfo is missing from disk, write_save must synthesize it cleanly with zero duplicate attributes."""
        isolated_dir = os.path.join(self.temp_dir, "NoInfo_999")
        os.makedirs(isolated_dir, exist_ok=True)
        save_file = os.path.join(isolated_dir, "NoInfo_999")
        info_file = os.path.join(isolated_dir, "SaveGameInfo")

        with open(save_file, "wb") as f:
            f.write(b'\xef\xbb\xbf<?xml version="1.0" encoding="utf-8"?>\n<SaveGame xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:xsd="http://www.w3.org/2001/XMLSchema"><player><name>SoloHero</name><money>500</money></player></SaveGame>')

        # Confirm SaveGameInfo does NOT exist initially
        self.assertFalse(os.path.exists(info_file))

        mgr = SaveManager(saves_dir=self.temp_dir)
        mgr.xbox_wgs_targets = []
        self.assertTrue(mgr.load_save(save_file))
        mgr.set_player_data({"money": 123456})

        success, msg = mgr.write_save()
        self.assertTrue(success, f"write_save failed: {msg}")

        # Confirm SaveGameInfo was synthesized and has 0 duplicate attributes
        self.assertTrue(os.path.exists(info_file), "SaveGameInfo must be synthesized on write_save")
        self._check_root_attributes(info_file, "Farmer")
        info_parsed = ET.parse(info_file)
        self.assertEqual(info_parsed.getroot().find("money").text, "123456")

    def test_parse_xml_with_angle_bracket_comments_and_duplicate_attributes(self):
        """Adversarial test: Ensure _parse_xml_file recovers corrupted saves with duplicate attributes even when comments contain XML tags."""
        corrupt_comment_dir = os.path.join(self.temp_dir, "CommentCorrupt_123")
        os.makedirs(corrupt_comment_dir, exist_ok=True)
        corrupt_file = os.path.join(corrupt_comment_dir, "CommentCorrupt_123")
        corrupt_info = os.path.join(corrupt_comment_dir, "SaveGameInfo")

        corrupt_content = (
            b'\xef\xbb\xbf<?xml version="1.0" encoding="utf-8"?>\n'
            b'<!-- Save modified by external tool: <Config version="1.0" status="active"> -->\n'
            b'<SaveGame xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
            b'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
            b'xmlns:xsd="http://www.w3.org/2001/XMLSchema">\n'
            b'  <player><name>CommentHero</name><money>5555</money></player>\n'
            b'</SaveGame>'
        )
        with open(corrupt_file, "wb") as f:
            f.write(corrupt_content)
        with open(corrupt_info, "wb") as f:
            f.write(b'\xef\xbb\xbf<?xml version="1.0" encoding="utf-8"?>\n<Farmer xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:xsd="http://www.w3.org/2001/XMLSchema"><name>CommentHero</name></Farmer>')

        mgr = SaveManager(saves_dir=self.temp_dir)
        mgr.xbox_wgs_targets = []
        loaded = mgr.load_save(corrupt_file)
        self.assertTrue(loaded, "Must recover corrupted save despite tags inside comments")
        self.assertEqual(mgr.get_player_data().get("name"), "CommentHero")

        # Modifying and writing must produce valid XML without duplicate attributes
        mgr.set_player_data({"money": 6666})
        success, msg = mgr.write_save()
        self.assertTrue(success, f"write_save failed: {msg}")
        self._check_root_attributes(corrupt_file, "SaveGame")

    def test_validate_xml_bytes_redos_immunity(self):
        """Security test: Ensure _validate_xml_bytes executes in sub-millisecond time without catastrophic backtracking."""
        mgr = SaveManager(saves_dir=self.temp_dir)

        # 500 whitespace characters followed by invalid tag
        malformed_bytes = b'\xef\xbb\xbf<?xml version="1.0"?>' + b' ' * 500 + b'InvalidRootTag'
        t0 = time.time()
        valid, err = mgr._validate_xml_bytes(malformed_bytes)
        elapsed = time.time() - t0

        self.assertFalse(valid, "Malformed XML must be rejected")
        self.assertLess(elapsed, 0.1, f"Validation took {elapsed:.4f}s; potential catastrophic backtracking detected!")

    def test_root_custom_namespace_preservation_in_serialize(self):
        """Preservation test: Ensure custom root XML namespace declarations in root_elem.attrib are preserved in serialized output."""
        mgr = SaveManager(saves_dir=self.temp_dir)
        root = ET.Element("SaveGame")
        root.attrib["xmlns:custom"] = "http://example.com/custommod"
        root.attrib["gameVersion"] = "1.6.15"
        player = ET.SubElement(root, "player")
        name = ET.SubElement(player, "name")
        name.text = "CustomNsHero"

        serialized = mgr._serialize_xml(root)
        valid, err = mgr._validate_xml_bytes(serialized)
        self.assertTrue(valid, f"Serialized XML with custom namespace failed validation: {err}")
        self.assertIn(b'xmlns:custom="http://example.com/custommod"', serialized)
        self.assertIn(b'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"', serialized)
        self.assertIn(b'xmlns:xsd="http://www.w3.org/2001/XMLSchema"', serialized)

    def test_multi_container_wgs_unindexed_guid_does_not_corrupt_tail(self):
        """Xbox WGS test: Ensure a container with a valid GUID that is not in containers.index does NOT corrupt the tail container entry."""
        import struct
        import uuid

        wgs_base = os.path.join(self.temp_dir, "MockWGS_Unindexed")
        os.makedirs(wgs_base, exist_ok=True)

        guid_existing = "44444444-4444-4444-4444-444444444444"
        guid_unindexed = "77777777-7777-7777-7777-777777777777"
        dir_existing_name = uuid.UUID(guid_existing).hex.upper()
        dir_unindexed_name = uuid.UUID(guid_unindexed).hex.upper()

        dir_unindexed = os.path.join(wgs_base, dir_unindexed_name)
        os.makedirs(dir_unindexed, exist_ok=True)
        with open(os.path.join(dir_unindexed, "SaveData"), "wb") as f:
            f.write(b"XYZ" * 100)

        # Index only has existing GUID
        u_exist_le = uuid.UUID(guid_existing).bytes_le
        orig_ft = 987654321
        orig_sz = 1234

        idx_data = bytearray(b"\x00" * 32)
        idx_data += u_exist_le + struct.pack("<QQQ", orig_ft, 0, orig_sz)
        idx_path = os.path.join(wgs_base, "containers.index")
        with open(idx_path, "wb") as f:
            f.write(idx_data)

        mgr = SaveManager(saves_dir=self.temp_dir)
        self.assertTrue(mgr.load_save(self.test_save_file))
        pname = mgr.get_player_data().get("name")

        mgr.xbox_wgs_targets = [{
            "save_path": os.path.join(dir_unindexed, "SaveData"),
            "info_path": None,
            "container_dir": dir_unindexed,
            "farmer_name": pname
        }]

        success, msg = mgr.write_save()
        self.assertTrue(success, f"write_save failed: {msg}")

        # Confirm existing GUID entry at the end was NOT corrupted
        with open(idx_path, "rb") as f:
            updated_idx = f.read()

        tail_ft = struct.unpack("<Q", updated_idx[-24:-16])[0]
        tail_sz = struct.unpack("<Q", updated_idx[-8:])[0]
        self.assertEqual(tail_ft, orig_ft, "Tail container timestamp must NOT be corrupted by unindexed GUID sync")
        self.assertEqual(tail_sz, orig_sz, "Tail container size must NOT be corrupted by unindexed GUID sync")

    def test_wgs_pull_atomic_rejection_on_corrupt_companion(self):
        """Safety test: If WGS companion SaveGameInfo is corrupt XML, load_save must abort pull without corrupting local save."""
        char_dir = os.path.join(self.temp_dir, "CloudPullHero_111")
        os.makedirs(char_dir, exist_ok=True)
        local_save = os.path.join(char_dir, "CloudPullHero_111")
        local_info = os.path.join(char_dir, "SaveGameInfo")

        orig_local_xml = b'\xef\xbb\xbf<?xml version="1.0" encoding="utf-8"?>\n<SaveGame xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:xsd="http://www.w3.org/2001/XMLSchema"><player><name>CloudPullHero</name><money>1111</money></player></SaveGame>'
        orig_info_xml = b'\xef\xbb\xbf<?xml version="1.0" encoding="utf-8"?>\n<Farmer xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:xsd="http://www.w3.org/2001/XMLSchema"><name>CloudPullHero</name></Farmer>'
        with open(local_save, "wb") as f:
            f.write(orig_local_xml)
        with open(local_info, "wb") as f:
            f.write(orig_info_xml)

        past = time.time() - 500
        os.utime(local_save, (past, past))
        os.utime(local_info, (past, past))

        # WGS container with newer SaveData, but totally malformed SaveGameInfo
        wgs_dir = os.path.join(self.temp_dir, "WGS_CorruptCompanion")
        os.makedirs(wgs_dir, exist_ok=True)
        wgs_save = os.path.join(wgs_dir, "WGS_Save")
        wgs_info = os.path.join(wgs_dir, "WGS_Info")
        with open(wgs_save, "wb") as f:
            f.write(b'\xef\xbb\xbf<?xml version="1.0" encoding="utf-8"?>\n<SaveGame xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xmlns:xsd="http://www.w3.org/2001/XMLSchema"><player><name>CloudPullHero</name><money>9999</money></player></SaveGame>')
        with open(wgs_info, "wb") as f:
            f.write(b'<<<THIS IS TOTALLY CORRUPTED AND UNPARSABLE XML>>>')

        mgr = SaveManager(saves_dir=self.temp_dir)
        mgr.xbox_wgs_targets = [{
            "save_path": wgs_save,
            "info_path": wgs_info,
            "container_dir": wgs_dir,
            "farmer_name": "CloudPullHero"
        }]

        loaded = mgr.load_save(local_save)
        self.assertTrue(loaded)
        # Because companion was corrupt, pull must be aborted, preserving local money 1111
        self.assertEqual(mgr.get_player_data().get("money"), 1111)
        with open(local_save, "rb") as f:
            self.assertEqual(f.read(), orig_local_xml, "Local save must NOT be overwritten when cloud companion is corrupt")


if __name__ == "__main__":
    unittest.main()
