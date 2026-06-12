"""
Stardew Valley MasterMenu - World Unlocks & Quests Tab
Macro unlocks for Community Center, Ginger Island, Special Wallet Keys, and Museum.
"""

import customtkinter as ctk
from typing import Dict, Any
from .components import CardFrame, SectionHeader, ActionCard
from .theme import FONTS
from core.save_manager import SaveManager


class TabWorldUnlocks(ctk.CTkScrollableFrame):
    """World progression, town restorations, and special key flags."""
    def __init__(self, master, save_mgr: SaveManager, on_data_changed=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.save_mgr = save_mgr
        self.on_data_changed = on_data_changed
        self.grid_columnconfigure(0, weight=1)

        self._build_ui()

    def _build_ui(self):
        row = 0

        # --- MAJOR RESTORATIONS ---
        sec_major = SectionHeader(self, "Major Valley Restorations", "Complete major world milestones and town repairs")
        sec_major.grid(row=row, column=0, sticky="ew", pady=(4, 8))
        row += 1

        card_cc = ActionCard(
            self,
            title="Complete All Community Center Bundles",
            description="Repairs the Greenhouse, Bus Stop, Minecarts, and Quarry Bridge. Marks all Junimo bundles complete.",
            button_text="Restore CC",
            action=self._unlock_cc,
            style="primary"
        )
        card_cc.grid(row=row, column=0, sticky="ew", pady=(0, 10))
        row += 1

        card_island = ActionCard(
            self,
            title="Unlock Ginger Island & 130 Golden Walnuts",
            description="Instantly repairs Willy's boat, unlocks the Island Resort, Farmhouse Obelisk, and Qi's Walnut Room.",
            button_text="Unlock Island",
            action=self._unlock_island,
            style="primary"
        )
        card_island.grid(row=row, column=0, sticky="ew", pady=(0, 10))
        row += 1

        card_museum = ActionCard(
            self,
            title="Complete Museum Collection (95 Pieces)",
            description="Awards full museum completion, enabling Gunther's rewards and Stardrop.",
            button_text="Complete Museum",
            action=self._unlock_museum,
            style="gold"
        )
        card_museum.grid(row=row, column=0, sticky="ew", pady=(0, 16))
        row += 1

        # --- SPECIAL WALLET KEYS & CHARMS ---
        sec_keys = SectionHeader(self, "Special Wallet Items & Keys", "Toggle permanent keys and access tokens")
        sec_keys.grid(row=row, column=0, sticky="ew", pady=(4, 8))
        row += 1

        card_keys = CardFrame(self)
        card_keys.grid(row=row, column=0, sticky="ew", pady=(0, 16))
        card_keys.grid_columnconfigure((0, 1), weight=1)
        row += 1

        self.key_checkboxes = {}
        keys_list = [
            ("hasSkullKey", "Skull Key (Skull Cavern)"),
            ("hasRustyKey", "Rusty Key (Sewers Access)"),
            ("hasClubCard", "Club Card (Casino Access)"),
            ("hasSpecialCharm", "Special Charm (Permanent Luck Boost)"),
            ("hasMagicInk", "Magic Ink (Wizard Buildings)"),
            ("hasDarkTalisman", "Dark Talisman (Witch's Swamp)"),
            ("hasMagnifyingGlass", "Magnifying Glass (Secret Notes)"),
            ("HasTownKey", "Key to the Town (Enter Any Building 24/7)"),
        ]

        for i, (key_tag, key_label) in enumerate(keys_list):
            r = i // 2
            c = i % 2
            chk = ctk.CTkCheckBox(card_keys, text=key_label, font=FONTS["body"])
            chk.grid(row=r, column=c, sticky="w", padx=14, pady=10)
            self.key_checkboxes[key_tag] = chk

        btn_all_keys = ctk.CTkButton(
            card_keys,
            text="Grant All Special Keys",
            font=FONTS["caption_bold"],
            height=30,
            fg_color=("#487541", "#5E9354"),
            hover_color=("#395E33", "#4D7C45"),
            command=self._grant_all_keys
        )
        btn_all_keys.grid(row=4, column=0, columnspan=2, sticky="ew", padx=14, pady=(4, 14))

    def _grant_all_keys(self):
        for chk in self.key_checkboxes.values():
            chk.select()
        if self.on_data_changed:
            self.on_data_changed("All special keys enabled!")

    def _unlock_cc(self):
        self.save_mgr.unlock_community_center_all()
        if self.on_data_changed:
            self.on_data_changed("Community Center fully completed!")

    def _unlock_island(self):
        self.save_mgr.unlock_ginger_island_all()
        if self.on_data_changed:
            self.on_data_changed("Ginger Island and 130 Golden Walnuts unlocked!")

    def _unlock_museum(self):
        self.save_mgr.complete_museum_collection()
        if self.on_data_changed:
            self.on_data_changed("Museum collection completed!")

    def load_from_save(self, keys_data: Dict[str, bool]):
        """Populates key checkboxes from save."""
        for tag, chk in self.key_checkboxes.items():
            if keys_data.get(tag, False):
                chk.select()
            else:
                chk.deselect()

    def export_data(self) -> Dict[str, bool]:
        """Returns dict of key tags to boolean status."""
        return {tag: chk.get() == 1 for tag, chk in self.key_checkboxes.items()}
