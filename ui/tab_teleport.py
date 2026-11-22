"""
Stardew Valley MasterMenu - Warp & Teleportation Tab
Instant coordinate and map location teleportation for the player.
"""

import customtkinter as ctk
from .components import CardFrame, SectionHeader
from .theme import FONTS
from core.save_manager import SaveManager
from core.locations_database import WARP_LOCATIONS


class TabTeleport(ctk.CTkScrollableFrame):
    """Player position and map location injector."""
    def __init__(self, master, save_mgr: SaveManager, on_data_changed=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.save_mgr = save_mgr
        self.on_data_changed = on_data_changed
        self.grid_columnconfigure(0, weight=1)

        self._build_ui()

    def _build_ui(self):
        row = 0

        sec_header = SectionHeader(self, "Fast Teleport & Map Warps", "Select any destination to instantly relocate your farmer")
        sec_header.grid(row=row, column=0, sticky="ew", pady=(4, 8))
        row += 1

        for loc in WARP_LOCATIONS:
            card = CardFrame(self)
            card.grid(row=row, column=0, sticky="ew", pady=3)
            card.grid_columnconfigure(1, weight=1)
            row += 1

            lbl_name = ctk.CTkLabel(
                card,
                text=loc["name"],
                font=FONTS["body_bold"],
                text_color=("#2D261E", "#F7F2EB"),
                anchor="w"
            )
            lbl_name.grid(row=0, column=0, sticky="w", padx=14, pady=(8, 0))

            lbl_desc = ctk.CTkLabel(
                card,
                text=f"{loc['desc']} (Map: {loc['location']} [{loc['tileX']}, {loc['tileY']}])",
                font=FONTS["caption"],
                text_color=("#635647", "#B5A99B"),
                anchor="w"
            )
            lbl_desc.grid(row=1, column=0, sticky="w", padx=14, pady=(0, 8))

            btn_warp = ctk.CTkButton(
                card,
                text="Teleport",
                font=FONTS["caption_bold"],
                width=85,
                height=28,
                fg_color=("#487541", "#5E9354"),
                hover_color=("#395E33", "#4D7C45"),
                command=lambda target=loc: self._teleport(target)
            )
            btn_warp.grid(row=0, column=1, rowspan=2, padx=14, pady=8, sticky="e")

    def _teleport(self, loc):
        self.save_mgr.warp_player(
            location_name=loc["location"],
            tile_x=loc["tileX"],
            tile_y=loc["tileY"]
        )
        if self.on_data_changed:
            self.on_data_changed(f"Farmer relocated to {loc['name']}!")
