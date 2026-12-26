# 🌱 Stardew Valley MasterMenu

<p align="center">
  <a href="https://github.com/lunizura/stardew-mastermenu/actions/workflows/ci.yml"><img src="https://github.com/lunizura/stardew-mastermenu/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <img src="https://img.shields.io/badge/Stardew_Valley-1.6%2B-brightgreen?style=flat-square&logo=stardewvalley" alt="Stardew 1.6+">
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue?style=flat-square&logo=python" alt="Python Version">
  <img src="https://img.shields.io/badge/Platform-Windows_|_Steam_|_Xbox_Game_Pass-purple?style=flat-square" alt="Platform">
  <img src="https://img.shields.io/badge/License-MIT-orange?style=flat-square" alt="License">
</p>

A cozy standalone desktop application and complete save control suite for **Stardew Valley 1.6+**. Featuring a clean pastoral UI (Valley Sage Green & warm parchment aesthetic), automatic safety backups, dual-file synchronization (`SaveGame` + `SaveGameInfo`), and native support for both **Steam / GOG** and **Xbox PC Game Pass (WGS Connected Storage)**.

<p align="center">
  <img src="assets/showcase.png" alt="Stardew Valley MasterMenu desktop application UI" width="95%" />
</p>

---

## ✨ Features Overview

### 🧑 1. Player & Stats
* **Currencies:** Adjust Gold (`g`), Casino Qi Coins, Qi Gems, and Golden Walnuts with custom values or quick buttons (`+50,000g`, `+1,000,000g`).
* **Vitals & Limits:** Set Maximum Health, Maximum Energy/Stamina, and live pools.
* **Speed & Reach:** Fine-tune movement speed multiplier (1x–4x) and magnetic item attraction radius.
* **Skills & Mastery:** Adjust individual skill levels (0–10) across Farming, Mining, Foraging, Fishing, Combat, and Luck, plus 1.6 Mastery XP.
* **Professions:** 1-Click macro to unlock all **30 professions simultaneously**.

### ⏳ 2. Time, Calendar & Weather
* **Date Manipulation:** Switch between seasons (Spring, Summer, Fall, Winter), day of month (1–28), and year.
* **Clock Time:** Jump between Morning (6:00 AM), Noon (12:00 PM), Evening (6:00 PM), Midnight (12:00 AM), or custom hour.
* **Weather Forecast:** Force Rain, Lightning Storm, Snow, Windy Debris, and **1.6 Green Rain** mystic events.

### 🌾 3. Farm & Animals
* **Water All Crops:** Instantly waters all tilled dirt tiles across Farm, Greenhouse, and Island Farm.
* **Instant Harvest:** Sets all crops to their mature harvestable phase with 1 click.
* **Pet All Animals:** Pets every animal and pet today, setting happiness to 255 and affection to 5 full stars.
* **Refill Silos:** Restores all silos to full 240/240 golden hay capacity.

### 💖 4. Social & Friendships
* **Complete Villager Roster:** Filter by Bachelorettes, Bachelors, Townspeople, and Special characters.
* **Heart Sliders:** Set exact hearts (0 to 14) for any resident with real-time feedback.
* **Max All:** Instantly grants 2,500 friendship points (10 hearts) to the entire valley.

### 🎁 5. 1.6 Item Spawner & Backpack Injection
* **Searchable Catalog:** Fast real-time keyword search across hundreds of items.
* **Category Filters:** Minerals, Resources, Crops, Tools, Combat, Food, and 1.6 Specials (Books & Trinkets).
* **Quality & Stack:** Choose stack count (1 to 999) and quality tier (Normal, Silver, Gold, Iridium).
* **Direct Injection:** Injects valid qualified item IDs (`(O)74`, `(W)62`, `(TR)FairyBox`) into your inventory.

### 🗝️ 6. World Unlocks & Quests
* **Community Center:** Complete all Junimo bundles and restore the Greenhouse, Bus Stop, Minecarts, and Quarry Bridge.
* **Ginger Island:** Repair Willy's boat, unlock resort, obelisk, and grant 130 Golden Walnuts.
* **Special Items & Keys:** Skull Key, Rusty Key, Club Card, Special Charm, Magic Ink, Dark Talisman, Magnifying Glass, and Key to the Town.
* **Museum:** Complete Gunther's 95 archaeological donations.

### 🗺️ 7. Fast Teleport
* Relocate your farmer directly to: Farm Porch, Farmhouse interior, Greenhouse, Town Square, Pierre's, Saloon, Blacksmith, Museum, Beach Docks, Mountain Mines, Wizard's Tower, Secret Woods, Sewers, Calico Desert, Skull Cavern, or Ginger Island.

### 🛡️ 8. Automatic Safety Backups
* Automatically creates a timestamped `.bak` snapshot in `MasterMenu_Backups/` before every write.
* Includes manual "Backup Save" button for instant peace of mind.

---

## 🚀 Quick Start (Running Standalone)

1. Download the latest `StardewMasterMenu.exe` from [GitHub Releases](https://github.com/lunizura/stardew-mastermenu/releases).
2. Double-click to launch.
3. The app automatically detects your saves in `%AppData%\StardewValley\Saves`.
4. Select your save from the top dropdown, tweak your settings, and click **Save Changes**.

---

## 🛠️ Building from Source

### Prerequisites
* Python 3.10+
* `pip install -r requirements.txt`

### Run in Development
```bash
python app.py
```

### Run Tests
```bash
python test_engine.py
```

### Compile Standalone Executable
```bash
python build_exe.py
```
Or run `publish.bat` to compile the single-file `.exe` and package the release `.zip`.

---

## 📄 License
MIT License. Free to use, modify, and distribute.
