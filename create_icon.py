"""
Procedural Pixel Art Icon Generator for Stardew Valley MasterMenu
Creates a 64x64 high-detail pixel art masterpiece:
- Circular antique gold medallion with engraved celestial stars and rich color ramping
- Glowing amethyst-purple Stardrop with golden rim lighting and celestial sparkles
- Exports high-res PNG and multi-size Windows .ICO (16x16 up to 256x256)
"""

import os
import math
from PIL import Image

def create_pixel_icon(size: int = 64) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    pixels = img.load()
    cx, cy = 31.5, 31.5

    # Color Palette: Royal Twilight & Antique Gold
    C_TRANSPARENT = (0, 0, 0, 0)
    
    # Gold Medallion Colors
    GOLD_OUTLINE = (42, 26, 10, 255)
    GOLD_DARK = (92, 58, 20, 255)
    GOLD_MID = (168, 114, 38, 255)
    GOLD_LIGHT = (228, 172, 60, 255)
    GOLD_SHINE = (252, 224, 130, 255)
    GOLD_SPECULAR = (255, 248, 210, 255)
    
    # Inner Twilight Medallion Face
    TWILIGHT_EDGE = (24, 18, 38, 255)
    TWILIGHT_MID = (34, 25, 54, 255)
    TWILIGHT_CORE = (48, 34, 76, 255)

    # 1. DRAW CIRCULAR MEDALLION
    for y in range(size):
        for x in range(size):
            dx = x - cx
            dy = y - cy
            dist = math.sqrt(dx * dx + dy * dy)

            # Outer rim radius: 29
            if dist > 29.5:
                continue
            elif dist > 28.0:
                pixels[x, y] = GOLD_OUTLINE
            elif dist > 25.0:
                # Beveled Gold Rim with top-left lighting
                angle = math.atan2(dy, dx)
                # Lighting vector from top-left (-1, -1)
                light = -(dx + dy) / (dist * 1.414)
                if light > 0.5:
                    pixels[x, y] = GOLD_SPECULAR if dist > 26.5 else GOLD_SHINE
                elif light > 0.0:
                    pixels[x, y] = GOLD_LIGHT
                elif light > -0.5:
                    pixels[x, y] = GOLD_MID
                else:
                    pixels[x, y] = GOLD_DARK
            elif dist > 24.0:
                # Inner rim groove
                pixels[x, y] = GOLD_OUTLINE
            else:
                # Inner Twilight Face with subtle radial gradient
                t_factor = dist / 24.0
                r = int(TWILIGHT_CORE[0] * (1 - t_factor) + TWILIGHT_EDGE[0] * t_factor)
                g = int(TWILIGHT_CORE[1] * (1 - t_factor) + TWILIGHT_EDGE[1] * t_factor)
                b = int(TWILIGHT_CORE[2] * (1 - t_factor) + TWILIGHT_EDGE[2] * t_factor)
                # Subtle stars in background
                pixels[x, y] = (r, g, b, 255)

    # 2. ENGRAVED CARDINAL STARS ON MEDALLION RIM
    cardinals = [(31, 4), (32, 4), (31, 58), (32, 58), (4, 31), (4, 32), (58, 31), (58, 32)]
    for sx, sy in cardinals:
        if 0 <= sx < size and 0 <= sy < size:
            pixels[sx, sy] = GOLD_SPECULAR

    # Small corner accent gems/stars on rim
    accents = [(12, 12), (51, 12), (12, 51), (51, 51)]
    for ax, ay in accents:
        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                if abs(dx) + abs(dy) <= 1:
                    pixels[ax + dx, ay + dy] = GOLD_SHINE if (dx == 0 and dy == 0) else GOLD_MID

    # 3. DRAW STARDROP
    # Stardrop is a 5-pointed starfruit shape centered around (31.5, 34)
    # Parametric formula for 5-lobed starfruit
    PURPLE_OUTLINE = (28, 8, 42, 255)
    PURPLE_DEEP = (52, 14, 78, 255)
    PURPLE_DARK = (84, 24, 118, 255)
    PURPLE_MID = (128, 42, 172, 255)
    PURPLE_LIGHT = (176, 78, 224, 255)
    PURPLE_BRIGHT = (214, 130, 248, 255)
    PURPLE_HIGHLIGHT = (242, 192, 255, 255)
    STEM_GREEN = (78, 142, 52, 255)
    STEM_LIGHT = (124, 196, 84, 255)
    GOLD_GLOW = (255, 218, 102, 255)

    scx, scy = 31.5, 34.0
    
    def stardrop_radius(angle):
        # 5 lobes: top, top-right, bottom-right, bottom-left, top-left
        # Standard Stardrop points: angle offset -pi/2 points up
        a = angle + math.pi / 2
        # Modulation: 5 sharp star lobes with soft rounded belly
        r_base = 15.0
        r_star = r_base + 6.0 * math.cos(5 * a) + 2.0 * math.cos(10 * a)
        return r_star

    # Stardrop Body
    for y in range(size):
        for x in range(size):
            dx = x - scx
            dy = y - scy
            dist = math.sqrt(dx * dx + dy * dy)
            if dist == 0:
                pixels[x, y] = PURPLE_HIGHLIGHT
                continue

            angle = math.atan2(dy, dx)
            max_r = stardrop_radius(angle)

            if dist > max_r + 1.8:
                continue
            elif dist > max_r + 0.6:
                # Outer Dark Outline
                pixels[x, y] = PURPLE_OUTLINE
            elif dist > max_r - 1.2:
                # Rim Shading / Gold rim light on bottom-right
                if dy > 0:
                    pixels[x, y] = GOLD_GLOW
                else:
                    pixels[x, y] = PURPLE_DEEP
            else:
                # Faceted / Curvature Shading
                # Top-left lighting
                nl = -(dx * 0.7 + dy * 0.7) / dist
                # Central ridge highlight
                ridge = math.cos(5 * (angle + math.pi/2))
                
                if dist < 6.5 and nl > 0.2:
                    pixels[x, y] = PURPLE_HIGHLIGHT
                elif nl > 0.4:
                    pixels[x, y] = PURPLE_BRIGHT if ridge > 0.2 else PURPLE_LIGHT
                elif nl > 0.0:
                    pixels[x, y] = PURPLE_LIGHT if ridge > 0.2 else PURPLE_MID
                elif nl > -0.4:
                    pixels[x, y] = PURPLE_MID if ridge > 0.2 else PURPLE_DARK
                else:
                    pixels[x, y] = PURPLE_DARK if ridge > 0.2 else PURPLE_DEEP

    # 4. STARDROP STEM & LEAF
    stem_pixels = [
        (31, 14, STEM_LIGHT), (32, 14, STEM_GREEN),
        (31, 15, STEM_LIGHT), (32, 15, STEM_GREEN),
        (31, 16, STEM_GREEN), (32, 16, STEM_GREEN),
        (33, 14, STEM_LIGHT), (34, 13, STEM_LIGHT), (35, 13, STEM_GREEN) # Tiny leaf
    ]
    for sx, sy, col in stem_pixels:
        pixels[sx, sy] = col

    # 5. CELESTIAL SPARKLES (TWILIGHT GLOW)
    sparkles = [
        # Top-left cluster
        (18, 20), (19, 20), (18, 21), (19, 21),
        (16, 26),
        # Top-right cluster
        (45, 21), (46, 21), (45, 22), (46, 22),
        (48, 27),
        # Bottom sparkles
        (22, 48), (42, 47)
    ]
    SPARKLE_WHITE = (255, 255, 255, 255)
    SPARKLE_CYAN = (168, 235, 255, 230)
    for spx, spy in sparkles:
        pixels[spx, spy] = SPARKLE_WHITE
        # Glow halos
        for gx, gy in [(spx+1, spy), (spx-1, spy), (spx, spy+1), (spx, spy-1)]:
            if 0 <= gx < size and 0 <= gy < size:
                if pixels[gx, gy][3] != 0:
                    pixels[gx, gy] = SPARKLE_CYAN

    # Core Stardrop Star Reflection Glint
    pixels[27, 28] = SPARKLE_WHITE
    pixels[28, 28] = SPARKLE_WHITE
    pixels[27, 29] = SPARKLE_WHITE
    pixels[28, 29] = SPARKLE_CYAN

    return img

def main():
    proj_dir = os.path.abspath(os.path.dirname(__file__))
    assets_dir = os.path.join(proj_dir, "assets")
    os.makedirs(assets_dir, exist_ok=True)

    print("Generating 64x64 High-Detail Stardrop Medallion Pixel Art...")
    icon_64 = create_pixel_icon(64)
    
    png_path = os.path.join(assets_dir, "app_icon.png")
    # Save crisp pixel art master PNG (also scaled 256x256 using Nearest Neighbor for high-DPI display)
    icon_256 = icon_64.resize((256, 256), Image.Resampling.NEAREST)
    icon_256.save(png_path, "PNG")
    print(f"Saved master pixel art PNG: {png_path}")

    # Generate multi-size Windows .ICO
    ico_path = os.path.join(assets_dir, "app_icon.ico")
    sizes = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
    icon_layers = [icon_64.resize(s, Image.Resampling.NEAREST) for s in sizes]
    
    icon_layers[-1].save(
        ico_path,
        format="ICO",
        sizes=[(s[0], s[1]) for s in sizes],
        append_images=icon_layers[:-1]
    )
    print(f"Saved multi-resolution Windows ICO: {ico_path}")

if __name__ == "__main__":
    main()
