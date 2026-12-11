#!/usr/bin/env python3
"""Sistema visual del perfil de NewtonSupreme.

SVG a 760 px, paleta esmeralda, tipografía grande para móvil.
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

THEMES = {
    "dark": {
        "canvas": "#050a08",
        "wash_top": "#0c1c16",
        "card": "#0a1410",
        "inset": "#07110d",
        "text": "#f4fbf7",
        "muted": "#c9ebdc",
        "line": "#1c4a38",
        "accent": "#4ade80",
        "accent_deep": "#34d399",
        "soft": "#a7f3d0",
        "on_accent": "#052e22",
        "glow": 0.40,
        "sheen": 0.07,
        "track": "#143028",
    },
    "light": {
        "canvas": "#ffffff",
        "wash_top": "#f2fbf7",
        "card": "#f3fbf7",
        "inset": "#ffffff",
        "text": "#052e22",
        "muted": "#1a4f3e",
        "line": "#b7e7d4",
        "accent": "#047857",
        "accent_deep": "#059669",
        "soft": "#047857",
        "on_accent": "#ffffff",
        "glow": 0.20,
        "sheen": 0.55,
        "track": "#d7f3e6",
    },
}

LANG_DARK = ["#4ade80", "#34d399", "#22c55e", "#6ee7b7", "#10b981", "#059669"]
LANG_LIGHT = ["#047857", "#059669", "#0f766e", "#166534", "#10b981", "#065f46"]

ACHIEVEMENTS = (
    ("01", "Diplomado en IA", "Aplicada a la Ingeniería · 2026"),
    ("02", "Fundador de NewApps", "Creador de MediCore"),
    ("03", "Tres empresas de México", "De forma simultánea"),
    ("04", "APIs bancarias en producción", "Bancamiga · BNC · Bancaribe"),
)

LAYERS = (
    ("Producto", "TypeScript · React · Next.js · Flutter"),
    ("Backend", "Node.js · NestJS · Python · FastAPI"),
    ("Banca", ".NET · Bancamiga · BNC · Bancaribe"),
    ("Inteligencia", "RAG · Agentes · Visión · PostgreSQL"),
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
.driftA, .driftB { transform-box: fill-box; transform-origin: center; }
.driftA { animation: driftA 18s ease-in-out infinite; }
.driftB { animation: driftB 22s ease-in-out infinite; }
.pulse { animation: pulse 2.4s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }
.ring { animation: ring 2.6s ease-out infinite; transform-box: fill-box; transform-origin: center; }
@keyframes driftA { 0%, 100% { transform: translate(0px, 0px); } 50% { transform: translate(18px, 12px); } }
@keyframes driftB { 0%, 100% { transform: translate(0px, 0px); } 50% { transform: translate(-14px, 8px); } }
@keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.25; } }
@keyframes ring { 0% { opacity: 0.7; transform: scale(1); } 100% { opacity: 0; transform: scale(2.2); } }
@media (prefers-reduced-motion: reduce) {
  .driftA, .driftB, .pulse, .ring { animation: none; }
  .ring, .motion { opacity: 0; }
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


def fit_size(content: str, max_width: float, size: int, weight: int = 400, minimum: int = 20, tracking: float = 0) -> int:
    current = size
    while current > minimum and text_width(content, current, weight, tracking) > max_width:
        current -= 1
    if text_width(content, current, weight, tracking) > max_width + 0.8:
        ISSUES.append(f"no cabe [{content}] a {current}px en {max_width:.0f}px")
    return current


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


def backdrop(theme: str, width: int, height: int, animate: bool) -> str:
    t = theme_of(theme)
    drift_a = ' class="driftA"' if animate else ""
    drift_b = ' class="driftB"' if animate else ""
    return f'''<defs>
    <clipPath id="frame"><rect width="{width}" height="{height}" rx="28"/></clipPath>
    <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M 32 0 H 0 V 32" fill="none" stroke="{t["accent"]}" stroke-opacity="0.18" stroke-width="1"/>
    </pattern>
    <linearGradient id="wash" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{t["wash_top"]}"/>
      <stop offset="1" stop-color="{t["canvas"]}"/>
    </linearGradient>
    <radialGradient id="glowA" cx="86%" cy="0%" r="58%">
      <stop offset="0" stop-color="{t["accent"]}" stop-opacity="{t["glow"]}"/>
      <stop offset="72%" stop-color="{t["accent"]}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowB" cx="0%" cy="108%" r="50%">
      <stop offset="0" stop-color="{t["accent_deep"]}" stop-opacity="{t["glow"] * 0.65}"/>
      <stop offset="70%" stop-color="{t["accent_deep"]}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="sheen" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#ffffff" stop-opacity="{t["sheen"]}"/>
      <stop offset="1" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="sparkFill" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{t["accent"]}" stop-opacity="0.38"/>
      <stop offset="1" stop-color="{t["accent"]}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <g clip-path="url(#frame)">
    <rect width="{width}" height="{height}" fill="url(#wash)"/>
    <rect width="{width}" height="{height}" fill="url(#grid)" opacity="0.45"/>
    <ellipse{drift_a} cx="{width * 0.84:.0f}" cy="24" rx="280" ry="150" fill="url(#glowA)"/>
    <ellipse{drift_b} cx="30" cy="{height - 10}" rx="240" ry="130" fill="url(#glowB)"/>
    <rect width="{width}" height="110" fill="url(#sheen)"/>'''


def close_frame(theme: str, width: int, height: int) -> str:
    t = theme_of(theme)
    return (
        "</g>"
        f'<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="27" fill="none" '
        f'stroke="{t["line"]}" stroke-width="1.5"/>'
    )


def remember(key: str, width: int, height: int) -> None:
    SIZES[key] = (width, height)


def build_hero(theme: str) -> str:
    t = theme_of(theme)
    tag = f"hero-{theme}"
    width, height = W, 492
    box = (16, 8, width - 16, height - 12)
    badge = "DISPONIBLE PARA TRABAJO REMOTO"
    badge_size = fit_size(badge, 620, 26, 700, 22, 0.35)
    badge_w = 26 + text_width(badge, badge_size, 700, 0.35) + 20
    name = "Leandro Márquez"
    name_size = fit_size(name, 680, 66, 700, 52, -0.6)
    role = f"Ingeniero de Sistemas{MID}IA{MID}Full Stack"
    role_size = fit_size(role, 680, 30, 400, 24)
    line_a = "Summa Cum Laude"
    line_b = f"Fundador de NewApps{MID}Venezuela"
    line_b_size = fit_size(line_b, 680, 28, 400, 22)
    parts = [
        backdrop(theme, width, height, True),
        f'<rect x="40" y="32" width="{badge_w:.1f}" height="52" rx="26" fill="{t["inset"]}" stroke="{t["accent"]}" stroke-opacity="0.55"/>',
        f'<circle class="ring" cx="66" cy="58" r="8" fill="none" stroke="{t["accent"]}" stroke-width="1.5"/>',
        f'<circle class="pulse" cx="66" cy="58" r="6" fill="{t["accent"]}"/>',
        text(tag, badge, 84, 58, badge_size, t["text"], 700, tracking=0.35, box=box),
        f'<rect x="40" y="108" width="64" height="5" rx="2.5" fill="{t["accent"]}"/>',
        text(tag, name, 40, 172, name_size, t["text"], 700, tracking=-0.6, box=box),
        text(tag, "@NewtonSupreme", 40, 230, 30, t["accent"], 700, box=box),
        text(tag, role, 40, 278, role_size, t["muted"], 400, box=box),
        f'<path d="M40 318 H{width - 40}" fill="none" stroke="{t["line"]}" stroke-width="1.5"/>',
        text(tag, line_a, 40, 364, 32, t["accent"], 700, box=box),
        text(tag, line_b, 40, 412, line_b_size, t["muted"], 400, box=box),
        '<g class="motion">',
        '<path id="orbit" d="M724 430 m -26 0 a 26 26 0 1 1 52 0 a 26 26 0 1 1 -52 0" fill="none"/>',
        f'<circle r="4" fill="{t["accent"]}"><animateMotion dur="16s" repeatCount="indefinite"><mpath href="#orbit" xlink:href="#orbit"/></animateMotion></circle>',
        "</g>",
        f'<circle cx="724" cy="430" r="26" fill="none" stroke="{t["accent"]}" stroke-opacity="0.45" stroke-width="1.5"/>',
        close_frame(theme, width, height),
    ]
    remember("hero", width, height)
    return document(width, height, "Leandro Márquez, ingeniero de sistemas", "Disponible para trabajo remoto. Ingeniero de Sistemas, mención IA, Summa Cum Laude, fundador de NewApps.", "\n".join(parts), motion=True)


def racha_caption(data: dict) -> str:
    longest = int(data["longest_streak"])
    if longest <= 0:
        return ""
    if longest == 1:
        return "Máxima 1 día"
    return f"Máxima {fmt_int(longest)} días"


def estrellas(count: int) -> str:
    if count == 1:
        return "1 estrella recibida"
    return f"{fmt_int(count)} estrellas recibidas"


def sparkline(weeks: list[int], x: float, y: float, w: float, h: float, color: str) -> str:
    vals = list(weeks[-52:] if len(weeks) > 52 else weeks)
    if len(vals) < 2:
        vals = [0, 0]
    peak = max(vals) or 1
    pts = []
    last = len(vals) - 1
    for index, value in enumerate(vals):
        px = x + w * index / last
        py = y + h - (h * value / peak)
        pts.append((px, py))
    line = "M " + " L ".join(f"{px:.1f} {py:.1f}" for px, py in pts)
    area = f"{line} L {pts[-1][0]:.1f} {y + h:.1f} L {pts[0][0]:.1f} {y + h:.1f} Z"
    end_x, end_y = pts[-1]
    return "\n".join(
        [
            f'<path d="{area}" fill="url(#sparkFill)"/>',
            f'<path d="{line}" fill="none" stroke="{color}" stroke-width="3.5" stroke-linejoin="round" stroke-linecap="round"/>',
            f'<circle class="pulse" cx="{end_x:.1f}" cy="{end_y:.1f}" r="5" fill="{color}"/>',
        ]
    )


def build_profile(theme: str, data: dict) -> str:
    t = theme_of(theme)
    tag = f"profile-{theme}"
    width = W
    box_pad = 20
    y = 36
    chunks: list[str] = []
    chunks.append(f'<circle class="pulse" cx="52" cy="{y + 16}" r="7" fill="{t["accent"]}"/>')
    chunks.append(text(tag, "EN VIVO", 70, y + 16, 24, t["accent"], 700, tracking=0.8, box=(0, 0, width, 4000)))
    y = 108
    chunks.append(text(tag, "Perfil", 36, y, 48, t["text"], 700, box=(0, 0, width, 4000)))
    y = 168
    chunks.append(text(tag, "Ingeniero de Sistemas", 36, y, 36, t["text"], 700, box=(0, 0, width, 4000)))
    y = 214
    chunks.append(text(tag, f"Mención IA{MID}Summa Cum Laude", 36, y, 28, t["accent"], 700, box=(0, 0, width, 4000)))
    y = 256
    for num, title, subtitle in ACHIEVEMENTS:
        chunks.append(f'<rect x="28" y="{y}" width="{width - 56}" height="108" rx="20" fill="{t["card"]}" stroke="{t["line"]}"/>')
        chunks.append(f'<rect x="28" y="{y}" width="6" height="108" rx="3" fill="{t["accent"]}"/>')
        chunks.append(text(tag, num, 56, y + 54, 28, t["accent"], 700, box=(40, y, 120, y + 108)))
        title_size = fit_size(title, 560, 30, 700, 24)
        chunks.append(text(tag, title, 128, y + 38, title_size, t["text"], 700, box=(120, y + 8, width - 28, y + 70)))
        sub_size = fit_size(subtitle, 560, 24, 400, 20)
        chunks.append(text(tag, subtitle, 128, y + 74, sub_size, t["muted"], 400, box=(120, y + 48, width - 28, y + 102)))
        y += 122
    y += 8
    chunks.append(f'<circle class="pulse" cx="48" cy="{y + 8}" r="6" fill="{t["accent"]}"/>')
    chunks.append(text(tag, "Telemetría", 66, y + 8, 36, t["text"], 700, box=(0, 0, width, 4000)))
    y += 40
    metrics = [
        (fmt_int(data["commits_year"]), "Commits del año", ""),
        (fmt_int(data["total_contributions"]), "Contribuciones", ""),
        (fmt_int(data["current_streak"]), "Racha actual", racha_caption(data)),
        (fmt_int(data["public_repos"]), "Repos públicos", ""),
    ]
    cell_w = (width - 28 * 2 - 16) / 2
    cell_h = 168
    for index, (value, label, caption) in enumerate(metrics):
        col = index % 2
        row = index // 2
        x = 28 + col * (cell_w + 16)
        cy = y + row * (cell_h + 16)
        chunks.append(f'<rect x="{x:.1f}" y="{cy}" width="{cell_w:.1f}" height="{cell_h}" rx="22" fill="{t["card"]}" stroke="{t["line"]}"/>')
        chunks.append(f'<rect x="{x + 22:.1f}" y="{cy + 22}" width="36" height="5" rx="2.5" fill="{t["accent"]}"/>')
        chunks.append(text(tag, value, x + 22, cy + 78, 52, t["accent"], 700, box=(x + 12, cy + 40, x + cell_w - 12, cy + 110)))
        chunks.append(text(tag, label, x + 22, cy + 118, 24, t["text"], 700, box=(x + 12, cy + 96, x + cell_w - 12, cy + 140)))
        if caption:
            chunks.append(text(tag, caption, x + 22, cy + 146, 20, t["muted"], 400, box=(x + 12, cy + 130, x + cell_w - 12, cy + 164)))
    y += 2 * (cell_h + 16) + 8
    chunks.append(f'<rect x="28" y="{y}" width="{width - 56}" height="168" rx="22" fill="{t["card"]}" stroke="{t["line"]}"/>')
    chunks.append(text(tag, "Actividad semanal", 52, y + 32, 24, t["text"], 700, box=(40, y + 8, width - 40, y + 52)))
    chunks.append(sparkline(data["weekly"], 52, y + 52, width - 104, 78, t["accent"]))
    y += 184
    star_line = estrellas(int(data["stars"]))
    chunks.append(f'<circle cx="44" cy="{y + 4}" r="6" fill="{t["accent"]}"/>')
    chunks.append(text(tag, star_line, 62, y + 4, 26, t["muted"], 700, box=(0, 0, width, y + 40)))
    height = y + 48
    tight = (box_pad, box_pad, width - box_pad, height - box_pad)
    # Re-check is already done with a loose box. The final canvas must contain it.
    body = "\n".join([backdrop(theme, width, height, True), *chunks, close_frame(theme, width, height)])
    remember("profile", width, height)
    del tight
    return document(
        width,
        height,
        "Perfil y telemetría de Leandro Márquez",
        "Ingeniero de Sistemas, diplomado en IA, NewApps, MediCore, tres empresas de México y APIs de Bancamiga, BNC y Bancaribe.",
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
    chunks: list[str] = []
    chunks.append(text(tag, "Stack", 36, 58, 48, t["text"], 700, box=(0, 0, width, 4000)))
    chunks.append(text(tag, "Arquitectura por capas", 36, 108, 28, t["accent"], 700, box=(0, 0, width, 4000)))
    y = 140
    for label, value in LAYERS:
        chunks.append(f'<rect x="28" y="{y}" width="{width - 56}" height="96" rx="18" fill="{t["card"]}" stroke="{t["line"]}"/>')
        chunks.append(text(tag, label, 48, y + 32, 22, t["accent"], 700, box=(40, y + 8, width - 40, y + 50)))
        value_size = fit_size(value, width - 100, 26, 700, 20)
        chunks.append(text(tag, value, 48, y + 66, value_size, t["text"], 700, box=(40, y + 44, width - 40, y + 90)))
        y += 108
    y += 12
    chunks.append(text(tag, "Lenguajes", 36, y + 20, 40, t["text"], 700, box=(0, 0, width, 4000)))
    y += 48
    chunks.append(text(tag, "Por bytes en los repositorios públicos.", 36, y + 8, 24, t["muted"], 400, box=(0, 0, width, 4000)))
    y += 36
    parts = language_parts(data["languages"])
    total = sum(size for _, size in parts) or 1
    palette = LANG_DARK if theme == "dark" else LANG_LIGHT
    bar_x = 36
    bar_w = width - 72
    for index, (name, size) in enumerate(parts):
        color = palette[index % len(palette)]
        pct = fmt_pct(100 * size / total)
        chunks.append(f'<rect x="36" y="{y + 6}" width="16" height="16" rx="4" fill="{color}"/>')
        chunks.append(text(tag, name, 64, y + 14, 26, t["text"], 700, box=(48, y - 12, width - 130, y + 42)))
        chunks.append(text(tag, pct, width - 36, y + 14, 26, t["accent"], 700, "end", box=(width - 190, y - 12, width - 12, y + 42)))
        y += 40
        ratio = size / total
        chunks.append(f'<rect x="{bar_x}" y="{y}" width="{bar_w}" height="14" rx="7" fill="{t["track"]}"/>')
        chunks.append(f'<rect x="{bar_x}" y="{y}" width="{max(bar_w * ratio, 14):.1f}" height="14" rx="7" fill="{color}"/>')
        y += 36
    height = y + 28
    body = "\n".join([backdrop(theme, width, height, False), *chunks, close_frame(theme, width, height)])
    remember("stack", width, height)
    return document(width, height, "Stack y lenguajes", "Arquitectura por capas y distribución real de lenguajes.", body)


def build_section(theme: str, key: str, kicker: str, title: str, desc: str) -> str:
    t = theme_of(theme)
    tag = f"section-{key}-{theme}"
    width, height = W, 132
    box = (24, 12, width - 24, height - 12)
    title_size = fit_size(title, width - 80, 44, 700, 32)
    body = "\n".join(
        [
            backdrop(theme, width, height, False),
            text(tag, kicker, 36, 42, 22, t["accent"], 700, tracking=0.6, box=box),
            text(tag, title, 36, 92, title_size, t["text"], 700, box=box),
            close_frame(theme, width, height),
        ]
    )
    remember(key, width, height)
    return document(width, height, title, desc, body)


def build_closing(theme: str) -> str:
    t = theme_of(theme)
    tag = f"closing-{theme}"
    width, height = W, 148
    box = (24, 12, width - 24, height - 12)
    line = "Sistemas e inteligencia artificial"
    line_size = fit_size(line, width - 80, 28, 400, 22)
    body = "\n".join(
        [
            backdrop(theme, width, height, False),
            text(tag, "NewApps", width / 2, 48, 36, t["accent"], 700, "middle", box=box),
            text(tag, line, width / 2, 92, line_size, t["text"], 700, "middle", box=box),
            text(tag, "Trabajo remoto", width / 2, 124, 24, t["muted"], 400, "middle", box=box),
            close_frame(theme, width, height),
        ]
    )
    remember("closing", width, height)
    return document(width, height, "Cierre", "NewApps, sistemas e inteligencia artificial, trabajo remoto.", body)


def contact_icon(kind: str, color: str) -> str:
    common = f'fill="none" stroke="{color}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "linkedin":
        return (
            f'<circle cx="6.4" cy="6.2" r="1.25" fill="{color}"/>'
            f'<path {common} d="M6.4 10.4 V18.4 M11.2 18.4 V13.6 A2.5 2.5 0 0 1 16.2 13.6 V18.4 M11.2 10.6 V18.4"/>'
        )
    if kind == "portfolio":
        return (
            f'<rect {common} x="3.2" y="3.2" width="10" height="10" rx="1.6"/>'
            f'<path {common} d="M10.2 13.2 L20 3.6 M15 3.6 H20 V8.6"/>'
        )
    return (
        f'<rect {common} x="3" y="5.5" width="18" height="13" rx="1.8"/>'
        f'<path {common} d="M4 7 L12 12.2 L20 7"/>'
    )


def build_contact(theme: str, kind: str) -> str:
    t = theme_of(theme)
    spec = {
        "linkedin": ("LinkedIn", "leandromarquezdev", "linkedin", "LinkedIn de Leandro Márquez"),
        "portfolio": ("Portafolio", "leandro-marquez.netlify.app", "portfolio", "Portafolio de Leandro Márquez"),
        "email": ("Correo", "ytleandroguerra100yt@gmail.com", "mail", "Correo de Leandro Márquez"),
    }[kind]
    title, subtitle, icon, desc = spec
    tag = f"contact-{kind}-{theme}"
    width, height = W, 132
    box = (20, 12, width - 20, height - 12)
    sub_size = fit_size(subtitle, 520, 24, 400, 18)
    body = "\n".join(
        [
            backdrop(theme, width, height, False),
            f'<rect x="28" y="28" width="76" height="76" rx="22" fill="{t["inset"]}" stroke="{t["line"]}"/>',
            f'<g transform="translate(46 46) scale(1.7)">{contact_icon(icon, t["accent"])}</g>',
            text(tag, title, 124, 52, 32, t["text"], 700, box=box),
            text(tag, subtitle, 124, 90, sub_size, t["muted"], 400, box=box),
            f'<circle cx="{width - 58}" cy="66" r="24" fill="{t["accent"]}"/>',
            text(tag, "↗", width - 58, 66, 26, t["on_accent"], 700, "middle", box=(width - 82, 42, width - 34, 90)),
            close_frame(theme, width, height),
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
        ("linkedin", LINKEDIN_URL, "LinkedIn de Leandro Márquez"),
        ("portfolio", PORTFOLIO_URL, "Portafolio de Leandro Márquez"),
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
        if "aa" == slug:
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
