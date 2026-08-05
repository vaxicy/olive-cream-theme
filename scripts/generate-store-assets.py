#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generate Chrome Web Store assets for "Olive Cream Theme".
- Screenshots (English only): store-assets/screenshots/en/
- Promo tiles (English only): store-assets/promo/ 440x280 + 1400x560

Screenshot #1 is generated with a headless browser (Playwright) for realism.
Screenshot #2 and promo tiles are code-drawn with PIL.
"""

from PIL import Image, ImageDraw, ImageFont
import os
import subprocess
import sys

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
#  Chrome New Tab Page mockup (used by screenshot 1)
# ============================================================
def ntp_mockup(W, H):
    """Draw a realistic Chrome New Tab Page screenshot using the theme palette."""
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img, "RGBA")
    s = W / 1280.0

    # ---------- top window frame ----------
    d.rectangle([0, 0, W, int(4 * s)], fill=FRAME)

    # ---------- tab bar ----------
    tab_h = int(40 * s)
    tab_y = int(8 * s)
    # inactive tab
    in_x = int(14 * s)
    in_w = int(180 * s)
    d.rounded_rectangle([in_x, tab_y, in_x + in_w, tab_y + tab_h],
                        radius=int(10 * s), fill=FRAME)
    # active tab
    ac_x = in_x + in_w + int(6 * s)
    ac_w = int(200 * s)
    d.rounded_rectangle([ac_x, tab_y, ac_x + ac_w, tab_y + tab_h],
                        radius=int(10 * s), fill=CREAM)
    tf = font(int(14 * s))
    draw_left(d, in_x + int(34 * s), tab_y + tab_h / 2, "Extensions", tf, TEXT_SOFT)
    draw_left(d, ac_x + int(34 * s), tab_y + tab_h / 2, "New Tab", tf, TEXT)
    # close 'x' on active tab
    cx = ac_x + ac_w - int(22 * s)
    cy = tab_y + tab_h / 2
    d.line([(cx - 4, cy - 4), (cx + 4, cy + 4)], fill=TEXT_SOFT, width=1)
    d.line([(cx - 4, cy + 4), (cx + 4, cy - 4)], fill=TEXT_SOFT, width=1)
    # new-tab '+' button
    plus_x = ac_x + ac_w + int(14 * s)
    d.line([(plus_x - 4, tab_y + tab_h / 2), (plus_x + 4, tab_y + tab_h / 2)], fill=TEXT_SOFT, width=1)
    d.line([(plus_x, tab_y + tab_h / 2 - 4), (plus_x, tab_y + tab_h / 2 + 4)], fill=TEXT_SOFT, width=1)

    # ---------- toolbar / omnibox row ----------
    bar_y = tab_y + tab_h + int(6 * s)
    bar_h = int(44 * s)
    d.rectangle([0, bar_y, W, bar_y + bar_h], fill=CREAM)

    # nav buttons (left)
    nx = int(18 * s)
    ny = bar_y + bar_h / 2
    # back arrow
    d.polygon([(nx, ny - 5), (nx - 5, ny), (nx, ny + 5)], fill=TEXT_SOFT)
    d.line([(nx - 5, ny), (nx + 5, ny)], fill=TEXT_SOFT, width=1)
    nx += int(32 * s)
    # forward arrow
    d.polygon([(nx, ny - 5), (nx + 5, ny), (nx, ny + 5)], fill=TEXT_SOFT)
    d.line([(nx - 5, ny), (nx + 5, ny)], fill=TEXT_SOFT, width=1)
    nx += int(32 * s)
    # refresh circle arrow
    d.arc([nx - 6, ny - 6, nx + 6, ny + 6], start=30, end=330, fill=TEXT_SOFT, width=2)
    d.polygon([(nx + 5, ny - 3), (nx + 8, ny - 8), (nx + 2, ny - 7)], fill=TEXT_SOFT)
    nx += int(32 * s)
    # home icon
    d.polygon([(nx, ny - 6), (nx - 7, ny + 1), (nx - 4, ny + 1), (nx - 4, ny + 6),
               (nx + 4, ny + 6), (nx + 4, ny + 1), (nx + 7, ny + 1)], fill=TEXT_SOFT)

    # omnibox
    ox = int(130 * s)
    oy = bar_y + int(6 * s)
    ow = W - ox - int(220 * s)
    oh = int(32 * s)
    d.rounded_rectangle([ox, oy, ox + ow, oy + oh], radius=int(16 * s),
                        fill=CREAM_LT, outline=LINE, width=max(1, int(s)))
    # site info / Google icon
    d.ellipse([ox + int(10 * s), oy + oh / 2 - int(7 * s),
               ox + int(24 * s), oy + oh / 2 + int(7 * s)], fill=FRAME)
    of = font(int(14 * s))
    draw_left(d, ox + int(34 * s), oy + oh / 2, "Search Google or type a URL", of, TEXT_SOFT)
    # AI mode badge (right side of omnibox)
    ai_w = int(70 * s)
    ai_x = ox + ow - ai_w - int(10 * s)
    d.rounded_rectangle([ai_x, oy + int(5 * s), ai_x + ai_w, oy + oh - int(5 * s)],
                        radius=int(10 * s), fill=(240, 245, 255, 180))
    draw_center(d, ai_x + ai_w / 2, oy + oh / 2, "AI Mode", font(int(11 * s)), ACCENT)

    # toolbar extension icons (right)
    ex_x = W - int(18 * s)
    for _ in range(5):
        d.ellipse([ex_x - int(7 * s), ny - int(7 * s), ex_x + int(7 * s), ny + int(7 * s)], fill=FRAME)
        ex_x -= int(26 * s)

    # ---------- bookmarks bar ----------
    bm_y = bar_y + bar_h + int(2 * s)
    bm_h = int(32 * s)
    d.rectangle([0, bm_y, W, bm_y + bm_h], fill=CREAM)
    bmf = font(int(12 * s))
    bmx = int(14 * s)
    for name in ["Apps", "AI", "UI", "Tools", "Models", "Nav", "G", "Dev", "Temp", "API"]:
        draw_left(d, bmx, bm_y + bm_h / 2, name, bmf, TEXT_SOFT)
        bmx += text_w(d, name, bmf) + int(28 * s)

    # ---------- main content: Google logo ----------
    logo_y = bm_y + bm_h + int(120 * s)
    logo_f = font(int(92 * s), bold=True)
    # theme-aware "Google" palette: warm gold + olive green alternation
    colors = [ACCENT, ACTIVE_TAB, ACCENT, ACTIVE_TAB, ACCENT, ACTIVE_TAB]
    letters = ["G", "o", "o", "g", "l", "e"]
    # compute total width with tight tracking (0.78 of each letter's advance)
    tracking = 0.78
    total = sum(text_w(d, ch, logo_f) * tracking for ch in letters)
    lx = (W - total) / 2
    for ch, col in zip(letters, colors):
        w = text_w(d, ch, logo_f)
        draw_center(d, lx + w / 2, logo_y, ch, logo_f, col)
        lx += w * tracking

    # ---------- search box ----------
    sb_y = logo_y + int(70 * s)
    sb_h = int(52 * s)
    sb_x = int(W / 2 - 300 * s)
    sb_w = int(600 * s)
    d.rounded_rectangle([sb_x, sb_y, sb_x + sb_w, sb_y + sb_h], radius=int(26 * s),
                        fill=WHITE, outline=LINE, width=1)
    # search icon
    si_x = sb_x + int(20 * s)
    si_y = sb_y + sb_h / 2
    d.ellipse([si_x - 6, si_y - 6, si_x + 2, si_y + 2], outline=TEXT_SOFT, width=2)
    d.line([(si_x + 2, si_y + 2), (si_x + 7, si_y + 7)], fill=TEXT_SOFT, width=2)
    sf2 = font(int(16 * s))
    draw_left(d, sb_x + int(44 * s), sb_y + sb_h / 2, "Search Google or type a URL", sf2, TEXT_SOFT)
    # mic icon
    mic_x = sb_x + sb_w - int(54 * s)
    d.ellipse([mic_x - 5, si_y - 6, mic_x + 5, si_y + 2], outline=TEXT_SOFT, width=2)
    d.line([(mic_x, si_y + 2), (mic_x, si_y + 7)], fill=TEXT_SOFT, width=2)
    d.arc([mic_x - 7, si_y - 4, mic_x + 7, si_y + 8], start=0, end=180, fill=TEXT_SOFT, width=2)
    # camera / lens icon
    cam_x = sb_x + sb_w - int(24 * s)
    d.ellipse([cam_x - 7, si_y - 7, cam_x + 7, si_y + 7], outline=TEXT_SOFT, width=2)
    d.ellipse([cam_x - 2, si_y - 2, cam_x + 2, si_y + 2], outline=TEXT_SOFT, width=1)

    # ---------- shortcuts ----------
    sc_y = sb_y + sb_h + int(50 * s)
    sc_size = int(64 * s)
    gap = int(48 * s)
    total_w = 3 * sc_size + 2 * gap
    sx = (W - total_w) / 2

    # YouTube tile
    d.rounded_rectangle([sx, sc_y, sx + sc_size, sc_y + sc_size],
                        radius=int(16 * s), fill=CARD, outline=LINE, width=1)
    yt_cx = sx + sc_size / 2
    yt_cy = sc_y + sc_size / 2
    d.rounded_rectangle([yt_cx - 14, yt_cy - 10, yt_cx + 14, yt_cy + 10],
                        radius=int(6 * s), fill=(255, 0, 0))
    d.polygon([(yt_cx - 4, yt_cy - 5), (yt_cx + 6, yt_cy), (yt_cx - 4, yt_cy + 5)], fill=WHITE)
    nf = font(int(13 * s))
    draw_center(d, sx + sc_size / 2, sc_y + sc_size + int(18 * s), "YouTube", nf, TEXT)
    sx += sc_size + gap

    # Chrome Web Store tile
    d.rounded_rectangle([sx, sc_y, sx + sc_size, sc_size + sc_y],
                        radius=int(16 * s), fill=CARD, outline=LINE, width=1)
    cws_cx = sx + sc_size / 2
    cws_cy = sc_y + sc_size / 2
    # shopping bag body
    d.rounded_rectangle([cws_cx - 12, cws_cy - 8, cws_cx + 12, cws_cy + 12],
                        radius=int(5 * s), fill=(245, 245, 245), outline=TEXT_SOFT, width=1)
    # handle
    d.arc([cws_cx - 8, cws_cy - 16, cws_cx + 8, cws_cy + 2], start=0, end=180,
          fill=TEXT_SOFT, width=2)
    # chrome colors dots
    d.ellipse([cws_cx - 7, cws_cy - 2, cws_cx - 3, cws_cy + 2], fill=(234, 67, 53))
    d.ellipse([cws_cx - 1, cws_cy - 2, cws_cx + 3, cws_cy + 2], fill=(251, 188, 5))
    d.ellipse([cws_cx + 5, cws_cy - 2, cws_cx + 9, cws_cy + 2], fill=(52, 168, 83))
    draw_center(d, sx + sc_size / 2, sc_y + sc_size + int(18 * s), "Chrome Web Store", nf, TEXT)
    sx += sc_size + gap

    # Add shortcut tile
    d.rounded_rectangle([sx, sc_y, sx + sc_size, sc_y + sc_size],
                        radius=int(16 * s), fill=CARD, outline=LINE, width=1)
    plus_cx = sx + sc_size / 2
    plus_cy = sc_y + sc_size / 2
    d.line([(plus_cx - 8, plus_cy), (plus_cx + 8, plus_cy)], fill=TEXT_SOFT, width=2)
    d.line([(plus_cx, plus_cy - 8), (plus_cx, plus_cy + 8)], fill=TEXT_SOFT, width=2)
    draw_center(d, sx + sc_size / 2, sc_y + sc_size + int(18 * s), "Add shortcut", nf, TEXT)

    # ---------- top-right Gmail / Images links ----------
    rf = font(int(13 * s))
    rx = W - int(120 * s)
    draw_left(d, rx, int(50 * s), "Gmail", rf, TEXT_SOFT)
    rx += text_w(d, "Gmail", rf) + int(24 * s)
    draw_left(d, rx, int(50 * s), "Images", rf, TEXT_SOFT)
    # grid menu icon
    mx = rx + text_w(d, "Images", rf) + int(24 * s)
    my = int(50 * s)
    for row in range(3):
        for col in range(3):
            d.rectangle([mx + col * 5, my - 6 + row * 5, mx + 3 + col * 5, my - 3 + row * 5], fill=TEXT_SOFT)
    # avatar
    ax = mx + int(28 * s)
    d.ellipse([ax - 10, my - 10, ax + 10, my + 10], fill=ACCENT)

    # ---------- bottom-right customize button ----------
    cb_w = int(150 * s)
    cb_h = int(36 * s)
    cb_x = W - cb_w - int(24 * s)
    cb_y = H - cb_h - int(24 * s)
    d.rounded_rectangle([cb_x, cb_y, cb_x + cb_w, cb_y + cb_h], radius=int(18 * s),
                        fill=(255, 255, 255, 230), outline=LINE, width=1)
    # pencil icon
    px = cb_x + int(16 * s)
    py = cb_y + cb_h / 2
    d.polygon([(px - 4, py + 4), (px, py - 4), (px + 4, py + 4)], fill=TEXT_SOFT)
    cf = font(int(13 * s))
    draw_left(d, px + int(12 * s), py, "Customize Chrome", cf, TEXT)

    return img


# ============================================================
#  Screenshot 1: realistic Chrome New Tab Page
# ============================================================
def make_screenshot_browser():
    W, H = 1280, 800
    return ntp_mockup(W, H)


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

    # leaf decoration (top right, fully inside bounds, moved up a bit)
    draw_leaf(d, W - 170, 100, 130, ACTIVE_TAB, angle=25)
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


def run_headless_screenshot():
    script = os.path.join(os.path.dirname(__file__), "generate-screenshot-headless.py")
    print("running headless screenshot script:", script)
    subprocess.check_call([sys.executable, script])


def main():
    os.makedirs(os.path.join(OUT, "screenshots", "en"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "promo"), exist_ok=True)

    # Screenshot #1: headless browser (Playwright) for realistic Chrome NTP
    run_headless_screenshot()

    # Screenshot #2 + promo tiles: PIL
    imgs = {
        os.path.join(OUT, "screenshots", "en", "screenshot-2-palette.png"): make_screenshot_palette(),
        os.path.join(OUT, "promo", "440x280.png"): make_promo_small(),
        os.path.join(OUT, "promo", "1400x560.png"): make_promo_big(),
    }
    for path, im in imgs.items():
        im.save(path)
        print("saved:", path, im.size)

if __name__ == "__main__":
    main()
