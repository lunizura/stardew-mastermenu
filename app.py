"""
Stardew Valley MasterMenu - Standalone Desktop Application
The complete, all-in-one editor and control suite for Stardew Valley 1.6+.
"""

import os
import sys
import threading
import tkinter.filedialog as fd
import customtkinter as ctk
from typing import Optional, Dict, Any

from core.save_manager import SaveManager
from ui.theme import THEME_COLORS, FONTS
from ui.components import CardFrame
from ui.tab_player import TabPlayer
from ui.tab_time_weather import TabTimeWeather
from ui.tab_farm_animals import TabFarmAnimals
from ui.tab_social import TabSocial
from ui.tab_spawner import TabSpawner
from ui.tab_world_unlocks import TabWorldUnlocks
from ui.tab_teleport import TabTeleport


def get_asset_path(relative_path: str) -> str:
    base = getattr(sys, '_MEIPASS', os.path.abspath(os.path.dirname(__file__)))
    return os.path.join(base, relative_path)


class StardewMasterMenu(ctk.CTk):
    """Main window for Stardew Valley MasterMenu desktop suite."""

    def __init__(self):
        super().__init__()
        self.title("Stardew Valley MasterMenu — Complete 1.6 Control Suite")
        self.geometry("1100x750")
        self.minsize(980, 650)

        # Set App Window Icon
        ico_file = get_asset_path(os.path.join("assets", "app_icon.ico"))
        if os.path.exists(ico_file):
            try:
                self.iconbitmap(ico_file)
            except Exception:
                pass

        # Start with Cozy Light mode (default for pastoral aesthetic), support toggle
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("green")

        self.save_mgr = SaveManager()
        self.available_saves = []
        self.current_save_info = None

        self._init_layout()
        self._populate_saves_dropdown()

    def _init_layout(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # =====================================================================
        # TOP HEADER BAR
        # =====================================================================
        self.top_bar = ctk.CTkFrame(self, height=65, corner_radius=0, fg_color=("#EADEC8", "#26221E"))
        self.top_bar.grid(row=0, column=0, columnspan=2, sticky="ew")
        self.top_bar.grid_columnconfigure(1, weight=1)

        # Title
        f_title = ctk.CTkFrame(self.top_bar, fg_color="transparent")
        f_title.grid(row=0, column=0, padx=16, pady=10, sticky="w")

        lbl_app = ctk.CTkLabel(f_title, text="Stardew MasterMenu", font=FONTS["header_title"],
                               text_color=("#487541", "#5E9354"))
        lbl_app.pack(anchor="w")

        self.lbl_farmer_badge = ctk.CTkLabel(f_title, text="No save loaded", font=FONTS["caption"],
                                             text_color=("#635647", "#B5A99B"))
        self.lbl_farmer_badge.pack(anchor="w")

        # Save File Selector
        f_save_picker = ctk.CTkFrame(self.top_bar, fg_color="transparent")
        f_save_picker.grid(row=0, column=1, padx=10, pady=10, sticky="w")

        lbl_select = ctk.CTkLabel(f_save_picker, text="Save:", font=FONTS["body_bold"])
        lbl_select.pack(side="left", padx=(0, 6))

        self.combo_saves = ctk.CTkComboBox(f_save_picker, width=240, font=FONTS["body"],
                                           command=self._on_save_selected)
        self.combo_saves.pack(side="left", padx=(0, 6))

        btn_browse = ctk.CTkButton(f_save_picker, text="Browse...", width=75, height=28,
                                   font=FONTS["caption_bold"], fg_color=("#D2C2A4", "#3C352E"),
                                   text_color=("#2D261E", "#F7F2EB"), hover_color=("#B6A280", "#52493F"),
                                   command=self._browse_custom_save)
        btn_browse.pack(side="left")

        # Right Action Controls (Backup, Save Changes, Theme toggle)
        f_actions = ctk.CTkFrame(self.top_bar, fg_color="transparent")
        f_actions.grid(row=0, column=2, padx=16, pady=10, sticky="e")

        self.theme_btn = ctk.CTkButton(f_actions, text="Theme", width=65, height=32,
                                       font=FONTS["caption_bold"], fg_color=("#D2C2A4", "#3C352E"),
                                       text_color=("#2D261E", "#F7F2EB"), hover_color=("#B6A280", "#52493F"),
                                       command=self._toggle_theme)
        self.theme_btn.pack(side="left", padx=4)

        btn_backup = ctk.CTkButton(f_actions, text="Backup Save", width=95, height=32,
                                   font=FONTS["caption_bold"], fg_color=("#C6851F", "#E5A02D"),
                                   hover_color=("#A86F15", "#C6851F"), command=self._manual_backup)
        btn_backup.pack(side="left", padx=4)

        btn_save = ctk.CTkButton(f_actions, text="Save Changes", width=115, height=32,
                                 font=FONTS["body_bold"], fg_color=("#487541", "#5E9354"),
                                 hover_color=("#395E33", "#4D7C45"), command=self._save_all_changes)
        btn_save.pack(side="left", padx=4)

        # =====================================================================
        # LEFT SIDEBAR NAVIGATION
        # =====================================================================
        self.sidebar = ctk.CTkFrame(self, width=200, corner_radius=0, fg_color=("#FAF6ED", "#1B1815"))
        self.sidebar.grid(row=1, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        nav_items = [
            ("player", "Player & Stats"),
            ("time", "Time & Calendar"),
            ("farm", "Farm & Animals"),
            ("social", "Social & Hearts"),
            ("spawner", "1.6 Item Spawner"),
            ("unlocks", "World & Unlocks"),
            ("teleport", "Fast Teleport"),
        ]

        self.nav_buttons = {}
        for tag, title in nav_items:
            btn = ctk.CTkButton(
                self.sidebar,
                text=title,
                font=FONTS["body_bold"],
                height=42,
                corner_radius=8,
                anchor="w",
                fg_color="transparent",
                text_color=("#2D261E", "#B5A99B"),
                hover_color=("#EADEC8", "#26221E"),
                command=lambda t=tag: self._switch_tab(t)
            )
            btn.pack(fill="x", padx=10, pady=3)
            self.nav_buttons[tag] = btn

        # =====================================================================
        # MAIN CONTENT CONTAINER (TABS)
        # =====================================================================
        self.content_area = ctk.CTkFrame(self, fg_color="transparent")
        self.content_area.grid(row=1, column=1, sticky="nsew", padx=14, pady=10)
        self.content_area.grid_columnconfigure(0, weight=1)
        self.content_area.grid_rowconfigure(0, weight=1)

        # Instantiate all tab views
        self.tabs = {
            "player": TabPlayer(self.content_area, self.save_mgr, on_data_changed=self._show_toast),
            "time": TabTimeWeather(self.content_area, self.save_mgr, on_data_changed=self._show_toast),
            "farm": TabFarmAnimals(self.content_area, self.save_mgr, on_data_changed=self._show_toast),
            "social": TabSocial(self.content_area, self.save_mgr, on_data_changed=self._show_toast),
            "spawner": TabSpawner(self.content_area, self.save_mgr, on_data_changed=self._show_toast),
            "unlocks": TabWorldUnlocks(self.content_area, self.save_mgr, on_data_changed=self._show_toast),
            "teleport": TabTeleport(self.content_area, self.save_mgr, on_data_changed=self._show_toast),
        }

        # =====================================================================
        # BOTTOM STATUS TOAST BAR
        # =====================================================================
        self.bottom_bar = ctk.CTkFrame(self, height=32, corner_radius=0, fg_color=("#EADEC8", "#26221E"))
        self.bottom_bar.grid(row=2, column=0, columnspan=2, sticky="ew")

        self.lbl_status = ctk.CTkLabel(self.bottom_bar, text="Ready. Choose a save file to begin.",
                                       font=FONTS["caption"], text_color=("#635647", "#B5A99B"))
        self.lbl_status.pack(side="left", padx=16, pady=4)

        # Default open player tab
        self._switch_tab("player")

    def _toggle_theme(self):
        current = ctk.get_appearance_mode()
        new_mode = "dark" if current == "Light" else "light"
        ctk.set_appearance_mode(new_mode)
        self._show_toast(f"Theme switched to {new_mode.capitalize()} mode")

    def _switch_tab(self, tab_key: str):
        for k, view in self.tabs.items():
            if k == tab_key:
                view.grid(row=0, column=0, sticky="nsew")
                self.nav_buttons[k].configure(
                    fg_color=("#487541", "#5E9354"),
                    text_color="#F7F2EB"
                )
            else:
                view.grid_forget()
                self.nav_buttons[k].configure(
                    fg_color="transparent",
                    text_color=("#2D261E", "#B5A99B")
                )

    def _populate_saves_dropdown(self):
        self.available_saves = self.save_mgr.list_save_folders()
        if self.available_saves:
            names = [s["folder_name"] for s in self.available_saves]
            self.combo_saves.configure(values=names)
            # Default to first save
            self.combo_saves.set(names[0])
            self._load_save_by_path(self.available_saves[0]["path"])
        else:
            self.combo_saves.configure(values=["No saves found"])
            self.combo_saves.set("No saves found")

    def _on_save_selected(self, choice: str):
        for s in self.available_saves:
            if s["folder_name"] == choice:
                self._load_save_by_path(s["path"])
                break

    def _browse_custom_save(self):
        filename = fd.askopenfilename(
            title="Select Stardew Valley Save File",
            filetypes=[("Stardew Save", "*"), ("XML Files", "*.xml")]
        )
        if filename:
            self._load_save_by_path(filename)

    def _load_save_by_path(self, path: str):
        success = self.save_mgr.load_save(path)
        if success:
            p_data = self.save_mgr.get_player_data()
            tw_data = self.save_mgr.get_time_and_weather()
            friendships = self.save_mgr.get_friendships()

            # Update tabs
            self.tabs["player"].load_from_save(p_data)
            self.tabs["time"].load_from_save(tw_data)
            self.tabs["social"].load_from_save(friendships)
            self.tabs["unlocks"].load_from_save(p_data.get("keys", {}))

            badge_text = f"Farmer: {p_data.get('name')} | Farm: {p_data.get('farmName')} | {tw_data.get('season').capitalize()} {tw_data.get('dayOfMonth')}, Year {tw_data.get('year')}"
            self.lbl_farmer_badge.configure(text=badge_text)
            self._show_toast(f"Loaded save: {os.path.basename(path)}")
        else:
            self._show_toast("Failed to parse save file.")

    def _manual_backup(self):
        success, msg = self.save_mgr.create_safety_backup()
        if success:
            self._show_toast(f"Backup created: {os.path.basename(msg)}")
        else:
            self._show_toast(f"Backup failed: {msg}")

    def _save_all_changes(self):
        """Flushes all UI state to memory and writes securely to disk."""
        # 1. Update Player tab data
        p_data = self.tabs["player"].export_data()
        self.save_mgr.set_player_data(p_data)

        # 2. Update Time and Weather data
        tw_data = self.tabs["time"].export_data()
        self.save_mgr.set_time_and_weather(tw_data)

        # 3. Update Social & Friendships
        soc_data = self.tabs["social"].export_data()
        for npc, hearts in soc_data.items():
            self.save_mgr.set_friendship(npc, hearts)

        # 4. Update Keys
        keys_data = self.tabs["unlocks"].export_data()
        self.save_mgr.set_player_data({"keys": keys_data})

        # 5. Write to disk (with auto-backup and SaveGameInfo sync)
        success, msg = self.save_mgr.write_save()
        if success:
            self._show_toast("Saved to Local & Xbox Cloud saves! (If game is open: Exit to Title & re-load to apply).")
        else:
            self._show_toast(f"Save error: {msg}")

    def _show_toast(self, message: str):
        self.lbl_status.configure(text=message)


def main():
    app = StardewMasterMenu()
    app.mainloop()


if __name__ == "__main__":
    main()
