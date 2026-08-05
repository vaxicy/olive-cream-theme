#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generate Chrome Web Store screenshot #1 for "Olive Cream Theme" using Playwright.
Renders a realistic Chrome New Tab Page in headless Chromium with theme colors
read directly from manifest.json, then screenshots it at 1280x800.
"""

import json
import os
from pathlib import Path

try:
    from playwright.sync_api import sync_playwright
except ImportError as e:
    raise SystemExit(
        "Playwright is required. Install it with:\n"
        "  pip install playwright\n"
        "  playwright install chromium\n"
    ) from e

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "manifest.json"
OUT_DIR = ROOT / "store-assets" / "screenshots" / "en"
OUT_FILE = OUT_DIR / "screenshot-1-browser.png"


def rgb_to_hex(rgb):
    return "#%02X%02X%02X" % tuple(rgb)


def load_theme_colors():
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    c = data["theme"]["colors"]
    return {
        "frame": rgb_to_hex(c["frame"]),
        "frameInactive": rgb_to_hex(c.get("frame_inactive", c["frame"])),
        "toolbar": rgb_to_hex(c["toolbar"]),
        "tabText": rgb_to_hex(c["tab_text"]),
        "tabBackgroundText": rgb_to_hex(c["tab_background_text"]),
        "bookmarkText": rgb_to_hex(c["bookmark_text"]),
        "ntpBackground": rgb_to_hex(c["ntp_background"]),
        "ntpText": rgb_to_hex(c["ntp_text"]),
        "ntpLink": rgb_to_hex(c["ntp_link"]),
        "ntpHeader": rgb_to_hex(c["ntp_header"]),
        "buttonBackground": rgb_to_hex(c["button_background"]),
        "toolbarButtonIcon": rgb_to_hex(c["toolbar_button_icon"]),
        "toolbarButtonIconHover": rgb_to_hex(c["toolbar_button_icon_hover"]),
        "toolbarButtonBackgroundHover": rgb_to_hex(c["toolbar_button_background_hover"]),
        "toolbarButtonBackgroundPressed": rgb_to_hex(c["toolbar_button_background_pressed"]),
        "omniboxText": rgb_to_hex(c["omnibox_text"]),
        "omniboxBackground": rgb_to_hex(c["omnibox_background"]),
    }


def build_html(colors):
    c = colors
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=1280, initial-scale=1.0">
<title>Olive Cream Theme Screenshot</title>
<style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{
  width: 100%;
  height: 100%;
  min-width: 1280px;
  min-height: 800px;
  overflow: hidden;
  font-family: "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  background: {c["ntpBackground"]};
  color: {c["ntpText"]};
}}
.window-frame {{
  height: 4px;
  background: {c["frame"]};
}}
.tab-bar {{
  height: 48px;
  background: {c["frame"]};
  display: flex;
  align-items: flex-end;
  padding: 0 14px;
  gap: 6px;
}}
.tab {{
  height: 40px;
  border-radius: 10px 10px 0 0;
  display: flex;
  align-items: center;
  padding: 0 34px 0 34px;
  font-size: 14px;
  position: relative;
}}
.tab.inactive {{
  background: {c["frame"]};
  color: {c["tabBackgroundText"]};
  border: 1px solid rgba(120,130,112,0.18);
  border-bottom: none;
}}
.tab.active {{
  background: {c["toolbar"]};
  color: {c["tabText"]};
  z-index: 1;
}}
.tab-close {{
  position: absolute;
  right: 12px;
  top: 50%;
  transform: translateY(-50%);
  width: 12px;
  height: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}}
.tab-close::before, .tab-close::after {{
  content: "";
  position: absolute;
  width: 10px;
  height: 1px;
  background: {c["tabBackgroundText"]};
}}
.tab-close::before {{ transform: rotate(45deg); }}
.tab-close::after {{ transform: rotate(-45deg); }}
.new-tab {{
  width: 30px;
  height: 30px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: {c["tabBackgroundText"]};
  font-size: 18px;
  margin-bottom: 5px;
}}
.toolbar {{
  height: 44px;
  background: {c["toolbar"]};
  display: flex;
  align-items: center;
  padding: 0 14px;
}}
.nav-btns {{
  display: flex;
  align-items: center;
  gap: 22px;
  margin-right: 18px;
}}
.nav-btn {{
  width: 16px;
  height: 16px;
  color: {c["toolbarButtonIcon"]};
}}
.omnibox {{
  flex: 1;
  height: 32px;
  max-width: 930px;
  background: {c["omniboxBackground"]};
  border: 1px solid #E1DCD1;
  border-radius: 16px;
  display: flex;
  align-items: center;
  padding: 0 12px;
  gap: 10px;
}}
.site-icon {{
  width: 16px;
  height: 16px;
  border-radius: 50%;
  background: {c["frame"]};
}}
.omnibox-text {{
  flex: 1;
  font-size: 14px;
  color: {c["tabBackgroundText"]};
}}
.ai-badge {{
  font-size: 11px;
  color: #C8A96B;
  background: rgba(240, 245, 255, 0.7);
  padding: 2px 8px;
  border-radius: 10px;
}}
.toolbar-icons {{
  display: flex;
  align-items: center;
  gap: 12px;
  margin-left: 14px;
}}
.toolbar-icon {{
  width: 14px;
  height: 14px;
  border-radius: 50%;
  background: {c["frame"]};
}}
.bookmark-bar {{
  height: 32px;
  background: {c["toolbar"]};
  display: flex;
  align-items: center;
  padding: 0 14px;
  gap: 28px;
  font-size: 12px;
  color: {c["bookmarkText"]};
}}
.top-links {{
  position: absolute;
  top: 136px;
  right: 18px;
  display: flex;
  align-items: center;
  gap: 24px;
  font-size: 13px;
  color: {c["tabBackgroundText"]};
}}
.menu-grid {{
  width: 16px;
  height: 16px;
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 2px;
}}
.menu-grid span {{
  background: {c["tabBackgroundText"]};
  border-radius: 1px;
}}
.avatar {{
  width: 22px;
  height: 22px;
  border-radius: 50%;
  background: #C8A96B;
}}
.main {{
  position: relative;
  height: calc(800px - 4px - 48px - 44px - 32px);
  display: flex;
  flex-direction: column;
  align-items: center;
  padding-top: 108px;
}}
.logo {{
  font-size: 92px;
  font-weight: 600;
  letter-spacing: -6px;
  margin-bottom: 34px;
  font-family: "Product Sans", "Segoe UI", sans-serif;
}}
.logo .g1 {{ color: #4285F4; }}
.logo .o1 {{ color: #EA4335; }}
.logo .o2 {{ color: #FBBC05; }}
.logo .g2 {{ color: #4285F4; }}
.logo .l  {{ color: #34A853; }}
.logo .e  {{ color: #EA4335; }}
.search-box {{
  width: 600px;
  height: 52px;
  background: #FFFFFF;
  border: 1px solid #E1DCD1;
  border-radius: 26px;
  display: flex;
  align-items: center;
  padding: 0 20px;
  gap: 14px;
  margin-bottom: 50px;
}}
.search-icon {{
  width: 20px;
  height: 20px;
  position: relative;
}}
.search-icon::before {{
  content: "";
  position: absolute;
  width: 10px;
  height: 10px;
  border: 2px solid {c["toolbarButtonIcon"]};
  border-radius: 50%;
  top: 0;
  left: 0;
}}
.search-icon::after {{
  content: "";
  position: absolute;
  width: 7px;
  height: 2px;
  background: {c["toolbarButtonIcon"]};
  transform: rotate(45deg);
  bottom: 3px;
  right: 2px;
}}
.search-placeholder {{
  flex: 1;
  font-size: 16px;
  color: {c["tabBackgroundText"]};
}}
.mic-icon, .lens-icon {{
  width: 20px;
  height: 20px;
  color: {c["toolbarButtonIcon"]};
}}
.shortcuts {{
  display: flex;
  gap: 48px;
}}
.shortcut {{
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 14px;
}}
.tile {{
  width: 64px;
  height: 64px;
  border-radius: 16px;
  background: #FFFDF8;
  border: 1px solid #E1DCD1;
  display: flex;
  align-items: center;
  justify-content: center;
}}
.tile-label {{
  font-size: 13px;
  color: {c["ntpText"]};
}}
.youtube-play {{
  width: 28px;
  height: 20px;
  background: #FF0000;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
}}
.youtube-play::after {{
  content: "";
  width: 0;
  height: 0;
  border-top: 5px solid transparent;
  border-bottom: 5px solid transparent;
  border-left: 8px solid #FFFFFF;
  margin-left: 2px;
}}
.cws-bag {{
  width: 24px;
  height: 20px;
  background: #F5F5F5;
  border: 1px solid {c["toolbarButtonIcon"]};
  border-radius: 4px;
  position: relative;
}}
.cws-bag::before {{
  content: "";
  position: absolute;
  top: -6px;
  left: 4px;
  width: 14px;
  height: 10px;
  border: 2px solid {c["toolbarButtonIcon"]};
  border-bottom: none;
  border-radius: 8px 8px 0 0;
}}
.cws-dots {{
  position: absolute;
  bottom: 4px;
  left: 3px;
  display: flex;
  gap: 3px;
}}
.cws-dots span {{
  width: 5px;
  height: 5px;
  border-radius: 50%;
}}
.plus {{
  width: 24px;
  height: 24px;
  position: relative;
}}
.plus::before, .plus::after {{
  content: "";
  position: absolute;
  background: {c["toolbarButtonIcon"]};
  border-radius: 1px;
}}
.plus::before {{ width: 16px; height: 2px; top: 11px; left: 4px; }}
.plus::after {{ width: 2px; height: 16px; top: 4px; left: 11px; }}
.customize {{
  position: absolute;
  bottom: 24px;
  right: 24px;
  height: 36px;
  padding: 0 16px;
  background: rgba(255, 255, 255, 0.9);
  border: 1px solid #E1DCD1;
  border-radius: 18px;
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: {c["ntpText"]};
}}
.pencil {{
  width: 12px;
  height: 12px;
  position: relative;
}}
.pencil::before {{
  content: "";
  position: absolute;
  width: 0;
  height: 0;
  border-left: 4px solid transparent;
  border-right: 4px solid transparent;
  border-top: 8px solid {c["toolbarButtonIcon"]};
  top: 0;
  left: 2px;
}}
</style>
</head>
<body>
  <div class="window-frame"></div>
  <div class="tab-bar">
    <div class="tab inactive">Extensions</div>
    <div class="tab active">New Tab<div class="tab-close"></div></div>
    <div class="new-tab">+</div>
  </div>
  <div class="toolbar">
    <div class="nav-btns">
      <svg class="nav-btn" viewBox="0 0 16 16"><path fill="currentColor" d="M4 8l6-6v12z"/></svg>
      <svg class="nav-btn" viewBox="0 0 16 16"><path fill="currentColor" d="M12 8L6 2v12z"/></svg>
      <svg class="nav-btn" viewBox="0 0 16 16"><path fill="none" stroke="currentColor" stroke-width="1.5" d="M2 8a6 6 0 1 1 11.6 2"/><path fill="currentColor" d="M16 6l-2 4-2-4z"/></svg>
      <svg class="nav-btn" viewBox="0 0 16 16"><path fill="currentColor" d="M8 2l-6 6h4v6h4v-6h4z"/></svg>
    </div>
    <div class="omnibox">
      <div class="site-icon"></div>
      <div class="omnibox-text">Search Google or type a URL</div>
      <div class="ai-badge">AI Mode</div>
    </div>
    <div class="toolbar-icons">
      <div class="toolbar-icon" style="background:{c['ntpLink']}"></div>
      <div class="toolbar-icon" style="background:{c['ntpLink']}"></div>
      <div class="toolbar-icon" style="background:{c['ntpLink']}"></div>
    </div>
  </div>
  <div class="bookmark-bar">
    <span>Apps</span><span>AI</span><span>UI</span><span>Tools</span><span>Models</span><span>Nav</span><span>G</span><span>Dev</span><span>Temp</span><span>API</span>
  </div>
  <div class="top-links">
    <span>Gmail</span>
    <span>Images</span>
    <div class="menu-grid"><span></span><span></span><span></span><span></span><span></span><span></span><span></span><span></span><span></span></div>
    <div class="avatar"></div>
  </div>
  <div class="main">
    <div class="logo">
      <span class="g1">G</span><span class="o1">o</span><span class="o2">o</span><span class="g2">g</span><span class="l">l</span><span class="e">e</span>
    </div>
    <div class="search-box">
      <div class="search-icon"></div>
      <div class="search-placeholder">Search Google or type a URL</div>
      <svg class="mic-icon" viewBox="0 0 20 20"><path fill="none" stroke="currentColor" stroke-width="2" d="M10 14v3"/><path fill="none" stroke="currentColor" stroke-width="2" d="M6 10a4 4 0 0 0 8 0"/><rect x="6" y="3" width="8" height="10" rx="4" fill="none" stroke="currentColor" stroke-width="2"/></svg>
      <svg class="lens-icon" viewBox="0 0 20 20"><circle cx="10" cy="10" r="7" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="10" cy="10" r="3" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>
    </div>
    <div class="shortcuts">
      <div class="shortcut">
        <div class="tile"><div class="youtube-play"></div></div>
        <div class="tile-label">YouTube</div>
      </div>
      <div class="shortcut">
        <div class="tile"><div class="cws-bag"><div class="cws-dots"><span style="background:#EA4335"></span><span style="background:#FBBC05"></span><span style="background:#34A853"></span></div></div></div>
        <div class="tile-label">Chrome Web Store</div>
      </div>
      <div class="shortcut">
        <div class="tile"><div class="plus"></div></div>
        <div class="tile-label">Add shortcut</div>
      </div>
    </div>
    <div class="customize"><div class="pencil"></div>Customize Chrome</div>
  </div>
</body>
</html>"""


def screenshot(html_content: str, out_path: Path, width: int = 1280, height: int = 800):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context(
            viewport={"width": width, "height": height},
            device_scale_factor=1,
        )
        page = context.new_page()
        page.set_content(html_content)
        page.wait_for_load_state("networkidle")
        page.screenshot(
            path=str(out_path),
            full_page=False,
            clip={"x": 0, "y": 0, "width": width, "height": height},
        )
        context.close()
        browser.close()


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    colors = load_theme_colors()
    html = build_html(colors)
    screenshot(html, OUT_FILE)
    print("saved:", OUT_FILE)


if __name__ == "__main__":
    main()
