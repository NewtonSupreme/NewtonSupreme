#!/usr/bin/env python3
"""Sistema visual del perfil de NewtonSupreme.

SVG a 760 px. Verde de Rial tomado de somosrial.com (`--rial: #ACE524`),
con blanco puro y negro puro. Tipografía grande, una sola columna.
Las métricas salen de la API de GitHub. Si un campo falla, se conserva
la última instantánea real. Las tarjetas de proyectos son WebP en
assets/showcases/ y no se regeneran en este script.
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
        "hero_bg": WHITE,
        "hero_ink": INK,
        "hero_stroke": INK,
        "profile_bg": BLACK,
        "profile_ink": WHITE,
        "profile_stroke": WHITE,
        "stack_bg": WHITE,
        "stack_ink": INK,
        "stack_stroke": INK,
        "section_ink": WHITE,
        "secondary_bg": WHITE,
        "secondary_ink": INK,
        "secondary_stroke": INK,
    },
    "light": {
        "hero_bg": BLACK,
        "hero_ink": WHITE,
        "hero_stroke": WHITE,
        "profile_bg": WHITE,
        "profile_ink": INK,
        "profile_stroke": INK,
        "stack_bg": BLACK,
        "stack_ink": WHITE,
        "stack_stroke": WHITE,
        "section_ink": INK,
        "secondary_bg": BLACK,
        "secondary_ink": WHITE,
        "secondary_stroke": WHITE,
    },
}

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
}

STYLE = """<style><![CDATA[
.pulse { animation: pulse 2.4s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
@keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.35; } }
@media (prefers-reduced-motion: reduce) {
  .pulse { animation: none; }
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
<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{esc(title)}" font-family="{FONT}">
  <title>{esc(title)}</title>
  <desc>{esc(desc)}</desc>
  {style}
  <defs>{SHADOW}</defs>
  {body}
</svg>
'''


def remember(key: str, width: int, height: int) -> None:
    SIZES[key] = (width, height)


def advance(y: float, size: float, gap: float, nxt: float) -> float:
    return y + size * 0.38 + gap + nxt * 0.72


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
    line = smooth_line(pts)
    area = f"{line} L {pts[-1][0]:.1f} {y + h - 2:.1f} L {pts[0][0]:.1f} {y + h - 2:.1f} Z"
    end_x, end_y = pts[-1]
    return "\n".join(
        [
            f'<path d="{area}" fill="url(#sparkFill)"/>',
            f'<path d="{line}" fill="none" stroke="{RIAL}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/>',
            f'<circle class="pulse" cx="{end_x:.1f}" cy="{end_y:.1f}" r="6" fill="{RIAL}"/>',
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
    margin = 14
    card_x = margin
    card_w = width - margin * 2
    left = card_x + 28
    right = card_x + card_w - 28
    inner = right - left

    commits = fmt_int(int(data["commits_year"]))
    repos = fmt_int(int(data["public_repos"]))
    number_size = fit_size(commits, inner - 40, 112, 800, 72, -4)
    label = "commits este año"
    label_size = fit_size(label, inner, 32, 800, 24)

    nodes: list[str] = [
        '<linearGradient id="sparkFill" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{RIAL}" stop-opacity="0.55"/>'
        f'<stop offset="1" stop-color="{RIAL}" stop-opacity="0"/>'
        "</linearGradient>"
    ]
    y = margin + 28
    _w, pill_h, pill = green_pill(tag, "ESTE AÑO", left, y, 20, 1.6)
    nodes.append(pill)
    number_y = y + pill_h + 18 + number_size * 0.62
    nodes.append(text(tag, commits, left, number_y, number_size, INK, 800, tracking=-4, box=(left, y, right, number_y + 80)))
    label_y = advance(number_y, number_size, 4, label_size)
    nodes.append(text(tag, label, left, label_y, label_size, INK, 800, box=(left, label_y - 30, right, label_y + 30)))

    chart_y = label_y + 28
    chart_h = 156
    nodes.append(rect(left, chart_y, inner, chart_h, 28, BLACK))
    nodes.append(sparkline(data["weekly"], left + 18, chart_y + 16, inner - 36, chart_h - 28))

    tiles_y = chart_y + chart_h + 16
    tile_gap = 12
    tile_w = (inner - tile_gap * 2) / 3
    tile_h = 168
    tiles = (
        (repos, "repositorios", "públicos"),
        ("3", "empresas de México", "simultáneas"),
        ("3", "bancos", "en producción"),
    )
    for index, (value, title, caption) in enumerate(tiles):
        x = left + index * (tile_w + tile_gap)
        nodes.append(rect(x, tiles_y, tile_w, tile_h, 28, WHITE))
        value_size = fit_size(value, tile_w - 24, 58, 800, 40, -1.5)
        title_size = fit_size(title, tile_w - 24, 20, 800, 15)
        caption_size = fit_size(caption, tile_w - 24, 18, 700, 14)
        tile_box = (x + 4, tiles_y, x + tile_w - 4, tiles_y + tile_h)
        nodes.append(text(tag, value, x + tile_w / 2, tiles_y + 52, value_size, INK, 800, "middle", -1.5, box=tile_box))
        nodes.append(text(tag, title, x + tile_w / 2, tiles_y + 102, title_size, INK, 800, "middle", box=tile_box))
        nodes.append(text(tag, caption, x + tile_w / 2, tiles_y + 132, caption_size, INK, 700, "middle", box=tile_box))

    bank_y = tiles_y + tile_h + 16
    bank_nodes, bank_h = chip_row(
        tag,
        [
            ("Bancamiga", BLACK, WHITE),
            ("BNC", BLACK, WHITE),
            ("Bancaribe", BLACK, WHITE),
        ],
        left,
        bank_y,
        right,
        24,
    )
    nodes.extend(bank_nodes)
    green_h = (bank_y + bank_h + 28) - margin
    green_bottom = margin + green_h
    grad_node = nodes[0]
    rest = nodes[1:]
    ordered = [
        f"<defs>{grad_node}</defs>",
        rect(card_x, margin, card_w, green_h, 36, RIAL, extra=' filter="url(#shadow)"'),
        *rest,
        rect(card_x, margin, card_w, green_h, 36, "none", INK, 2.5),
    ]

    # Profile card
    py = green_bottom + 18
    ink = t["profile_ink"]
    pbox = (left, py, right, py + 2000)
    block: list[str] = []
    cursor = py + 28
    _pw, ph, ppill = green_pill(tag, "PERFIL", left, cursor, 20, 1.6)
    block.append(ppill)
    title = "Ingeniero de Sistemas"
    title_size = fit_size(title, inner, 48, 800, 36, -1.2)
    title_y = cursor + ph + 16 + title_size * 0.62
    block.append(text(tag, title, left, title_y, title_size, ink, 800, tracking=-1.2, box=pbox))
    sub = f"Mención IA{MID}Summa Cum Laude"
    sub_size = fit_size(sub, inner, 28, 800, 22)
    sub_color = RIAL if t["profile_bg"] == BLACK else INK
    sub_y = advance(title_y, title_size, 8, sub_size)
    block.append(text(tag, sub, left, sub_y, sub_size, sub_color, 800, box=pbox))
    diploma = "Diplomado en IA Aplicada a la Ingeniería (2026)"
    diploma_size = 26
    lines = wrap_words(diploma, diploma_size, 700, inner)
    if len(lines) == 1 and text_width(diploma, diploma_size, 700) > inner:
        lines = wrap_words(diploma.replace(" (", " · ").replace(")", ""), diploma_size, 700, inner)
    line_y = sub_y
    for line in lines:
        line_y = advance(line_y, sub_size if line_y == sub_y else diploma_size, 8, diploma_size)
        block.append(text(tag, line, left, line_y, diploma_size, ink, 700, box=pbox))
    row_y = line_y + 28
    row_h = 76
    for label_text in ACHIEVEMENTS:
        block.append(rect(left, row_y, inner, row_h, 38, RIAL))
        row_size = fit_size(label_text, inner - 48, 30, 800, 22)
        block.append(text(tag, label_text, left + inner / 2, row_y + row_h / 2, row_size, INK, 800, "middle", box=(left + 12, row_y, right - 12, row_y + row_h)))
        row_y += row_h + 12
    profile_h = (row_y + 16) - py
    profile_nodes = [
        rect(card_x, py, card_w, profile_h, 36, t["profile_bg"], extra=' filter="url(#shadow)"'),
        *block,
        rect(card_x, py, card_w, profile_h, 36, "none", t["profile_stroke"], 2.5),
    ]
    height = int(py + profile_h + 22)
    body = "\n".join([*ordered, *profile_nodes])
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


def build_stack(theme: str, data: dict) -> str:
    t = theme_of(theme)
    tag = f"stack-{theme}"
    width = W
    margin = 14
    card_x = margin
    card_w = width - margin * 2
    left = card_x + 28
    right = card_x + card_w - 28
    inner = right - left
    ink = t["stack_ink"]
    bg = t["stack_bg"]
    label_color = RIAL if bg == BLACK else INK
    box = (left, margin, right, 4000)
    parts = language_parts(data["languages"])
    total = sum(size for _, size in parts) or 1
    nodes: list[str] = []
    y = margin + 28
    _w, pill_h, pill = green_pill(tag, "LENGUAJES", left, y, 20, 1.4)
    nodes.append(pill)
    title_size = 52
    title_y = y + pill_h + 14 + title_size * 0.62
    nodes.append(text(tag, "Analíticas", left, title_y, title_size, ink, 800, tracking=-1.6, box=box))
    note = "Por bytes en los repositorios públicos."
    note_size = fit_size(note, inner, 24, 700, 18)
    note_y = advance(title_y, title_size, 6, note_size)
    nodes.append(text(tag, note, left, note_y, note_size, ink, 700, box=box))
    y = note_y + 28
    bar_h = 30
    for name, size in parts:
        pct = fmt_pct(100 * size / total)
        name_size = fit_size(name, inner * 0.62, 28, 800, 20)
        nodes.append(text(tag, name, left, y + 16, name_size, ink, 800, box=(left - 2, y - 10, right - 100, y + 46)))
        nodes.append(text(tag, pct, right, y + 16, 28, ink, 800, "end", box=(right - 160, y - 10, right + 2, y + 46)))
        y += 40
        track_color = WHITE if bg == BLACK else BLACK
        nodes.append(rect(left, y, inner, bar_h, bar_h / 2, track_color))
        fill_w = max(inner * size / total, 8)
        nodes.append(rect(left, y, min(fill_w, inner), bar_h, bar_h / 2, RIAL))
        y += bar_h + 18
    y += 8
    _w, pill_h, pill = green_pill(tag, "STACK", left, y, 20, 1.4)
    nodes.append(pill)
    y += pill_h + 18
    for label, value in LAYERS:
        nodes.append(text(tag, label, left, y + 12, 22, label_color, 800, tracking=0.4, box=box))
        y += 36
        for line in wrap_words(value, 26, 700, inner):
            nodes.append(text(tag, line, left, y + 12, 26, ink, 700, box=box))
            y += 36
        y += 12
    card_h = (y + 12) - margin
    height = int(margin + card_h + 22)
    body = "\n".join(
        [
            rect(card_x, margin, card_w, card_h, 36, bg, extra=' filter="url(#shadow)"'),
            *nodes,
            rect(card_x, margin, card_w, card_h, 36, "none", t["stack_stroke"], 2.5),
        ]
    )
    remember("stack", width, height)
    return document(width, height, "Analíticas del stack", "Distribución real de lenguajes y arquitectura por capas.", body)


def build_section(theme: str, key: str, kicker: str, title: str, desc: str) -> str:
    t = theme_of(theme)
    tag = f"section-{key}-{theme}"
    width = W
    left = 8
    _w, pill_h, pill = green_pill(tag, kicker, left, 8, 20, 1.5)
    title_size = fit_size(title, width - 16, 56, 800, 40, -1.6)
    title_y = 8 + pill_h + 12 + title_size * 0.62
    height = int(title_y + title_size * 0.45 + 8)
    body = "\n".join(
        [
            pill,
            text(tag, title, left, title_y, title_size, t["section_ink"], 800, tracking=-1.6, box=(0, 0, width, height)),
        ]
    )
    remember(key, width, height)
    return document(width, height, title, desc, body)


def build_closing(theme: str) -> str:
    del theme
    tag = "closing"
    width, height = W, 168
    margin = 14
    card_x = margin
    card_w = width - margin * 2
    card_h = height - margin - 20
    box = (card_x + 16, margin, card_x + card_w - 16, margin + card_h)
    body = "\n".join(
        [
            rect(card_x, margin, card_w, card_h, 36, RIAL, extra=' filter="url(#shadow)"'),
            text(tag, "NewApps", width / 2, margin + 48, 42, INK, 800, "middle", tracking=-1.2, box=box),
            text(tag, "Sistemas e inteligencia artificial", width / 2, margin + 92, 24, INK, 700, "middle", box=box),
            text(tag, "Trabajo remoto", width / 2, margin + 124, 22, INK, 800, "middle", tracking=0.6, box=box),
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
            rect(card_x, card_y, card_w, card_h, card_h / 2, bg, extra=' filter="url(#shadow)"'),
            rect(card_x, card_y, card_w, card_h, card_h / 2, "none", stroke, 2.5),
            mark,
            text(tag, title, text_x, title_y, 34, ink, 800, tracking=-0.6, box=box),
            text(tag, subtitle, text_x, sub_y, sub_size, ink, 700, box=box),
            text(tag, "↗", right, (title_y + sub_y) / 2, 32, ink, 800, "end", box=box),
        ]
    )
    remember(f"contact-{kind}", width, height)
    return document(width, height, title, desc, body)



def picture(dark: str, light: str, alt: str, width: int, height: int) -> str:
    return (
        f'<picture><source media="(prefers-color-scheme: dark)" srcset="{dark}" />'
        f'<source media="(prefers-color-scheme: light)" srcset="{light}" />'
        f'<img alt="{esc(alt)}" src="{light}" width="{width}" height="{height}" /></picture>'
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
    def block(key: str, dark: str, light: str, alt: str) -> str:
        width, height = SIZES[key]
        return picture(dark, light, alt, width, height)

    hero = block(
        "hero",
        "./assets/hero-dark.svg",
        "./assets/hero-light.svg",
        "Leandro Márquez, ingeniero de sistemas con mención en IA, disponible para trabajo remoto",
    )
    profile = block(
        "profile",
        "./assets/profile-dark.svg",
        "./assets/profile-light.svg",
        "Perfil: ingeniero de sistemas, diplomado en IA, NewApps, MediCore, tres empresas de México y APIs de Bancamiga, BNC y Bancaribe",
    )
    projects_head = block("projects", "./assets/section-projects-dark.svg", "./assets/section-projects-light.svg", "Proyectos")
    stack = block("stack", "./assets/stack-dark.svg", "./assets/stack-light.svg", "Arquitectura por capas y distribución real de lenguajes")
    activity = block("activity", "./assets/section-activity-dark.svg", "./assets/section-activity-light.svg", "Actividad en GitHub")
    snake = picture(SNAKE_DARK, SNAKE_LIGHT, "Serpiente animada sobre el calendario de contribuciones", 760, 166)
    closing = block("closing", "./assets/closing-dark.svg", "./assets/closing-light.svg", "NewApps, sistemas e inteligencia artificial, trabajo remoto")

    def showcase(slug: str) -> str:
        item = manifest[slug]
        card = picture(
            f"./assets/showcases/{slug}-dark.webp",
            f"./assets/showcases/{slug}-light.webp",
            item["alt"],
            int(item["width"]),
            int(item["height"]),
        )
        return f'<p align="center">\n<a href="{item["href"]}">\n{card}\n</a>\n</p>'

    contacts = []
    for kind, url, alt in (
        ("portfolio", PORTFOLIO_URL, "Portafolio de Leandro Márquez"),
        ("linkedin", LINKEDIN_URL, "LinkedIn de Leandro Márquez"),
        ("email", EMAIL_URL, "Correo de Leandro Márquez"),
    ):
        width, height = SIZES[f"contact-{kind}"]
        card = picture(f"./assets/contact/{kind}-dark.svg", f"./assets/contact/{kind}-light.svg", alt, width, height)
        contacts.append(f'<p align="center">\n<a href="{url}">\n{card}\n</a>\n</p>')

    rest = [slug for slug in manifest if slug != "medicore"]
    project_blocks = "\n\n".join(showcase(slug) for slug in rest)
    return f"""<!--
Perfil de Leandro Márquez (NewtonSupreme).

Los SVG de métricas los regenera .github/workflows/metrics.yml
con la API de GitHub. Las tarjetas de proyectos viven en assets/showcases/.
La serpiente sigue en la rama output.

Permisos: Settings > Actions > General > Workflow permissions > Read and write.
-->

<p align="center">
{hero}
</p>

<p align="center">
{profile}
</p>

{showcase("medicore")}

<p align="center">
{projects_head}
</p>

{project_blocks}

<p align="center">
{stack}
</p>

<p align="center">
{activity}
</p>

<p align="center">
{snake}
</p>

{chr(10).join(contacts)}

<p align="center">
{closing}
</p>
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
    return live


def merge_metrics(base: dict, live: dict) -> dict:
    merged = json.loads(json.dumps(base))
    for key in ("commits_year", "public_repos", "stars", "current_streak", "longest_streak", "total_contributions"):
        if isinstance(live.get(key), int):
            merged[key] = live[key]
    if live.get("weekly"):
        merged["weekly"] = [int(item) for item in live["weekly"]]
    if live.get("languages"):
        merged["languages"] = {name: int(size) for name, size in live["languages"].items()}
    if live.get("repos"):
        merged["repos"] = live["repos"]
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
        f'estrellas={merged["stars"]} racha={merged["current_streak"]}'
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
    if re.search(r"\bSenior\b|Claude Code|culminando|graduating|pendiente de título", content, re.IGNORECASE):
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
        write(ROOT / "assets" / f"stack-{theme}.svg", build_stack(theme, data))
        write(ROOT / "assets" / f"section-projects-{theme}.svg", build_section(theme, "projects", "PROYECTOS", "Código público", "Proyectos"))
        write(ROOT / "assets" / f"section-activity-{theme}.svg", build_section(theme, "activity", "ACTIVIDAD", "Calendario público", "Actividad en GitHub"))
        write(ROOT / "assets" / f"closing-{theme}.svg", build_closing(theme))
        for kind in ("linkedin", "portfolio", "email"):
            write(ROOT / "assets" / "contact" / f"{kind}-{theme}.svg", build_contact(theme, kind))
    if ISSUES:
        print("\n".join(ISSUES), file=sys.stderr)
        raise SystemExit(f"{len(ISSUES)} textos fuera de su caja")


def write_readme(manifest: dict) -> None:
    content = build_readme(manifest)
    banned = ("\u2014", "\u2013", "shields.io", "skillicons", "capsule-render", "readme-typing-svg", "komarev", "foreignObject", "Claude Code")
    for token in banned:
        if token in content:
            raise SystemExit(f"README con contenido no permitido: {token}")
    if re.search(r"\bSenior\b|culminando|graduating|pendiente de título", content, re.IGNORECASE):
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
