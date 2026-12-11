#!/usr/bin/env python3
"""Sistema visual del perfil de NewtonSupreme.

SVG a 760 px, paleta Rial (#ACE524), negro y blanco.
Las métricas salen de la API de GitHub. Si un campo falla, se conserva
la última instantánea real. Las tarjetas de proyectos son WebP en
assets/showcases/ y no se regeneran en este script.

Los <img> del README no llevan height: el WebView de GitHub en Android
conserva esa altura cuando el ancho se reduce y abre un hueco blanco.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date, timedelta
from pathlib import Path

import marks

USER = os.environ.get("GH_USER", "NewtonSupreme")
ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "scripts" / "metrics_snapshot.json"
MANIFEST = ROOT / "scripts" / "showcase_manifest.json"

FONT = "'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
MID = " · "
W = 760

# Verde exacto de la marca Rial: variable CSS --rial en somosrial.com.
RIAL = "#ACE524"
BLACK = "#0A0A0A"
INK = "#000000"
WHITE = "#FFFFFF"
MIST = "#F5F5F7"

MEDICORE_URL = "https://demo.medicore-app.workers.dev/"
LINKEDIN_URL = "https://www.linkedin.com/in/leandromarquezdev"
PORTFOLIO_URL = "https://leandro-marquez.netlify.app/"
EMAIL_URL = "mailto:ytleandroguerra100yt@gmail.com"
SNAKE_DARK = "https://raw.githubusercontent.com/NewtonSupreme/NewtonSupreme/output/github-contribution-grid-snake-dark.svg"
SNAKE_LIGHT = "https://raw.githubusercontent.com/NewtonSupreme/NewtonSupreme/output/github-contribution-grid-snake.svg"

EXCLUDED_LANGS = {"Hack", "Just"}
ISSUES: list[str] = []
SIZES: dict[str, tuple[int, int]] = {}

REGULAR = {
    " ": 28, "!": 29, '"': 47, "#": 63, "$": 64, "%": 98, "&": 67, "'": 30,
    "(": 36, ")": 36, "*": 50, "+": 66, ",": 29, "-": 46, ".": 29, "/": 36,
    "0": 63, "1": 56, "2": 61, "3": 62, "4": 65, "5": 59, "6": 62, "7": 57,
    "8": 62, "9": 62, ":": 29, ";": 30, "<": 66, "=": 66, ">": 66, "?": 56,
    "@": 102, "A": 69, "B": 67, "C": 73, "D": 72, "E": 67, "F": 61, "G": 78,
    "H": 74, "I": 28, "J": 57, "K": 67, "L": 57, "M": 90, "N": 75, "O": 78,
    "P": 67, "Q": 78, "R": 72, "S": 67, "T": 65, "U": 74, "V": 69, "W": 99,
    "X": 68, "Y": 68, "Z": 63, "[": 36, "\\": 36, "]": 36, "^": 47, "_": 59,
    "`": 33, "a": 56, "b": 61, "c": 57, "d": 61, "e": 58, "f": 37, "g": 61,
    "h": 59, "i": 24, "j": 26, "k": 55, "l": 24, "m": 88, "n": 59, "o": 60,
    "p": 61, "q": 61, "r": 38, "s": 53, "t": 33, "u": 59, "v": 56, "w": 82,
    "x": 55, "y": 56, "z": 55, "{": 43, "|": 33, "}": 43, "~": 66, "á": 56,
    "é": 58, "í": 28, "ó": 60, "ú": 59, "Á": 69, "É": 67, "Í": 28, "Ó": 78,
    "Ú": 74, "ñ": 59, "Ñ": 75, "ü": 59, "Ü": 74, "¿": 61, "¡": 33, "·": 33,
    "↗": 72,
}
BOLD = {
    " ": 28, "!": 34, '"': 55, "#": 65, "$": 65, "%": 102, "&": 72, "'": 34,
    "(": 38, ")": 38, "*": 56, "+": 68, ",": 33, "-": 47, ".": 33, "/": 39,
    "0": 67, "1": 56, "2": 63, "3": 65, "4": 68, "5": 62, "6": 65, "7": 58,
    "8": 65, "9": 65, ":": 33, ";": 34, "<": 68, "=": 68, ">": 68, "?": 61,
    "@": 102, "A": 75, "B": 72, "C": 74, "D": 72, "E": 67, "F": 61, "G": 78,
    "H": 75, "I": 28, "J": 58, "K": 72, "L": 61, "M": 93, "N": 76, "O": 78,
    "P": 67, "Q": 78, "R": 72, "S": 67, "T": 67, "U": 73, "V": 75, "W": 104,
    "X": 74, "Y": 73, "Z": 66, "[": 38, "\\": 39, "]": 38, "^": 58, "_": 58,
    "`": 37, "a": 58, "b": 63, "c": 59, "d": 63, "e": 60, "f": 40, "g": 63,
    "h": 62, "i": 28, "j": 30, "k": 58, "l": 28, "m": 91, "n": 62, "o": 61,
    "p": 63, "q": 63, "r": 41, "s": 56, "t": 37, "u": 62, "v": 60, "w": 85,
    "x": 58, "y": 60, "z": 57, "{": 47, "|": 37, "}": 47, "~": 68, "á": 58,
    "é": 60, "í": 31, "ó": 61, "ú": 62, "Á": 75, "É": 67, "Í": 30, "Ó": 78,
    "Ú": 73, "ñ": 62, "Ñ": 76, "ü": 62, "Ü": 73, "¿": 61, "¡": 34, "·": 33,
    "↗": 78,
}

# El modo oscuro se ve sobre #0d1117 y el claro sobre #ffffff.
# Cada uno alterna negro puro y blanco puro. El verde solo pinta acentos.
THEMES = {
    "dark": {
        "canvas": "#0A0A0A",
        "card": "#000000",
        "inset": "#141414",
        "text": "#FFFFFF",
        "muted": "#C8C8C8",
        "line": "#2A2A2A",
        "border": "#3A3A3A",
        "accent": "#ACE524",
        "lime": "#ACE524",
        "on_accent": "#000000",
        "track": "#1C1C1C",
    },
    "light": {
        "canvas": "#FFFFFF",
        "card": "#FFFFFF",
        "inset": "#F4F4F4",
        "text": "#000000",
        "muted": "#3A3A3A",
        "line": "#000000",
        "border": "#000000",
        "accent": "#000000",
        "lime": "#ACE524",
        "on_accent": "#000000",
        "track": "#F0F0F0",
    },
}

LANG_DARK = ["#ACE524", "#FFFFFF", "#C8C8C8", "#8A8A8A", "#5C5C5C", "#E8E8E8"]
LANG_LIGHT = ["#ACE524", "#000000", "#3A3A3A", "#6E6E6E", "#A3A3A3", "#D4D4D4"]

ACHIEVEMENTS = (
    "Diplomado IA 2026",
    "Fundador de NewApps",
    "Creador de MediCore",
)

LAYERS = (
    ("Frontend", "TypeScript · React · Next.js · Flutter"),
    ("Backend y banca", "Node.js · NestJS · Python · FastAPI · .NET · Bancamiga · BNC · Bancaribe"),
    ("IA y datos", "RAG · Agentes · Visión · PostgreSQL"),
    ("Infraestructura", "Docker · Cloudflare · Supabase · Vercel"),
)

FALLBACK = {
    "commits_year": 463,
    "public_repos": 15,
    "stars": 1,
    "current_streak": 1,
    "longest_streak": 19,
    "total_contributions": 1205,
    "weekly": [
        0, 0, 0, 0, 0, 0, 0, 0, 0, 8, 13, 16, 2, 3, 24, 45, 25, 33, 38, 3,
        36, 44, 49, 30, 17, 6, 41, 55, 17, 5, 47, 27, 33, 14, 90, 66, 15, 20,
        109, 23, 1, 2, 2, 21, 10, 19, 39, 40, 106, 0, 1, 0, 10,
    ],
    "languages": {
        "HTML": 508717, "CSS": 164039, "JavaScript": 279716, "PHP": 52175,
        "Hack": 20650, "Python": 208239, "Java": 22042, "TypeScript": 5534277,
        "PLpgSQL": 122930, "Shell": 20445, "Just": 7776, "Aiken": 9296,
    },
    "repos": {},
    "private_repos": 21,
    "contributions_span": 1295,
    "achievements": ["yolo"],
}

STYLE = """<style><![CDATA[
.pulse { animation: pulse 2.4s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
.sheen { animation: sheen 5.6s ease-in-out infinite; }
.draw { animation: draw 2.6s cubic-bezier(.22,.8,.3,1) forwards; }
.bar { transform-box: fill-box; transform-origin: left center; animation: bar 1.15s cubic-bezier(.2,.7,.2,1) forwards; }
@keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.45; } }
@keyframes sheen { from { transform: translateX(0); } to { transform: translateX(920px); } }
@keyframes draw { to { stroke-dashoffset: 0; } }
@keyframes bar { from { transform: scaleX(0.05); } to { transform: scaleX(1); } }
@media (prefers-reduced-motion: reduce) {
  .pulse, .sheen, .draw, .bar { animation: none; }
  .draw { stroke-dashoffset: 0; }
  .sheen { opacity: 0; }
}
]]></style>"""

SHADOW = (
    '<filter id="shadow" x="-25%" y="-25%" width="150%" height="160%">'
    '<feDropShadow dx="0" dy="10" stdDeviation="8" flood-color="#000000" flood-opacity="0.38"/>'
    "</filter>"
)


def esc(value: str) -> str:
    return (
        value.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def text_width(content: str, size: float, weight: int = 400, tracking: float = 0) -> float:
    table = BOLD if weight >= 700 else REGULAR
    width = sum(table.get(ch, 80) for ch in content) / 100 * size
    if tracking and content:
        width += tracking * (len(content) - 1)
    return width


def fit_size(content: str, max_width: float, size: int, weight: int = 400, minimum: int = 20, tracking: float = 0) -> int:
    current = size
    while current > minimum and text_width(content, current, weight, tracking) > max_width:
        current -= 1
    if text_width(content, current, weight, tracking) > max_width + 0.8:
        ISSUES.append(f"no cabe [{content}] a {current}px en {max_width:.0f}px")
    return current


def wrap_words(content: str, size: float, weight: int, max_width: float, tracking: float = 0) -> list[str]:
    def wrap_spaces(text: str) -> list[str]:
        words = text.split(" ")
        lines: list[str] = []
        current = ""
        for word in words:
            trial = word if not current else f"{current} {word}"
            if not current or text_width(trial, size, weight, tracking) <= max_width:
                current = trial
            else:
                lines.append(current)
                current = word
        if current:
            lines.append(current)
        return lines

    if " · " not in content:
        return wrap_spaces(content)
    parts = content.split(" · ")
    lines: list[str] = []
    current = ""
    for part in parts:
        trial = part if not current else f"{current} · {part}"
        if text_width(trial, size, weight, tracking) <= max_width:
            current = trial
            continue
        if current:
            lines.append(current)
        if text_width(part, size, weight, tracking) <= max_width:
            current = part
        else:
            lines.extend(wrap_spaces(part))
            current = ""
    if current:
        lines.append(current)
    return lines or [content]


def fmt_int(value: int) -> str:
    return f"{int(value):,}".replace(",", ".")


def fmt_pct(part: float) -> str:
    return f"{part:.1f}".replace(".", ",") + "%"


def theme_of(name: str) -> dict:
    return THEMES[name]


def track(tag: str, content: str, x: float, y: float, size: float, weight: int, anchor: str, tracking_value: float, box: tuple[float, float, float, float]) -> None:
    width = text_width(content, size, weight, tracking_value)
    if anchor == "start":
        left, right = x, x + width
    elif anchor == "end":
        left, right = x - width, x
    else:
        left, right = x - width / 2, x + width / 2
    top = y - size * 0.72
    bottom = y + size * 0.38
    x0, y0, x1, y1 = box
    if left < x0 - 1 or right > x1 + 1 or top < y0 - 1 or bottom > y1 + 1:
        ISSUES.append(
            f"{tag}: [{content}] x {left:.0f}-{right:.0f} y {top:.0f}-{bottom:.0f} caja {box}"
        )


def text(tag: str, content: str, x: float, y: float, size: float, fill: str, weight: int = 400, anchor: str = "start", tracking: float = 0, box: tuple[float, float, float, float] | None = None) -> str:
    if box is not None:
        track(tag, content, x, y, size, weight, anchor, tracking, box)
    space = f' letter-spacing="{tracking}"' if tracking else ""
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" fill="{fill}" font-size="{size}" font-weight="{weight}" '
        f'text-anchor="{anchor}" dominant-baseline="central"{space}>{esc(content)}</text>'
    )


def rect(x: float, y: float, w: float, h: float, rx: float, fill: str, stroke: str | None = None, sw: float = 0, extra: str = "") -> str:
    stroke_attr = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return (
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" '
        f'fill="{fill}"{stroke_attr}{extra}/>'
    )


def document(width: int, height: int, title: str, desc: str, body: str, motion: bool = False) -> str:
    style = STYLE if motion else ""
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{width}" height="{height}" viewBox="0 0 {width} {height}" preserveAspectRatio="xMidYMid meet" role="img" aria-label="{esc(title)}" font-family="{FONT}">
  <title>{esc(title)}</title>
  <desc>{esc(desc)}</desc>
  {style}
  <defs>{SHADOW}</defs>
  {body}
</svg>
'''


def backdrop(theme: str, width: int, height: int, animate: bool) -> str:
    t = theme_of(theme)
    sheen = '<rect class="sheen" x="-150" y="0" width="110" height="6" fill="#FFFFFF" opacity="0.72"/>' if animate else ""
    return f'''<defs>
    <clipPath id="frame"><rect width="{width}" height="{height}" rx="26"/></clipPath>
    <linearGradient id="sparkFill" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{t["lime"]}" stop-opacity="0.55"/>
      <stop offset="1" stop-color="{t["lime"]}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <g clip-path="url(#frame)">
    <rect width="{width}" height="{height}" fill="{t["canvas"]}"/>
    <rect width="{width}" height="6" fill="{t["lime"]}"/>
    {sheen}'''


def close_frame(theme: str, width: int, height: int) -> str:
    t = theme_of(theme)
    return (
        "</g>"
        f'<rect x="1.25" y="1.25" width="{width - 2.5}" height="{height - 2.5}" rx="25" fill="none" '
        f'stroke="{t["border"]}" stroke-width="2.5"/>'
    )


def remember(key: str, width: int, height: int) -> None:
    SIZES[key] = (width, height)


def build_hero(theme: str) -> str:
    t = theme_of(theme)
    tag = f"hero-{theme}"
    width = W
    badge = "DISPONIBLE PARA TRABAJO REMOTO"
    badge_size = fit_size(badge, 620, 20, 700, 16, 0.7)
    badge_x, badge_y, badge_h = 32, 26, 46
    text_x = 76
    badge_w = (text_x - badge_x) + text_width(badge, badge_size, 700, 0.7) + 20
    name = "Leandro Márquez"
    name_size = fit_size(name, width - 72, 62, 700, 46, -1.1)
    role = f"Ingeniero de Sistemas{MID}IA{MID}Full Stack"
    role_size = fit_size(role, width - 72, 26, 400, 20)
    line_b = f"Fundador de NewApps{MID}Venezuela"
    line_b_size = fit_size(line_b, width - 72, 24, 400, 18)
    name_y = 148
    handle_y = 206
    role_y = 250
    summa_y = 318
    line_y = 362
    height = 404
    box = (20, 14, width - 20, height - 14)
    handle_fill = t["lime"] if theme == "dark" else t["text"]
    parts = [
        backdrop(theme, width, height, True),
        f'<rect x="{badge_x}" y="{badge_y}" width="{badge_w:.1f}" height="{badge_h}" rx="23" fill="{t["lime"]}"/>',
        f'<circle class="pulse" cx="56" cy="{badge_y + badge_h / 2:.1f}" r="5.5" fill="#000000"/>',
        text(tag, badge, text_x, badge_y + badge_h / 2, badge_size, "#000000", 700, tracking=0.7, box=box),
        text(tag, name, 32, name_y, name_size, t["text"], 700, tracking=-1.1, box=box),
        text(tag, "@NewtonSupreme", 32, handle_y, 26, handle_fill, 700, box=box),
        text(tag, role, 32, role_y, role_size, t["muted"], 400, box=box),
        f'<rect x="32" y="282" width="64" height="6" rx="3" fill="{t["lime"]}"/>',
        text(tag, "Summa Cum Laude", 32, summa_y, 30, t["text"], 700, box=box),
        text(tag, line_b, 32, line_y, line_b_size, t["muted"], 400, box=box),
        close_frame(theme, width, height),
    ]
    remember("hero", width, height)
    return document(width, height, "Leandro Márquez, ingeniero de sistemas", "Disponible para trabajo remoto. Ingeniero de Sistemas, mención IA, Summa Cum Laude, fundador de NewApps.", "\n".join(parts), motion=True)


def green_pill(tag: str, label: str, x: float, y: float, size: int = 22, tracking: float = 1.1, box: tuple[float, float, float, float] | None = None) -> tuple[float, float, str]:
    width = text_width(label, size, 800, tracking) + 36
    height = size + 26
    node = "\n".join(
        [
            rect(x, y, width, height, height / 2, RIAL),
            text(tag, label, x + width / 2, y + height / 2, size, INK, 800, "middle", tracking, box=(x + 4, y, x + width - 4, y + height)),
        ]
    )
    return width, height, node


def chip_row(tag: str, items: list[tuple[str, str, str]], x: float, y: float, max_x: float, size: int = 26) -> tuple[list[str], float]:
    gap = 10
    height = size + 28
    while size >= 20:
        height = size + 28
        cursor = x
        fits = True
        widths = []
        for label, _fill, _color in items:
            width = text_width(label, size, 800, -0.3) + 36
            widths.append(width)
            cursor += width + gap
        if cursor - gap <= max_x + 1:
            break
        size -= 1
    else:
        fits = False
    height = size + 28
    cursor = x
    nodes: list[str] = []
    for (label, fill, color), width in zip(items, [text_width(label, size, 800, -0.3) + 36 for label, _, _ in items]):
        nodes.append(rect(cursor, y, width, height, height / 2, fill))
        nodes.append(
            text(
                tag,
                label,
                cursor + width / 2,
                y + height / 2,
                size,
                color,
                800,
                "middle",
                -0.3,
                box=(cursor + 2, y, cursor + width - 2, y + height),
            )
        )
        cursor += width + gap
    if not fits:
        ISSUES.append(f"{tag}: los chips no caben en {max_x - x:.0f}px")
    return nodes, height


def smooth_line(pts: list[tuple[float, float]]) -> str:
    if len(pts) < 2:
        return ""
    parts = [f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"]
    for index in range(1, len(pts) - 1):
        mx = (pts[index][0] + pts[index + 1][0]) / 2
        my = (pts[index][1] + pts[index + 1][1]) / 2
        parts.append(f"Q {pts[index][0]:.1f} {pts[index][1]:.1f} {mx:.1f} {my:.1f}")
    parts.append(f"L {pts[-1][0]:.1f} {pts[-1][1]:.1f}")
    return " ".join(parts)


def sparkline(weeks: list[int], x: float, y: float, w: float, h: float) -> str:
    vals = list(weeks[-52:] if len(weeks) > 52 else weeks)
    if len(vals) < 2:
        vals = [0, 0]
    peak = max(vals) or 1
    last = len(vals) - 1
    pts = []
    for index, value in enumerate(vals):
        px = x + w * index / last
        py = y + 8 + (h - 16) * (1 - value / peak)
        pts.append((px, py))
    line = "M " + " L ".join(f"{px:.1f} {py:.1f}" for px, py in pts)
    area = f"{line} L {pts[-1][0]:.1f} {y + h:.1f} L {pts[0][0]:.1f} {y + h:.1f} Z"
    length = 0.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        length += ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
    length = max(length, 1.0)
    end_x, end_y = pts[-1]
    return "\n".join(
        [
            f'<path d="{area}" fill="url(#sparkFill)"/>',
            f'<path class="draw" d="{line}" fill="none" stroke="{color}" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="{length:.1f}" stroke-dashoffset="{length:.1f}"/>',
            f'<circle class="pulse" cx="{end_x:.1f}" cy="{end_y:.1f}" r="5" fill="{color}"/>',
        ]
    )


def build_hero(theme: str) -> str:
    t = theme_of(theme)
    tag = f"hero-{theme}"
    width = W
    margin = 14
    card_x = margin
    card_w = width - margin * 2
    left = card_x + 32
    right = card_x + card_w - 32
    box = (left - 2, 0, right + 2, 4000)
    ink = t["hero_ink"]
    bg = t["hero_bg"]

    status = "DISPONIBLE · REMOTO"
    status_size = fit_size(status, 430, 26, 800, 20, 1.4)
    status_y = margin + 52
    name_size = 86
    name_y = advance(status_y, status_size, 28, name_size)
    name2_y = name_y + 78
    handle = "@NewtonSupreme"
    handle_size = 34
    handle_y = name2_y + 70
    handle_w = text_width(handle, handle_size, 800) + 40
    role = f"Ingeniero de Sistemas{MID}IA{MID}Full Stack"
    role_size = fit_size(role, right - left, 32, 700, 24)
    role_y = handle_y + 58
    chip_y = role_y + 40
    chips = [
        ("Summa Cum Laude", RIAL, INK),
        ("NewApps", ink, bg),
        ("Venezuela", ink, bg),
    ]
    chip_nodes, chip_h = chip_row(tag, chips, left, chip_y, right, 26)
    card_y = margin
    card_h = (chip_y + chip_h + 32) - card_y
    height = int(card_y + card_h + 22)

    handle_node = []
    if bg == BLACK:
        handle_node.append(text(tag, handle, left, handle_y, handle_size, RIAL, 800, box=box))
    else:
        handle_node.append(rect(left, handle_y - 26, handle_w, 52, 26, BLACK))
        handle_node.append(
            text(tag, handle, left + handle_w / 2, handle_y, handle_size, RIAL, 800, "middle", box=(left + 8, handle_y - 26, left + handle_w - 8, handle_y + 26))
        )

    body = "\n".join(
        [
            f'<clipPath id="heroClip"><rect x="{card_x}" y="{card_y}" width="{card_w}" height="{card_h:.0f}" rx="36"/></clipPath>',
            '<g filter="url(#shadow)">',
            '<g clip-path="url(#heroClip)">',
            rect(card_x, card_y, card_w, card_h, 36, bg),
            f'<circle cx="{card_x + card_w - 6:.0f}" cy="{card_y + 8}" r="118" fill="{RIAL}"/>',
            f'<circle class="pulse" cx="{left + 10:.0f}" cy="{status_y:.0f}" r="8" fill="{RIAL}"/>',
            text(tag, status, left + 28, status_y, status_size, ink, 800, tracking=1.4, box=box),
            text(tag, "Leandro", left, name_y, name_size, ink, 800, tracking=-3.2, box=box),
            text(tag, "Márquez", left, name2_y, name_size, ink, 800, tracking=-3.2, box=box),
            *handle_node,
            text(tag, role, left, role_y, role_size, ink, 700, box=box),
            *chip_nodes,
            "</g>",
            "</g>",
            rect(card_x, card_y, card_w, card_h, 36, "none", t["hero_stroke"], 2.5),
        ]
    )
    remember("hero", width, height)
    return document(
        width,
        height,
        "Leandro Márquez, ingeniero de sistemas",
        "Disponible para trabajo remoto. Ingeniero de Sistemas, mención IA, Summa Cum Laude, fundador de NewApps.",
        body,
        motion=True,
    )


def build_profile(theme: str, data: dict) -> str:
    t = theme_of(theme)
    tag = f"profile-{theme}"
    width = W
    box_pad = 20
    y = 36
    chunks: list[str] = []
    chunks.append(f'<circle class="pulse" cx="52" cy="{y + 16}" r="7" fill="{t["lime"]}"/>')
    chunks.append(text(tag, "EN VIVO", 70, y + 16, 24, t["accent"], 700, tracking=0.8, box=(0, 0, width, 4000)))
    y = 108
    chunks.append(text(tag, "Perfil", 36, y, 48, t["text"], 700, box=(0, 0, width, 4000)))
    y = 168
    chunks.append(text(tag, "Ingeniero de Sistemas", 36, y, 36, t["text"], 700, box=(0, 0, width, 4000)))
    y = 214
    chunks.append(text(tag, f"Mención IA{MID}Summa Cum Laude", 36, y, 28, t["accent"], 700, box=(0, 0, width, 4000)))
    y = 256
    for num, title, subtitle in ACHIEVEMENTS:
        chunks.append(f'<rect x="28" y="{y}" width="{width - 56}" height="108" rx="20" fill="{t["card"]}" stroke="{t["line"]}" stroke-width="1.5"/>')
        chunks.append(f'<rect x="48" y="{y + 30}" width="56" height="48" rx="14" fill="{t["lime"]}"/>')
        chunks.append(text(tag, num, 76, y + 54, 22, "#000000", 700, "middle", box=(48, y + 30, 104, y + 78)))
        title_size = fit_size(title, 540, 28, 700, 22)
        chunks.append(text(tag, title, 124, y + 40, title_size, t["text"], 700, box=(116, y + 12, width - 36, y + 64)))
        sub_size = fit_size(subtitle, 540, 22, 400, 18)
        chunks.append(text(tag, subtitle, 124, y + 74, sub_size, t["muted"], 400, box=(116, y + 52, width - 36, y + 100)))
        y += 120
    y += 10
    chunks.append(f'<circle class="pulse" cx="48" cy="{y + 8}" r="6" fill="{t["lime"]}"/>')
    chunks.append(text(tag, "En vivo", 66, y + 8, 36, t["text"], 700, box=(0, 0, width, 4000)))
    y += 44
    def dias(count: int) -> str:
        return "día" if int(count) == 1 else "días"

    span = int(data.get("contributions_span") or data["total_contributions"])
    private = int(data.get("private_repos") or 21)
    metrics = [
        (fmt_int(data["commits_year"]), "Commits", "último año"),
        (fmt_int(span), "Contribuciones", "mayo 2024 · presente"),
        (fmt_int(data["longest_streak"]), "Racha máxima", dias(data["longest_streak"])),
        (fmt_int(data["current_streak"]), "Racha actual", dias(data["current_streak"])),
        (fmt_int(data["public_repos"]), "Públicos", "repositorios"),
        (fmt_int(private), "Privados", "repositorios"),
    ]
    cell_w = (width - 28 * 2 - 14) / 2
    cell_h = 150
    gap = 14
    for index, (value, label, caption) in enumerate(metrics):
        col = index % 2
        row = index // 2
        x = 28 + col * (cell_w + gap)
        cy = y + row * (cell_h + gap)
        chunks.append(f'<rect x="{x:.1f}" y="{cy}" width="{cell_w:.1f}" height="{cell_h}" rx="22" fill="{t["card"]}" stroke="{t["line"]}" stroke-width="1.5"/>')
        chunks.append(f'<rect x="{x + 20:.1f}" y="{cy + 18}" width="36" height="5" rx="2.5" fill="{t["lime"]}"/>')
        value_size = fit_size(value, cell_w - 44, 46, 700, 32)
        chunks.append(text(tag, value, x + 20, cy + 64, value_size, t["accent"], 700, box=(x + 12, cy + 20, x + cell_w - 12, cy + 96)))
        chunks.append(text(tag, label, x + 20, cy + 104, 22, t["text"], 700, box=(x + 12, cy + 86, x + cell_w - 12, cy + 122)))
        cap_size = fit_size(caption, cell_w - 44, 18, 400, 14)
        chunks.append(text(tag, caption, x + 20, cy + 128, cap_size, t["muted"], 400, box=(x + 12, cy + 112, x + cell_w - 12, cy + 146)))
    rows = (len(metrics) + 1) // 2
    y += rows * (cell_h + gap) + 8
    chunks.append(f'<rect x="28" y="{y}" width="{width - 56}" height="168" rx="22" fill="{t["card"]}" stroke="{t["line"]}" stroke-width="1.5"/>')
    chunks.append(text(tag, "Actividad semanal", 52, y + 32, 24, t["text"], 700, box=(40, y + 8, width - 40, y + 52)))
    chunks.append(sparkline(data["weekly"], 52, y + 52, width - 104, 78, t["lime"]))
    y += 184
    star_line = estrellas(int(data["stars"]))
    chunks.append(f'<circle cx="44" cy="{y + 4}" r="6" fill="{t["accent"]}"/>')
    chunks.append(text(tag, star_line, 62, y + 4, 26, t["muted"], 700, box=(0, 0, width, y + 40)))
    height = y + 48
    tight = (box_pad, box_pad, width - box_pad, height - box_pad)
    # Re-check is already done with a loose box. The final canvas must contain it.
    body = "\n".join([backdrop(theme, width, height, True), *chunks, close_frame(theme, width, height)])
    remember("profile", width, height)
    return document(
        width,
        height,
        "Perfil y actividad de Leandro Márquez",
        "Ingeniero de Sistemas, diplomado en IA, NewApps, MediCore, tres empresas de México y bancos Bancamiga, BNC y Bancaribe.",
        body,
        motion=True,
    )


def language_parts(raw: dict[str, int]) -> list[tuple[str, int]]:
    items = [(name, size) for name, size in raw.items() if name not in EXCLUDED_LANGS and size > 0]
    items.sort(key=lambda item: item[1], reverse=True)
    if not items:
        return [("Otros", 1)]
    top = items[:5]
    rest = sum(size for _, size in items[5:])
    if rest:
        top.append(("Otros", rest))
    return top


SPECIALTIES = (
    ("FRONTEND", (
        ("typescript", "TypeScript"),
        ("javascript", "JavaScript"),
        ("html", "HTML5"),
        ("css", "CSS3"),
        ("react", "React"),
        ("next", "Next.js"),
    )),
    ("BACKEND Y APIS", (
        ("node", "Node.js"),
        ("nestjs", "NestJS"),
        ("fastapi", "FastAPI"),
        ("dotnet", "C# · .NET"),
    )),
    ("IA Y DATOS", (
        ("python", "Python"),
        ("postgres", "SQL · PostgreSQL"),
    )),
    ("INFRA Y CLOUD", (
        ("docker", "Docker"),
        ("cloudflare", "Cloudflare"),
        ("supabase", "Supabase"),
    )),
)

AGENTS = (
    ("claude", "Claude"),
    ("codex", "Codex"),
    ("grok", "Grok Bot"),
    ("antigravity", "Antigravity"),
    ("gemini", "Gemini"),
)

ACHIEVEMENT_COPY = {
    "yolo": ("YOLO", "Pull request fusionado sin revisión"),
    "pull-shark": ("Pull Shark", "Pull requests fusionados"),
    "galaxy-brain": ("Galaxy Brain", "Respuestas aceptadas"),
    "pair-extraordinaire": ("Pair Extraordinaire", "Commits en coautoría"),
    "starstruck": ("Starstruck", "Estrellas en repositorios"),
    "quickdraw": ("Quickdraw", "Issue cerrado en minutos"),
    "arctic-code-vault-contributor": ("Arctic Code Vault", "Código archivado en 2020"),
    "public-sponsor": ("Sponsor público", "Patrocinio público"),
}


def lime_pill(tag: str, label: str, x: float, y: float, theme: dict) -> tuple[str, float]:
    size = 16
    width = text_width(label, size, 700, 0.9) + 28
    body = "\n".join(
        [
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{width:.1f}" height="30" rx="15" fill="{theme["lime"]}"/>',
            text(tag, label, x + 14, y + 15, size, "#000000", 700, tracking=0.9, box=(x, y, x + width, y + 30)),
        ]
    )
    return body, width


def build_stack(theme: str, data: dict) -> str:
    t = theme_of(theme)
    tag = f"stack-{theme}"
    width = W
    chunks: list[str] = []
    pill, _ = lime_pill(tag, "STACK", 32, 26, t)
    chunks.append(pill)
    chunks.append(text(tag, "Especialidades", 32, 96, 44, t["text"], 700, box=(20, 60, width - 20, 130)))
    y = 128
    tile_w = (width - 28 * 2 - 14) / 2
    tile_h = 104
    for section, items in SPECIALTIES:
        pill, _ = lime_pill(tag, section, 32, y, t)
        chunks.append(pill)
        y += 42
        for index, (glyph, label) in enumerate(items):
            col = index % 2
            row = index // 2
            x = 28 + col * (tile_w + 14)
            cy = y + row * (tile_h + 12)
            chunks.append(f'<rect x="{x:.1f}" y="{cy:.1f}" width="{tile_w:.1f}" height="{tile_h}" rx="22" fill="{t["card"]}" stroke="{t["line"]}" stroke-width="1.5"/>')
            chunks.append(marks.plate(glyph, x + 16, cy + 20, 64))
            label_size = fit_size(label, tile_w - 112, 24, 700, 16)
            chunks.append(text(tag, label, x + 96, cy + 52, label_size, t["text"], 700, box=(x + 92, cy + 16, x + tile_w - 12, cy + tile_h - 12)))
        rows = (len(items) + 1) // 2
        y += rows * (tile_h + 12) + 8
    chunks.append(text(tag, "Lenguajes", 32, y + 28, 36, t["text"], 700, box=(20, y, width - 20, y + 56)))
    y += 52
    chunks.append(text(tag, "Bytes en los repositorios públicos.", 32, y + 8, 22, t["muted"], 400, box=(20, y - 12, width - 20, y + 28)))
    y += 32
    parts = language_parts(data["languages"])
    total = sum(size for _, size in parts) or 1
    palette = LANG_DARK if theme == "dark" else LANG_LIGHT
    bar_x = 32
    bar_w = width - 64
    for index, (name, size) in enumerate(parts):
        color = palette[index % len(palette)]
        pct = fmt_pct(100 * size / total)
        chunks.append(f'<rect x="32" y="{y + 4}" width="14" height="14" rx="4" fill="{color}"/>')
        chunks.append(text(tag, name, 56, y + 11, 22, t["text"], 700, box=(48, y - 10, width - 140, y + 32)))
        chunks.append(text(tag, pct, width - 32, y + 11, 22, t["accent"], 700, "end", box=(width - 180, y - 10, width - 16, y + 32)))
        y += 34
        ratio = size / total
        chunks.append(f'<rect x="{bar_x}" y="{y}" width="{bar_w}" height="12" rx="6" fill="{t["track"]}"/>')
        chunks.append(
            f'<rect class="bar" x="{bar_x}" y="{y}" width="{max(bar_w * ratio, 12):.1f}" height="12" rx="6" fill="{color}"/>'
        )
        y += 28
    height = y + 24
    body = "\n".join([backdrop(theme, width, height, True), *chunks, close_frame(theme, width, height)])
    remember("stack", width, height)
    return document(
        width,
        height,
        "Stack y especialidades",
        "TypeScript, JavaScript, Python, C#, HTML5, CSS3, SQL, React, Next.js, Node.js, NestJS, FastAPI, Docker, Cloudflare y Supabase.",
        body,
        motion=True,
    )


def build_agents(theme: str) -> str:
    t = theme_of(theme)
    tag = f"agents-{theme}"
    width = W
    chunks: list[str] = []
    pill, _ = lime_pill(tag, "IA Y AGENTES", 32, 26, t)
    chunks.append(pill)
    chunks.append(text(tag, "Especialista", 32, 96, 44, t["text"], 700, box=(20, 64, width - 20, 130)))
    chunks.append(text(tag, "Herramientas con las que construye agentes.", 32, 140, 24, t["muted"], 400, box=(20, 116, width - 20, 164)))
    y = 172
    row_h = 108
    for glyph, label in AGENTS:
        chunks.append(f'<rect x="28" y="{y}" width="{width - 56}" height="{row_h - 12}" rx="22" fill="{t["card"]}" stroke="{t["line"]}" stroke-width="1.5"/>')
        chunks.append(marks.plate(glyph, 48, y + 16, 64))
        chunks.append(text(tag, label, 132, y + 48, 32, t["text"], 700, box=(124, y + 16, width - 40, y + row_h - 24)))
        y += row_h
    height = y + 16
    body = "\n".join([backdrop(theme, width, height, True), *chunks, close_frame(theme, width, height)])
    remember("agents", width, height)
    return document(
        width,
        height,
        "Especialista en IA y agentes",
        "Claude, Codex, Grok Bot, Antigravity y Gemini.",
        body,
        motion=True,
    )


def build_logros(theme: str, data: dict) -> str:
    t = theme_of(theme)
    tag = f"logros-{theme}"
    width = W
    slugs = [slug for slug in data.get("achievements") or ["yolo"] if isinstance(slug, str)]
    if not slugs:
        slugs = ["yolo"]
    chunks: list[str] = []
    pill, _ = lime_pill(tag, "LOGROS", 32, 26, t)
    chunks.append(pill)
    chunks.append(text(tag, "GitHub", 32, 96, 44, t["text"], 700, box=(20, 64, width - 20, 130)))
    chunks.append(text(tag, "Logros públicos del perfil.", 32, 140, 24, t["muted"], 400, box=(20, 116, width - 20, 164)))
    y = 172
    for slug in slugs:
        title, detail = ACHIEVEMENT_COPY.get(slug, (slug.replace("-", " ").title(), "Logro público de GitHub"))
        glyph = "yolo" if slug == "yolo" else "medal"
        chunks.append(f'<rect x="28" y="{y}" width="{width - 56}" height="132" rx="24" fill="{t["card"]}" stroke="{t["line"]}" stroke-width="1.5"/>')
        chunks.append(marks.plate(glyph, 48, y + 26, 80))
        title_size = fit_size(title, width - 220, 32, 700, 22)
        chunks.append(text(tag, title, 148, y + 52, title_size, t["text"], 700, box=(140, y + 24, width - 36, y + 78)))
        detail_size = fit_size(detail, width - 220, 20, 400, 14)
        chunks.append(text(tag, detail, 148, y + 90, detail_size, t["muted"], 400, box=(140, y + 70, width - 36, y + 116)))
        y += 148
    height = y + 12
    body = "\n".join([backdrop(theme, width, height, True), *chunks, close_frame(theme, width, height)])
    remember("logros", width, height)
    return document(width, height, "Logros de GitHub", "Logros públicos verificados en el perfil de GitHub.", body, motion=True)


def build_section(theme: str, key: str, kicker: str, title: str, desc: str) -> str:
    t = theme_of(theme)
    tag = f"section-{key}-{theme}"
    width = W
    height = 140
    kicker_size = 18
    kicker_w = text_width(kicker, kicker_size, 700, 1.1) + 36
    title_size = fit_size(title, width - 80, 40, 700, 30)
    box = (24, 12, width - 24, height - 12)
    body = "\n".join(
        [
            backdrop(theme, width, height, False),
            f'<rect x="32" y="26" width="{kicker_w:.1f}" height="34" rx="17" fill="{t["lime"]}"/>',
            text(tag, kicker, 50, 43, kicker_size, "#000000", 700, tracking=1.1, box=(32, 26, 32 + kicker_w, 60)),
            text(tag, title, 32, 100, title_size, t["text"], 700, box=box),
            close_frame(theme, width, height),
        ]
    )
    remember(key, width, height)
    return document(width, height, title, desc, body)


def build_closing(theme: str) -> str:
    t = theme_of(theme)
    tag = f"closing-{theme}"
    width = W
    height = 168
    box = (24, 12, width - 24, height - 12)
    line = "Sistemas e inteligencia artificial"
    line_size = fit_size(line, width - 80, 26, 400, 20)
    pill = "TRABAJO REMOTO"
    pill_size = 18
    pill_w = text_width(pill, pill_size, 700, 1.1) + 36
    pill_x = (width - pill_w) / 2
    body = "\n".join(
        [
            backdrop(theme, width, height, False),
            text(tag, "NewApps", width / 2, 54, 40, t["text"], 700, "middle", box=box),
            text(tag, line, width / 2, 96, line_size, t["muted"], 400, "middle", box=box),
            f'<rect x="{pill_x:.1f}" y="116" width="{pill_w:.1f}" height="34" rx="17" fill="{t["lime"]}"/>',
            text(tag, pill, width / 2, 133, pill_size, "#000000", 700, "middle", tracking=1.1, box=(pill_x, 116, pill_x + pill_w, 150)),
            close_frame(theme, width, height),
        ]
    )
    remember("closing", width, height)
    return document(width, height, "Cierre", "NewApps, sistemas e inteligencia artificial, trabajo remoto.", body)


def build_contact(theme: str, kind: str) -> str:
    t = theme_of(theme)
    spec = {
        "linkedin": ("LinkedIn", "linkedin.com/in/leandromarquezdev", "LinkedIn de Leandro Márquez", False),
        "portfolio": ("Portafolio", "leandro-marquez.netlify.app", "Portafolio de Leandro Márquez", True),
        "email": ("Correo", "ytleandroguerra100yt@gmail.com", "Correo de Leandro Márquez", False),
    }[kind]
    title, subtitle, desc, primary = spec
    tag = f"contact-{kind}-{theme}"
    width, height = W, 148
    margin = 14
    card_x = margin
    card_w = width - margin * 2
    card_h = height - margin - 18
    card_y = margin
    if primary:
        bg, ink, stroke = RIAL, INK, INK
    else:
        bg, ink, stroke = t["secondary_bg"], t["secondary_ink"], t["secondary_stroke"]
    left = card_x + 32
    right = card_x + card_w - 28
    text_x = left
    mark = ""
    if not primary:
        mark = f'<circle cx="{left + 8:.1f}" cy="{card_y + 58:.1f}" r="8" fill="{RIAL}"/>'
        text_x = left + 28
    sub_size = fit_size(subtitle, right - text_x - 56, 22, 700, 16)
    title_y = card_y + 46
    sub_y = card_y + 86
    box = (text_x, card_y + 8, right, card_y + card_h - 8)
    body = "\n".join(
        [
            backdrop(theme, width, height, False),
            f'<rect x="28" y="28" width="76" height="76" rx="22" fill="{t["inset"]}" stroke="{t["line"]}" stroke-width="1.5"/>',
            f'<g transform="translate(46 46) scale(1.7)">{contact_icon(icon, t["accent"])}</g>',
            text(tag, title, 124, 52, 32, t["text"], 700, box=box),
            text(tag, subtitle, 124, 90, sub_size, t["muted"], 400, box=box),
            f'<circle cx="{width - 58}" cy="66" r="26" fill="{t["lime"]}"/>',
            text(tag, "↗", width - 58, 66, 26, "#000000", 700, "middle", box=(width - 86, 40, width - 30, 92)),
            close_frame(theme, width, height),
        ]
    )
    remember(f"contact-{kind}", width, height)
    return document(width, height, title, desc, body)


def picture(dark: str, light: str, alt: str) -> str:
    # Sin height: en el WebView de GitHub para Android un height fijo no
    # se encoge con el ancho y reserva un bloque blanco de cientos de px.
    return (
        f'<picture><source media="(prefers-color-scheme: dark)" srcset="{dark}" />'
        f'<source media="(prefers-color-scheme: light)" srcset="{light}" />'
        f'<img alt="{esc(alt)}" src="{light}" width="100%" /></picture>'
    )


def load_manifest() -> dict:
    if not MANIFEST.exists():
        raise SystemExit("Falta scripts/showcase_manifest.json. Ejecuta scripts/render_showcases.mjs.")
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    for slug, item in data.items():
        for name in ("href", "alt", "width", "height"):
            if name not in item:
                raise SystemExit(f"Manifiesto incompleto en {slug}")
        path_dark = ROOT / "assets" / "showcases" / f"{slug}-dark.webp"
        path_light = ROOT / "assets" / "showcases" / f"{slug}-light.webp"
        if not path_dark.exists() or not path_light.exists():
            raise SystemExit(f"Falta la tarjeta {slug}")
    return data


def build_readme(manifest: dict) -> str:
    def block(dark: str, light: str, alt: str) -> str:
        return f'<p align="center">{picture(dark, light, alt)}</p>'

    hero = block(
        "./assets/hero-dark.svg",
        "./assets/hero-light.svg",
        "Leandro Márquez, ingeniero de sistemas con mención en IA, disponible para trabajo remoto",
    )
    profile = block(
        "./assets/profile-dark.svg",
        "./assets/profile-light.svg",
        "Perfil: ingeniero de sistemas, diplomado en IA, NewApps, MediCore, tres empresas de México y APIs de Bancamiga, BNC y Bancaribe",
    )
    projects_head = block("./assets/section-projects-dark.svg", "./assets/section-projects-light.svg", "Proyectos")
    logros = f'<p align="center"><a href="https://github.com/{USER}?tab=achievements">{picture("./assets/logros-dark.svg", "./assets/logros-light.svg", "Logros públicos de GitHub")}</a></p>'
    agents = block(
        "./assets/agents-dark.svg",
        "./assets/agents-light.svg",
        "Especialista en IA y agentes: Claude, Codex, Grok Bot, Antigravity y Gemini",
    )
    stack = block(
        "./assets/stack-dark.svg",
        "./assets/stack-light.svg",
        "Stack y especialidades: TypeScript, JavaScript, Python, C#, HTML5, CSS3, SQL, React, Next.js, Node.js, NestJS, FastAPI, Docker, Cloudflare y Supabase",
    )
    activity = block("./assets/section-activity-dark.svg", "./assets/section-activity-light.svg", "Actividad en GitHub este año")
    snake = block(SNAKE_DARK, SNAKE_LIGHT, "Serpiente animada sobre el calendario de contribuciones")
    closing = block("./assets/closing-dark.svg", "./assets/closing-light.svg", "NewApps, sistemas e inteligencia artificial, trabajo remoto")

    def showcase(slug: str) -> str:
        item = manifest[slug]
        card = picture(
            f"./assets/showcases/{slug}-dark.webp",
            f"./assets/showcases/{slug}-light.webp",
            item["alt"],
        )
        return f'<p align="center"><a href="{item["href"]}">{card}</a></p>'

    contacts = []
    for kind, url, alt in (
        ("portfolio", PORTFOLIO_URL, "Portafolio de Leandro Márquez"),
        ("linkedin", LINKEDIN_URL, "LinkedIn de Leandro Márquez"),
        ("email", EMAIL_URL, "Correo de Leandro Márquez"),
    ):
        card = picture(f"./assets/contact/{kind}-dark.svg", f"./assets/contact/{kind}-light.svg", alt)
        contacts.append(f'<p align="center"><a href="{url}">{card}</a></p>')

    rest = [slug for slug in manifest if slug != "medicore"]
    parts = [
        hero,
        profile,
        logros,
        agents,
        stack,
        showcase("medicore"),
        projects_head,
        *[showcase(slug) for slug in rest],
        activity,
        snake,
        *contacts,
        closing,
    ]
    body = "\n".join(parts)
    return f"""<!--
Perfil de Leandro Márquez (NewtonSupreme).

Los SVG de métricas los regenera .github/workflows/metrics.yml
con la API de GitHub. Las tarjetas de proyectos viven en assets/showcases/.
La serpiente sigue en la rama output.

Los img no llevan height. En el WebView de GitHub para Android esa altura
no se recalcula cuando el ancho baja y deja un hueco blanco entre tarjetas.

Permisos: Settings > Actions > General > Workflow permissions > Read and write.
-->

{body}
"""


def github_json(url: str, token: str, payload: dict | None = None) -> dict | list | None:
    data = None if payload is None else json.dumps(payload).encode()
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "NewtonSupreme-profile",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if payload is not None:
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data=data, headers=headers, method="POST" if payload is not None else "GET")
    try:
        with urllib.request.urlopen(request, timeout=40) as response:
            return json.loads(response.read().decode())
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as error:
        print(f"aviso: {url} no respondió ({error})", file=sys.stderr)
        return None


def resolve_token() -> str:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
    if token:
        return token
    try:
        return subprocess.check_output(["gh", "auth", "token"], text=True, stderr=subprocess.DEVNULL, timeout=15).strip()
    except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
        return ""


def compute_streaks(days: list[tuple[str, int]]) -> tuple[int, int]:
    parsed = [(date.fromisoformat(day), count) for day, count in days]
    parsed.sort()
    by = {day: count for day, count in parsed}
    if not parsed:
        return 0, 0
    last = parsed[-1][0]
    start = last if by[last] > 0 else last - timedelta(days=1)
    current = 0
    cursor = start
    while by.get(cursor, 0) > 0:
        current += 1
        cursor -= timedelta(days=1)
    longest = run = 0
    for _, count in parsed:
        if count > 0:
            run += 1
            longest = max(longest, run)
        else:
            run = 0
    return current, longest


def fetch_metrics(token: str) -> dict:
    live: dict = {}
    user = github_json(f"https://api.github.com/users/{USER}", token)
    if isinstance(user, dict) and "public_repos" in user:
        live["public_repos"] = int(user["public_repos"])
    repos: list[dict] = []
    page = 1
    while page <= 5:
        batch = github_json(
            f"https://api.github.com/users/{USER}/repos?per_page=100&page={page}&type=owner&sort=updated",
            token,
        )
        if not isinstance(batch, list) or not batch:
            break
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    if repos:
        languages: dict[str, int] = {}
        repo_meta: dict[str, dict] = {}
        stars = 0
        for repo in repos:
            if repo.get("fork"):
                continue
            name = repo["name"]
            if name == "aa":
                continue
            count = int(repo.get("stargazers_count") or 0)
            stars += count
            repo_meta[name] = {"stars": count, "language": repo.get("language")}
            stats = github_json(f"https://api.github.com/repos/{USER}/{name}/languages", token)
            if isinstance(stats, dict):
                for lang, size in stats.items():
                    languages[lang] = languages.get(lang, 0) + int(size)
        live["repos"] = repo_meta
        live["stars"] = stars
        if languages:
            live["languages"] = languages
    if token:
        query = """
        query($login: String!) {
          user(login: $login) {
            contributionsCollection {
              totalCommitContributions
              contributionCalendar {
                totalContributions
                weeks { contributionDays { date contributionCount } }
              }
            }
          }
        }
        """
        gql = github_json("https://api.github.com/graphql", token, {"query": query, "variables": {"login": USER}})
        if isinstance(gql, dict) and not gql.get("errors") and gql.get("data", {}).get("user"):
            collection = gql["data"]["user"]["contributionsCollection"]
            calendar = collection["contributionCalendar"]
            flat = []
            weekly = []
            for week in calendar["weeks"]:
                weekly.append(sum(int(day["contributionCount"]) for day in week["contributionDays"]))
                for day in week["contributionDays"]:
                    flat.append((day["date"], int(day["contributionCount"])))
            current, longest = compute_streaks(flat)
            live["commits_year"] = int(collection["totalCommitContributions"])
            live["total_contributions"] = int(calendar["totalContributions"])
            live["current_streak"] = current
            live["longest_streak"] = longest
            live["weekly"] = weekly
        span = fetch_contribution_span(token)
        if span is not None:
            live["contributions_span"] = span
    me = github_json("https://api.github.com/user", token) if token else None
    if isinstance(me, dict) and me.get("login") == USER and isinstance(me.get("owned_private_repos"), int):
        live["private_repos"] = int(me["owned_private_repos"])
    achievements = fetch_achievements()
    if achievements:
        live["achievements"] = achievements
    return live


def fetch_contribution_span(token: str) -> int | None:
    """Suma las contribuciones públicas desde el 1 de mayo de 2024.

    La API solo acepta ventanas de un año, así que se parten sin solaparse.
    """
    start = date(2024, 5, 1)
    end = date.today() + timedelta(days=1)
    cursor = start
    total = 0
    query = """
    query($login: String!, $from: DateTime!, $to: DateTime!) {
      user(login: $login) {
        contributionsCollection(from: $from, to: $to) {
          contributionCalendar { totalContributions }
        }
      }
    }
    """
    while cursor < end:
        nxt = min(cursor + timedelta(days=364), end - timedelta(days=1))
        if nxt < cursor:
            break
        payload = {
            "query": query,
            "variables": {
                "login": USER,
                "from": f"{cursor.isoformat()}T00:00:00Z",
                "to": f"{nxt.isoformat()}T23:59:59Z",
            },
        }
        gql = github_json("https://api.github.com/graphql", token, payload)
        calendar = (
            gql.get("data", {}).get("user", {}).get("contributionsCollection", {}).get("contributionCalendar")
            if isinstance(gql, dict) and not gql.get("errors")
            else None
        )
        if not isinstance(calendar, dict) or "totalContributions" not in calendar:
            return None
        total += int(calendar["totalContributions"])
        cursor = nxt + timedelta(days=1)
    return total


def fetch_achievements() -> list[str] | None:
    request = urllib.request.Request(
        f"https://github.com/{USER}?tab=achievements",
        headers={"User-Agent": "NewtonSupreme-profile"},
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            html = response.read().decode("utf-8", "replace")
    except (urllib.error.URLError, TimeoutError):
        return None
    found: list[str] = []
    for slug in re.findall(r"/achievements/([a-z0-9-]+)", html):
        if slug not in found:
            found.append(slug)
    return found[:8] or None


def merge_metrics(base: dict, live: dict) -> dict:
    merged = json.loads(json.dumps(base))
    for key in (
        "commits_year",
        "public_repos",
        "private_repos",
        "stars",
        "current_streak",
        "longest_streak",
        "total_contributions",
        "contributions_span",
    ):
        if isinstance(live.get(key), int):
            merged[key] = live[key]
    if isinstance(live.get("achievements"), list) and live["achievements"]:
        merged["achievements"] = [str(item) for item in live["achievements"]]
    if live.get("weekly"):
        merged["weekly"] = [int(item) for item in live["weekly"]]
    if live.get("languages"):
        merged["languages"] = {name: int(size) for name, size in live["languages"].items()}
    if live.get("repos"):
        merged["repos"] = live["repos"]
    repos = merged.get("repos") or {}
    if isinstance(repos, dict):
        repos.pop("aa", None)
        merged["repos"] = repos
    return merged


def load_metrics() -> tuple[dict, bool]:
    base = FALLBACK
    if SNAPSHOT.exists():
        try:
            base = merge_metrics(FALLBACK, json.loads(SNAPSHOT.read_text(encoding="utf-8")))
        except json.JSONDecodeError:
            base = FALLBACK
    live = fetch_metrics(resolve_token())
    useful = any(key in live for key in ("public_repos", "repos", "weekly", "commits_year"))
    if not useful:
        print("métricas: instantánea de respaldo")
        return base, False
    merged = merge_metrics(base, live)
    print(
        "métricas: API "
        f'commits={merged["commits_year"]} repos={merged["public_repos"]} '
        f'privados={merged.get("private_repos")} '
        f'contribuciones={merged.get("contributions_span")} '
        f'racha={merged["current_streak"]}/{merged["longest_streak"]} '
        f'logros={",".join(merged.get("achievements") or [])}'
    )
    return merged, True


def validate_svg(path: Path, content: str) -> None:
    try:
        ET.fromstring(content.encode("utf-8"))
    except ET.ParseError as error:
        raise SystemExit(f"XML inválido en {path}: {error}") from error
    stripped = content.replace("http://www.w3.org/2000/svg", "").replace("http://www.w3.org/1999/xlink", "")
    banned = ("\u2014", "\u2013", "foreignObject", "@import", "shields.io", "skillicons", "capsule-render", "<script", "https://", "http://")
    for token in banned:
        if token in stripped:
            raise SystemExit(f"Contenido no permitido ({token}) en {path}")
    if re.search(r"url\(\s*(?!#)", content):
        raise SystemExit(f"URL externa dentro de {path}")
    if re.search(r"\bSenior\b|Semi-Senior|Semi Senior|Claude Code|culminando|graduating|pendiente de título", content, re.IGNORECASE):
        raise SystemExit(f"Frase no permitida en {path}")
    lowered = content.lower()
    for token in ("#f2fbf7", "#047857", "#4ade80", "#34d399", "#059669", "#10b981", "#6ee7b7", "#d1fae5", "#050a08"):
        if token in lowered:
            raise SystemExit(f"Color fuera de la paleta ({token}) en {path}")
    if "#ace524" not in lowered:
        raise SystemExit(f"Falta el verde Rial #ACE524 en {path}")


def write(path: Path, content: str) -> None:
    validate_svg(path, content)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"wrote {path.relative_to(ROOT)}")


def cleanup() -> None:
    for pattern in ("bento-overview-*.svg", "flagship-*.svg"):
        for path in (ROOT / "assets").glob(pattern):
            path.unlink()
            print(f"removed {path.relative_to(ROOT)}")
    projects = ROOT / "assets" / "projects"
    if projects.exists():
        for path in projects.glob("*.svg"):
            path.unlink()
            print(f"removed {path.relative_to(ROOT)}")


def write_assets(data: dict) -> None:
    ISSUES.clear()
    SIZES.clear()
    for theme in ("dark", "light"):
        write(ROOT / "assets" / f"hero-{theme}.svg", build_hero(theme))
        write(ROOT / "assets" / f"profile-{theme}.svg", build_profile(theme, data))
        write(ROOT / "assets" / f"logros-{theme}.svg", build_logros(theme, data))
        write(ROOT / "assets" / f"agents-{theme}.svg", build_agents(theme))
        write(ROOT / "assets" / f"stack-{theme}.svg", build_stack(theme, data))
        write(ROOT / "assets" / f"section-projects-{theme}.svg", build_section(theme, "projects", "PROYECTOS", "Código público", "Proyectos"))
        write(ROOT / "assets" / f"section-activity-{theme}.svg", build_section(theme, "activity", "ESTE AÑO", "Actividad", "Actividad en GitHub este año"))
        write(ROOT / "assets" / f"closing-{theme}.svg", build_closing(theme))
        for kind in ("linkedin", "portfolio", "email"):
            write(ROOT / "assets" / "contact" / f"{kind}-{theme}.svg", build_contact(theme, kind))
    if ISSUES:
        print("\n".join(ISSUES), file=sys.stderr)
        raise SystemExit(f"{len(ISSUES)} textos fuera de su caja")


def write_readme(manifest: dict) -> None:
    content = build_readme(manifest)
    banned = ("\u2014", "\u2013", "shields.io", "skillicons", "capsule-render", "readme-typing-svg", "komarev", "foreignObject", "Claude Code", "Semi-Senior")
    for token in banned:
        if token in content:
            raise SystemExit(f"README con contenido no permitido: {token}")
    if re.search(r"<img\b[^>]*\bheight\s*=", content, re.IGNORECASE):
        raise SystemExit("README: los img no llevan height")
    if content.count('width="100%"') < 10:
        raise SystemExit("README: los img deben usar width 100%")
    if re.search(r"\bSenior\b|Semi Senior|culminando|graduating|pendiente de título", content, re.IGNORECASE):
        raise SystemExit("README con una frase no permitida")
    for needle in (MEDICORE_URL, LINKEDIN_URL, PORTFOLIO_URL, EMAIL_URL, SNAKE_DARK, SNAKE_LIGHT):
        if needle not in content:
            raise SystemExit(f"README sin el enlace {needle}")
    for slug, item in manifest.items():
        if item["href"] not in content:
            raise SystemExit(f"README sin {slug}")
        if slug == "aa" or "NewtonSupreme/aa" in content:
            raise SystemExit("El repo vacío aa no debe aparecer")
    path = ROOT / "README.md"
    path.write_text(content, encoding="utf-8")
    print("wrote README.md")


def main() -> None:
    data, live = load_metrics()
    manifest = load_manifest()
    cleanup()
    write_assets(data)
    write_readme(manifest)
    if live:
        SNAPSHOT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"wrote {SNAPSHOT.relative_to(ROOT)}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
