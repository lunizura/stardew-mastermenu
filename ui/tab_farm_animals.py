"""
Stardew Valley MasterMenu - Farm & Animals Tab
Macro actions for watering crops, instant harvests, animal affection, and silo refills.
"""

import customtkinter as ctk
from .components import SectionHeader, ActionCard
from core.save_manager import SaveManager


class TabFarmAnimals(ctk.CTkScrollableFrame):
    """Farm automation, crop acceleration, and animal management."""
    def __init__(self, master, save_mgr: SaveManager, on_data_changed=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.save_mgr = save_mgr
        self.on_data_changed = on_data_changed
        self.grid_columnconfigure(0, weight=1)

        self._build_ui()

    def _build_ui(self):
        row = 0

        # --- CROPS & IRRIGATION ---
        sec_crops = SectionHeader(self, "Crops & Irrigation", "Instant field maintenance across the farm and greenhouse")
        sec_crops.grid(row=row, column=0, sticky="ew", pady=(4, 8))
        row += 1

        card_water = ActionCard(
            self,
            title="Water All Crops & Soil",
            description="Waters every single tilled tile on your Farm, Greenhouse, and Ginger Island farm instantly.",
            button_text="Water All",
            action=self._water_crops,
            style="primary"
        )
        card_water.grid(row=row, column=0, sticky="ew", pady=(0, 10))
        row += 1

        card_mature = ActionCard(
            self,
            title="Instant Harvest (Mature All Crops)",
            description="Advances every planted crop directly to its final harvestable growth phase.",
            button_text="Mature All",
            action=self._mature_crops,
            style="gold"
        )
        card_mature.grid(row=row, column=0, sticky="ew", pady=(0, 16))
        row += 1

        # --- ANIMALS & LIVESTOCK ---
        sec_animals = SectionHeader(self, "Animals & Livestock", "Keep your pets and barn animals happy, fed, and loved")
        sec_animals.grid(row=row, column=0, sticky="ew", pady=(4, 8))
        row += 1

        card_pet = ActionCard(
            self,
            title="Pet & Love All Animals",
            description="Marks every cow, chicken, duck, pig, goat, and pet as petted today, with max 5-star affection and happiness.",
            button_text="Love All",
            action=self._pet_animals,
            style="primary"
        )
        card_pet.grid(row=row, column=0, sticky="ew", pady=(0, 10))
        row += 1

        card_silos = ActionCard(
            self,
            title="Refill All Silos (Infinite Hay)",
            description="Completely fills every silo on your property to 240/240 capacity with fresh golden hay.",
            button_text="Fill Silos",
            action=self._fill_silos,
            style="gold"
        )
        card_silos.grid(row=row, column=0, sticky="ew", pady=(0, 14))

    def _water_crops(self):
        count = self.save_mgr.water_all_crops()
        if self.on_data_changed:
            self.on_data_changed(f"Watered {count} soil tiles successfully!")

    def _mature_crops(self):
        count = self.save_mgr.mature_all_crops()
        if self.on_data_changed:
            self.on_data_changed(f"Matured {count} crops ready for harvest!")

    def _pet_animals(self):
        count = self.save_mgr.pet_and_love_all_animals()
        if self.on_data_changed:
            self.on_data_changed(f"Petted and maxed affection for {count} animals!")

    def _fill_silos(self):
        count = self.save_mgr.fill_all_silos()
        if self.on_data_changed:
            self.on_data_changed(f"Filled {count} silos to maximum hay capacity!")
