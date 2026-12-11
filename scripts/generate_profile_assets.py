#!/usr/bin/env python3
"""Genera las tarjetas SVG del perfil de NewtonSupreme.

Las métricas salen de la API pública de GitHub. Las tarjetas de proyectos
y de MediCore son contenido fijo. Sin dependencias externas.

Uso:
  GITHUB_TOKEN=... python scripts/generate_profile_assets.py
  python scripts/generate_profile_assets.py --static
  python scripts/generate_profile_assets.py --metrics
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import date, timedelta
from pathlib import Path

USER = os.environ.get("GH_USER", "NewtonSupreme")
ROOT = Path(__file__).resolve().parents[1]

FONT = "Segoe UI, Ubuntu, Cantarell, Helvetica Neue, Arial, sans-serif"

EXCLUDED_LANGS = {"Hack", "Just"}

LANG_COLORS = {
    "TypeScript": "#3178C6",
    "JavaScript": "#F1E05A",
    "HTML": "#E34F26",
    "Python": "#3572A5",
    "CSS": "#563D7C",
    "PLpgSQL": "#336790",
    "PHP": "#4F5D95",
    "Java": "#B07219",
    "Aiken": "#0033AD",
    "Shell": "#89E051",
    "Dart": "#00B4AB",
    "C#": "#178600",
    "Go": "#00ADD8",
    "Rust": "#DEA584",
}

THEMES = {
    "dark": {
        "bg": "#111827",
        "text": "#F8FAFC",
        "muted": "#94A3B8",
        "line": "#243044",
        "accent": "#22D3EE",
        "accent2": "#818CF8",
        "track": "#1E293B",
        "chip": "#0F172A",
        "chip_text": "#E2E8F0",
        "panel": "#0B1220",
        "good": "#34D399",
        "empty": "#161B22",
        "levels": ["#161B22", "#134E4A", "#0F766E", "#2DD4BF", "#99F6E4"],
        "on_accent": "#041016",
    },
    "light": {
        "bg": "#FFFFFF",
        "text": "#0F172A",
        "muted": "#475569",
        "line": "#E2E8F0",
        "accent": "#0E7490",
        "accent2": "#4F46E5",
        "track": "#E2E8F0",
        "chip": "#F1F5F9",
        "chip_text": "#0F172A",
        "panel": "#F8FAFC",
        "good": "#047857",
        "empty": "#EBEDF0",
        "levels": ["#EBEDF0", "#CCFBF1", "#5EEAD4", "#0D9488", "#115E59"],
        "on_accent": "#FFFFFF",
    },
}

MONTHS = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]

PROJECTS = [
    {
        "slug": "fundora",
        "kicker": "TypeScript · Cardano",
        "title": "Fundora",
        "lines": ("Crowdfunding on-chain en Cardano.", "Custodia hasta el hito, o reembolso."),
        "tags": ("TypeScript", "Aiken", "DeFi"),
        "accent": "#3178C6",
    },
    {
        "slug": "lycos",
        "kicker": "TypeScript · WhatsApp",
        "title": "Lycos Team Bot",
        "lines": ("Bot de WhatsApp para el equipo Lycos.", "Operación diaria, desplegado en Vercel."),
        "tags": ("TypeScript", "WhatsApp", "Vercel"),
        "accent": "#22C55E",
    },
    {
        "slug": "reconocimiento",
        "kicker": "Python · Visión",
        "title": "Reconocimiento facial",
        "lines": ("Identificación de rostros", "sobre imágenes y video."),
        "tags": ("Python", "Visión", "IA"),
        "accent": "#3572A5",
    },
    {
        "slug": "scraper",
        "kicker": "Python · Datos",
        "title": "Web Scraper",
        "lines": ("Extractor de contenido", "para blogs y libros."),
        "tags": ("Python", "Datos", "Automatización"),
        "accent": "#3572A5",
    },
    {
        "slug": "newbank",
        "kicker": "Java · Banca",
        "title": "NewBank GUI",
        "lines": ("Gestión de cuentas bancarias", "con interfaz de escritorio y SQLite."),
        "tags": ("Java", "GUI", "SQLite"),
        "accent": "#B07219",
    },
    {
        "slug": "smarttech",
        "kicker": "PHP · Admin",
        "title": "SmartTech Panel",
        "lines": ("Panel administrativo en PHP", "para productos y operación interna."),
        "tags": ("PHP", "CRUD", "Panel"),
        "accent": "#4F5D95",
    },
    {
        "slug": "techsmart",
        "kicker": "HTML · Tienda",
        "title": "TechSmart Ecommerce",
        "lines": ("Tienda en línea con catálogo,", "carrito, registro y contacto."),
        "tags": ("HTML", "CSS", "Tienda"),
        "accent": "#E34F26",
    },
    {
        "slug": "portafolio",
        "kicker": "HTML · Marca",
        "title": "Portafolio V2",
        "lines": ("Segunda versión del sitio", "de portafolio personal."),
        "tags": ("HTML", "CSS", "Portafolio"),
        "accent": "#0E7490",
    },
]


def esc(value: str) -> str:
    return (
        value.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def fmt_int(value: int) -> str:
    return f"{value:,}".replace(",", ".")


def fmt_pct(part: int, total: int) -> str:
    if total <= 0:
        return "0%"
    return f"{(part / total) * 100:.1f}".replace(".", ",") + "%"


def theme_of(name: str) -> dict:
    return THEMES[name]


def svg_shell(width: int, height: int, theme: str, title: str, desc: str, body: str) -> str:
    t = theme_of(theme)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="{esc(title)}">
  <title>{esc(title)}</title>
  <desc>{esc(desc)}</desc>
  <defs>
    <linearGradient id="accent" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{t['accent']}"/>
      <stop offset="100%" stop-color="{t['accent2']}"/>
    </linearGradient>
    <clipPath id="card"><rect width="{width}" height="{height}" rx="22"/></clipPath>
  </defs>
  <g clip-path="url(#card)" font-family="{FONT}">
    <rect width="{width}" height="{height}" fill="{t['bg']}"/>
    <rect width="{width}" height="5" fill="url(#accent)"/>
    {body}
  </g>
  <rect width="{width}" height="{height}" rx="22" fill="none" stroke="{t['line']}" stroke-width="1.5"/>
</svg>
"""


def text(x, y, content, size, fill, weight=400, anchor="start", extra="") -> str:
    return (
        f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" font-weight="{weight}" '
        f'text-anchor="{anchor}" dominant-baseline="middle" {extra}>{esc(content)}</text>'
    )


def level_for(count: int) -> int:
    if count <= 0:
        return 0
    if count <= 2:
        return 1
    if count <= 6:
        return 2
    if count <= 14:
        return 3
    return 4


def compute_streaks(days: list[dict]) -> tuple[int, int]:
    parsed = [(date.fromisoformat(item["date"]), int(item["count"])) for item in days]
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


def github_request(url: str, token: str, payload: dict | None = None) -> dict:
    data = None if payload is None else json.dumps(payload).encode()
    request = urllib.request.Request(
        url,
        data=data,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "NewtonSupreme-profile-metrics",
            "Content-Type": "application/json",
        },
        method="POST" if payload is not None else "GET",
    )
    try:
        with urllib.request.urlopen(request, timeout=40) as response:
            return json.loads(response.read().decode())
    except urllib.error.HTTPError as error:
        detail = error.read().decode(errors="replace")[:500]
        raise SystemExit(f"GitHub API {error.code} en {url}: {detail}") from error


def resolve_token() -> str:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        return token
    try:
        return subprocess.check_output(["gh", "auth", "token"], text=True).strip()
    except (subprocess.CalledProcessError, FileNotFoundError) as error:
        raise SystemExit("Falta GITHUB_TOKEN para generar las métricas.") from error


def fetch_metrics(token: str) -> dict:
    user = github_request(f"https://api.github.com/users/{USER}", token)
    repos = []
    page = 1
    while page <= 5:
        batch = github_request(
            f"https://api.github.com/users/{USER}/repos?per_page=100&page={page}&type=owner&sort=updated",
            token,
        )
        if not isinstance(batch, list) or not batch:
            break
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1

    languages: dict[str, int] = {}
    for repo in repos:
        if repo.get("fork"):
            continue
        name = repo["name"]
        stats = github_request(f"https://api.github.com/repos/{USER}/{name}/languages", token)
        if isinstance(stats, dict):
            for lang, size in stats.items():
                languages[lang] = languages.get(lang, 0) + int(size)

    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays { date contributionCount }
            }
          }
        }
      }
    }
    """
    gql = github_request(
        "https://api.github.com/graphql",
        token,
        {"query": query, "variables": {"login": USER}},
    )
    if gql.get("errors"):
        raise SystemExit(f"GraphQL: {gql['errors']}")
    calendar = gql["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = []
    flat = []
    for week in calendar["weeks"]:
        days = [
            {"date": day["date"], "count": int(day["contributionCount"])}
            for day in week["contributionDays"]
        ]
        weeks.append(days)
        flat.extend(days)
    current, longest = compute_streaks(flat)
    public_repos = sum(1 for repo in repos if not repo.get("fork"))
    return {
        "name": user.get("name") or "Leandro Marquez",
        "public_repos": public_repos,
        "total_contributions": int(calendar["totalContributions"]),
        "current_streak": current,
        "longest_streak": longest,
        "languages": languages,
        "weeks": weeks,
    }


def filtered_languages(raw: dict[str, int]) -> tuple[list[tuple[str, int]], list[tuple[str, int]]]:
    items = [(name, size) for name, size in raw.items() if name not in EXCLUDED_LANGS and size > 0]
    items.sort(key=lambda item: item[1], reverse=True)
    return items[:8], items[8:]


def card_stats(theme: str, data: dict) -> str:
    t = theme_of(theme)
    langs, _ = filtered_languages(data["languages"])
    lang_count = len([name for name in data["languages"] if name not in EXCLUDED_LANGS])
    stats = [
        (fmt_int(data["total_contributions"]), "Contribuciones", "último año"),
        (f"{data['longest_streak']} días", "Racha más larga", "días seguidos"),
        (str(data["public_repos"]), "Repos públicos", "código propio"),
        (str(lang_count), "Lenguajes", "en GitHub"),
    ]
    columns = []
    for index, (value, label, hint) in enumerate(stats):
        x = 48 + index * 212
        columns.append(
            "\n".join(
                [
                    f'<circle cx="{x}" cy="156" r="4" fill="{t["accent"]}"/>',
                    text(x + 14, 142, value, 26, t["text"], 700),
                    text(x + 14, 168, label, 13, t["muted"], 600),
                    text(x + 14, 186, hint, 11, t["muted"]),
                ]
            )
        )
    body = "\n".join(
        [
            f'<circle cx="58" cy="58" r="26" fill="url(#accent)"/>',
            text(58, 59, "LM", 16, t["on_accent"], 700, "middle"),
            text(100, 46, "Leandro Marquez", 22, t["text"], 700),
            text(100, 72, "Ingeniero de Sistemas · Mención en Inteligencia Artificial", 13, t["muted"], 500),
            f'<circle cx="106" cy="100" r="4" fill="{t["good"]}">'
            f'<animate attributeName="opacity" values="1;0.35;1" dur="2.2s" repeatCount="indefinite"/></circle>',
            text(118, 100, "Los Salias, Miranda · Disponible para trabajo remoto", 12, t["accent"], 600),
            *columns,
        ]
    )
    return svg_shell(
        880,
        214,
        theme,
        "Estadísticas de GitHub de Leandro Marquez",
        "Repositorios públicos, contribuciones del último año, racha y lenguajes.",
        body,
    )


def card_languages(theme: str, data: dict) -> str:
    t = theme_of(theme)
    top, rest = filtered_languages(data["languages"])
    total = sum(data["languages"][name] for name in data["languages"] if name not in EXCLUDED_LANGS) or 1
    maximum = top[0][1] if top else 1
    rows = []
    for index, (name, size) in enumerate(top):
        y = 78 + index * 34
        # Escala suavizada: TypeScript sigue llenando la barra y el resto se lee.
        width = max(18, int(520 * ((size / maximum) ** 0.42)))
        color = LANG_COLORS.get(name, t["accent"])
        if theme == "light" and color.upper() == "#F1E05A":
            color = "#A16207"
        rows.append(
            "\n".join(
                [
                    text(28, y, name, 13, t["text"], 600),
                    f'<rect x="150" y="{y - 7}" width="520" height="14" rx="7" fill="{t["track"]}"/>',
                    f'<rect x="150" y="{y - 7}" width="{width}" height="14" rx="7" fill="{color}"/>',
                    text(852, y, fmt_pct(size, total), 13, t["muted"], 700, "end"),
                ]
            )
        )
    extra_names = [name for name, _ in rest[:4]]
    if extra_names == ["Shell", "Aiken"] or set(extra_names) == {"Shell", "Aiken"}:
        extras = "Aiken (Cardano) y Shell"
    elif extra_names:
        extras = ", ".join(extra_names)
    else:
        extras = "el gráfico muestra el volumen principal"
    body = "\n".join(
        [
            text(28, 36, "Lenguajes en repositorios públicos", 18, t["text"], 700),
            text(28, 56, "Participación por bytes. El trabajo de producción abarca más stack.", 12, t["muted"]),
            *rows,
            text(28, 78 + len(top) * 34 + 6, f"También en los repos: {extras}.", 12, t["muted"]),
        ]
    )
    height = 78 + len(top) * 34 + 36
    return svg_shell(
        880,
        height,
        theme,
        "Lenguajes más usados en GitHub",
        "Distribución por bytes en los repositorios públicos.",
        body,
    )


def dias(value: int) -> str:
    return "1 día" if value == 1 else f"{fmt_int(value)} días"


def card_streak(theme: str, data: dict) -> str:
    t = theme_of(theme)
    blocks = [
        (dias(data["current_streak"]), "Racha actual"),
        (dias(data["longest_streak"]), "Mejor racha"),
        (fmt_int(data["total_contributions"]), "Contribuciones del año"),
    ]
    panels = []
    for index, (value, label) in enumerate(blocks):
        x = 24 + index * 284
        panels.append(
            "\n".join(
                [
                    f'<rect x="{x}" y="62" width="268" height="96" rx="16" fill="{t["panel"]}" stroke="{t["line"]}"/>',
                    text(x + 134, 98, value, 30, t["text"], 700, "middle"),
                    text(x + 134, 128, label, 13, t["muted"], 600, "middle"),
                ]
            )
        )
    body = "\n".join(
        [
            text(28, 36, "Constancia", 18, t["text"], 700),
            text(560, 36, "Calendario público de GitHub", 12, t["muted"], 500, "end"),
            *panels,
        ]
    )
    return svg_shell(
        880,
        182,
        theme,
        "Racha de contribuciones",
        "Racha actual, racha más larga y total del último año.",
        body,
    )


def card_activity(theme: str, data: dict) -> str:
    t = theme_of(theme)
    cell = 12
    gap = 3
    step = cell + gap
    origin_x = 46
    origin_y = 58
    weeks = data["weeks"]
    rects = []
    last_label_at = -4
    labels = []
    for column, week in enumerate(weeks):
        starts_month = any(int(day["date"][8:10]) == 1 for day in week)
        if column == 0 or (starts_month and column - last_label_at >= 3):
            if starts_month:
                marker = next(day for day in week if int(day["date"][8:10]) == 1)
            else:
                marker = week[0]
            month = MONTHS[int(marker["date"][5:7]) - 1]
            labels.append(text(origin_x + column * step, 46, month, 11, t["muted"], 600))
            last_label_at = column
        for row, day in enumerate(week):
            color = t["levels"][level_for(int(day["count"]))]
            x = origin_x + column * step
            y = origin_y + row * step
            rects.append(
                f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2.5" fill="{color}">'
                f"<title>{esc(day['date'])}: {day['count']}</title></rect>"
            )
    legend = []
    legend_x = 690
    legend.append(text(legend_x - 8, origin_y + 7 * step + 22, "Menos", 11, t["muted"], 500, "end"))
    for index, color in enumerate(t["levels"]):
        legend.append(
            f'<rect x="{legend_x + index * 16}" y="{origin_y + 7 * step + 15}" width="12" height="12" rx="2.5" fill="{color}"/>'
        )
    legend.append(text(legend_x + 5 * 16 + 4, origin_y + 7 * step + 22, "Más", 11, t["muted"], 500))
    weekdays = [
        text(8, origin_y + 1 * step + 6, "lun", 10, t["muted"]),
        text(8, origin_y + 3 * step + 6, "mié", 10, t["muted"]),
        text(8, origin_y + 5 * step + 6, "vie", 10, t["muted"]),
    ]
    body = "\n".join(
        [
            text(28, 28, "Actividad del último año", 18, t["text"], 700),
            text(852, 28, f"{fmt_int(data['total_contributions'])} contribuciones", 13, t["accent"], 700, "end"),
            *labels,
            *weekdays,
            *rects,
            *legend,
        ]
    )
    height = origin_y + 7 * step + 42
    return svg_shell(
        880,
        height,
        theme,
        "Gráfico de contribuciones del último año",
        "Calendario de actividad pública en GitHub.",
        body,
    )


def icon_star(cx: int, cy: int, fill: str) -> str:
    return (
        f'<path fill="{fill}" d="M{cx} {cy - 9} l2.4 5.1 5.6.7-4.1 3.8 1.1 5.5L{cx} {cy + 3.2} '
        f'l-5 2.9 1.1-5.5-4.1-3.8 5.6-.7z"/>'
    )


def icon_plus(cx: int, cy: int, fill: str) -> str:
    return (
        f'<rect x="{cx - 7}" y="{cy - 2.2}" width="14" height="4.4" rx="1.4" fill="{fill}"/>'
        f'<rect x="{cx - 2.2}" y="{cy - 7}" width="4.4" height="14" rx="1.4" fill="{fill}"/>'
    )


def icon_bank(cx: int, cy: int, fill: str) -> str:
    return (
        f'<path fill="{fill}" d="M{cx} {cy - 9} l9 5v1.6h-18v-1.6z"/>'
        f'<rect x="{cx - 7}" y="{cy - 1}" width="2.4" height="7" fill="{fill}"/>'
        f'<rect x="{cx - 1.2}" y="{cy - 1}" width="2.4" height="7" fill="{fill}"/>'
        f'<rect x="{cx + 4.6}" y="{cy - 1}" width="2.4" height="7" fill="{fill}"/>'
        f'<rect x="{cx - 8}" y="{cy + 6.4}" width="16" height="2.2" rx="1" fill="{fill}"/>'
    )


def icon_pulse(cx: int, cy: int, fill: str) -> str:
    return (
        f'<path d="M{cx - 9} {cy} h4 l2-5 3 9 2-4h5" fill="none" stroke="{fill}" '
        f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def icon_code(cx: int, cy: int, fill: str) -> str:
    return (
        f'<path d="M{cx - 2} {cy - 7} l-5 7 5 7 M{cx + 2} {cy - 7} l5 7-5 7" fill="none" '
        f'stroke="{fill}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
    )


def icon_rocket(cx: int, cy: int, fill: str) -> str:
    return (
        f'<path fill="{fill}" d="M{cx} {cy - 10}c4 2 6 6 6 10 0 2-2 5-6 6-4-1-6-4-6-6 0-4 2-8 6-10z"/>'
        f'<circle cx="{cx}" cy="{cy - 1}" r="1.6" fill="#0B1220"/>'
        f'<path fill="{fill}" d="M{cx - 6} {cy + 1} l-3 6 5-2z M{cx + 6} {cy + 1} l3 6-5-2z"/>'
    )


def card_trophies(theme: str, data: dict) -> str:
    t = theme_of(theme)
    trophies = [
        ("Summa Cum Laude", "Ingeniería de Sistemas, UBA", "#7C3AED", icon_star),
        ("MediCore en producción", "SaaS clínico completo", "#0E7490", icon_plus),
        ("Tres bancos integrados", "Bancamiga, BNC y Bancaribe", "#1D4ED8", icon_bank),
        (f"{fmt_int(data['total_contributions'])} contribuciones", "Último año en GitHub", "#059669", icon_pulse),
        ("Stack de punta a punta", "Web, móvil, datos e IA", "#4F46E5", icon_code),
        ("Fundador de NewApps", "Producto propio en el mercado", "#C026D3", icon_rocket),
    ]
    tiles = []
    for index, (title, subtitle, color, icon) in enumerate(trophies):
        column = index % 3
        row = index // 3
        x = 20 + column * 286
        y = 64 + row * 118
        cx = x + 36
        cy = y + 48
        tiles.append(
            "\n".join(
                [
                    f'<rect x="{x}" y="{y}" width="274" height="106" rx="16" fill="{t["panel"]}" stroke="{t["line"]}"/>',
                    f'<circle cx="{cx}" cy="{cy}" r="22" fill="{color}"/>',
                    icon(cx, cy, "#FFFFFF"),
                    text(x + 70, y + 42, title, 13, t["text"], 700),
                    text(x + 70, y + 64, subtitle, 11, t["muted"], 500),
                ]
            )
        )
    body = "\n".join(
        [
            text(28, 36, "Trofeos", 18, t["text"], 700),
            text(852, 36, "Hitos que ya están en producción", 12, t["muted"], 500, "end"),
            *tiles,
        ]
    )
    return svg_shell(
        880,
        312,
        theme,
        "Trofeos de Leandro Marquez",
        "Logros académicos, de producto y de actividad en GitHub.",
        body,
    )


def chip(x: int, y: int, label: str, theme: str) -> tuple[int, str]:
    t = theme_of(theme)
    width = int(len(label) * 6.7) + 22
    height = 26
    node = "\n".join(
        [
            f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="13" fill="{t["chip"]}" stroke="{t["line"]}"/>',
            text(x + width / 2, y + 13.5, label, 12, t["chip_text"], 600, "middle"),
        ]
    )
    return width, node


def card_medicore(theme: str) -> str:
    t = theme_of(theme)
    rows = [
        ["Historia clínica", "Agenda", "Facturación"],
        ["Conciliación bancaria", "WhatsApp y correo", "Portal del paciente"],
    ]
    chips = []
    y = 132
    for row in rows:
        x = 28
        for label in row:
            width, node = chip(x, y, label, theme)
            chips.append(node)
            x += width + 8
        y += 36
    body = "\n".join(
        [
            f'<circle cx="40" cy="42" r="5" fill="{t["good"]}">'
            f'<animate attributeName="opacity" values="1;0.3;1" dur="2s" repeatCount="indefinite"/></circle>',
            text(54, 42, "EN PRODUCCIÓN  ·  NEWAPPS", 12, t["accent"], 700),
            text(28, 78, "MediCore", 32, t["text"], 700),
            text(28, 108, "Gestión clínica completa: de la historia clínica al cobro y al paciente.", 14, t["muted"], 500),
            *chips,
            text(28, 222, "demo.medicore-app.workers.dev", 13, t["accent"], 700),
        ]
    )
    return svg_shell(
        880,
        250,
        theme,
        "MediCore, SaaS clínico en producción",
        "Historia clínica, agenda, facturación, conciliación bancaria, avisos y portal del paciente.",
        body,
    )


def card_project(theme: str, project: dict) -> str:
    t = theme_of(theme)
    tags = []
    x = 24
    for label in project["tags"]:
        width, node = chip(x, 112, label, theme)
        tags.append(node)
        x += width + 6
    body = "\n".join(
        [
            f'<rect x="0" y="0" width="6" height="158" fill="{project["accent"]}"/>',
            text(24, 28, project["kicker"], 11, t["accent"], 700),
            text(24, 54, project["title"], 20, t["text"], 700),
            text(24, 80, project["lines"][0], 13, t["muted"], 500),
            text(24, 98, project["lines"][1], 13, t["muted"], 500),
            *tags,
        ]
    )
    return svg_shell(
        424,
        158,
        theme,
        project["title"],
        " ".join(project["lines"]),
        body,
    )


def write(path: Path, content: str) -> None:
    if "\u2014" in content or "\u2013" in content:
        raise SystemExit(f"Hay un guion largo en {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"wrote {path.relative_to(ROOT)}")


def write_metrics(data: dict) -> None:
    folder = ROOT / "assets" / "metrics"
    builders = {
        "stats": card_stats,
        "languages": card_languages,
        "streak": card_streak,
        "activity": card_activity,
        "trophies": card_trophies,
    }
    for theme in ("dark", "light"):
        for name, builder in builders.items():
            write(folder / f"{name}-{theme}.svg", builder(theme, data))


def write_static() -> None:
    folder = ROOT / "assets" / "cards"
    for theme in ("dark", "light"):
        write(folder / f"medicore-{theme}.svg", card_medicore(theme))
        for project in PROJECTS:
            write(folder / f"{project['slug']}-{theme}.svg", card_project(theme, project))


def main() -> None:
    parser = argparse.ArgumentParser(description="Genera los SVG del perfil de GitHub.")
    parser.add_argument("--metrics", action="store_true", help="Solo tarjetas que dependen de GitHub.")
    parser.add_argument("--static", action="store_true", help="Solo MediCore y proyectos.")
    args = parser.parse_args()
    do_metrics = args.metrics or not args.static
    do_static = args.static or not args.metrics
    if do_static:
        write_static()
    if do_metrics:
        data = fetch_metrics(resolve_token())
        snapshot = {
            "public_repos": data["public_repos"],
            "total_contributions": data["total_contributions"],
            "current_streak": data["current_streak"],
            "longest_streak": data["longest_streak"],
            "languages": data["languages"],
        }
        print(json.dumps(snapshot, ensure_ascii=False, indent=2))
        write_metrics(data)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
