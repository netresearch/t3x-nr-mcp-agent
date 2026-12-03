#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["cairosvg"]
# ///
# SPDX-License-Identifier: GPL-2.0-or-later
# SPDX-FileCopyrightText: Netresearch DTT GmbH
"""Render the social preview cards.

One 1200x630 card per language, built from the headline the page itself renders,
so the preview cannot say something the page does not. Output is committed:
og:image has to resolve, and the card only changes when the headline does.

    uv run scripts/render_og.py
"""

from __future__ import annotations

import atexit
import html
import json
import os
import shutil
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONTENT = HERE / "content"
ASSETS = HERE / "assets"

FONTS = ASSETS / "fonts"
LOGO = HERE / "lufox_horizontal_schwarz-blau.svg"

# Lufox tokens: surface-100, brand blue, ink and ink-muted.
BACKGROUND = "#F5F3EE"
BLUE = "#2563EB"
TEXT = "#15171C"
MUTED = "#3D4048"

# Cairo finds fonts through fontconfig only. Point it at the page's own woff2
# files so the card uses Manrope and IBM Plex Sans rather than a system
# fallback. The @fontsource Manrope files name their family "Manrope
# ExtraLight"; the alias maps the CSS name onto it.
_FONTCONFIG_DIR = tempfile.mkdtemp(prefix="render-og-fonts-")
atexit.register(shutil.rmtree, _FONTCONFIG_DIR, ignore_errors=True)
_FONTCONFIG = Path(_FONTCONFIG_DIR) / "fonts.conf"
_FONTCONFIG.write_text(
    f"""<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig>
  <include ignore_missing="yes">/etc/fonts/fonts.conf</include>
  <dir>{html.escape(str(FONTS))}</dir>
  <cachedir>{html.escape(_FONTCONFIG_DIR)}</cachedir>
  <alias binding="same"><family>Manrope</family><prefer><family>Manrope ExtraLight</family></prefer></alias>
</fontconfig>
""",
    encoding="utf-8",
)
os.environ["FONTCONFIG_FILE"] = str(_FONTCONFIG)

# Imported after FONTCONFIG_FILE is set: fontconfig reads it when cairo loads.
import cairosvg

SUBTITLE = {
    "en": "Alpha — reads by default, asks before it writes",
    "de": "Alpha – liest standardmäßig, fragt vor dem Schreiben",
}


def wrap(text: str, width: int) -> list[str]:
    lines: list[str] = []
    current = ""
    for word in text.split():
        candidate = f"{current} {word}".strip()
        if len(candidate) > width and current:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines


def card(title: str, subtitle: str) -> str:
    lines = wrap(title, 26)
    tspans = "".join(
        f'<tspan x="72" dy="{0 if index == 0 else 78}">{html.escape(line)}</tspan>'
        for index, line in enumerate(lines)
    )
    # Anchor the block so one-line and three-line titles both sit sensibly.
    baseline = 330 - (len(lines) - 1) * 39
    # Nest the logo's own markup: cairosvg does not scale an SVG <image> to its box.
    logo = LOGO.read_text(encoding="utf-8")
    logo = logo[logo.index(">", logo.index("<svg")) + 1 : logo.rindex("</svg>")]

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">
  <rect width="1200" height="630" fill="{BACKGROUND}"/>
  <rect width="1200" height="10" fill="{BLUE}"/>
  <rect x="72" y="{baseline - 110}" width="120" height="8" fill="{BLUE}"/>
  <svg x="72" y="72" width="192" height="48" viewBox="134.3 94.6 1340.4 335.4">{logo}</svg>
  <text x="72" y="{baseline}" font-family="Manrope" font-size="66"
        font-weight="800" letter-spacing="-2" fill="{TEXT}">{tspans}</text>
  <text x="72" y="558" font-family="IBM Plex Sans" font-size="26"
        fill="{MUTED}">{html.escape(subtitle)}</text>
</svg>"""


def main() -> None:
    for lang in ("en", "de"):
        content = json.loads((CONTENT / f"{lang}.json").read_text(encoding="utf-8"))
        target = ASSETS / f"og-mcp-agent-{lang}.png"
        cairosvg.svg2png(
            bytestring=card(content["hero"]["title"], SUBTITLE[lang]).encode("utf-8"),
            write_to=str(target),
            output_width=1200,
            output_height=630,
        )
        print(f"Wrote {target}")


if __name__ == "__main__":
    main()
