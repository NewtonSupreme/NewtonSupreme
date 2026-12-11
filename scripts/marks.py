"""Marcas vectoriales del perfil, en blanco y verde Rial sobre placa negra.

Cada dibujo vive en una caja de 48×48. No son archivos de marca ajenos:
son signos propios, reconocibles, en la paleta del perfil.
"""

GLYPHS = {
    "typescript": """
        <rect x="6" y="6" width="36" height="36" rx="8" fill="{ink}"/>
        <text x="24" y="31" text-anchor="middle" font-size="15" font-weight="700" fill="{lime}">TS</text>
    """,
    "javascript": """
        <rect x="6" y="6" width="36" height="36" rx="8" fill="{ink}"/>
        <text x="24" y="31" text-anchor="middle" font-size="15" font-weight="700" fill="{lime}">JS</text>
    """,
    "html": """
        <path d="M10 5h28l-2.6 29.2L24 42l-11.4-7.8z" fill="{ink}"/>
        <text x="24" y="30" text-anchor="middle" font-size="16" font-weight="700" fill="{lime}">5</text>
    """,
    "css": """
        <path d="M10 5h28l-2.6 29.2L24 42l-11.4-7.8z" fill="{ink}"/>
        <rect x="14" y="16" width="20" height="4.5" rx="1" fill="{lime}"/>
        <text x="24" y="34" text-anchor="middle" font-size="13" font-weight="700" fill="{lime}">3</text>
    """,
    "python": """
        <rect x="16" y="7" width="22" height="11" rx="5.5" fill="{ink}"/>
        <rect x="29" y="7" width="11" height="20" rx="5.5" fill="{ink}"/>
        <circle cx="34" cy="12.5" r="1.8" fill="{lime}"/>
        <rect x="10" y="30" width="22" height="11" rx="5.5" fill="{lime}"/>
        <rect x="8" y="21" width="11" height="20" rx="5.5" fill="{lime}"/>
        <circle cx="13.5" cy="35.5" r="1.8" fill="{ink}"/>
    """,
    "dotnet": """
        <rect x="5" y="5" width="38" height="38" rx="12" fill="none" stroke="{ink}" stroke-width="2.6"/>
        <text x="24" y="31" text-anchor="middle" font-size="16" font-weight="700" fill="{ink}">C#</text>
        <circle cx="38" cy="10" r="3" fill="{lime}"/>
    """,
    "react": """
        <g fill="none" stroke="{ink}" stroke-width="2.2">
            <ellipse cx="24" cy="24" rx="16" ry="6.2"/>
            <ellipse cx="24" cy="24" rx="16" ry="6.2" transform="rotate(60 24 24)"/>
            <ellipse cx="24" cy="24" rx="16" ry="6.2" transform="rotate(120 24 24)"/>
        </g>
        <circle cx="24" cy="24" r="3.1" fill="{lime}"/>
    """,
    "next": """
        <circle cx="24" cy="24" r="17" fill="none" stroke="{ink}" stroke-width="2.4"/>
        <path d="M16 33V15h3.4L28 28.2V15H32v18h-3.4L20 19.6V33z" fill="{ink}"/>
    """,
    "node": """
        <polygon points="24,4 43,15 43,33 24,44 5,33 5,15" fill="{ink}"/>
        <text x="24" y="30" text-anchor="middle" font-size="13" font-weight="700" fill="{lime}">JS</text>
    """,
    "nestjs": """
        <path d="M7 20h34v3c0 12-7 18-17 18S7 35 7 23z" fill="{ink}"/>
        <ellipse cx="17" cy="28" rx="4" ry="5" fill="{lime}"/>
        <ellipse cx="26" cy="26" rx="4.2" ry="5.2" fill="{lime}"/>
        <ellipse cx="34" cy="29" rx="3.6" ry="4.6" fill="{lime}"/>
    """,
    "fastapi": """
        <path d="M26 4 12 26h9l-3 18 18-24h-9z" fill="{lime}"/>
    """,
    "postgres": """
        <circle cx="32" cy="14" r="9" fill="{ink}"/>
        <ellipse cx="20" cy="22" rx="12" ry="13" fill="{ink}"/>
        <path d="M13 30c-2 8 4 14 10 13" fill="none" stroke="{ink}" stroke-width="4" stroke-linecap="round"/>
        <circle cx="15" cy="20" r="2" fill="{lime}"/>
        <path d="M24 30l5 3" stroke="{lime}" stroke-width="2" stroke-linecap="round"/>
    """,
    "docker": """
        <rect x="18" y="16" width="6" height="5" rx="1" fill="{ink}"/>
        <rect x="25" y="16" width="6" height="5" rx="1" fill="{ink}"/>
        <rect x="32" y="16" width="6" height="5" rx="1" fill="{lime}"/>
        <rect x="25" y="10" width="6" height="5" rx="1" fill="{ink}"/>
        <path d="M8 27c2-5 8-7 13-5 1 3 6 5 12 4 3 1 5 4 4 8-1 5-6 9-13 9H16c-6 0-10-4-8-16z" fill="{ink}"/>
        <circle cx="16" cy="30" r="1.3" fill="{lime}"/>
        <path d="M8 38c6 3 20 3 28-2" fill="none" stroke="{lime}" stroke-width="1.8" stroke-linecap="round"/>
    """,
    "cloudflare": """
        <path d="M16 33h18c5 0 8-3 7-7-1-4-5-7-9-6-1-6-6-9-11-8-5 1-8 5-7 10-5 0-8 4-6 8 1 2 4 3 8 3z" fill="{ink}"/>
        <path d="M24 16l-4 8h5l-2 8 8-10h-5z" fill="{lime}"/>
    """,
    "supabase": """
        <path d="M14 40 28 6h6L30 22h10L20 44h-6l4-14H14z" fill="{ink}"/>
        <path d="M28 22h8L22 40l2-10" fill="{lime}"/>
    """,
    "claude": """
        <g stroke="{ink}" stroke-width="3.2" stroke-linecap="round">
            <path d="M24 5v9M24 34v9M5 24h9M34 24h9"/>
            <path d="M11 11l6.4 6.4M30.6 30.6 37 37M37 11l-6.4 6.4M17.4 30.6 11 37"/>
        </g>
        <circle cx="24" cy="24" r="4" fill="{lime}"/>
    """,
    "codex": """
        <rect x="6" y="6" width="36" height="36" rx="10" fill="{ink}"/>
        <path d="M20 16 12 24l8 8M28 16l8 8-8 8M27 14l-4 20" fill="none" stroke="{lime}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
    """,
    "grok": """
        <circle cx="24" cy="24" r="16" fill="{ink}"/>
        <text x="24" y="31" text-anchor="middle" font-size="20" font-weight="700" fill="{lime}">G</text>
        <ellipse cx="24" cy="24" rx="20" ry="7.5" fill="none" stroke="{lime}" stroke-width="1.8" transform="rotate(-28 24 24)"/>
    """,
    "antigravity": """
        <circle cx="24" cy="27" r="7" fill="none" stroke="{ink}" stroke-width="2.4"/>
        <ellipse cx="24" cy="27" rx="18" ry="6.5" fill="none" stroke="{ink}" stroke-width="2" transform="rotate(-32 24 27)"/>
        <circle cx="39" cy="16" r="3.2" fill="{lime}"/>
        <path d="M24 8v4" stroke="{lime}" stroke-width="2" stroke-linecap="round"/>
    """,
    "gemini": """
        <path d="M24 3c1.4 9.2 6.4 14.2 16 16-9.6 1.8-14.6 6.8-16 16-1.4-9.2-6.4-14.2-16-16 9.6-1.8 14.6-6.8 16-16z" fill="{ink}"/>
        <path d="M36 6c.5 3.2 2.2 4.8 5.4 5.4-3.2.5-4.9 2.2-5.4 5.4-.5-3.2-2.2-4.9-5.4-5.4 3.2-.6 4.9-2.2 5.4-5.4z" fill="{lime}"/>
    """,
    "yolo": """
        <rect x="4" y="16" width="16" height="11" rx="3" fill="{ink}"/>
        <rect x="28" y="16" width="16" height="11" rx="3" fill="{ink}"/>
        <path d="M20 21h8" stroke="{ink}" stroke-width="2.4" stroke-linecap="round"/>
        <path d="M4 20H1M47 20h-3" stroke="{ink}" stroke-width="2.2" stroke-linecap="round"/>
        <path d="M8 20h8M32 20h8" stroke="{lime}" stroke-width="1.6" stroke-linecap="round"/>
    """,
    "medal": """
        <path d="M18 6h12l-2 10H20z" fill="{lime}"/>
        <circle cx="24" cy="28" r="12" fill="{ink}"/>
        <circle cx="24" cy="28" r="6" fill="none" stroke="{lime}" stroke-width="2"/>
    """,
}


def placed(name: str, x: float, y: float, size: float, ink: str = "#FFFFFF", lime: str = "#ACE524") -> str:
    scale = size / 48
    body = GLYPHS[name].format(ink=ink, lime=lime)
    return f'<g transform="translate({x:.2f} {y:.2f}) scale({scale:.5f})">{body}</g>'


def plate(name: str, x: float, y: float, size: float = 64) -> str:
    pad = size * 0.16
    radius = size * 0.28
    icon = placed(name, x + pad, y + pad, size - pad * 2)
    return (
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{size:.1f}" height="{size:.1f}" rx="{radius:.1f}" fill="#000000" stroke="#ACE524" stroke-width="1.6"/>'
        + icon
    )
