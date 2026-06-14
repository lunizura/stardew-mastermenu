"""
Stardew Valley MasterMenu - Time, Calendar & Weather Tab
Complete control over seasons, days, years, in-game time of day, and weather forecasts.
"""

import customtkinter as ctk
from typing import Dict, Any
from .components import CardFrame, SectionHeader, StatSlider, ActionCard
from .theme import FONTS
from core.save_manager import SaveManager


class TabTimeWeather(ctk.CTkScrollableFrame):
    """Calendar dates, time of day, and weather forecast editor."""
    def __init__(self, master, save_mgr: SaveManager, on_data_changed=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.save_mgr = save_mgr
        self.on_data_changed = on_data_changed
        self.grid_columnconfigure(0, weight=1)

        self._build_ui()

    def _build_ui(self):
        row = 0

        # --- CALENDAR & DATE ---
        sec_calendar = SectionHeader(self, "Calendar & Date", "Change season, year, or specific day of month")
        sec_calendar.grid(row=row, column=0, sticky="ew", pady=(4, 8))
        row += 1

        card_cal = CardFrame(self)
        card_cal.grid(row=row, column=0, sticky="ew", pady=(0, 16))
        card_cal.grid_columnconfigure((1, 3), weight=1)
        row += 1

        # Season
        lbl_season = ctk.CTkLabel(card_cal, text="Season:", font=FONTS["body_bold"])
        lbl_season.grid(row=0, column=0, sticky="w", padx=(14, 8), pady=12)
        self.combo_season = ctk.CTkComboBox(card_cal, values=["Spring", "Summer", "Fall", "Winter"], font=FONTS["body"])
        self.combo_season.set("Spring")
        self.combo_season.grid(row=0, column=1, sticky="ew", padx=8, pady=12)

        # Day of Month
        lbl_day = ctk.CTkLabel(card_cal, text="Day (1-28):", font=FONTS["body_bold"])
        lbl_day.grid(row=0, column=2, sticky="w", padx=(14, 8), pady=12)
        self.ent_day = ctk.CTkEntry(card_cal, font=FONTS["body"], height=30)
        self.ent_day.insert(0, "1")
        self.ent_day.grid(row=0, column=3, sticky="ew", padx=(8, 14), pady=12)

        # Year
        lbl_year = ctk.CTkLabel(card_cal, text="Year:", font=FONTS["body_bold"])
        lbl_year.grid(row=1, column=0, sticky="w", padx=(14, 8), pady=(0, 14))
        self.ent_year = ctk.CTkEntry(card_cal, font=FONTS["body"], height=30)
        self.ent_year.insert(0, "1")
        self.ent_year.grid(row=1, column=1, sticky="ew", padx=8, pady=(0, 14))

        # --- TIME OF DAY ---
        sec_time = SectionHeader(self, "Time of Day", "Fast-forward or rewind the clock")
        sec_time.grid(row=row, column=0, sticky="ew", pady=(4, 8))
        row += 1

        card_time = CardFrame(self)
        card_time.grid(row=row, column=0, sticky="ew", pady=(0, 16))
        card_time.grid_columnconfigure(0, weight=1)
        row += 1

        self.slider_time = StatSlider(card_time, "Clock Time (HHMM)", from_=600, to=2600, initial=600, step=100)
        self.slider_time.pack(fill="x", padx=10, pady=8)

        # Quick Time presets
        f_presets = ctk.CTkFrame(card_time, fg_color="transparent")
        f_presets.pack(fill="x", padx=14, pady=(0, 12))

        times = [("6:00 AM (Morning)", 600), ("12:00 PM (Noon)", 1200),
                 ("6:00 PM (Evening)", 1800), ("12:00 AM (Midnight)", 2400)]
        for label, val in times:
            btn = ctk.CTkButton(
                f_presets,
                text=label,
                font=FONTS["caption"],
                height=28,
                fg_color=("#EADEC8", "#302B26"),
                text_color=("#2D261E", "#F7F2EB"),
                hover_color=("#D2C2A4", "#3C352E"),
                command=lambda v=val: self.slider_time.set_value(v)
            )
            btn.pack(side="left", padx=4, expand=True, fill="x")

        # --- WEATHER CONDITIONS ---
        sec_weather = SectionHeader(self, "Weather System", "Set specific weather conditions including 1.6 Green Rain")
        sec_weather.grid(row=row, column=0, sticky="ew", pady=(4, 8))
        row += 1

        card_weather = CardFrame(self)
        card_weather.grid(row=row, column=0, sticky="ew", pady=(0, 16))
        card_weather.grid_columnconfigure((0, 1), weight=1)
        row += 1

        self.chk_rain = ctk.CTkCheckBox(card_weather, text="Rainy Weather", font=FONTS["body"])
        self.chk_rain.grid(row=0, column=0, sticky="w", padx=14, pady=10)

        self.chk_storm = ctk.CTkCheckBox(card_weather, text="Lightning Storm", font=FONTS["body"])
        self.chk_storm.grid(row=0, column=1, sticky="w", padx=14, pady=10)

        self.chk_snow = ctk.CTkCheckBox(card_weather, text="Snowing (Winter)", font=FONTS["body"])
        self.chk_snow.grid(row=1, column=0, sticky="w", padx=14, pady=10)

        self.chk_debris = ctk.CTkCheckBox(card_weather, text="Windy / Debris Weather", font=FONTS["body"])
        self.chk_debris.grid(row=1, column=1, sticky="w", padx=14, pady=10)

        self.chk_green = ctk.CTkCheckBox(card_weather, text="1.6 Green Rain (Mystic Event)", font=FONTS["body_bold"],
                                         text_color=("#487541", "#5E9354"))
        self.chk_green.grid(row=2, column=0, columnspan=2, sticky="w", padx=14, pady=(10, 14))

    def load_from_save(self, data: Dict[str, Any]):
        """Populates UI with loaded values."""
        self.combo_season.set(data.get("season", "spring").capitalize())
        self.ent_day.delete(0, "end")
        self.ent_day.insert(0, str(data.get("dayOfMonth", 1)))
        self.ent_year.delete(0, "end")
        self.ent_year.insert(0, str(data.get("year", 1)))
        self.slider_time.set_value(data.get("timeOfDay", 600))

        if data.get("isRaining"):
            self.chk_rain.select()
        else:
            self.chk_rain.deselect()

        if data.get("isLightning"):
            self.chk_storm.select()
        else:
            self.chk_storm.deselect()

        if data.get("isSnowing"):
            self.chk_snow.select()
        else:
            self.chk_snow.deselect()

        if data.get("isDebrisWeather"):
            self.chk_debris.select()
        else:
            self.chk_debris.deselect()

        if data.get("isGreenRain"):
            self.chk_green.select()
        else:
            self.chk_green.deselect()

    def export_data(self) -> Dict[str, Any]:
        """Reads current values for saving."""
        def safe_int(entry, default=1):
            try:
                return int(entry.get())
            except (ValueError, TypeError):
                return default

        return {
            "season": self.combo_season.get().lower(),
            "dayOfMonth": safe_int(self.ent_day, 1),
            "year": safe_int(self.ent_year, 1),
            "timeOfDay": int(self.slider_time.get_value()),
            "isRaining": self.chk_rain.get() == 1,
            "isLightning": self.chk_storm.get() == 1,
            "isSnowing": self.chk_snow.get() == 1,
            "isDebrisWeather": self.chk_debris.get() == 1,
            "isGreenRain": self.chk_green.get() == 1
        }
