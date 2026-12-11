#!/usr/bin/env python3
"""Sistema visual del perfil de NewtonSupreme.

SVG puro a 846 px, temas dark y light, sin recursos remotos.
Las métricas salen de la API de GitHub. Si un campo falla, se conserva
la última instantánea real para no publicar ceros en blanco.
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

FONT = "'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
MID = " · "

HERO = (846, 300)
BENTO = (846, 250)
FLAGSHIP = (846, 200)
STACK = (846, 260)
SECTION = (846, 58)
CLOSING = (846, 42)
PROJECT_FILE = (420, 168)
PROJECT_CARD_W = 416
CONTACT_FILE = (276, 64)
CONTACT_BUTTON_W = 268

MEDICORE_URL = "https://demo.medicore-app.workers.dev/"
LINKEDIN_URL = "https://www.linkedin.com/in/leandromarquezdev"
PORTFOLIO_URL = "https://leandro-marquez.netlify.app/"
EMAIL_URL = "mailto:ytleandroguerra100yt@gmail.com"
SNAKE_DARK = "https://raw.githubusercontent.com/NewtonSupreme/NewtonSupreme/output/github-contribution-grid-snake-dark.svg"
SNAKE_LIGHT = "https://raw.githubusercontent.com/NewtonSupreme/NewtonSupreme/output/github-contribution-grid-snake.svg"

EXCLUDED_LANGS = {"Hack", "Just"}

# Anchos a tamaño 100. Máximo entre Inter y Liberation Sans (métrica de Arial).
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

THEMES = {
    "dark": {
        "canvas": "#0b0e14",
        "card": "#111622",
        "inset": "#0b0e14",
        "header": "#0e1420",
        "text": "#f8fafc",
        "muted": "#94a3b8",
        "line": "#1f2937",
        "line_strong": "#283548",
        "accent": "#38bdf8",
        "accent_soft": "#7dd3fc",
        "good": "#34d399",
        "good_deep": "#059669",
        "on_accent": "#041018",
        "dot": "#283548",
        "track": "#1a2233",
        "glow": (0.20, 0.0),
        "lang": {
            "TypeScript": "#38bdf8",
            "HTML": "#94a3b8",
            "JavaScript": "#7dd3fc",
            "Python": "#34d399",
            "CSS": "#6ee7b7",
            "PHP": "#059669",
            "Java": "#94a3b8",
            "PLpgSQL": "#64748b",
            "Shell": "#475569",
            "Aiken": "#38bdf8",
            "Otros": "#475569",
        },
    },
    "light": {
        "canvas": "#ffffff",
        "card": "#f8fafc",
        "inset": "#ffffff",
        "header": "#f1f5f9",
        "text": "#0f172a",
        "muted": "#475569",
        "line": "#e2e8f0",
        "line_strong": "#e2e8f0",
        "accent": "#0284c7",
        "accent_soft": "#0369a1",
        "good": "#059669",
        "good_deep": "#047857",
        "on_accent": "#ffffff",
        "dot": "#cbd5e1",
        "track": "#e2e8f0",
        "glow": (0.10, 0.0),
        "lang": {
            "TypeScript": "#0284c7",
            "HTML": "#64748b",
            "JavaScript": "#0ea5e9",
            "Python": "#059669",
            "CSS": "#10b981",
            "PHP": "#065f46",
            "Java": "#475569",
            "PLpgSQL": "#64748b",
            "Shell": "#94a3b8",
            "Aiken": "#0284c7",
            "Otros": "#94a3b8",
        },
    },
}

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
        "HTML": 508717,
        "CSS": 164039,
        "JavaScript": 279716,
        "PHP": 52175,
        "Hack": 20650,
        "Python": 208239,
        "Java": 22042,
        "TypeScript": 5534277,
        "PLpgSQL": 122930,
        "Shell": 20445,
        "Just": 7776,
        "Aiken": 9296,
    },
    "repos": {
        "fundora": {"stars": 0, "language": "TypeScript"},
        "lycos-team-whatsapp-bot": {"stars": 0, "language": "TypeScript"},
        "Reconocimiento-Facial": {"stars": 0, "language": "Python"},
        "SmartTech-Panel": {"stars": 0, "language": "PHP"},
        "Web-Scraper-Python": {"stars": 0, "language": "Python"},
        "Portafolio_V2": {"stars": 0, "language": "HTML"},
        "HomeMaster-Page.github.io": {"stars": 1, "language": "HTML"},
    },
}

PROJECTS = [
    {
        "slug": "fundora",
        "repo": "fundora",
        "category": "DEFI · CARDANO",
        "title": "Fundora",
        "description": "Crowdfunding on-chain en Cardano. Custodia o reembolso.",
        "tags": ["TypeScript", "Aiken", "DeFi"],
        "icon": "fundora",
        "alt": "Fundora, crowdfunding on-chain en Cardano con custodia hasta el hito",
    },
    {
        "slug": "lycos",
        "repo": "lycos-team-whatsapp-bot",
        "category": "WHATSAPP",
        "title": "Lycos Team Bot",
        "description": "Bot de WhatsApp para el equipo Lycos. Demo en Vercel.",
        "tags": ["TypeScript", "WhatsApp", "Vercel"],
        "icon": "lycos",
        "alt": "Lycos Team Bot, bot de WhatsApp con demo en Vercel",
    },
    {
        "slug": "reconocimiento",
        "repo": "Reconocimiento-Facial",
        "category": "VISIÓN · IA",
        "title": "Reconocimiento facial",
        "description": "Identificación de rostros sobre imágenes y video.",
        "tags": ["Python", "Visión", "IA"],
        "icon": "scan",
        "alt": "Reconocimiento facial sobre imágenes y video",
    },
    {
        "slug": "smarttech",
        "repo": "SmartTech-Panel",
        "category": "OPERACIONES",
        "title": "SmartTech Panel",
        "description": "Panel administrativo en PHP para la operación interna.",
        "tags": ["PHP", "Panel", "CRUD"],
        "icon": "panel",
        "alt": "SmartTech Panel, panel administrativo en PHP",
    },
    {
        "slug": "scraper",
        "repo": "Web-Scraper-Python",
        "category": "DATOS",
        "title": "Web Scraper",
        "description": "Extractor de contenido para blogs y libros.",
        "tags": ["Python", "Datos"],
        "icon": "doc",
        "alt": "Web Scraper en Python para blogs y libros",
    },
    {
        "slug": "portafolio",
        "repo": "Portafolio_V2",
        "category": "MARCA",
        "title": "Portafolio V2",
        "description": "Segunda versión del sitio de portafolio personal.",
        "tags": ["HTML", "CSS", "Sitio"],
        "icon": "window",
        "alt": "Portafolio V2, sitio personal",
    },
]

ACCENT_PILLS = {"Bancamiga", "BNC", "Bancaribe"}
ISSUES: list[str] = []

NODES = {
    "a": (548, 78),
    "b": (628, 50),
    "c": (714, 46),
    "d": (792, 78),
    "e": (816, 124),
    "f": (758, 172),
    "g": (668, 196),
    "h": (574, 162),
    "i": (674, 116),
}
BENDS = {
    ("a", "b"): 16,
    ("b", "c"): -14,
    ("c", "d"): 14,
    ("d", "e"): 18,
    ("e", "f"): -16,
    ("f", "g"): 12,
    ("g", "h"): -14,
    ("h", "a"): 16,
    ("i", "b"): 10,
    ("i", "d"): -8,
    ("i", "f"): 12,
    ("i", "h"): -12,
}
ROUTES = (
    (["a", "b", "c", "d", "e"], "8.5s", "0s"),
    (["h", "i", "f", "e"], "11s", "2.2s"),
)

STYLE = """<style><![CDATA[
.pulse { animation: pulse 2.8s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
.glow { animation: glow 12s ease-in-out infinite; }
@keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.28; } }
@keyframes glow { 0%, 100% { opacity: 0.42; } 50% { opacity: 1; } }
@media (prefers-reduced-motion: reduce) {
  .pulse, .glow { animation: none; }
  .motion { display: none; }
}
]]></style>"""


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
    top = y - size * 0.62
    bottom = y + size * 0.42
    x0, y0, x1, y1 = box
    if left < x0 - 0.6 or right > x1 + 0.6 or top < y0 - 1 or bottom > y1 + 1:
        ISSUES.append(
            f"{tag}: [{content}] ocupa x {left:.1f} a {right:.1f}, y {top:.1f} a {bottom:.1f}, caja {box}"
        )


def text(tag: str, content: str, x: float, y: float, size: float, fill: str, weight: int = 400, anchor: str = "start", tracking: float = 0, box: tuple[float, float, float, float] | None = None) -> str:
    if box is not None:
        track(tag, content, x, y, size, weight, anchor, tracking, box)
    space = f' letter-spacing="{tracking}"' if tracking else ""
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" fill="{fill}" font-size="{size}" font-weight="{weight}" '
        f'text-anchor="{anchor}" dominant-baseline="central"{space}>{esc(content)}</text>'
    )


def rect(x: float, y: float, w: float, h: float, rx: float, fill: str, stroke: str | None = None, extra: str = "") -> str:
    stroke_attr = f' stroke="{stroke}"' if stroke else ""
    return (
        f'<rect x="{x + 0.5:.1f}" y="{y + 0.5:.1f}" width="{w - 1:.1f}" height="{h - 1:.1f}" '
        f'rx="{rx}" fill="{fill}"{stroke_attr}{extra}/>'
    )


def document(width: int, height: int, title: str, desc: str, body: str, motion: bool = False) -> str:
    style = STYLE if motion else ""
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{esc(title)}" font-family="{FONT}">
  <title>{esc(title)}</title>
  <desc>{esc(desc)}</desc>
  {style}
  {body}
</svg>
'''


def pill(tag: str, label: str, x: float, y: float, theme: str, box: tuple[float, float, float, float], accent: bool = False) -> tuple[float, str]:
    t = theme_of(theme)
    size = 11
    width = text_width(label, size, 400) + 18
    height = 22
    fill = t["inset"]
    stroke = t["accent"] if accent else t["line_strong"]
    color = t["accent"] if accent else t["text"]
    node = "\n".join(
        [
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{width:.1f}" height="{height}" rx="11" fill="{fill}" stroke="{stroke}"/>',
            text(tag, label, x + width / 2, y + 11, size, color, 400, "middle", box=(x, y, x + width, y + height)),
        ]
    )
    return width, node


def flow_pills(tag: str, labels: list[str], x: float, y: float, max_x: float, theme: str, box: tuple[float, float, float, float], accent_set: set[str] | None = None) -> tuple[list[str], float]:
    accent_set = accent_set or set()
    cursor = x
    row_y = y
    nodes: list[str] = []
    height = 22
    for label in labels:
        width = text_width(label, 11, 400) + 18
        if cursor + width > max_x + 0.5 and cursor > x + 0.5:
            row_y += height + 6
            cursor = x
        piece_w, node = pill(tag, label, cursor, row_y, theme, box, label in accent_set)
        nodes.append(node)
        cursor += piece_w + 6
    return nodes, row_y + height


def icon_paths(kind: str) -> str:
    common = 'fill="none" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "fundora":
        return f'<path {common} d="M12 3 L20.5 8 V16 L12 21 L3.5 16 V8 Z"/><path {common} d="M12 8 V16 M9 12 H15"/>'
    if kind == "lycos":
        return f'<path {common} d="M5 5 H17.5 A2 2 0 0 1 19.5 7 V14 A2 2 0 0 1 17.5 16 H11 L7.5 20 V16 H5 A2 2 0 0 1 3 14 V7 A2 2 0 0 1 5 5 Z"/>'
    if kind == "scan":
        return f'<path {common} d="M4 9 V5 H8 M16 5 H20 V9 M20 15 V19 H16 M8 19 H4 V15"/><circle {common} cx="12" cy="12" r="3"/>'
    if kind == "panel":
        return f'<rect {common} x="3.5" y="3.5" width="7" height="7" rx="1.4"/><rect {common} x="13.5" y="3.5" width="7" height="7" rx="1.4"/><rect {common} x="3.5" y="13.5" width="7" height="7" rx="1.4"/><rect {common} x="13.5" y="13.5" width="7" height="7" rx="1.4"/>'
    if kind == "doc":
        return f'<path {common} d="M7 3.5 H14 L19 8.5 V20.5 H7 Z"/><path {common} d="M14 3.5 V8.5 H19 M10 13 H16 M10 16.5 H14"/>'
    if kind == "window":
        return f'<rect {common} x="3.5" y="4" width="17" height="16" rx="2"/><path {common} d="M3.5 8.5 H20.5"/><circle cx="6.5" cy="6.4" r="0.8" fill="currentColor"/>'
    if kind == "linkedin":
        return f'<circle cx="6.5" cy="6.2" r="1.15" fill="currentColor"/><path {common} d="M6.5 10.5 V18.5 M11.2 18.5 V13.2 A2.5 2.5 0 0 1 16.2 13.2 V18.5 M11.2 10.8 V18.5"/>'
    if kind == "site":
        return f'<rect {common} x="3.5" y="3.5" width="11" height="11" rx="1.6"/><path {common} d="M11 13 L19.5 4.5 M14.5 4.5 H19.5 V9.5"/>'
    if kind == "mail":
        return f'<rect {common} x="3.5" y="6" width="17" height="12.5" rx="1.6"/><path {common} d="M4.5 7.2 L12 12.4 L19.5 7.2"/>'
    raise KeyError(kind)


def icon_badge(x: float, y: float, kind: str, theme: str, box: float = 34) -> str:
    t = theme_of(theme)
    inner = icon_paths(kind).replace("currentColor", t["accent"]).replace('stroke-width="1.6"', f'stroke="{t["accent"]}" stroke-width="1.6"')
    # circle fills in linkedin need an explicit fill color
    inner = inner.replace('fill="currentColor"', f'fill="{t["accent"]}"')
    pad = (box - 24) / 2
    return "\n".join(
        [
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{box}" height="{box}" rx="9" fill="{t["inset"]}" stroke="{t["line_strong"]}"/>',
            f'<g transform="translate({x + pad:.1f} {y + pad:.1f})">{inner}</g>',
        ]
    )


def star(x: float, y: float, fill: str) -> str:
    return (
        f'<path fill="{fill}" d="M{x + 6:.1f} {y + 0.6:.1f} l1.25 2.65 2.9.38-2.15 2.05.55 2.85'
        f' -2.55-1.45 -2.55 1.45.55-2.85-2.15-2.05 2.9-.38 z"/>'
    )


def curve_points(a: tuple[float, float], b: tuple[float, float], bend: float) -> tuple[tuple[float, float], tuple[float, float], tuple[float, float]]:
    ax, ay = a
    bx, by = b
    mx, my = (ax + bx) / 2, (ay + by) / 2
    dx, dy = bx - ax, by - ay
    length = (dx * dx + dy * dy) ** 0.5 or 1
    return a, (mx + (-dy / length) * bend, my + (dx / length) * bend), b


def directed_quad(start: str, end: str) -> tuple[tuple[float, float], tuple[float, float], tuple[float, float]]:
    if (start, end) in BENDS:
        return curve_points(NODES[start], NODES[end], BENDS[(start, end)])
    p0, control, p1 = curve_points(NODES[end], NODES[start], BENDS[(end, start)])
    return p1, control, p0


def quad_path(names: list[str]) -> str:
    p0, control, p1 = directed_quad(names[0], names[1])
    parts = [f"M {p0[0]:.1f} {p0[1]:.1f} Q {control[0]:.1f} {control[1]:.1f} {p1[0]:.1f} {p1[1]:.1f}"]
    for left, right in zip(names[1:], names[2:]):
        _, control, p1 = directed_quad(left, right)
        parts.append(f"Q {control[0]:.1f} {control[1]:.1f} {p1[0]:.1f} {p1[1]:.1f}")
    return " ".join(parts)


def edge_d(a: str, b: str) -> str:
    p0, control, p1 = curve_points(NODES[a], NODES[b], BENDS[(a, b)])
    return f"M {p0[0]:.1f} {p0[1]:.1f} Q {control[0]:.1f} {control[1]:.1f} {p1[0]:.1f} {p1[1]:.1f}"


def signal_graph(theme: str) -> str:
    t = theme_of(theme)
    edges = [f'<path d="{edge_d(a, b)}" fill="none" stroke="{t["accent"]}" stroke-opacity="0.38" stroke-width="1"/>' for a, b in BENDS]
    nodes = []
    for name, (x, y) in NODES.items():
        outer = 6.4 if name == "i" else 4.6
        core = 2.15 if name == "i" else 1.45
        core_fill = t["good"] if name == "i" else t["accent"]
        nodes.append(
            f'<circle cx="{x}" cy="{y}" r="{outer}" fill="{t["canvas"]}" stroke="{t["accent"]}" stroke-width="1"/>'
            f'<circle cx="{x}" cy="{y}" r="{core}" fill="{core_fill}"/>'
        )
    routes = []
    pulses = []
    for index, (names, dur, begin) in enumerate(ROUTES):
        routes.append(f'<path id="route{index}" d="{quad_path(names)}" fill="none"/>')
        pulses.append(
            f'<circle r="2.35" fill="{t["accent"]}" filter="url(#soft)">'
            f'<animateMotion dur="{dur}" begin="{begin}" repeatCount="indefinite" calcMode="linear">'
            f'<mpath href="#route{index}" xlink:href="#route{index}"/>'
            f"</animateMotion></circle>"
        )
    return "\n".join(
        [
            "<defs>",
            *routes,
            '<filter id="soft" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="1.5" result="b"/>'
            '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>',
            "</defs>",
            *edges,
            *nodes,
            '<g class="motion">',
            *pulses,
            "</g>",
        ]
    )


def crop_marks(color: str, width: int, height: int) -> str:
    inset, length = 16, 11
    corners = (
        (inset, inset, 1, 1),
        (width - inset, inset, -1, 1),
        (inset, height - inset, 1, -1),
        (width - inset, height - inset, -1, -1),
    )
    parts = []
    for x, y, dx, dy in corners:
        parts.append(
            f'<path d="M {x + dx * length} {y} H {x} V {y + dy * length}" fill="none" stroke="{color}" stroke-width="1" opacity="0.7"/>'
        )
    return "\n".join(parts)


def build_hero(theme: str) -> str:
    t = theme_of(theme)
    tag = f"hero-{theme}"
    width, height = HERO
    box = (0, 0, width, height)
    glow_a, _ = t["glow"]
    badge = "DISPONIBLE PARA TRABAJO REMOTO"
    badge_w = 30 + text_width(badge, 11, 700, 1.05) + 14
    footer = [
        ("Summa Cum Laude", t["good"]),
        ("Fundador de NewApps", t["accent"]),
        ("Venezuela (UTC-4)", t["muted"]),
    ]
    footer_w = [14 + text_width(label, 12, 400) for label, _ in footer]
    gap = (width - 80 - sum(footer_w)) / (len(footer) - 1)
    body = [
        f'<clipPath id="heroClip"><rect width="{width}" height="{height}" rx="18"/></clipPath>',
        '<linearGradient id="gridFade" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        '<stop offset="0.42" stop-color="#fff" stop-opacity="0.2"/>'
        '<stop offset="0.74" stop-color="#fff" stop-opacity="1"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0.35"/></linearGradient>',
        '<mask id="gridMask"><rect width="846" height="300" fill="url(#gridFade)"/></mask>',
        f'<pattern id="dots" width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="0.75" fill="{t["dot"]}"/></pattern>',
        f'<radialGradient id="glowA" cx="16%" cy="0%" r="58%"><stop offset="0" stop-color="{t["accent"]}" stop-opacity="{glow_a}"/><stop offset="70%" stop-color="{t["accent"]}" stop-opacity="0"/></radialGradient>',
        f'<radialGradient id="glowB" cx="78%" cy="38%" r="42%"><stop offset="0" stop-color="{t["good"]}" stop-opacity="{glow_a * 0.7}"/><stop offset="72%" stop-color="{t["good"]}" stop-opacity="0"/></radialGradient>',
        '<g clip-path="url(#heroClip)">',
        f'<rect width="{width}" height="{height}" fill="{t["canvas"]}"/>',
        '<rect width="846" height="300" fill="url(#dots)" mask="url(#gridMask)" opacity="0.9"/>',
        '<ellipse class="glow" cx="150" cy="20" rx="280" ry="150" fill="url(#glowA)"/>',
        '<ellipse cx="690" cy="110" rx="180" ry="110" fill="url(#glowB)"/>',
        f'<path d="M520 46 V208 M520 70 H830 M520 196 H830" fill="none" stroke="{t["line_strong"]}" stroke-width="1" opacity="0.85"/>',
        signal_graph(theme),
        crop_marks(t["line_strong"], width, height),
        f'<rect x="40" y="28" width="{badge_w:.1f}" height="28" rx="14" fill="{t["card"]}" stroke="{t["line_strong"]}"/>',
        f'<circle class="pulse" cx="56" cy="42" r="3.4" fill="{t["good"]}"/>',
        text(tag, badge, 68, 42, 11, t["text"], 700, tracking=1.05, box=box),
        f'<rect x="40" y="76" width="36" height="2" rx="1" fill="{t["accent"]}"/>',
        text(tag, "Leandro Márquez", 40, 118, 42, t["text"], 700, tracking=-0.4, box=box),
        text(tag, "@NewtonSupreme", 40, 162, 15, t["accent"], 400, box=box),
        text(tag, f"Ingeniero de Sistemas{MID}Mención IA{MID}Full Stack Developer", 40, 192, 15, t["muted"], 400, box=box),
        f'<path d="M40 228 H806" fill="none" stroke="{t["line"]}" stroke-width="1"/>',
    ]
    x = 40
    for (label, color), item_w in zip(footer, footer_w):
        body.append(f'<rect x="{x:.1f}" y="261" width="5" height="5" rx="1" fill="{color}"/>')
        body.append(text(tag, label, x + 12, 264, 12, t["muted"], 400, box=box))
        x += item_w + gap
    body.append("</g>")
    body.append(rect(0, 0, width, height, 18, "none", t["line"]))
    return document(
        width,
        height,
        "Leandro Márquez, ingeniero de sistemas",
        "Disponible para trabajo remoto. Ingeniero de Sistemas, mención IA, fundador de NewApps.",
        "\n".join(body),
        motion=True,
    )


def profile_lines() -> list[tuple[str, str]]:
    return [
        ("01", "Diplomado en IA Aplicada a la Ingeniería (2026)"),
        ("02", "Fundador de NewApps y creador de MediCore"),
        ("03", "Tres empresas de México, al mismo tiempo"),
        ("04", "Bancamiga, BNC y Bancaribe en producción"),
    ]


def sparkline(weeks: list[int], x: float, y: float, w: float, h: float, theme: str) -> str:
    t = theme_of(theme)
    vals = weeks[-40:] if len(weeks) > 40 else list(weeks)
    if not vals:
        vals = [0, 0]
    peak = max(vals) or 1
    pts = []
    last = len(vals) - 1 or 1
    for index, value in enumerate(vals):
        px = x + w * index / last
        py = y + h - (h * value / peak)
        pts.append((px, py))
    line = "M " + " L ".join(f"{px:.1f} {py:.1f}" for px, py in pts)
    area = f"{line} L {pts[-1][0]:.1f} {y + h:.1f} L {pts[0][0]:.1f} {y + h:.1f} Z"
    return "\n".join(
        [
            f'<path d="{area}" fill="url(#sparkFill)"/>',
            f'<path d="{line}" fill="none" stroke="{t["accent"]}" stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round"/>',
            f'<path d="M {x:.1f} {y + h:.1f} H {x + w:.1f}" fill="none" stroke="{t["line"]}" stroke-width="1"/>',
        ]
    )


def build_bento(theme: str, data: dict) -> str:
    t = theme_of(theme)
    tag = f"bento-{theme}"
    width, height = BENTO
    left_w, right_w, gap = 528, 304, 14
    right_x = left_w + gap
    left_box = (16, 8, left_w - 16, height - 10)
    right_box = (right_x + 14, 8, right_x + right_w - 14, height - 8)
    metrics = [
        (fmt_int(data["commits_year"]), "Commits", "en el año"),
        (fmt_int(data["public_repos"]), "Repositorios", "públicos"),
        (fmt_int(data["stars"]), "Estrellas", "recibidas"),
        (fmt_int(data["current_streak"]), "Racha", "día" if data["current_streak"] == 1 else "días"),
    ]
    body = [
        f'<clipPath id="leftClip"><rect width="{left_w}" height="{height}" rx="18"/></clipPath>',
        f'<clipPath id="rightClip"><rect x="{right_x}" width="{right_w}" height="{height}" rx="18"/></clipPath>',
        f'<linearGradient id="sparkFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t["accent"]}" stop-opacity="0.28"/><stop offset="1" stop-color="{t["accent"]}" stop-opacity="0"/></linearGradient>',
        '<g clip-path="url(#leftClip)">',
        f'<rect width="{left_w}" height="{height}" fill="{t["card"]}"/>',
        f'<circle cx="28" cy="22" r="3.2" fill="{t["line_strong"]}"/>',
        f'<circle cx="42" cy="22" r="3.2" fill="{t["accent"]}" opacity="0.85"/>',
        f'<circle cx="56" cy="22" r="3.2" fill="{t["good"]}" opacity="0.9"/>',
        text(tag, "PERFIL", left_w - 22, 22, 11, t["muted"], 700, "end", 1.4, left_box),
        f'<path d="M18 42 H{left_w - 18}" fill="none" stroke="{t["line"]}"/>',
        text(tag, "Ingeniero de Sistemas", 24, 74, 22, t["text"], 700, box=left_box),
        text(tag, f"Mención IA{MID}Summa Cum Laude", 24, 102, 13, t["accent"], 400, box=left_box),
        f'<path d="M24 122 H{left_w - 24}" fill="none" stroke="{t["line"]}"/>',
    ]
    for index, (num, line) in enumerate(profile_lines()):
        y = 146 + index * 24
        body.append(text(tag, num, 24, y, 12, t["accent"], 700, box=left_box))
        body.append(text(tag, line, 56, y, 13, t["text"], 400, box=left_box))
    body.append("</g>")
    body.append(rect(0, 0, left_w, height, 18, "none", t["line"]))
    body += [
        '<g clip-path="url(#rightClip)">',
        f'<rect x="{right_x}" width="{right_w}" height="{height}" fill="{t["card"]}"/>',
        f'<circle class="pulse" cx="{right_x + 22}" cy="24" r="3.3" fill="{t["good"]}"/>',
        text(tag, "EN VIVO", right_x + 34, 24, 11, t["good"], 700, tracking=1.3, box=right_box),
        text(tag, "Telemetría", right_x + 18, 44, 18, t["text"], 700, box=right_box),
    ]
    for index, (value, label, caption) in enumerate(metrics):
        col = index % 2
        row = index // 2
        x = right_x + 18 + col * 146
        y = 74 + row * 62
        body.append(text(tag, value, x, y, 22, t["text"], 700, box=right_box))
        body.append(text(tag, label, x, y + 20, 11, t["text"], 400, box=right_box))
        body.append(text(tag, caption, x, y + 34, 11, t["muted"], 400, box=right_box))
    body.append(f'<path d="M{right_x + 18} 188 H{right_x + right_w - 18}" fill="none" stroke="{t["line"]}"/>')
    body.append(sparkline(data["weekly"], right_x + 18, 196, right_w - 36, 22, theme))
    body.append(text(tag, "Contribuciones por semana", right_x + 18, 234, 11, t["muted"], 400, box=right_box))
    body.append("</g>")
    body.append(rect(right_x, 0, right_w, height, 18, "none", t["line"]))
    return document(
        width,
        height,
        "Perfil y telemetría de Leandro Márquez",
        "Ingeniero de Sistemas, NewApps, MediCore, tres empresas de México y APIs de Bancamiga, BNC y Bancaribe. Métricas de GitHub.",
        "\n".join(body),
        motion=True,
    )


def mini_chart(x: float, y: float, w: float, h: float, theme: str) -> str:
    t = theme_of(theme)
    ratios = [0.72, 0.58, 0.64, 0.4, 0.46, 0.24, 0.16]
    pts = []
    for index, ratio in enumerate(ratios):
        px = x + w * index / (len(ratios) - 1)
        py = y + h * ratio
        pts.append((px, py))
    line = "M " + " L ".join(f"{px:.1f} {py:.1f}" for px, py in pts)
    area = f"{line} L {pts[-1][0]:.1f} {y + h:.1f} L {pts[0][0]:.1f} {y + h:.1f} Z"
    end_x, end_y = pts[-1]
    return "\n".join(
        [
            f'<path d="{area}" fill="{t["accent"]}" opacity="0.12"/>',
            f'<path d="{line}" fill="none" stroke="{t["accent"]}" stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round"/>',
            f'<circle class="pulse" cx="{end_x:.1f}" cy="{end_y:.1f}" r="3" fill="{t["good"]}"/>',
        ]
    )


def build_flagship(theme: str) -> str:
    t = theme_of(theme)
    tag = f"flagship-{theme}"
    width, height = FLAGSHIP
    box = (20, 8, 430, height - 8)
    panel = (448, 16, 374, 168)
    px, py, pw, ph = panel
    pills = ["Cloudflare", "WhatsApp", "Bancamiga", "BNC", "Bancaribe"]
    body = [
        f'<clipPath id="flagClip"><rect width="{width}" height="{height}" rx="18"/></clipPath>',
        '<g clip-path="url(#flagClip)">',
        f'<rect width="{width}" height="{height}" fill="{t["card"]}"/>',
        text(tag, "PROYECTO INSIGNIA · NEWAPPS", 28, 34, 11, t["accent"], 700, tracking=1.25, box=box),
        text(tag, "MediCore", 28, 74, 36, t["text"], 700, box=box),
        text(tag, "Historia clínica, agenda, facturación y avisos.", 28, 110, 14, t["muted"], 400, box=box),
        text(tag, "WhatsApp, correo y conciliación con la banca.", 28, 130, 14, t["muted"], 400, box=box),
    ]
    cursor = 28
    for label in pills:
        piece, node = pill(tag, label, cursor, 154, theme, box, label in ACCENT_PILLS)
        body.append(node)
        cursor += piece + 6
    body += [
        f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="12" fill="{t["inset"]}" stroke="{t["line"]}"/>',
        f'<circle cx="{px + 18}" cy="{py + 18}" r="2.4" fill="{t["line_strong"]}"/>',
        f'<circle cx="{px + 28}" cy="{py + 18}" r="2.4" fill="{t["accent"]}"/>',
        f'<circle cx="{px + 38}" cy="{py + 18}" r="2.4" fill="{t["good"]}"/>',
        text(tag, "medicore", px + 52, py + 18, 11, t["muted"], 700, box=(px, py, px + pw, py + ph)),
        f'<circle class="pulse" cx="{px + pw - 18}" cy="{py + 18}" r="3" fill="{t["good"]}"/>',
    ]
    modules = (("Historia", 0.62), ("Agenda", 0.84), ("Cobros", 0.5))
    for index, (label, amount) in enumerate(modules):
        y = py + 50 + index * 26
        body.append(text(tag, label, px + 16, y, 11, t["text"], 400, box=(px, py, px + pw, py + ph)))
        body.append(f'<rect x="{px + 92}" y="{y - 4}" width="108" height="8" rx="4" fill="{t["track"]}"/>')
        body.append(f'<rect x="{px + 92}" y="{y - 4}" width="{108 * amount:.1f}" height="8" rx="4" fill="{t["accent"]}"/>')
    body.append(mini_chart(px + pw - 132, py + 46, 112, 62, theme))
    button_y = py + ph - 36
    body += [
        f'<rect x="{px + 14}" y="{button_y}" width="{pw - 28}" height="26" rx="8" fill="{t["accent"]}"/>',
        text(tag, "Explorar demo ↗", px + pw / 2, button_y + 13, 13, t["on_accent"], 700, "middle", box=(px + 14, button_y, px + pw - 14, button_y + 26)),
        "</g>",
        rect(0, 0, width, height, 18, "none", t["line"]),
    ]
    return document(
        width,
        height,
        "MediCore, proyecto insignia de NewApps",
        "SaaS clínico en producción: historia, agenda, facturación, avisos y conciliación bancaria.",
        "\n".join(body),
        motion=True,
    )


def build_project(theme: str, project: dict, data: dict, side: str) -> str:
    t = theme_of(theme)
    tag = f'{project["slug"]}-{theme}'
    file_w, file_h = PROJECT_FILE
    card_x = 0 if side == "left" else file_w - PROJECT_CARD_W
    box = (card_x + 16, 6, card_x + PROJECT_CARD_W - 16, file_h - 8)
    info = data["repos"].get(project["repo"], {})
    language = info.get("language") or project["tags"][0]
    stars = int(info.get("stars") or 0)
    labels: list[str] = []
    if language:
        labels.append(language)
    for item in project["tags"]:
        if item not in labels:
            labels.append(item)
    star_text = fmt_int(stars)
    right = card_x + PROJECT_CARD_W - 18
    body = [
        rect(card_x, 0, PROJECT_CARD_W, file_h, 16, t["card"], t["line"]),
        icon_badge(card_x + 16, 16, project["icon"], theme),
        text(tag, project["category"], card_x + 60, 33, 11, t["muted"], 700, tracking=1.15, box=box),
        text(tag, star_text, right, 33, 12, t["muted"], 700, "end", box=box),
        star(right - text_width(star_text, 12, 700) - 16, 27, t["muted"]),
        text(tag, project["title"], card_x + 18, 74, 18, t["text"], 700, box=box),
        text(tag, project["description"], card_x + 18, 100, 12, t["muted"], 400, box=box),
    ]
    nodes, _ = flow_pills(tag, labels, card_x + 18, 124, card_x + PROJECT_CARD_W - 18, theme, box)
    body.extend(nodes)
    return document(file_w, file_h, project["title"], project["description"], "\n".join(body))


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
    width, height = STACK
    left_w, right_w, right_x = 518, 314, 532
    left_box = (16, 8, left_w - 16, height - 10)
    right_box = (right_x + 16, 8, right_x + right_w - 16, height - 10)
    layers = [
        ("Frontend", ["TypeScript", "React", "Next.js", "Flutter"]),
        ("Backend y banca", ["Node.js", "NestJS", "Python", "FastAPI", ".NET", "Bancamiga", "BNC", "Bancaribe"]),
        ("IA y datos", ["RAG", "Agentes", "Visión", "PostgreSQL"]),
        ("Infraestructura", ["Docker", "Cloudflare", "Supabase", "Vercel"]),
    ]
    parts = language_parts(data["languages"])
    total = sum(size for _, size in parts) or 1
    body = [
        f'<clipPath id="stackL"><rect width="{left_w}" height="{height}" rx="18"/></clipPath>',
        f'<clipPath id="stackR"><rect x="{right_x}" width="{right_w}" height="{height}" rx="18"/></clipPath>',
        '<g clip-path="url(#stackL)">',
        f'<rect width="{left_w}" height="{height}" fill="{t["card"]}"/>',
        text(tag, "STACK", 22, 26, 11, t["accent"], 700, tracking=1.5, box=left_box),
        text(tag, "Arquitectura", 22, 50, 18, t["text"], 700, box=left_box),
    ]
    y = 74
    pill_x = 148
    for label, names in layers:
        rows_y = y
        nodes, bottom = flow_pills(tag, names, pill_x, y, left_w - 18, theme, left_box, ACCENT_PILLS)
        mid = (rows_y + bottom) / 2
        body.append(text(tag, label, 20, mid, 12, t["muted"], 400, box=left_box))
        body.extend(nodes)
        y = bottom + 12
    body += [
        "</g>",
        rect(0, 0, left_w, height, 18, "none", t["line"]),
        '<g clip-path="url(#stackR)">',
        f'<rect x="{right_x}" width="{right_w}" height="{height}" fill="{t["card"]}"/>',
        text(tag, "LENGUAJES", right_x + 18, 26, 11, t["accent"], 700, tracking=1.5, box=right_box),
        text(tag, "Distribución", right_x + 18, 50, 18, t["text"], 700, box=right_box),
        text(tag, "Por bytes en repositorios públicos.", right_x + 18, 72, 11, t["muted"], 400, box=right_box),
        text(tag, "El volumen sigue al repositorio más grande.", right_x + 18, 88, 11, t["muted"], 400, box=right_box),
    ]
    bar_x = right_x + 18
    bar_w = right_w - 36
    gap_px = 2
    usable = bar_w - gap_px * (len(parts) - 1)
    cursor = bar_x
    for name, size in parts:
        seg = usable * size / total
        color = t["lang"].get(name, t["lang"]["Otros"])
        body.append(f'<rect x="{cursor:.1f}" y="106" width="{max(seg, 0.8):.1f}" height="10" rx="2" fill="{color}"/>')
        cursor += seg + gap_px
    for index, (name, size) in enumerate(parts):
        y = 136 + index * 18
        color = t["lang"].get(name, t["lang"]["Otros"])
        body.append(f'<rect x="{right_x + 18}" y="{y - 5}" width="8" height="8" rx="2" fill="{color}"/>')
        body.append(text(tag, name, right_x + 34, y, 12, t["text"], 400, box=right_box))
        body.append(text(tag, fmt_pct(100 * size / total), right_x + right_w - 18, y, 12, t["muted"], 700, "end", box=right_box))
    body += ["</g>", rect(right_x, 0, right_w, height, 18, "none", t["line"])]
    return document(
        width,
        height,
        "Arquitectura y lenguajes",
        "Stack por capas y distribución real de lenguajes en los repositorios públicos.",
        "\n".join(body),
    )


def build_section(theme: str, kicker: str, title: str, desc: str) -> str:
    t = theme_of(theme)
    tag = f"section-{kicker}-{theme}"
    width, height = SECTION
    box = (0, 0, width, height)
    body = "\n".join(
        [
            text(tag, kicker, 2, 16, 11, t["accent"], 700, tracking=1.6, box=box),
            text(tag, title, 2, 40, 16, t["text"], 700, box=box),
        ]
    )
    return document(width, height, kicker, desc, body)


def build_closing(theme: str) -> str:
    t = theme_of(theme)
    tag = f"closing-{theme}"
    width, height = CLOSING
    box = (20, 0, width - 20, height)
    line = f"NewApps{MID}Sistemas e inteligencia artificial{MID}Trabajo remoto"
    body = "\n".join(
        [
            f'<path d="M160 8 H686" fill="none" stroke="{t["line"]}"/>',
            text(tag, line, width / 2, 26, 12, t["muted"], 400, "middle", box=box),
        ]
    )
    return document(width, height, "Cierre", line, body)


def build_contact(theme: str, kind: str, rect_x: float) -> str:
    t = theme_of(theme)
    spec = {
        "linkedin": ("LinkedIn", "leandromarquezdev", "linkedin", "LinkedIn de Leandro Márquez"),
        "portfolio": ("Portafolio", "leandro-marquez.netlify.app", "site", "Portafolio de Leandro Márquez"),
        "email": ("Correo", "ytleandroguerra100yt@gmail.com", "mail", "Correo de Leandro Márquez"),
    }[kind]
    title, subtitle, icon, desc = spec
    tag = f"contact-{kind}-{theme}"
    file_w, file_h = CONTACT_FILE
    box = (rect_x + 8, 4, rect_x + CONTACT_BUTTON_W - 8, file_h - 4)
    body = "\n".join(
        [
            rect(rect_x, 0, CONTACT_BUTTON_W, file_h, 16, t["card"], t["line"]),
            icon_badge(rect_x + 14, 15, icon, theme, 34),
            text(tag, title, rect_x + 58, 24, 13, t["text"], 700, box=box),
            text(tag, subtitle, rect_x + 58, 44, 11, t["muted"], 400, box=box),
            text(tag, "↗", rect_x + CONTACT_BUTTON_W - 22, 32, 14, t["accent"], 700, "middle", box=box),
        ]
    )
    return document(file_w, file_h, title, desc, body)


def picture(dark: str, light: str, alt: str, width: int, height: int) -> str:
    # Una sola línea, sin espacios entre etiquetas: dos imágenes de 420 px
    # caben en los 846 px del README. Un salto de línea se vuelve un espacio
    # y empuja la segunda tarjeta a la fila siguiente.
    return (
        f'<picture><source media="(prefers-color-scheme: dark)" srcset="{dark}" />'
        f'<source media="(prefers-color-scheme: light)" srcset="{light}" />'
        f'<img alt="{esc(alt)}" src="{light}" width="{width}" height="{height}" /></picture>'
    )


def build_readme() -> str:
    hero = picture("./assets/hero-dark.svg", "./assets/hero-light.svg", "Leandro Márquez, ingeniero de sistemas con mención en IA, disponible para trabajo remoto", *HERO)
    bento = picture("./assets/bento-overview-dark.svg", "./assets/bento-overview-light.svg", "Perfil: ingeniero de sistemas, diplomado en IA, NewApps, MediCore, tres empresas de México y APIs de Bancamiga, BNC y Bancaribe", *BENTO)
    flagship = picture("./assets/flagship-medicore-dark.svg", "./assets/flagship-medicore-light.svg", "MediCore, SaaS clínico de NewApps: historia, agenda, facturación y conciliación bancaria", *FLAGSHIP)
    projects_head = picture("./assets/section-projects-dark.svg", "./assets/section-projects-light.svg", "Proyectos públicos", *SECTION)
    stack = picture("./assets/stack-dark.svg", "./assets/stack-light.svg", "Arquitectura por capas y distribución real de lenguajes", *STACK)
    activity = picture("./assets/section-activity-dark.svg", "./assets/section-activity-light.svg", "Actividad: calendario de contribuciones", *SECTION)
    snake = picture(SNAKE_DARK, SNAKE_LIGHT, "Serpiente animada sobre el calendario de contribuciones", 846, 185)
    closing = picture("./assets/closing-dark.svg", "./assets/closing-light.svg", "NewApps, sistemas e inteligencia artificial, trabajo remoto", *CLOSING)
    rows = []
    for index in range(0, len(PROJECTS), 2):
        links = []
        for project in PROJECTS[index : index + 2]:
            block = picture(
                f'./assets/projects/{project["slug"]}-dark.svg',
                f'./assets/projects/{project["slug"]}-light.svg',
                project["alt"],
                *PROJECT_FILE,
            )
            url = f'https://github.com/{USER}/{project["repo"]}'
            links.append(f'<a href="{url}">{block}</a>')
        rows.append('<p align="center">' + "".join(links) + "</p>")
    contacts = []
    for kind, url, alt in (
        ("linkedin", LINKEDIN_URL, "LinkedIn de Leandro Márquez"),
        ("portfolio", PORTFOLIO_URL, "Portafolio de Leandro Márquez"),
        ("email", EMAIL_URL, "Correo de Leandro Márquez"),
    ):
        block = picture(
            f"./assets/contact/{kind}-dark.svg",
            f"./assets/contact/{kind}-light.svg",
            alt,
            *CONTACT_FILE,
        )
        contacts.append(f'<a href="{url}">{block}</a>')
    contact_row = '<p align="center">' + "".join(contacts) + "</p>"
    return f"""<!--
Perfil de Leandro Márquez (NewtonSupreme).

SVG propios en assets/. Los regenera .github/workflows/metrics.yml
con la API de GitHub. La serpiente sigue en la rama output:
github-contribution-grid-snake-dark.svg y github-contribution-grid-snake.svg.

Permisos: Settings > Actions > General > Workflow permissions > Read and write.
-->

<p align="center">
{hero}
</p>

<p align="center">
{bento}
</p>

<p align="center">
<a href="{MEDICORE_URL}">
{flagship}
</a>
</p>

<p align="center">
{projects_head}
</p>

{chr(10).join(rows)}

<p align="center">
{stack}
</p>

<p align="center">
{activity}
</p>

<p align="center">
{snake}
</p>

{contact_row}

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


def assert_graph() -> None:
    for name, (x, y) in NODES.items():
        if not (530 <= x <= 824 and 40 <= y <= 204):
            raise SystemExit(f"Nodo {name} fuera del área del grafo: {x}, {y}")
    for (a, b), bend in BENDS.items():
        _, control, _ = curve_points(NODES[a], NODES[b], bend)
        if not (500 <= control[0] <= 836 and 28 <= control[1] <= 220):
            raise SystemExit(f"Curva {a}-{b} invade el texto: {control}")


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


def write(path: Path, content: str) -> None:
    validate_svg(path, content)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"wrote {path.relative_to(ROOT)}")


def write_assets(data: dict) -> None:
    ISSUES.clear()
    assert_graph()
    for theme in ("dark", "light"):
        write(ROOT / "assets" / f"hero-{theme}.svg", build_hero(theme))
        write(ROOT / "assets" / f"bento-overview-{theme}.svg", build_bento(theme, data))
        write(ROOT / "assets" / f"flagship-medicore-{theme}.svg", build_flagship(theme))
        write(ROOT / "assets" / f"stack-{theme}.svg", build_stack(theme, data))
        write(
            ROOT / "assets" / f"section-projects-{theme}.svg",
            build_section(theme, "PROYECTOS", "Seis piezas de código público. MediCore vive en producción.", "Proyectos destacados"),
        )
        write(
            ROOT / "assets" / f"section-activity-{theme}.svg",
            build_section(theme, "ACTIVIDAD", "La serpiente recorre el calendario público.", "Actividad en GitHub"),
        )
        write(ROOT / "assets" / f"closing-{theme}.svg", build_closing(theme))
        for index, project in enumerate(PROJECTS):
            side = "left" if index % 2 == 0 else "right"
            write(
                ROOT / "assets" / "projects" / f"{project['slug']}-{theme}.svg",
                build_project(theme, project, data, side),
            )
        pad = CONTACT_FILE[0] - CONTACT_BUTTON_W
        for kind, rect_x in (("linkedin", 0), ("portfolio", pad // 2), ("email", pad)):
            write(ROOT / "assets" / "contact" / f"{kind}-{theme}.svg", build_contact(theme, kind, rect_x))
    if ISSUES:
        print("\n".join(ISSUES), file=sys.stderr)
        raise SystemExit(f"{len(ISSUES)} textos fuera de su caja")


def write_readme() -> None:
    content = build_readme()
    banned = ("\u2014", "\u2013", "shields.io", "skillicons", "capsule-render", "readme-typing-svg", "komarev", "foreignObject")
    for token in banned:
        if token in content:
            raise SystemExit(f"README con contenido no permitido: {token}")
    for needle in (MEDICORE_URL, LINKEDIN_URL, PORTFOLIO_URL, EMAIL_URL, SNAKE_DARK, SNAKE_LIGHT):
        if needle not in content:
            raise SystemExit(f"README sin el enlace {needle}")
    for project in PROJECTS:
        if f'https://github.com/{USER}/{project["repo"]}' not in content:
            raise SystemExit(f"README sin {project['repo']}")
    path = ROOT / "README.md"
    path.write_text(content, encoding="utf-8")
    print("wrote README.md")


def main() -> None:
    data, live = load_metrics()
    write_assets(data)
    write_readme()
    if live:
        SNAPSHOT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"wrote {SNAPSHOT.relative_to(ROOT)}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
