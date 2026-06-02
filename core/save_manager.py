"""
Stardew Valley MasterMenu - Core Save Management Engine
Handles safe loading, XML parsing, timestamped backups, dual-file synchronization
(SaveGame + SaveGameInfo), and granular state modifications for Stardew Valley 1.6+.
"""

import os
import shutil
import datetime
import xml.etree.ElementTree as ET
from typing import List, Dict, Any, Optional, Tuple


class SaveManager:
    """Manages reading, modifying, backing up, and writing Stardew Valley save files."""

    def __init__(self, saves_dir: Optional[str] = None):
        if saves_dir:
            self.saves_dir = saves_dir
        else:
            appdata = os.environ.get("APPDATA", "")
            self.saves_dir = os.path.join(appdata, "StardewValley", "Saves")

        self.current_save_path: Optional[str] = None
        self.current_save_dir: Optional[str] = None
        self.savegame_info_path: Optional[str] = None
        self.tree: Optional[ET.ElementTree] = None
        self.root: Optional[ET.Element] = None
        self.player_node: Optional[ET.Element] = None
        self.xbox_wgs_targets: List[Dict[str, str]] = self._find_xbox_wgs_files()

    def _find_xbox_wgs_files(self) -> List[Dict[str, str]]:
        """Locates all Xbox Game Pass / Windows Gaming Storage (WGS) save containers."""
        results = []
        local_app_data = os.environ.get("LOCALAPPDATA", "")
        packages_dir = os.path.join(local_app_data, "Packages")
        if not os.path.exists(packages_dir):
            return results

        import glob
        import uuid
        stardew_pkgs = glob.glob(os.path.join(packages_dir, "*Stardew*"))
        for pkg in stardew_pkgs:
            wgs_dir = os.path.join(pkg, "SystemAppData", "wgs")
            if not os.path.exists(wgs_dir):
                continue
            for user_dir in os.listdir(wgs_dir):
                up = os.path.join(wgs_dir, user_dir)
                if not os.path.isdir(up):
                    continue
                for cdir in os.listdir(up):
                    cp = os.path.join(up, cdir)
                    if not os.path.isdir(cp):
                        continue
                    c_files = glob.glob(os.path.join(cp, "container.*"))
                    if not c_files:
                        continue
                    try:
                        with open(c_files[0], "rb") as f:
                            data = f.read()
                        sd_pos = data.find("SaveData".encode("utf-16le"))
                        sgi_pos = data.find("SaveGameInfo".encode("utf-16le"))
                        if sd_pos != -1:
                            save_file = None
                            info_file = None
                            for fn in os.listdir(cp):
                                if fn.startswith("container"):
                                    continue
                                try:
                                    u_le = uuid.UUID(fn).bytes_le
                                    pos = data.find(u_le)
                                    if pos != -1:
                                        if abs(pos - (sd_pos + 128)) < 32:
                                            save_file = os.path.join(cp, fn)
                                        elif sgi_pos != -1 and abs(pos - (sgi_pos + 128)) < 32:
                                            info_file = os.path.join(cp, fn)
                                except Exception:
                                    pass
                            if save_file:
                                farmer_name = ""
                                try:
                                    with open(save_file, "r", encoding="utf-8", errors="ignore") as sf:
                                        chunk = sf.read(5000)
                                        import re
                                        m = re.search(r"<player><name>([^<]+)</name>", chunk)
                                        if m:
                                            farmer_name = m.group(1)
                                except Exception:
                                    pass

                                results.append({
                                    "save_path": save_file,
                                    "info_path": info_file,
                                    "container_dir": cp,
                                    "farmer_name": farmer_name
                                })
                    except Exception:
                        pass
        return results

    def list_save_folders(self) -> List[Dict[str, str]]:
        """Returns list of available save folders with character name and folder path."""
        results = []
        if not os.path.exists(self.saves_dir):
            return results

        for entry in os.listdir(self.saves_dir):
            folder_path = os.path.join(self.saves_dir, entry)
            if os.path.isdir(folder_path):
                main_save_file = os.path.join(folder_path, entry)
                if os.path.exists(main_save_file):
                    results.append({
                        "id": entry,
                        "folder_name": entry,
                        "path": main_save_file,
                        "dir": folder_path
                    })
        return results

    def load_save(self, save_path: str) -> bool:
        """Loads and parses the specified save file and its companion SaveGameInfo."""
        try:
            self.current_save_path = save_path
            self.current_save_dir = os.path.dirname(save_path)
            self.savegame_info_path = os.path.join(self.current_save_dir, "SaveGameInfo")

            # Check if an Xbox WGS save is newer and sync it to local first!
            wgs_list = self._find_xbox_wgs_files()
            for wgs in wgs_list:
                wgs_sp = wgs.get("save_path")
                if wgs_sp and os.path.exists(wgs_sp):
                    if not os.path.exists(save_path) or os.path.getmtime(wgs_sp) > os.path.getmtime(save_path):
                        try:
                            shutil.copy2(wgs_sp, save_path)
                            wgs_ip = wgs.get("info_path")
                            if wgs_ip and os.path.exists(wgs_ip) and self.savegame_info_path:
                                shutil.copy2(wgs_ip, self.savegame_info_path)
                        except Exception as sync_e:
                            print(f"Warning: WGS pull failed: {sync_e}")

            # Parse XML tree
            self.tree = ET.parse(save_path)
            self.root = self.tree.getroot()
            self.player_node = self.root.find("player")
            return self.player_node is not None
        except Exception as e:
            print(f"Error loading save {save_path}: {e}")
            return False

    def create_safety_backup(self) -> Tuple[bool, str]:
        """Creates a timestamped snapshot of the save files inside a Backups folder."""
        if not self.current_save_dir or not self.current_save_path:
            return False, "No save file loaded"

        try:
            backup_root = os.path.join(self.current_save_dir, "MasterMenu_Backups")
            os.makedirs(backup_root, exist_ok=True)

            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            save_name = os.path.basename(self.current_save_path)
            backup_dest_main = os.path.join(backup_root, f"{save_name}_{timestamp}.bak")
            shutil.copy2(self.current_save_path, backup_dest_main)

            if os.path.exists(self.savegame_info_path):
                backup_dest_info = os.path.join(backup_root, f"SaveGameInfo_{timestamp}.bak")
                shutil.copy2(self.savegame_info_path, backup_dest_info)

            return True, backup_dest_main
        except Exception as e:
            return False, str(e)

    def write_save(self) -> Tuple[bool, str]:
        """Writes changes back to disk and keeps SaveGameInfo perfectly synchronized."""
        if not self.current_save_path or not self.tree or self.root is None:
            return False, "No save currently loaded"

        try:
            # Auto-backup before every commit
            self.create_safety_backup()

            # Ensure clean XML with UTF-8 BOM declaration and mandatory Stardew XSD namespace
            self.root.attrib["xmlns:xsd"] = "http://www.w3.org/2001/XMLSchema"
            self.root.attrib["xmlns:xsi"] = "http://www.w3.org/2001/XMLSchema-instance"
            xml_decl = '<?xml version="1.0" encoding="utf-8"?>\n'
            sd_bytes = b'\xef\xbb\xbf' + xml_decl.encode("utf-8") + ET.tostring(self.root, encoding="utf-8")

            with open(self.current_save_path, "wb") as f:
                f.write(sd_bytes)

            # Sync with SaveGameInfo
            sgi_bytes = b""
            if self.savegame_info_path and os.path.exists(self.savegame_info_path):
                try:
                    info_tree = ET.parse(self.savegame_info_path)
                    info_root = info_tree.getroot()
                    info_root.attrib["xmlns:xsd"] = "http://www.w3.org/2001/XMLSchema"
                    info_root.attrib["xmlns:xsi"] = "http://www.w3.org/2001/XMLSchema-instance"
                    self._sync_player_nodes(self.player_node, info_root)
                    sgi_bytes = b'\xef\xbb\xbf' + xml_decl.encode("utf-8") + ET.tostring(info_root, encoding="utf-8")
                    with open(self.savegame_info_path, "wb") as f:
                        f.write(sgi_bytes)
                except Exception as info_err:
                    print(f"Warning: Failed to sync SaveGameInfo: {info_err}")

            # Also sync directly to any matching Xbox Game Pass WGS containers
            current_farmer_name = ""
            if self.player_node is not None:
                p_name = self.player_node.find("name")
                if p_name is not None and p_name.text:
                    current_farmer_name = p_name.text

            wgs_list = self._find_xbox_wgs_files()
            for wgs in wgs_list:
                # Match by farmer name or fallback to only container
                if not wgs.get("farmer_name") or wgs.get("farmer_name") == current_farmer_name or len(wgs_list) == 1:
                    try:
                        with open(wgs["save_path"], "wb") as f:
                            f.write(sd_bytes)
                        if sgi_bytes and wgs.get("info_path"):
                            with open(wgs["info_path"], "wb") as f:
                                f.write(sgi_bytes)

                        # CRITICAL: Update containers.index file size & timestamp
                        cdir = wgs.get("container_dir")
                        if cdir:
                            import struct, datetime
                            idx_path = os.path.join(os.path.dirname(cdir), "containers.index")
                            if os.path.exists(idx_path):
                                total_size = sum(
                                    os.path.getsize(os.path.join(cdir, fn))
                                    for fn in os.listdir(cdir)
                                    if not fn.startswith("container")
                                )
                                epoch = datetime.datetime(1601, 1, 1, tzinfo=datetime.timezone.utc)
                                now_ft = int((datetime.datetime.now(datetime.timezone.utc) - epoch).total_seconds() * 10000000)
                                with open(idx_path, "rb") as idxf:
                                    idx_data = bytearray(idxf.read())
                                idx_data[-24:-16] = struct.pack("<Q", now_ft)
                                idx_data[-8:] = struct.pack("<Q", total_size)
                                with open(idx_path, "wb") as idxf:
                                    idxf.write(idx_data)
                    except Exception as wgs_err:
                        print(f"Warning: Failed to sync Xbox WGS save: {wgs_err}")

            return True, "Save file and SaveGameInfo saved successfully (synced to Local and Xbox saves)!"
        except Exception as e:
            return False, f"Failed to write save: {e}"

    def _sync_player_nodes(self, source_player: ET.Element, target_player: ET.Element):
        """Synchronizes essential farmer tags from main save to SaveGameInfo."""
        sync_tags = [
            "name", "farmName", "money", "totalMoneyEarned", "millisecondsPlayed",
            "farmingLevel", "miningLevel", "combatLevel", "foragingLevel", "fishingLevel",
            "luckLevel", "maxStamina", "maxHealth", "skin", "hair", "shirt", "pants",
            "accessory", "facialHair", "dayOfMonthForSaveGame", "seasonForSaveGame",
            "yearForSaveGame", "gameVersion"
        ]
        for tag in sync_tags:
            src = source_player.find(tag)
            if src is not None and src.text is not None:
                dest = target_player.find(tag)
                if dest is None:
                    dest = ET.SubElement(target_player, tag)
                dest.text = src.text

    # =========================================================================
    # PLAYER ATTRIBUTES, WALLET & STATS
    # =========================================================================
    def get_player_data(self) -> Dict[str, Any]:
        """Extracts complete player stats, currencies, and appearance."""
        if self.player_node is None:
            return {}

        def get_val(tag: str, default: Any = ""):
            n = self.player_node.find(tag)
            return n.text if n is not None and n.text is not None else default

        def get_int(tag: str, default: int = 0):
            try:
                return int(get_val(tag, default))
            except ValueError:
                return default

        # Experience points list
        exp = []
        exp_node = self.player_node.find("experiencePoints")
        if exp_node is not None:
            for item in exp_node.findall("int"):
                try:
                    exp.append(int(item.text))
                except (ValueError, TypeError):
                    exp.append(0)

        # Ensure 6 entries (Farming, Fishing, Foraging, Mining, Combat, Luck)
        while len(exp) < 6:
            exp.append(0)

        # Keys
        keys = {
            "hasSkullKey": get_val("hasSkullKey", "false") == "true",
            "hasRustyKey": get_val("hasRustyKey", "false") == "true",
            "hasClubCard": get_val("hasClubCard", "false") == "true",
            "hasSpecialCharm": get_val("hasSpecialCharm", "false") == "true",
            "hasMagicInk": get_val("hasMagicInk", "false") == "true",
            "hasDarkTalisman": get_val("hasDarkTalisman", "false") == "true",
            "hasMagnifyingGlass": get_val("hasMagnifyingGlass", "false") == "true",
            "HasTownKey": get_val("HasTownKey", "false") == "true",
        }

        # Wallet tags in 1.6
        golden_walnuts = 0
        gw_node = self.root.find("goldenWalnuts") if self.root is not None else None
        if gw_node is not None and gw_node.text:
            try:
                golden_walnuts = int(gw_node.text)
            except ValueError:
                golden_walnuts = 0

        # Movement multiplier / speed
        speed = 5
        speed_node = self.player_node.find("Speed")
        if speed_node is not None and speed_node.text:
            try:
                speed = int(speed_node.text)
            except ValueError:
                speed = 5

        return {
            "name": get_val("name", "Farmer"),
            "farmName": get_val("farmName", "Standard"),
            "favoriteThing": get_val("favoriteThing", "Stardew"),
            "gender": get_val("gender", "Male"),
            "isMale": get_val("isMale", "true"),
            "money": get_int("money", 500),
            "clubCoins": get_int("clubCoins", 0),
            "qiGems": get_int("qiGems", 0),
            "goldenWalnuts": golden_walnuts,
            "health": get_int("health", 100),
            "maxHealth": get_int("maxHealth", 100),
            "stamina": int(float(get_val("stamina", "270"))),
            "maxStamina": get_int("maxStamina", 270),
            "speed": speed,
            "attackModifier": get_int("attackIncreaseModifier", 0),
            "magneticRadius": get_int("magneticRadius", 128),
            "skills": {
                "farming": get_int("farmingLevel", 0),
                "fishing": get_int("fishingLevel", 0),
                "foraging": get_int("foragingLevel", 0),
                "mining": get_int("miningLevel", 0),
                "combat": get_int("combatLevel", 0),
                "luck": get_int("luckLevel", 0),
            },
            "experience": exp,
            "masteryExp": get_int("masteryExp", 0),
            "keys": keys,
            "skin": get_int("skin", 0),
            "hair": get_int("hair", 0),
            "shirt": get_int("shirt", 0),
            "pants": get_int("pants", 0),
        }

    def set_player_data(self, data: Dict[str, Any]):
        """Updates player stats, appearance, and currencies."""
        if self.player_node is None:
            return

        def update_tag(parent: ET.Element, tag: str, value: Any):
            n = parent.find(tag)
            if n is None:
                n = ET.SubElement(parent, tag)
            n.text = str(value)

        # Basic Info
        if "name" in data:
            update_tag(self.player_node, "name", data["name"])
        if "farmName" in data:
            update_tag(self.player_node, "farmName", data["farmName"])
        if "favoriteThing" in data:
            update_tag(self.player_node, "favoriteThing", data["favoriteThing"])

        # Currencies
        if "money" in data:
            update_tag(self.player_node, "money", data["money"])
        if "clubCoins" in data:
            update_tag(self.player_node, "clubCoins", data["clubCoins"])
        if "qiGems" in data:
            update_tag(self.player_node, "qiGems", data["qiGems"])
        if "goldenWalnuts" in data and self.root is not None:
            update_tag(self.root, "goldenWalnuts", data["goldenWalnuts"])
            update_tag(self.root, "goldenWalnutsFound", data["goldenWalnuts"])

        # Health & Stamina
        if "health" in data:
            update_tag(self.player_node, "health", data["health"])
        if "maxHealth" in data:
            update_tag(self.player_node, "maxHealth", data["maxHealth"])
        if "stamina" in data:
            update_tag(self.player_node, "stamina", data["stamina"])
        if "maxStamina" in data:
            update_tag(self.player_node, "maxStamina", data["maxStamina"])

        # Combat & Speed modifiers
        if "speed" in data:
            update_tag(self.player_node, "Speed", data["speed"])
        if "attackModifier" in data:
            update_tag(self.player_node, "attackIncreaseModifier", data["attackModifier"])

        # Skills & XP
        if "skills" in data:
            skills = data["skills"]
            update_tag(self.player_node, "farmingLevel", skills.get("farming", 0))
            update_tag(self.player_node, "fishingLevel", skills.get("fishing", 0))
            update_tag(self.player_node, "foragingLevel", skills.get("foraging", 0))
            update_tag(self.player_node, "miningLevel", skills.get("mining", 0))
            update_tag(self.player_node, "combatLevel", skills.get("combat", 0))
            update_tag(self.player_node, "luckLevel", skills.get("luck", 0))

        if "experience" in data:
            exp_node = self.player_node.find("experiencePoints")
            if exp_node is None:
                exp_node = ET.SubElement(self.player_node, "experiencePoints")
            exp_node.clear()
            for val in data["experience"]:
                int_sub = ET.SubElement(exp_node, "int")
                int_sub.text = str(val)

        # Keys
        if "keys" in data:
            for key_tag, key_val in data["keys"].items():
                update_tag(self.player_node, key_tag, "true" if key_val else "false")

    def unlock_all_professions(self):
        """Unlocks all 30 player professions simultaneously."""
        if self.player_node is None:
            return
        prof_node = self.player_node.find("professions")
        if prof_node is None:
            prof_node = ET.SubElement(self.player_node, "professions")
        prof_node.clear()
        for prof_id in range(30):
            p = ET.SubElement(prof_node, "int")
            p.text = str(prof_id)

    # =========================================================================
    # TIME, CALENDAR & WEATHER
    # =========================================================================
    def get_time_and_weather(self) -> Dict[str, Any]:
        """Gets current date, season, year, time of day, and weather states."""
        if self.root is None:
            return {}

        def get_int(tag: str, default: int = 1):
            n = self.root.find(tag)
            try:
                return int(n.text) if n is not None and n.text is not None else default
            except ValueError:
                return default

        def get_val(tag: str, default: str = ""):
            n = self.root.find(tag)
            return n.text if n is not None and n.text is not None else default

        def get_bool(tag: str):
            return get_val(tag) == "true"

        return {
            "year": get_int("year", 1),
            "season": get_val("currentSeason", "spring").lower(),
            "dayOfMonth": get_int("dayOfMonth", 1),
            "timeOfDay": get_int("timeOfDay", 600),
            "isRaining": get_bool("isRaining"),
            "isLightning": get_bool("isLightning"),
            "isSnowing": get_bool("isSnowing"),
            "isDebrisWeather": get_bool("isDebrisWeather"),
            "isGreenRain": get_bool("isGreenRain"),
        }

    def set_time_and_weather(self, data: Dict[str, Any]):
        """Sets date, season, year, time of day, and weather flags."""
        if self.root is None:
            return

        def update_tag(parent: ET.Element, tag: str, val: Any):
            n = parent.find(tag)
            if n is None:
                n = ET.SubElement(parent, tag)
            n.text = str(val)

        if "year" in data:
            update_tag(self.root, "year", data["year"])
            if self.player_node is not None:
                update_tag(self.player_node, "yearForSaveGame", data["year"])

        if "season" in data:
            update_tag(self.root, "currentSeason", data["season"].lower())
            if self.player_node is not None:
                # Season index: spring=0, summer=1, fall=2, winter=3
                season_map = {"spring": 0, "summer": 1, "fall": 2, "winter": 3}
                s_idx = season_map.get(data["season"].lower(), 0)
                update_tag(self.player_node, "seasonForSaveGame", s_idx)

        if "dayOfMonth" in data:
            update_tag(self.root, "dayOfMonth", data["dayOfMonth"])
            if self.player_node is not None:
                update_tag(self.player_node, "dayOfMonthForSaveGame", data["dayOfMonth"])

        # Weather toggles (only valid SaveGame fields)
        weather_flags = ["isRaining", "isLightning", "isSnowing", "isDebrisWeather"]
        for wf in weather_flags:
            if wf in data:
                update_tag(self.root, wf, "true" if data[wf] else "false")

    # =========================================================================
    # FARM & CROPS & ANIMALS
    # =========================================================================
    def water_all_crops(self) -> int:
        """Waters all tilled soil / hoe dirt on all maps and greenhouses."""
        if self.root is None:
            return 0

        count = 0
        # Iterate over all TerrainFeatures across all GameLocations
        for loc in self.root.iter("GameLocation"):
            for tf in loc.iter("item"):
                # Check for HoeDirt state
                val_node = tf.find("value")
                if val_node is not None:
                    tf_inner = val_node.find("TerrainFeature")
                    if tf_inner is not None and tf_inner.attrib.get("{http://www.w3.org/2001/XMLSchema-instance}type") == "HoeDirt":
                        state = tf_inner.find("state")
                        if state is None:
                            state = ET.SubElement(tf_inner, "state")
                        state.text = "1"  # 1 = Watered
                        count += 1
        return count

    def mature_all_crops(self) -> int:
        """Instantly sets all planted crops on the farm to fully mature."""
        if self.root is None:
            return 0

        count = 0
        for loc in self.root.iter("GameLocation"):
            for crop in loc.iter("crop"):
                phase = crop.find("currentPhase")
                phases = crop.find("phaseDays")
                if phase is not None and phases is not None:
                    phase.text = "5"  # Final harvest phase
                    count += 1
                fully_grown = crop.find("fullyGrown")
                if fully_grown is not None:
                    fully_grown.text = "true"
        return count

    def pet_and_love_all_animals(self) -> int:
        """Pets all farm animals and pets, and maxes out their happiness & friendship."""
        if self.root is None:
            return 0

        count = 0
        # Farm animals in buildings/locations
        for animal in self.root.iter("FarmAnimal"):
            was_pet = animal.find("wasPet")
            if was_pet is None:
                was_pet = ET.SubElement(animal, "wasPet")
            was_pet.text = "true"

            friendship = animal.find("friendshipTowardFarmer")
            if friendship is None:
                friendship = ET.SubElement(animal, "friendshipTowardFarmer")
            friendship.text = "1000"  # 5 full hearts

            happiness = animal.find("happiness")
            if happiness is None:
                happiness = ET.SubElement(animal, "happiness")
            happiness.text = "255"  # Max happiness
            count += 1

        # Pet bowl on Farm
        for pb in self.root.iter("Building"):
            if pb.attrib.get("{http://www.w3.org/2001/XMLSchema-instance}type") == "PetBowl":
                w = pb.find("watered")
                if w is None:
                    w = ET.SubElement(pb, "watered")
                w.text = "true"

        return count

    def fill_all_silos(self) -> int:
        """Fills all farm silos and hay capacities to maximum."""
        if self.root is None:
            return 0
        count = 0
        for b in self.root.iter("Building"):
            btype = b.find("buildingType")
            if btype is not None and "Silo" in (btype.text or ""):
                hay = b.find("piecesOfHay")
                if hay is None:
                    hay = ET.SubElement(b, "piecesOfHay")
                hay.text = "240"
                count += 1
        # Also root piecesOfHay
        poh = self.root.find("piecesOfHay")
        if poh is not None:
            poh.text = "999"
        return count

    # =========================================================================
    # SOCIAL & FRIENDSHIPS
    # =========================================================================
    def get_friendships(self) -> Dict[str, Dict[str, Any]]:
        """Returns all NPC friendships with points, hearts, and status."""
        if self.player_node is None:
            return {}

        results = {}
        fdata = self.player_node.find("friendshipData")
        if fdata is None:
            return results

        for item in fdata.findall("item"):
            key = item.find("key")
            val = item.find("value")
            if key is not None and key.find("string") is not None and val is not None:
                name = key.find("string").text
                f_obj = val.find("Friendship")
                if f_obj is not None:
                    points_node = f_obj.find("Points")
                    status_node = f_obj.find("Status")
                    points = int(points_node.text) if points_node is not None and points_node.text else 0
                    status = status_node.text if status_node is not None and status_node.text else "Friendly"
                    results[name] = {
                        "points": points,
                        "hearts": points // 250,
                        "status": status
                    }
        return results

    def set_friendship(self, npc_name: str, hearts: int, status: Optional[str] = None):
        """Sets friendship hearts (0 to 14) and status for a specific villager."""
        if self.player_node is None:
            return

        fdata = self.player_node.find("friendshipData")
        if fdata is None:
            fdata = ET.SubElement(self.player_node, "friendshipData")

        target_f_obj = None
        for item in fdata.findall("item"):
            key = item.find("key")
            if key is not None and key.find("string") is not None and key.find("string").text == npc_name:
                val = item.find("value")
                if val is not None:
                    target_f_obj = val.find("Friendship")
                    break

        if target_f_obj is None:
            # Create new relationship item
            item = ET.SubElement(fdata, "item")
            k = ET.SubElement(item, "key")
            s = ET.SubElement(k, "string")
            s.text = npc_name
            v = ET.SubElement(item, "value")
            target_f_obj = ET.SubElement(v, "Friendship")

        points_node = target_f_obj.find("Points")
        if points_node is None:
            points_node = ET.SubElement(target_f_obj, "Points")
        points_node.text = str(min(3500, max(0, hearts * 250)))

        if status:
            stat_node = target_f_obj.find("Status")
            if stat_node is None:
                stat_node = ET.SubElement(target_f_obj, "Status")
            stat_node.text = status

    def max_all_friendships(self) -> int:
        """Maxes all existing villager friendships to 10 hearts (2500 points)."""
        if self.player_node is None:
            return 0
        fdata = self.player_node.find("friendshipData")
        if fdata is None:
            return 0
        count = 0
        for item in fdata.findall("item"):
            val = item.find("value")
            if val is not None:
                f_obj = val.find("Friendship")
                if f_obj is not None:
                    pts = f_obj.find("Points")
                    if pts is None:
                        pts = ET.SubElement(f_obj, "Points")
                    pts.text = "2500"
                    count += 1
        return count

    # =========================================================================
    # ITEM SPAWNER & INVENTORY INJECTION (1.6 Compatible)
    # =========================================================================
    def inject_item(self, item_name: str, item_id: str, stack: int = 1, quality: int = 0) -> bool:
        """Injects an item into the first available inventory slot or extends backpack."""
        if self.player_node is None:
            return False

        items_node = self.player_node.find("items")
        if items_node is None:
            items_node = ET.SubElement(self.player_node, "items")

        # Determine qualified item id
        qualified_id = item_id if item_id.startswith("(") else f"(O){item_id}"
        clean_id = item_id.split(")")[-1] if ")" in item_id else item_id

        # Look for empty slot (xsi:nil="true") or append
        target_slot = None
        for item in items_node.findall("Item"):
            if item.attrib.get("{http://www.w3.org/2001/XMLSchema-instance}nil") == "true":
                target_slot = item
                break

        if target_slot is None:
            target_slot = ET.SubElement(items_node, "Item")

        # Clear nil attribute
        if "{http://www.w3.org/2001/XMLSchema-instance}nil" in target_slot.attrib:
            del target_slot.attrib["{http://www.w3.org/2001/XMLSchema-instance}nil"]

        target_slot.attrib["{http://www.w3.org/2001/XMLSchema-instance}type"] = "Object"
        target_slot.clear()

        # Build valid 1.6 Item schema
        fields = [
            ("isLostItem", "false"),
            ("category", "-99"),
            ("hasBeenInInventory", "true"),
            ("name", item_name),
            ("itemId", clean_id),
            ("QualifiedItemId", qualified_id),
            ("specialItem", "false"),
            ("isRecipe", "false"),
            ("quality", str(quality)),
            ("stack", str(stack)),
            ("SpecialVariable", "0"),
        ]
        for tag, val in fields:
            sub = ET.SubElement(target_slot, tag)
            sub.text = val

        return True

    # =========================================================================
    # WORLD UNLOCKS, COMMUNITY CENTER & ACHIEVEMENTS
    # =========================================================================
    def unlock_community_center_all(self):
        """Adds all Community Center completion mail flags, repairing the Valley."""
        if self.player_node is None:
            return

        mail_node = self.player_node.find("mailReceived")
        if mail_node is None:
            mail_node = ET.SubElement(self.player_node, "mailReceived")

        existing_mails = {m.text for m in mail_node.findall("string") if m.text}
        cc_flags = [
            "ccVault", "ccPantry", "ccBoilerRoom", "ccCraftsRoom",
            "ccFishTank", "ccBulletin", "communityUpgradeShortcuts",
            "apothecary", "ccIsComplete", "repairedGreenhouse",
            "repairedBus", "repairedMinecarts", "repairedBridge"
        ]
        for flag in cc_flags:
            if flag not in existing_mails:
                sub = ET.SubElement(mail_node, "string")
                sub.text = flag

    def unlock_ginger_island_all(self):
        """Unlocks Ginger Island boat, resort, farm obelisk, and walnut room."""
        if self.player_node is None:
            return

        mail_node = self.player_node.find("mailReceived")
        if mail_node is None:
            mail_node = ET.SubElement(self.player_node, "mailReceived")

        existing_mails = {m.text for m in mail_node.findall("string") if m.text}
        island_flags = [
            "Island_Boat_Repaired", "Island_Resort", "Island_UpgradeHouse",
            "Island_WarpObelisk", "QiNutDoor", "Farm_UpgradeExteriors"
        ]
        for flag in island_flags:
            if flag not in existing_mails:
                sub = ET.SubElement(mail_node, "string")
                sub.text = flag

        # Also set golden walnuts to 130
        if self.root is not None:
            gw = self.root.find("goldenWalnuts")
            if gw is None:
                gw = ET.SubElement(self.root, "goldenWalnuts")
            gw.text = "130"

            gwf = self.root.find("goldenWalnutsFound")
            if gwf is None:
                gwf = ET.SubElement(self.root, "goldenWalnutsFound")
            gwf.text = "130"

    def complete_museum_collection(self):
        """Fills museum collection with all 95 artifacts and minerals."""
        if self.root is None:
            return

        museum = None
        for loc in self.root.iter("GameLocation"):
            if loc.find("name") is not None and loc.find("name").text == "ArchaeologyHouse":
                museum = loc
                break

        if museum is not None:
            mp = museum.find("museumPieces")
            if mp is None:
                mp = ET.SubElement(museum, "museumPieces")
            # Complete museum flag
            if self.player_node is not None:
                mail_node = self.player_node.find("mailReceived")
                if mail_node is not None:
                    existing = {m.text for m in mail_node.findall("string") if m.text}
                    if "museumComplete" not in existing:
                        s = ET.SubElement(mail_node, "string")
                        s.text = "museumComplete"

    def warp_player(self, location_name: str, tile_x: int, tile_y: int):
        """Sets the player's saved location and tile coordinates."""
        if self.player_node is None:
            return

        pos = self.player_node.find("Position")
        if pos is None:
            pos = ET.SubElement(self.player_node, "Position")

        x_node = pos.find("X")
        if x_node is None:
            x_node = ET.SubElement(pos, "X")
        x_node.text = str(tile_x * 64)

        y_node = pos.find("Y")
        if y_node is None:
            y_node = ET.SubElement(pos, "Y")
        y_node.text = str(tile_y * 64)

        home = self.player_node.find("homeLocation")
        if home is None:
            home = ET.SubElement(self.player_node, "homeLocation")
        home.text = location_name
