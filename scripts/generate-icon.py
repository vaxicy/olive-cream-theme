"""Generate Olive Cream Theme icon: minimalist olive leaf on warm cream background.
Code-drawn, no text, rounded square, flat design. Output: store-assets/icon.png (128x128).
"""
from PIL import Image, ImageDraw

SIZE = 512  # render large, then downscale to 128 for crisp edges
RADIUS = 112
CREAM = (247, 244, 237)
OLIVE = (143, 162, 138)
OLIVE_DARK = (120, 140, 116)
GOLD = (200, 169, 107)

img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)

# Rounded square background (cream)
draw.rounded_rectangle([0, 0, SIZE - 1, SIZE - 1], radius=RADIUS, fill=CREAM)

# Soft inner border for a premium flat feel
draw.rounded_rectangle([14, 14, SIZE - 15, SIZE - 15], radius=RADIUS - 14,
                       outline=OLIVE, width=6)

# Abstract olive leaf: an angled ellipse with a central vein.
# Leaf body centered, rotated.
leaf_w, leaf_h = 150, 300
leaf = Image.new("RGBA", (leaf_w, leaf_h), (0, 0, 0, 0))
ld = ImageDraw.Draw(leaf)
ld.ellipse([0, 0, leaf_w - 1, leaf_h - 1], fill=OLIVE)
# Central vein (slightly darker)
ld.line([leaf_w // 2, 18, leaf_w // 2, leaf_h - 18], fill=OLIVE_DARK, width=6)

# Rotate leaf for a natural diagonal pose
leaf = leaf.rotate(35, resample=Image.BICUBIC, expand=True)
lw, lh = leaf.size
# Center the leaf
lx = (SIZE - lw) // 2
ly = (SIZE - lh) // 2 + 8
img.alpha_composite(leaf, (lx, ly))

# Golden accent: a small dot (fruit/berry) near the leaf base
d = ImageDraw.Draw(img)
ax, ay = SIZE // 2 - 6, SIZE // 2 + 118
d.ellipse([ax - 16, ay - 16, ax + 16, ay + 16], fill=GOLD)

# Downscale to 128 with antialiasing
icon = img.resize((128, 128), Image.LANCZOS)
icon.save("store-assets/icon.png")
print("Saved store-assets/icon.png", icon.size)
