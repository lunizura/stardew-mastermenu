"""
Stardew Valley MasterMenu - 1.6 Item Spawner Tab
Instant searchable item injection into player inventory with quality and stack controls.
"""

import customtkinter as ctk
from typing import Dict, Any, List
from .components import CardFrame, SectionHeader
from .theme import FONTS
from core.save_manager import SaveManager
from core.item_database import ITEMS_MASTER, CATEGORIES, search_items


class TabSpawner(ctk.CTkFrame):
    """Searchable 1.6 item spawner with stack size and quality tier modifiers."""
    def __init__(self, master, save_mgr: SaveManager, on_data_changed=None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.save_mgr = save_mgr
        self.on_data_changed = on_data_changed
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self.current_category = "All"
        self._build_ui()

    def _build_ui(self):
        # --- HEADER & CONTROLS ---
        sec_header = SectionHeader(self, "1.6 Item Catalog & Spawner", "Search and inject any item directly into your backpack")
        sec_header.grid(row=0, column=0, sticky="ew", pady=(4, 8))

        card_controls = CardFrame(self)
        card_controls.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        card_controls.grid_columnconfigure(0, weight=1)

        # Search Bar
        f_search = ctk.CTkFrame(card_controls, fg_color="transparent")
        f_search.pack(fill="x", padx=12, pady=(10, 6))

        self.ent_search = ctk.CTkEntry(
            f_search,
            placeholder_text="Search items (e.g. Prismatic Shard, Iridium, Scythe, Fairy Box)...",
            font=FONTS["body"],
            height=34
        )
        self.ent_search.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.ent_search.bind("<KeyRelease>", lambda e: self._refresh_results())

        # Category pills
        f_cats = ctk.CTkFrame(card_controls, fg_color="transparent")
        f_cats.pack(fill="x", padx=12, pady=(0, 8))

        self.cat_buttons = {}
        for cat in CATEGORIES:
            btn = ctk.CTkButton(
                f_cats,
                text=cat,
                font=FONTS["caption_bold"],
                height=26,
                fg_color=("#487541", "#5E9354") if cat == "All" else ("#EADEC8", "#26221E"),
                text_color=("#F7F2EB", "#F7F2EB") if cat == "All" else ("#2D261E", "#B5A99B"),
                hover_color=("#395E33", "#4D7C45"),
                command=lambda c=cat: self._set_category(c)
            )
            btn.pack(side="left", padx=2)
            self.cat_buttons[cat] = btn

        # Quantity & Quality modifiers
        f_mods = ctk.CTkFrame(card_controls, fg_color="transparent")
        f_mods.pack(fill="x", padx=12, pady=(0, 10))

        lbl_qty = ctk.CTkLabel(f_mods, text="Stack Quantity:", font=FONTS["body_bold"])
        lbl_qty.pack(side="left", padx=(0, 6))

        self.ent_qty = ctk.CTkEntry(f_mods, font=FONTS["body"], width=70, height=28)
        self.ent_qty.insert(0, "1")
        self.ent_qty.pack(side="left", padx=(0, 16))

        lbl_qual = ctk.CTkLabel(f_mods, text="Quality:", font=FONTS["body_bold"])
        lbl_qual.pack(side="left", padx=(0, 6))

        self.combo_quality = ctk.CTkComboBox(
            f_mods,
            values=["Normal (★0)", "Silver (★1)", "Gold (★2)", "Iridium (★4)"],
            font=FONTS["body"],
            width=130,
            height=28
        )
        self.combo_quality.set("Iridium (★4)")
        self.combo_quality.pack(side="left")

        # Quick Stack buttons
        for num in [1, 50, 999]:
            btn_quick = ctk.CTkButton(
                f_mods,
                text=str(num),
                width=45,
                height=28,
                font=FONTS["caption"],
                fg_color=("#EADEC8", "#302B26"),
                text_color=("#2D261E", "#F7F2EB"),
                hover_color=("#D2C2A4", "#3C352E"),
                command=lambda n=num: self._set_qty(n)
            )
            btn_quick.pack(side="left", padx=3)

        # --- SCROLLABLE ITEM RESULTS ---
        self.scroll_items = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll_items.grid(row=2, column=0, sticky="nsew")
        self.scroll_items.grid_columnconfigure(0, weight=1)

        self._refresh_results()

    def _set_qty(self, val: int):
        self.ent_qty.delete(0, "end")
        self.ent_qty.insert(0, str(val))

    def _set_category(self, cat: str):
        self.current_category = cat
        for c_name, btn in self.cat_buttons.items():
            is_active = (c_name == cat)
            btn.configure(
                fg_color=("#487541", "#5E9354") if is_active else ("#EADEC8", "#26221E"),
                text_color=("#F7F2EB", "#F7F2EB") if is_active else ("#2D261E", "#B5A99B")
            )
        self._refresh_results()

    def _refresh_results(self):
        # Clear existing items
        for widget in self.scroll_items.winfo_children():
            widget.destroy()

        query = self.ent_search.get()
        matches = search_items(query, self.current_category)

        if not matches:
            lbl_none = ctk.CTkLabel(
                self.scroll_items,
                text="No matching items found. Try another search term.",
                font=FONTS["body"],
                text_color=("#635647", "#B5A99B")
            )
            lbl_none.pack(pady=20)
            return

        for item in matches:
            row_frame = CardFrame(self.scroll_items)
            row_frame.pack(fill="x", pady=3)
            row_frame.grid_columnconfigure(1, weight=1)

            # Category badge
            lbl_cat = ctk.CTkLabel(
                row_frame,
                text=f"[{item['cat']}]",
                font=FONTS["badge"],
                text_color=("#487541", "#5E9354"),
                width=85,
                anchor="w"
            )
            lbl_cat.grid(row=0, column=0, rowspan=2, padx=(12, 4), pady=8, sticky="w")

            # Name and Description
            lbl_name = ctk.CTkLabel(
                row_frame,
                text=item["name"],
                font=FONTS["body_bold"],
                text_color=("#2D261E", "#F7F2EB"),
                anchor="w"
            )
            lbl_name.grid(row=0, column=1, sticky="w", padx=4, pady=(6, 0))

            lbl_desc = ctk.CTkLabel(
                row_frame,
                text=item["desc"],
                font=FONTS["caption"],
                text_color=("#635647", "#B5A99B"),
                anchor="w"
            )
            lbl_desc.grid(row=1, column=1, sticky="w", padx=4, pady=(0, 6))

            # Spawn Button
            btn_add = ctk.CTkButton(
                row_frame,
                text="+ Spawn",
                font=FONTS["caption_bold"],
                width=75,
                height=28,
                fg_color=("#487541", "#5E9354"),
                hover_color=("#395E33", "#4D7C45"),
                command=lambda it=item: self._spawn_item(it)
            )
            btn_add.grid(row=0, column=2, rowspan=2, padx=(4, 12), pady=8, sticky="e")

    def _spawn_item(self, item: Dict[str, str]):
        try:
            qty = max(1, min(999, int(self.ent_qty.get() or "1")))
        except ValueError:
            qty = 1

        quality_map = {
            "Normal (★0)": 0,
            "Silver (★1)": 1,
            "Gold (★2)": 2,
            "Iridium (★4)": 4
        }
        quality = quality_map.get(self.combo_quality.get(), 4)

        success = self.save_mgr.inject_item(
            item_name=item["name"],
            item_id=item["id"],
            stack=qty,
            quality=quality
        )
        if success and self.on_data_changed:
            self.on_data_changed(f"Spawned {qty}x {item['name']} ({self.combo_quality.get()}) into backpack!")
