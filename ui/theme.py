"""
Stardew Valley MasterMenu - Theme & Visual Design System
Implements the Cozy Stardew Pastoral aesthetic adhering strictly to antislop-ui:
Warm cream/parchment surfaces, dark oak depth, Valley Sage accents, and clean typography.
"""

# Color Palette (Cozy Stardew Pastoral)
THEME_COLORS = {
    "light": {
        "bg_canvas": "#F5EFE1",
        "bg_card": "#EADEC8",
        "bg_card_hover": "#E2D3B8",
        "border": "#D2C2A4",
        "border_strong": "#B6A280",
        "primary": "#487541",        # Valley Sage Green
        "primary_hover": "#395E33",
        "accent_gold": "#C6851F",     # Star Gold
        "accent_gold_hover": "#A86F15",
        "accent_rose": "#B85548",     # Terracotta
        "accent_rose_hover": "#984337",
        "text_primary": "#2D261E",
        "text_secondary": "#635647",
        "text_muted": "#8A7966",
        "entry_bg": "#FAF6ED",
        "scrollbar": "#C8B799",
    },
    "dark": {
        "bg_canvas": "#1B1815",
        "bg_card": "#26221E",
        "bg_card_hover": "#302B26",
        "border": "#3C352E",
        "border_strong": "#52493F",
        "primary": "#5E9354",        # Vibrant Valley Sage
        "primary_hover": "#4D7C45",
        "accent_gold": "#E5A02D",     # Warm Star Gold
        "accent_gold_hover": "#C6851F",
        "accent_rose": "#D96C5E",     # Warm Terracotta
        "accent_rose_hover": "#B85548",
        "text_primary": "#F7F2EB",
        "text_secondary": "#B5A99B",
        "text_muted": "#7A7064",
        "entry_bg": "#151310",
        "scrollbar": "#3C352E",
    }
}

FONT_FAMILY = "Segoe UI"

FONTS = {
    "header_title": (FONT_FAMILY, 19, "bold"),
    "header_sub": (FONT_FAMILY, 12, "normal"),
    "section_title": (FONT_FAMILY, 14, "bold"),
    "body_bold": (FONT_FAMILY, 12, "bold"),
    "body": (FONT_FAMILY, 12, "normal"),
    "caption": (FONT_FAMILY, 11, "normal"),
    "caption_bold": (FONT_FAMILY, 11, "bold"),
    "badge": (FONT_FAMILY, 10, "bold"),
}
