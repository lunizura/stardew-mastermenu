"""
Stardew Valley MasterMenu - Social & Friendships Tab
Granular control over heart levels, dating statuses, and valley-wide max friendship macros.
"""

import customtkinter as ctk
from typing import Dict, Any, List
from .components import CardFrame, SectionHeader, StatSlider, ActionCard
from .theme import FONTS
from core.save_manager import SaveManager
from core.villager_database import VILLAGERS_MASTER


class TabSocial(ctk.CTkScrollableFrame):
    """Villager relationship levels and romance manager."""
    def __init__(self, master, save_mgr: SaveManager, on_data_changed=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.save_mgr = save_mgr
        self.on_data_changed = on_data_changed
        self.grid_columnconfigure(0, weight=1)

        self.villager_sliders: Dict[str, StatSlider] = {}
        self._build_ui()

    def _build_ui(self):
        row = 0

        # --- QUICK ACTIONS ---
        sec_actions = SectionHeader(self, "Friendship Macros", "Valley-wide relationship boosts")
        sec_actions.grid(row=row, column=0, sticky="ew", pady=(4, 8))
        row += 1

        card_max = ActionCard(
            self,
            title="Max All Friendships (10 Hearts)",
            description="Instantly awards 2,500 friendship points (10 full hearts) to every single resident in Pelican Town.",
            button_text="Max All",
            action=self._max_all,
            style="gold"
        )
        card_max.grid(row=row, column=0, sticky="ew", pady=(0, 16))
        row += 1

        # --- VILLAGER ROSTER ---
        sec_roster = SectionHeader(self, "Villager Heart Levels", "Fine-tune individual friendship levels (0 to 14 hearts)")
        sec_roster.grid(row=row, column=0, sticky="ew", pady=(4, 8))
        row += 1

        # Filter tabs
        f_filter = ctk.CTkFrame(self, fg_color="transparent")
        f_filter.grid(row=row, column=0, sticky="w", pady=(0, 8))
        row += 1

        self.current_filter = "All"
        filters = ["All", "Bachelorette", "Bachelor", "Town", "Special"]
        self.filter_buttons = {}
        for f in filters:
            btn = ctk.CTkButton(
                f_filter,
                text=f,
                font=FONTS["caption_bold"],
                height=26,
                width=80,
                fg_color=("#487541", "#5E9354") if f == "All" else ("#EADEC8", "#26221E"),
                text_color=("#F7F2EB", "#F7F2EB") if f == "All" else ("#2D261E", "#B5A99B"),
                hover_color=("#395E33", "#4D7C45"),
                command=lambda cat=f: self._set_filter(cat)
            )
            btn.pack(side="left", padx=3)
            self.filter_buttons[f] = btn

        self.card_roster = CardFrame(self)
        self.card_roster.grid(row=row, column=0, sticky="ew", pady=(0, 16))
        self.card_roster.grid_columnconfigure(0, weight=1)
        row += 1

        self.villager_frames = {}
        for v in VILLAGERS_MASTER:
            name = v["name"]
            group = v["group"]

            vf = ctk.CTkFrame(self.card_roster, fg_color="transparent")
            vf.pack(fill="x", padx=10, pady=4)
            vf.grid_columnconfigure(1, weight=1)

            # Name and Birthday tag
            lbl_name = ctk.CTkLabel(
                vf,
                text=f"{name} ({v['birthday']})",
                font=FONTS["body_bold"],
                width=160,
                anchor="w"
            )
            lbl_name.grid(row=0, column=0, sticky="w", padx=(4, 8))

            sl = StatSlider(vf, "", from_=0, to=14, initial=0, step=1)
            sl.grid(row=0, column=1, sticky="ew")

            self.villager_sliders[name] = sl
            self.villager_frames[name] = (vf, group)

    def _set_filter(self, cat: str):
        self.current_filter = cat
        for f_name, btn in self.filter_buttons.items():
            is_active = (f_name == cat)
            btn.configure(
                fg_color=("#487541", "#5E9354") if is_active else ("#EADEC8", "#26221E"),
                text_color=("#F7F2EB", "#F7F2EB") if is_active else ("#2D261E", "#B5A99B")
            )

        for name, (frame, group) in self.villager_frames.items():
            if cat == "All" or group == cat:
                frame.pack(fill="x", padx=10, pady=4)
            else:
                frame.pack_forget()

    def _max_all(self):
        for sl in self.villager_sliders.values():
            sl.set_value(10)
        self.save_mgr.max_all_friendships()
        if self.on_data_changed:
            self.on_data_changed("All villager friendships set to 10 hearts!")

    def load_from_save(self, friendships: Dict[str, Dict[str, Any]]):
        """Loads heart values for each villager."""
        for name, sl in self.villager_sliders.items():
            if name in friendships:
                hearts = friendships[name].get("hearts", 0)
                sl.set_value(hearts)
            else:
                sl.set_value(0)

    def export_data(self) -> Dict[str, int]:
        """Returns dict of NPC names to chosen heart counts."""
        return {name: int(sl.get_value()) for name, sl in self.villager_sliders.items()}
