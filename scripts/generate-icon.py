"""Generate Olive Cream Theme icon: minimalist olive leaf on warm cream background.
Code-drawn, no text, rounded square, flat design. Output: store-assets/icon.png (128x128).
"""
from PIL import Image, ImageDraw

SIZE = 1024  # render very large, then downscale to 128 for smooth edges
RADIUS = 224
CREAM = (247, 244, 237)
OLIVE = (143, 162, 138)
OLIVE_DARK = (120, 140, 116)
GOLD = (200, 169, 107)

img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)

# Rounded square background (cream) - use full SIZE as inclusive bounds
draw.rounded_rectangle([0, 0, SIZE, SIZE], radius=RADIUS, fill=CREAM)

# Soft inner border for a premium flat feel
draw.rounded_rectangle([28, 28, SIZE - 28, SIZE - 28], radius=RADIUS - 28,
                       outline=OLIVE, width=12)

# Abstract olive leaf: an angled ellipse with a central vein.
# Leaf body centered, rotated. Render large to avoid jaggies.
leaf_w, leaf_h = 300, 600
leaf = Image.new("RGBA", (leaf_w, leaf_h), (0, 0, 0, 0))
ld = ImageDraw.Draw(leaf)
# Inclusive bounding box; fill uses anti-aliased oversampling at this scale
ld.ellipse([0, 0, leaf_w, leaf_h], fill=OLIVE)
# Central vein (slightly darker)
ld.line([leaf_w // 2, 36, leaf_w // 2, leaf_h - 36], fill=OLIVE_DARK, width=12)

# Rotate leaf for a natural diagonal pose
leaf = leaf.rotate(35, resample=Image.BICUBIC, expand=True)
lw, lh = leaf.size
# Center the leaf
lx = (SIZE - lw) // 2
ly = (SIZE - lh) // 2 + 16
img.alpha_composite(leaf, (lx, ly))

# Golden accent: a small dot (fruit/berry) near the leaf base
d = ImageDraw.Draw(img)
ax, ay = SIZE // 2 - 12, SIZE // 2 + 236
d.ellipse([ax - 32, ay - 32, ax + 32, ay + 32], fill=GOLD)

# Downscale to 128 with high-quality antialiasing
icon = img.resize((128, 128), Image.LANCZOS)
icon.save("store-assets/icon.png")
print("Saved store-assets/icon.png", icon.size)
