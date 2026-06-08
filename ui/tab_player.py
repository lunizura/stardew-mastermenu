"""
Stardew Valley MasterMenu - Player & Stats Tab
Allows adjusting currencies, wallet balances, HP/stamina, speed, skills, and professions.
"""

import customtkinter as ctk
from typing import Dict, Any
from .components import CardFrame, SectionHeader, StatSlider, ActionCard
from .theme import FONTS
from core.save_manager import SaveManager


class TabPlayer(ctk.CTkScrollableFrame):
    """Player stats, currencies, skills, and godmode attributes editor."""
    def __init__(self, master, save_mgr: SaveManager, on_data_changed=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.save_mgr = save_mgr
        self.on_data_changed = on_data_changed
        self.grid_columnconfigure(0, weight=1)

        self._build_ui()

    def _build_ui(self):
        row = 0

        # --- WALLET & CURRENCIES ---
        sec_wallet = SectionHeader(self, "Wallet & Currencies", "Adjust your farm's wealth and special tokens")
        sec_wallet.grid(row=row, column=0, sticky="ew", pady=(4, 8))
        row += 1

        card_wallet = CardFrame(self)
        card_wallet.grid(row=row, column=0, sticky="ew", pady=(0, 16))
        card_wallet.grid_columnconfigure((1, 3), weight=1)
        row += 1

        # Gold
        lbl_money = ctk.CTkLabel(card_wallet, text="Gold (g):", font=FONTS["body_bold"])
        lbl_money.grid(row=0, column=0, sticky="w", padx=(14, 8), pady=10)
        self.ent_money = ctk.CTkEntry(card_wallet, font=FONTS["body"], height=30)
        self.ent_money.grid(row=0, column=1, sticky="ew", padx=8, pady=10)

        # Quick Add Gold buttons
        f_quick_gold = ctk.CTkFrame(card_wallet, fg_color="transparent")
        f_quick_gold.grid(row=0, column=2, columnspan=2, sticky="w", padx=8)
        btn_10k = ctk.CTkButton(f_quick_gold, text="+50,000g", width=80, height=28,
                                font=FONTS["caption_bold"], fg_color=("#C6851F", "#E5A02D"),
                                hover_color=("#A86F15", "#C6851F"), command=lambda: self._add_gold(50000))
        btn_10k.pack(side="left", padx=2)
        btn_1m = ctk.CTkButton(f_quick_gold, text="+1,000,000g", width=95, height=28,
                               font=FONTS["caption_bold"], fg_color=("#C6851F", "#E5A02D"),
                               hover_color=("#A86F15", "#C6851F"), command=lambda: self._add_gold(1000000))
        btn_1m.pack(side="left", padx=2)

        # Casino Coins & Qi Gems
        lbl_coins = ctk.CTkLabel(card_wallet, text="Qi Casino Coins:", font=FONTS["body_bold"])
        lbl_coins.grid(row=1, column=0, sticky="w", padx=(14, 8), pady=10)
        self.ent_coins = ctk.CTkEntry(card_wallet, font=FONTS["body"], height=30)
        self.ent_coins.grid(row=1, column=1, sticky="ew", padx=8, pady=10)

        lbl_qi = ctk.CTkLabel(card_wallet, text="Qi Gems:", font=FONTS["body_bold"])
        lbl_qi.grid(row=1, column=2, sticky="w", padx=(14, 8), pady=10)
        self.ent_qi = ctk.CTkEntry(card_wallet, font=FONTS["body"], height=30)
        self.ent_qi.grid(row=1, column=3, sticky="ew", padx=(8, 14), pady=10)

        # Golden Walnuts
        lbl_walnuts = ctk.CTkLabel(card_wallet, text="Golden Walnuts:", font=FONTS["body_bold"])
        lbl_walnuts.grid(row=2, column=0, sticky="w", padx=(14, 8), pady=10)
        self.ent_walnuts = ctk.CTkEntry(card_wallet, font=FONTS["body"], height=30)
        self.ent_walnuts.grid(row=2, column=1, sticky="ew", padx=8, pady=(10, 14))

        # --- HEALTH, STAMINA & MOVEMENT ---
        sec_vitals = SectionHeader(self, "Vitals, Stamina & Speed", "Physical limits, movement speed, and magnetic reach")
        sec_vitals.grid(row=row, column=0, sticky="ew", pady=(4, 8))
        row += 1

        card_vitals = CardFrame(self)
        card_vitals.grid(row=row, column=0, sticky="ew", pady=(0, 16))
        card_vitals.grid_columnconfigure(0, weight=1)
        row += 1

        self.slider_hp = StatSlider(card_vitals, "Maximum Health", from_=100, to=1000, initial=100, step=10)
        self.slider_hp.pack(fill="x", padx=10, pady=6)

        self.slider_stamina = StatSlider(card_vitals, "Maximum Stamina", from_=270, to=1500, initial=270, step=10)
        self.slider_stamina.pack(fill="x", padx=10, pady=6)

        self.slider_speed = StatSlider(card_vitals, "Run Speed Multiplier", from_=5, to=20, initial=5, step=1)
        self.slider_speed.pack(fill="x", padx=10, pady=6)

        self.slider_magnet = StatSlider(card_vitals, "Magnet Item Reach", from_=128, to=1024, initial=128, step=64)
        self.slider_magnet.pack(fill="x", padx=10, pady=(6, 12))

        # --- SKILLS & 1.6 MASTERY ---
        sec_skills = SectionHeader(self, "Skills & 1.6 Mastery", "Max out individual skill tiers or all 30 professions")
        sec_skills.grid(row=row, column=0, sticky="ew", pady=(4, 8))
        row += 1

        card_skills = CardFrame(self)
        card_skills.grid(row=row, column=0, sticky="ew", pady=(0, 16))
        card_skills.grid_columnconfigure(0, weight=1)
        row += 1

        self.skills_sliders = {}
        skill_names = [("Farming", "farming"), ("Mining", "mining"), ("Foraging", "foraging"),
                       ("Fishing", "fishing"), ("Combat", "combat"), ("Luck", "luck")]
        for display_name, key in skill_names:
            sl = StatSlider(card_skills, f"{display_name} Level", from_=0, to=10, initial=0, step=1)
            sl.pack(fill="x", padx=10, pady=4)
            self.skills_sliders[key] = sl

        self.slider_mastery = StatSlider(card_skills, "1.6 Mastery XP", from_=0, to=150000, initial=0, step=5000)
        self.slider_mastery.pack(fill="x", padx=10, pady=(4, 12))

        # --- QUICK ACTIONS ---
        sec_actions = SectionHeader(self, "Quick Upgrades", "1-click complete player overhauls")
        sec_actions.grid(row=row, column=0, sticky="ew", pady=(4, 8))
        row += 1

        act_prof = ActionCard(
            self,
            title="Unlock All 30 Professions",
            description="Grants every single specialization perk simultaneously across Farming, Fishing, Foraging, Mining, and Combat.",
            button_text="Unlock All",
            action=self._unlock_all_professions,
            style="primary"
        )
        act_prof.grid(row=row, column=0, sticky="ew", pady=(0, 10))
        row += 1

        act_max_skills = ActionCard(
            self,
            title="Max All Skills to Level 10",
            description="Sets all 6 skill categories (Farming, Mining, Foraging, Fishing, Combat, Luck) directly to 10 with max XP.",
            button_text="Max Skills",
            action=self._max_all_skills,
            style="gold"
        )
        act_max_skills.grid(row=row, column=0, sticky="ew", pady=(0, 14))

    def _add_gold(self, amount: int):
        try:
            curr = int(self.ent_money.get() or "0")
            self.ent_money.delete(0, "end")
            self.ent_money.insert(0, str(curr + amount))
        except ValueError:
            self.ent_money.delete(0, "end")
            self.ent_money.insert(0, str(amount))

    def _unlock_all_professions(self):
        self.save_mgr.unlock_all_professions()
        if self.on_data_changed:
            self.on_data_changed("All 30 professions unlocked successfully!")

    def _max_all_skills(self):
        for sl in self.skills_sliders.values():
            sl.set_value(10)
        self.slider_mastery.set_value(150000)
        if self.on_data_changed:
            self.on_data_changed("All skills and Mastery XP set to maximum!")

    def load_from_save(self, data: Dict[str, Any]):
        """Populates UI elements with values from loaded save."""
        self.ent_money.delete(0, "end")
        self.ent_money.insert(0, str(data.get("money", 500)))

        self.ent_coins.delete(0, "end")
        self.ent_coins.insert(0, str(data.get("clubCoins", 0)))

        self.ent_qi.delete(0, "end")
        self.ent_qi.insert(0, str(data.get("qiGems", 0)))

        self.ent_walnuts.delete(0, "end")
        self.ent_walnuts.insert(0, str(data.get("goldenWalnuts", 0)))

        self.slider_hp.set_value(data.get("maxHealth", 100))
        self.slider_stamina.set_value(data.get("maxStamina", 270))
        self.slider_speed.set_value(data.get("speed", 5))
        self.slider_magnet.set_value(data.get("magneticRadius", 128))

        skills = data.get("skills", {})
        for k, sl in self.skills_sliders.items():
            sl.set_value(skills.get(k, 0))

        self.slider_mastery.set_value(data.get("masteryExp", 0))

    def export_data(self) -> Dict[str, Any]:
        """Reads current values from UI ready to save to disk."""
        def safe_int(entry, default=0):
            try:
                return int(entry.get())
            except (ValueError, TypeError):
                return default

        skills_dict = {k: int(sl.get_value()) for k, sl in self.skills_sliders.items()}
        # Calculate experience matching level
        level_exp_table = [0, 100, 380, 770, 1300, 2150, 3300, 4800, 6900, 10000, 15000]
        exp_list = [level_exp_table[min(10, skills_dict.get(k, 0))] for k in ["farming", "fishing", "foraging", "mining", "combat", "luck"]]

        return {
            "money": safe_int(self.ent_money, 500),
            "clubCoins": safe_int(self.ent_coins, 0),
            "qiGems": safe_int(self.ent_qi, 0),
            "goldenWalnuts": safe_int(self.ent_walnuts, 0),
            "maxHealth": int(self.slider_hp.get_value()),
            "health": int(self.slider_hp.get_value()),
            "maxStamina": int(self.slider_stamina.get_value()),
            "stamina": int(self.slider_stamina.get_value()),
            "speed": int(self.slider_speed.get_value()),
            "magneticRadius": int(self.slider_magnet.get_value()),
            "skills": skills_dict,
            "experience": exp_list,
            "masteryExp": int(self.slider_mastery.get_value())
        }
