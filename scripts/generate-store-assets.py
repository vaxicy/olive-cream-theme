#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generate Chrome Web Store assets for "Olive Cream Theme".
- Screenshots (English only): store-assets/screenshots/en/
- Promo tiles (English only): store-assets/promo/ 440x280 + 1400x560

All assets are code-drawn with PIL (no images/gradients/patterns), matching
the brand: olive leaves, cream paper, warm premium natural aesthetic.
"""

from PIL import Image, ImageDraw, ImageFont
import os

# ---------- Palette ----------
CREAM       = (247, 244, 237)   # #F7F4ED toolbar / ntp bg
FRAME       = (199, 211, 192)   # #C7D3C0 frame / sidebar-ish
ACTIVE_TAB  = (143, 162, 138)   # #8FA28A active tab
ACCENT      = (200, 169, 107)   # #C8A96B golden accent
TEXT        = (77, 85, 72)      # #4D5548 text
TEXT_SOFT   = (120, 130, 112)   # tab_background_text
WHITE       = (255, 255, 255)
CREAM_LT    = (255, 253, 248)   # omnibox bg
HOVER_BG    = (235, 230, 219)   # toolbar btn hover
CARD        = (255, 253, 248)
LINE        = (225, 218, 205)

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "store-assets")

# ---------- Fonts ----------
def font(size, bold=False):
    candidates = [
        "C:/Windows/Fonts/SegoeUI.ttf",
        "C:/Windows/Fonts/Segoe UI/SegoeUI.ttf",
    ]
    if bold:
        candidates = ["C:/Windows/Fonts/SegoeUIBold.ttf"] + candidates
    for c in candidates:
        if os.path.exists(c):
            try:
                return ImageFont.truetype(c, size)
            except Exception:
                pass
    return ImageFont.load_default()

def text_w(d, s, f):
    b = d.textbbox((0, 0), s, font=f)
    return b[2] - b[0]

def text_h(d, s, f):
    b = d.textbbox((0, 0), s, font=f)
    return b[3] - b[1]

def draw_center(d, cx, cy, s, f, fill):
    b = d.textbbox((0, 0), s, font=f)
    w = b[2] - b[0]
    h = b[3] - b[1]
    # align the text's bounding-box center with (cx, cy) for true vertical+horizontal centering
    d.text((cx - w / 2 - b[0], cy - h / 2 - b[1]), s, font=f, fill=fill)

def draw_left(d, x, cy, s, f, fill):
    h = text_h(d, s, f)
    d.text((x, cy - h / 2), s, font=f, fill=fill)

# ---------- Olive leaf decoration ----------
def draw_leaf(d, cx, cy, size, color, angle=20, fill_ratio=1.0):
    """Draw a smooth anti-aliased olive leaf (ellipse-ish) with a center vein.
    Renders at 4x scale then downsamples to avoid jagged edges."""
    scale = 4
    w = size * 0.42 * fill_ratio * scale
    h = size * 0.95 * scale
    leaf = Image.new("RGBA", (int(w * 2 + 16), int(h * 2 + 16)), (0, 0, 0, 0))
    ld = ImageDraw.Draw(leaf)
    lcx, lcy = leaf.size[0] / 2, leaf.size[1] / 2
    # inclusive bounds; drawn at 4x then downscaled for anti-aliasing
    ld.ellipse([lcx - w, lcy - h / 2, lcx + w, lcy + h / 2], fill=color + (255,))
    # vein (subtle off-white)
    vein_w = max(1 * scale, int(size * 0.02 * scale))
    ld.line([(lcx, lcy - h / 2 + 4 * scale), (lcx, lcy + h / 2 - 4 * scale)],
            fill=(255, 255, 255, 110), width=vein_w)
    leaf = leaf.rotate(angle, resample=Image.BICUBIC, expand=True)
    # downsample to target size for smooth edges
    target = (int(leaf.size[0] / scale), int(leaf.size[1] / scale))
    leaf = leaf.resize(target, Image.LANCZOS)
    base = d._image
    base.paste(leaf, (int(cx - leaf.size[0] / 2), int(cy - leaf.size[1] / 2)), leaf)


# ============================================================
#  Browser mockup (used by screenshots)
# ============================================================
def browser_mockup(W, H, title_text, page_title, page_lines, accent_chip):
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img, "RGBA")
    s = W / 1280.0  # scale base

    tb_h = int(64 * s)
    # window bar / toolbar
    d.rectangle([0, 0, W, tb_h], fill=CREAM)
    # frame top edge
    d.rectangle([0, 0, W, int(6 * s)], fill=FRAME)

    # tabs area background (frame color strip behind tabs)
    tabs_y = int(8 * s)
    tab_h = int(40 * s)
    tab_w = int(230 * s)
    tab_x0 = int(14 * s)
    # inactive tab
    d.rounded_rectangle([tab_x0, tabs_y, tab_x0 + tab_w, tabs_y + tab_h],
                        radius=int(10 * s), fill=FRAME)
    # active tab
    at_x = tab_x0 + tab_w + int(6 * s)
    d.rounded_rectangle([at_x, tabs_y, at_x + tab_w, tabs_y + tab_h],
                        radius=int(10 * s), fill=ACTIVE_TAB)
    tf = font(int(15 * s))
    draw_left(d, tab_x0 + int(14 * s), tabs_y + tab_h / 2, "New Tab", tf, TEXT_SOFT)
    draw_left(d, at_x + int(14 * s), tabs_y + tab_h / 2, page_title, tf, CREAM_LT)

    # toolbar (omnibox row) below tabs
    omni_y = tabs_y + tab_h + int(6 * s)
    omni_h = int(40 * s)
    d.rectangle([0, omni_y, W, omni_y + omni_h], fill=CREAM)
    # omnibox
    ox = int(14 * s)
    ow = int(W - 28 * s)
    d.rounded_rectangle([ox, omni_y, ox + ow, omni_y + omni_h],
                        radius=int(20 * s), fill=CREAM_LT, outline=LINE, width=max(1, int(s)))
    of = font(int(14 * s))
    draw_left(d, ox + int(20 * s), omni_y + omni_h / 2, title_text, of, TEXT)
    # extension icon dots (right)
    for i in range(3):
        cx = W - int(20 * s) - i * int(22 * s)
        cy = omni_y + omni_h / 2
        d.ellipse([cx - int(7 * s), cy - int(7 * s), cx + int(7 * s), cy + int(7 * s)], fill=FRAME)

    # main content area
    content_y = omni_y + omni_h + int(6 * s)
    # sidebar (frame tint)
    sb_w = int(220 * s)
    d.rectangle([0, content_y, sb_w, H], fill=FRAME)
    # sidebar items
    sf = font(int(14 * s))
    for i in range(6):
        yy = content_y + int(20 * s) + i * int(34 * s)
        if i == 0:
            d.rounded_rectangle([int(12 * s), yy, sb_w - int(12 * s), yy + int(26 * s)],
                                radius=int(6 * s), fill=ACTIVE_TAB)
            draw_left(d, int(24 * s), yy + int(13 * s), accent_chip, sf, CREAM_LT)
        else:
            draw_left(d, int(24 * s), yy + int(13 * s), "Item %d" % (i + 1), sf, TEXT)

    # content cards on the right
    cx0 = sb_w + int(24 * s)
    cw = W - cx0 - int(24 * s)
    ch = int(90 * s)
    gap = int(16 * s)
    yy = content_y + int(20 * s)
    hf = font(int(18 * s), bold=True)
    pf = font(int(14 * s))
    for i, (head, body) in enumerate(page_lines):
        d.rounded_rectangle([cx0, yy, cx0 + cw, yy + ch], radius=int(10 * s), fill=CARD, outline=LINE, width=max(1, int(s)))
        # accent left bar
        d.rounded_rectangle([cx0, yy, cx0 + int(6 * s), yy + ch], radius=int(3 * s), fill=ACCENT)
        draw_left(d, cx0 + int(22 * s), yy + int(24 * s), head, hf, TEXT)
        draw_left(d, cx0 + int(22 * s), yy + int(52 * s), body, pf, TEXT_SOFT)
        yy += ch + gap
    return img


# ============================================================
#  Screenshot 1: browser mockup with theme applied
# ============================================================
def make_screenshot_browser():
    W, H = 1280, 800
    lines = [
        ("Calm browsing", "A quiet, natural workspace inside your browser."),
        ("Warm minimalism", "Olive leaves, cream paper, soft afternoon light."),
        ("Readable text", "Balanced contrast for comfortable long sessions."),
        ("No clutter", "Pure color theme - no wallpaper, no gradients."),
    ]
    img = browser_mockup(W, H, "olive-cream-theme · Chrome Web Store", "Olive Cream",
                         lines, "Bookmarks")
    return img


# ============================================================
#  Screenshot 2: color palette + benefits
# ============================================================
def make_screenshot_palette():
    W, H = 1280, 800
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img, "RGBA")

    # Header
    hf = font(40, bold=True)
    draw_left(d, 60, 70, "Olive Cream Theme", hf, TEXT)
    sf = font(20)
    draw_left(d, 60, 120, "A peaceful natural workspace inside your browser.", sf, TEXT_SOFT)

    # color swatches
    sw = [("Toolbar", CREAM, TEXT), ("Frame", FRAME, TEXT),
          ("Active Tab", ACTIVE_TAB, CREAM_LT), ("Accent", ACCENT, TEXT),
          ("Text", TEXT, CREAM_LT)]
    sw_s = 200
    gap = 30
    x0 = 60
    y0 = 200
    lab = font(18, bold=True)
    val = font(15)
    for name, col, tcol in sw:
        d.rounded_rectangle([x0, y0, x0 + sw_s, y0 + sw_s], radius=14, fill=col, outline=LINE, width=2)
        draw_left(d, x0 + 16, y0 + sw_s + 18, name, lab, TEXT)
        hexv = "#%02X%02X%02X" % col
        draw_left(d, x0 + 16, y0 + sw_s + 44, hexv, val, TEXT_SOFT)
        x0 += sw_s + gap

    # benefits column
    bx = 60
    by = 530
    bf = font(26, bold=True)
    itf = font(19)
    d.text((bx, by), "Why you'll love it", font=bf, fill=TEXT)
    benefits = [
        "Warm, premium natural colors for everyday calm.",
        "Clean browser UI with balanced, readable contrast.",
        "Pure flat color - no wallpaper, no gradients, no noise.",
        "Comfortable for long-term browsing and focus.",
    ]
    yy = by + 50
    for b in benefits:
        # accent dot
        d.ellipse([bx, yy + 6, bx + 12, yy + 18], fill=ACCENT)
        d.text((bx + 28, yy), b, font=itf, fill=TEXT)
        yy += 46

    # leaf decoration (top right, fully inside bounds)
    draw_leaf(d, W - 170, 130, 130, ACTIVE_TAB, angle=25)
    return img


# ============================================================
#  Promo 440x280 (small tile)
# ============================================================
def make_promo_small():
    W, H = 440, 280
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img, "RGBA")
    # soft frame border
    d.rectangle([0, 0, W, int(8)], fill=FRAME)

    # leaf + accent decoration (right)
    draw_leaf(d, W - 80, H / 2, 120, ACTIVE_TAB, angle=20)

    # title
    tf = font(34, bold=True)
    draw_left(d, 32, 96, "Olive Cream", tf, TEXT)
    # subtitle
    sf = font(17)
    draw_left(d, 32, 142, "A calm, natural Chrome theme", sf, TEXT_SOFT)
    # CTA chip
    cw = 150
    ch = 40
    cx, cy = 32, H - 70
    d.rounded_rectangle([cx, cy, cx + cw, cy + ch], radius=20, fill=ACCENT)
    cf = font(16, bold=True)
    draw_center(d, cx + cw / 2, cy + ch / 2, "Add to Chrome", cf, CREAM_LT)
    return img


# ============================================================
#  Promo 1400x560 (marquee)
# ============================================================
def make_promo_big():
    W, H = 1400, 560
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 0, W, int(10)], fill=FRAME)

    # leaf cluster decoration (right)
    draw_leaf(d, W - 200, H / 2 - 30, 230, ACTIVE_TAB, angle=22)
    draw_leaf(d, W - 110, H / 2 + 70, 170, FRAME, angle=-15)
    # golden accent dot
    d.ellipse([W - 250, H / 2 + 120, W - 210, H / 2 + 160], fill=ACCENT)

    # title
    tf = font(66, bold=True)
    draw_left(d, 70, 200, "Olive Cream Theme", tf, TEXT)
    # subtitle (inside safe box, >=14 from bottom)
    sf = font(30)
    sub_y = 280
    draw_left(d, 70, sub_y, "A peaceful natural workspace inside your browser.", sf, TEXT_SOFT)
    # CTA
    cw = 260
    ch = 64
    cx, cy = 70, H - 130
    d.rounded_rectangle([cx, cy, cx + cw, cy + ch], radius=32, fill=ACCENT)
    cf = font(26, bold=True)
    draw_center(d, cx + cw / 2, cy + ch / 2, "Add to Chrome", cf, CREAM_LT)
    return img


def main():
    os.makedirs(os.path.join(OUT, "screenshots", "en"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "promo"), exist_ok=True)

    imgs = {
        os.path.join(OUT, "screenshots", "en", "screenshot-1-browser.png"): make_screenshot_browser(),
        os.path.join(OUT, "screenshots", "en", "screenshot-2-palette.png"): make_screenshot_palette(),
        os.path.join(OUT, "promo", "440x280.png"): make_promo_small(),
        os.path.join(OUT, "promo", "1400x560.png"): make_promo_big(),
    }
    for path, im in imgs.items():
        im.save(path)
        print("saved:", path, im.size)

if __name__ == "__main__":
    main()
