"""
Stardew Valley MasterMenu - Reusable UI Components
CustomTkinter widgets implementing clean cards, sliders, inputs, and feedback notifications.
"""

import customtkinter as ctk
from typing import Callable, Optional, Any
from .theme import THEME_COLORS, FONTS


class CardFrame(ctk.CTkFrame):
    """Clean rounded card container with theme-aware borders and padding."""
    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            corner_radius=10,
            border_width=1,
            fg_color=("#EADEC8", "#26221E"),
            border_color=("#D2C2A4", "#3C352E"),
            **kwargs
        )


class SectionHeader(ctk.CTkFrame):
    """Section title with optional subtitle and right-aligned badge or button."""
    def __init__(self, master, title: str, subtitle: Optional[str] = None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.grid_columnconfigure(0, weight=1)

        self.title_lbl = ctk.CTkLabel(
            self,
            text=title,
            font=FONTS["section_title"],
            text_color=("#2D261E", "#F7F2EB"),
            anchor="w"
        )
        self.title_lbl.grid(row=0, column=0, sticky="w")

        if subtitle:
            self.sub_lbl = ctk.CTkLabel(
                self,
                text=subtitle,
                font=FONTS["caption"],
                text_color=("#635647", "#B5A99B"),
                anchor="w"
            )
            self.sub_lbl.grid(row=1, column=0, sticky="w", pady=(1, 0))


class StatSlider(ctk.CTkFrame):
    """A clean labeled slider with live numeric value readout."""
    def __init__(self, master, label: str, from_: float, to: float, initial: float = 0,
                 step: Optional[float] = 1, on_change: Optional[Callable[[float], None]] = None, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self.grid_columnconfigure(1, weight=1)
        self.on_change = on_change
        self.is_int = (step is not None and step == 1)

        self.name_lbl = ctk.CTkLabel(
            self,
            text=label,
            font=FONTS["body_bold"],
            text_color=("#2D261E", "#F7F2EB"),
            width=140,
            anchor="w"
        )
        self.name_lbl.grid(row=0, column=0, sticky="w", padx=(4, 10))

        self.slider = ctk.CTkSlider(
            self,
            from_=from_,
            to=to,
            number_of_steps=int((to - from_) / step) if step else None,
            button_color=("#487541", "#5E9354"),
            button_hover_color=("#395E33", "#4D7C45"),
            progress_color=("#487541", "#5E9354"),
            command=self._on_slider_moved
        )
        self.slider.set(initial)
        self.slider.grid(row=0, column=1, sticky="ew", padx=6)

        self.val_lbl = ctk.CTkLabel(
            self,
            text=str(int(initial) if self.is_int else round(initial, 1)),
            font=FONTS["body_bold"],
            text_color=("#487541", "#5E9354"),
            width=50,
            anchor="e"
        )
        self.val_lbl.grid(row=0, column=2, sticky="e", padx=(8, 4))

    def _on_slider_moved(self, val: float):
        display_val = int(val) if self.is_int else round(val, 1)
        self.val_lbl.configure(text=str(display_val))
        if self.on_change:
            self.on_change(display_val)

    def set_value(self, val: float):
        self.slider.set(val)
        display_val = int(val) if self.is_int else round(val, 1)
        self.val_lbl.configure(text=str(display_val))

    def get_value(self) -> float:
        val = self.slider.get()
        return int(val) if self.is_int else val


class ActionCard(CardFrame):
    """A visual card describing a 1-click cheat or macro action with a direct button."""
    def __init__(self, master, title: str, description: str, button_text: str,
                 action: Callable[[], None], style: str = "primary", **kwargs):
        super().__init__(master, **kwargs)
        self.grid_columnconfigure(0, weight=1)

        btn_color = ("#487541", "#5E9354") if style == "primary" else ("#C6851F", "#E5A02D")
        btn_hover = ("#395E33", "#4D7C45") if style == "primary" else ("#A86F15", "#C6851F")

        self.t_lbl = ctk.CTkLabel(
            self,
            text=title,
            font=FONTS["body_bold"],
            text_color=("#2D261E", "#F7F2EB"),
            anchor="w"
        )
        self.t_lbl.grid(row=0, column=0, sticky="w", padx=14, pady=(12, 2))

        self.d_lbl = ctk.CTkLabel(
            self,
            text=description,
            font=FONTS["caption"],
            text_color=("#635647", "#B5A99B"),
            anchor="w",
            wraplength=380,
            justify="left"
        )
        self.d_lbl.grid(row=1, column=0, sticky="w", padx=14, pady=(0, 12))

        self.btn = ctk.CTkButton(
            self,
            text=button_text,
            font=FONTS["caption_bold"],
            fg_color=btn_color,
            hover_color=btn_hover,
            corner_radius=8,
            width=110,
            height=32,
            command=action
        )
        self.btn.grid(row=0, column=1, rowspan=2, padx=14, pady=12, sticky="e")
