"""
Gerador de assets SVG — Perfil GitHub Pedro Moreira de Souza (PedroM-K).
Conceito original: Dossiê Editorial Swiss-Terminal (preto fosco, grade 1px, bits binários 1/0 em verde fósforo).

Uso:
  python scripts/generate_profile.py
"""

from __future__ import annotations

import argparse
import base64
import io
import json
from datetime import datetime
from pathlib import Path
from xml.sax.saxutils import escape

try:
    from PIL import Image, ImageDraw, ImageFont, ImageOps
except ImportError:
    Image = ImageDraw = ImageFont = ImageOps = None  # Only needed for full regen, not --activity-only

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

# Original Palette — Matte Carbon + Editorial Hairlines + Phosphor Green
BG_BASE = "#090c0a"
BG_CARD = "#0d120f"
BG_SUB = "#121814"
LINE = "#233026"
LINE_DIM = "#18211a"
GREEN = "#4ade80"
GREEN_MID = "#22c55e"
GREEN_DARK = "#14532d"
TEXT_PRI = "#eef5f0"
TEXT_SEC = "#a7baac"
TEXT_MUTED = "#6b7e70"

FONT_SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, Helvetica, Arial, sans-serif"
FONT_MONO = "'Consolas', 'Cascadia Code', 'Courier New', monospace"
FONT_SERIF = "Georgia, 'Times New Roman', serif"


def load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    candidates = [
        Path("C:/Windows/Fonts") / name,
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"),
    ]
    for p in candidates:
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def generate_binary_text_left(text: str, box_w: int, box_h: int) -> str:
    """Renders left-aligned serif display text as dense, crisp '1' and '0' binary bits."""
    img = Image.new("L", (box_w, box_h), 0)
    draw = ImageDraw.Draw(img)
    font = load_font("georgiab.ttf", 104)
    bbox = draw.textbbox((0, 0), text, font=font)
    th = bbox[3] - bbox[1]
    tx = -bbox[0] + 2
    ty = (box_h - th) // 2 - bbox[1]
    draw.text((tx, ty), text, fill=255, font=font)

    bits = []
    px = img.load()
    step_x, step_y = 5, 6
    for row_idx, y in enumerate(range(3, box_h - 2, step_y)):
        for col_idx, x in enumerate(range(2, box_w - 2, step_x)):
            val = px[x, y]
            if val > 68:
                bit = "1" if ((row_idx * 31 + col_idx * 17 + (row_idx ^ col_idx)) % 5) in (0, 2, 3) else "0"
                op = "1" if val > 155 else "0.68"
                bits.append(
                    f'<text x="{x}" y="{y+2.5}" font-family="{FONT_MONO}" font-size="6.2" '
                    f'font-weight="700" fill="#ffffff" fill-opacity="{op}" text-anchor="middle">{bit}</text>'
                )
    return "".join(bits)


def render_binary_dither_mascot(avatar_path: Path, size: int = 204) -> str:
    """Renders the green pixel-art mascot with Bayer dither + crisp 1/0 binary texture."""
    src_img = ImageOps.fit(Image.open(avatar_path).convert("RGB"), (size, size), method=Image.Resampling.NEAREST)
    src_px = src_img.load()

    canvas = Image.new("RGB", (size, size), (18, 24, 20))
    draw = ImageDraw.Draw(canvas)
    bayer4 = [
        [0, 8, 2, 10],
        [12, 4, 14, 6],
        [3, 11, 1, 9],
        [15, 7, 13, 5],
    ]
    cpx = canvas.load()
    cell = 2
    for y in range(0, size, cell):
        for x in range(0, size, cell):
            r, g, b = src_px[x, y]
            is_mascot = (g > 75) and (g - max(r, b) > 25)
            if is_mascot:
                lum = int(min(255, max(0, (g - 55) * 1.35)))
                thresh = (bayer4[(y // cell) & 3][(x // cell) & 3] + 0.5) * 16.0
                if lum > thresh + 42:
                    col = (134, 239, 172)
                elif lum > thresh - 24:
                    col = (34, 197, 94)
                else:
                    col = (14, 34, 20)
                for dy in range(cell):
                    for dx in range(cell):
                        if x + dx < size and y + dy < size:
                            cpx[x + dx, y + dy] = col
            elif 72 <= x <= 132 and 76 <= y <= 116 and r < 45 and g < 45 and b < 45:
                for dy in range(cell):
                    for dx in range(cell):
                        if x + dx < size and y + dy < size:
                            cpx[x + dx, y + dy] = (9, 12, 10)

    bit_font = load_font("consolab.ttf", 8)
    bg_font = load_font("consola.ttf", 8)
    step_x, step_y = 8, 9
    for row_i, y in enumerate(range(3, size - 6, step_y)):
        for col_i, x in enumerate(range(3, size - 6, step_x)):
            r, g, b = src_px[min(size - 1, x + 2), min(size - 1, y + 3)]
            is_mascot = (g > 75) and (g - max(r, b) > 25)
            bit = "1" if ((row_i * 29 + col_i * 13 + (row_i ^ col_i)) % 5) in (0, 2, 4) else "0"
            if is_mascot:
                if g > 185:
                    draw.text((x, y), bit, fill=(220, 252, 231), font=bit_font)
                elif g > 140:
                    draw.text((x, y), bit, fill=(10, 28, 16), font=bit_font)
                else:
                    draw.text((x, y), bit, fill=(74, 222, 128), font=bit_font)
            elif not (72 <= x <= 132 and 76 <= y <= 116) and (row_i + col_i) % 2 == 0:
                draw.text((x, y), bit, fill=(30, 40, 33), font=bg_font)

    buf = io.BytesIO()
    canvas.save(buf, format="PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def render_binary_stipple_wolf(wolf_path: Path, box_w: int = 470, box_h: int = 246) -> str:
    """Renders the wolf flipped right (facing the contact CTA) in luminous green 1/0 binary bits."""
    src = Image.open(wolf_path).convert("L")
    bbox = src.point(lambda p: 255 if p > 35 else 0).getbbox()
    if bbox:
        src = src.crop(bbox)
    src = ImageOps.mirror(src)  # Face right toward the contact block
    src.thumbnail((box_w, box_h), Image.Resampling.LANCZOS)
    sw, sh = src.size
    ox = (box_w - sw) // 2
    oy = (box_h - sh) // 2

    canvas = Image.new("RGBA", (box_w, box_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    px = src.load()
    font = load_font("consolab.ttf", 7)

    step_x, step_y = 5, 6
    for row_i, y in enumerate(range(0, sh, step_y)):
        for col_i, x in enumerate(range(0, sw, step_x)):
            v = px[x, y]
            if v > 48:
                # Brighter toward the head (right side), deeper green toward the tail (left side)
                t = 1.0 - ((x / max(1, sw)) * 0.7 + (1.0 - y / max(1, sh)) * 0.3)
                r = int(218 * (1 - t) + 22 * t)
                g = int(252 * (1 - t) + 197 * t)
                b = int(231 * (1 - t) + 94 * t)
                alpha = int(min(255, max(80, v * 1.15)))
                bit = "1" if ((row_i * 31 + col_i * 17 + (row_i ^ col_i)) % 5) in (0, 2, 3) else "0"
                draw.text((ox + x, oy + y), bit, fill=(r, g, b, alpha), font=font)

    buf = io.BytesIO()
    canvas.save(buf, format="PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def build_banner(mascot_b64: str) -> str:
    w, h = 1200, 280
    bin_mask = generate_binary_text_left("Pedro Moreira", 840, 124)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Pedro Moreira — Engenharia de Software, Cibersegurança e Dados">
  <title>Pedro Moreira — Engenharia de Software · Cibersegurança &amp; Dados</title>
  <defs>
    <style>
      .sans {{ font-family: {FONT_SANS}; }}
      .mono {{ font-family: {FONT_MONO}; }}
      text {{ white-space: pre; }}
      .pulse {{ animation: pulse 2.4s ease-in-out infinite; }}
      .sw {{ animation: sw 6.5s ease-in-out infinite; }}
      @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.3; }} }}
      @keyframes sw {{ 0%, 60% {{ transform: translateX(-180px); }} 100% {{ transform: translateX(960px); }} }}
      @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
    </style>
    <linearGradient id="ink" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#dcfce7"/>
      <stop offset="0.55" stop-color="#4ade80"/>
      <stop offset="1" stop-color="#22c55e"/>
    </linearGradient>
    <linearGradient id="sheen" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="0.5" stop-color="#ffffff" stop-opacity="0.72"/>
      <stop offset="1" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <filter id="glow" x="-10%" y="-20%" width="120%" height="140%">
      <feGaussianBlur stdDeviation="6" result="b"/>
    </filter>
    <pattern id="dotGrid" width="24" height="24" patternUnits="userSpaceOnUse">
      <circle cx="1" cy="1" r="0.8" fill="#1e2d22"/>
    </pattern>
    <mask id="nm">
      <g transform="translate(42, 56)">
        {bin_mask}
      </g>
    </mask>
    <clipPath id="clipCover"><rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="4"/></clipPath>
  </defs>

  <g clip-path="url(#clipCover)">
    <rect width="{w}" height="{h}" fill="{BG_BASE}"/>
    <rect width="{w}" height="{h}" fill="url(#dotGrid)"/>

    <!-- Top Swiss editorial metadata strip -->
    <line x1="44" y1="42" x2="914" y2="42" stroke="{LINE}" stroke-width="1"/>
    <text class="mono" x="44" y="30" font-size="11.5" fill="{TEXT_MUTED}" letter-spacing="1.6">PEDRO MOREIRA DE SOUZA  //  BRASIL</text>
    <text class="mono" x="914" y="30" font-size="11.5" fill="{GREEN}" text-anchor="end" letter-spacing="1.2">GITHUB.COM/PEDROM-K</text>

    <!-- Left-aligned binary (1 & 0) hero name -->
    <g filter="url(#glow)" opacity="0.45">
      <rect x="42" y="56" width="840" height="124" fill="#16a34a" mask="url(#nm)"/>
    </g>
    <g mask="url(#nm)">
      <rect x="42" y="56" width="840" height="124" fill="url(#ink)"/>
      <g transform="skewX(-20)">
        <rect class="sw" x="42" y="56" width="150" height="124" fill="url(#sheen)"/>
      </g>
    </g>

    <!-- Editorial subtitle & availability line -->
    <text class="sans" x="46" y="210" font-size="17" font-weight="600" fill="{TEXT_PRI}">Engenharia de Software  —  Cibersegurança &amp; Análise de Dados</text>

    <circle cx="52" cy="240" r="4" fill="{GREEN}" class="pulse"/>
    <text class="mono" x="66" y="244.5" font-size="12.5" fill="{TEXT_SEC}">Aberto a oportunidades de estágio ou dev júnior</text>

    <!-- Subtle animated data bus at bottom -->
    <path d="M44 268 L914 268" stroke="{LINE_DIM}" stroke-width="1"/>
    <circle r="2.2" fill="{GREEN}">
      <animateMotion dur="7s" repeatCount="indefinite" path="M44 268 L914 268"/>
    </circle>

    <!-- Right integrated mascot stamp -->
    <line x1="944" y1="20" x2="944" y2="260" stroke="{LINE}" stroke-width="1"/>
    <rect x="968" y="24" width="208" height="208" fill="#101612" stroke="{LINE}" stroke-width="1.2"/>
    <image x="970" y="26" width="204" height="204" href="data:image/png;base64,{mascot_b64}" style="image-rendering: pixelated; image-rendering: crisp-edges;"/>
    <text class="mono" x="968" y="252" font-size="11" fill="{TEXT_MUTED}">@PEDROM-K</text>
    <text class="mono" x="1176" y="252" font-size="11" fill="{GREEN}" text-anchor="end">10 REPOS</text>
  </g>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="4" fill="none" stroke="{LINE}"/>
</svg>'''


def build_about() -> str:
    w, h = 1200, 236
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Sobre Pedro Moreira de Souza, especialidades em cibersegurança e dados, e ficha técnica.">
  <title>Sobre &amp; Especialidades — Pedro Moreira</title>
  <defs>
    <style>
      .sans {{ font-family: {FONT_SANS}; }}
      .mono {{ font-family: {FONT_MONO}; }}
      text {{ white-space: pre; }}
    </style>
  </defs>

  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="4" fill="{BG_CARD}" stroke="{LINE}"/>

  <!-- Column dividers -->
  <line x1="452" y1="22" x2="452" y2="{h-22}" stroke="{LINE}" stroke-width="1"/>
  <line x1="852" y1="22" x2="852" y2="{h-22}" stroke="{LINE}" stroke-width="1"/>

  <!-- COL 1: SOBRE -->
  <text class="mono" x="32" y="38" font-size="11.5" font-weight="700" fill="{GREEN}" letter-spacing="1.8">01 / SOBRE</text>
  <text class="sans" x="32" y="74" font-size="14.5" fill="{TEXT_PRI}" font-weight="600">Aprendo tirando ideias do papel e</text>
  <text class="sans" x="32" y="95" font-size="14.5" fill="{TEXT_PRI}" font-weight="600">entendendo como sistemas funcionam</text>
  <text class="sans" x="32" y="116" font-size="14.5" fill="{TEXT_PRI}" font-weight="600">por baixo dos panos.</text>

  <text class="sans" x="32" y="150" font-size="13.5" fill="{TEXT_SEC}">Construo desde ferramentas de análise</text>
  <text class="sans" x="32" y="170" font-size="13.5" fill="{TEXT_SEC}">estática de arquivos e dados até sistemas</text>
  <text class="sans" x="32" y="190" font-size="13.5" fill="{TEXT_SEC}">interativos de RPG para jogar com amigos.</text>

  <!-- COL 2: ESPECIALIDADES -->
  <text class="mono" x="480" y="38" font-size="11.5" font-weight="700" fill="{GREEN}" letter-spacing="1.8">02 / ESPECIALIDADES</text>

  <rect x="480" y="64" width="6" height="6" fill="{GREEN}"/>
  <text class="sans" x="498" y="71" font-size="14" font-weight="700" fill="{TEXT_PRI}">Cibersegurança</text>
  <text class="sans" x="498" y="91" font-size="13" fill="{TEXT_SEC}">Triagem estática (PE, ZIP/JAR), regras YARA-X</text>

  <rect x="480" y="116" width="6" height="6" fill="{GREEN}"/>
  <text class="sans" x="498" y="123" font-size="14" font-weight="700" fill="{TEXT_PRI}">Dados &amp; Bancos</text>
  <text class="sans" x="498" y="143" font-size="13" fill="{TEXT_SEC}">SQL, PostgreSQL, Supabase, modelagem e análise</text>

  <rect x="480" y="168" width="6" height="6" fill="{GREEN}"/>
  <text class="sans" x="498" y="175" font-size="14" font-weight="700" fill="{TEXT_PRI}">Engenharia &amp; Stack</text>
  <text class="sans" x="498" y="195" font-size="13" fill="{TEXT_SEC}">Python, TypeScript, React, Java, Node.js, Docker</text>

  <!-- COL 3: FICHA TÉCNICA -->
  <text class="mono" x="880" y="38" font-size="11.5" font-weight="700" fill="{GREEN}" letter-spacing="1.8">03 / FICHA</text>

  <g class="mono" font-size="12.5">
    <text x="880" y="74" fill="{TEXT_MUTED}">CURSO</text>
    <text x="1168" y="74" fill="{TEXT_PRI}" text-anchor="end">Eng. de Software</text>
    <line x1="880" y1="86" x2="1168" y2="86" stroke="{LINE_DIM}"/>

    <text x="880" y="109" fill="{TEXT_MUTED}">FOCO</text>
    <text x="1168" y="109" fill="{GREEN}" text-anchor="end">Segurança &amp; Dados</text>
    <line x1="880" y1="121" x2="1168" y2="121" stroke="{LINE_DIM}"/>

    <text x="880" y="144" fill="{TEXT_MUTED}">PROJETO ATUAL</text>
    <text x="1168" y="144" fill="{TEXT_PRI}" text-anchor="end">malware-triage</text>
    <line x1="880" y1="156" x2="1168" y2="156" stroke="{LINE_DIM}"/>

    <text x="880" y="179" fill="{TEXT_MUTED}">LOCAL</text>
    <text x="1168" y="179" fill="{TEXT_PRI}" text-anchor="end">Brasil</text>
    <line x1="880" y1="191" x2="1168" y2="191" stroke="{LINE_DIM}"/>

    <text x="880" y="213" fill="{TEXT_MUTED}">AUTOR</text>
    <text x="1168" y="213" fill="{TEXT_SEC}" text-anchor="end">Pedro Moreira de Souza</text>
  </g>
</svg>'''


def build_link_chip(idx: str, label: str, sub: str) -> str:
    w, h = 294, 54
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(label)}: {escape(sub)}">
  <title>{escape(label)}</title>
  <defs>
    <style>
      .sans {{ font-family: {FONT_SANS}; }}
      .mono {{ font-family: {FONT_MONO}; }}
      text {{ white-space: pre; }}
    </style>
  </defs>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="4" fill="{BG_CARD}" stroke="{LINE}"/>
  <text class="mono" x="16" y="32" font-size="12" font-weight="700" fill="{GREEN}">{escape(idx)}</text>
  <line x1="42" y1="14" x2="42" y2="40" stroke="{LINE}"/>
  <text class="sans" x="54" y="26" font-size="14" font-weight="700" fill="{TEXT_PRI}">{escape(label)}</text>
  <text class="mono" x="54" y="42" font-size="10.5" fill="{TEXT_MUTED}">{escape(sub)}</text>
  <text class="mono" x="{w-16}" y="33" font-size="14" fill="{GREEN}" text-anchor="end">↗</text>
</svg>'''


def build_activity(contrib_path: Path) -> str:
    """Original scientific/editorial data-analysis panel for GitHub commits (zero media-player chrome)."""
    w, h = 1200, 480
    data = json.loads(contrib_path.read_text(encoding="utf-8"))
    cal = data["data"]["viewer"]["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"]
    total = cal["totalContributions"]

    all_days = [d for wk in weeks for d in wk["contributionDays"]]
    active_days = sum(1 for d in all_days if d["contributionCount"] > 0)
    best_day = max(all_days, key=lambda d: d["contributionCount"])
    best_count = best_day["contributionCount"]
    best_date_str = best_day["date"]

    cur_streak = max_streak = 0
    for d in all_days:
        if d["contributionCount"] > 0:
            cur_streak += 1
            if cur_streak > max_streak:
                max_streak = cur_streak
        else:
            cur_streak = 0

    months_pt = ["JAN", "FEV", "MAR", "ABR", "MAI", "JUN", "JUL", "AGO", "SET", "OUT", "NOV", "DEZ"]
    best_dt = datetime.strptime(best_date_str, "%Y-%m-%d")
    best_label = f"{best_dt.day} {months_pt[best_dt.month - 1]}"
    last_dt = datetime.strptime(all_days[-1]["date"], "%Y-%m-%d")
    updated_label = f"{last_dt.day} {months_pt[last_dt.month - 1].lower()}"

    num_weeks = len(weeks)
    grid_x = 84
    cell = 15.5
    gap = 4.6
    step = cell + gap

    week_totals = [sum(d["contributionCount"] for d in wk["contributionDays"]) for wk in weeks]
    max_week = max(week_totals) or 1
    chart_top = 112
    chart_bottom = 224
    chart_h = chart_bottom - chart_top

    bars_svg = []
    for wi, wt in enumerate(week_totals):
        bx = grid_x + wi * step
        if wt == 0:
            bars_svg.append(f'<rect x="{bx:.1f}" y="{chart_bottom - 2}" width="{cell:.1f}" height="2" fill="#1b261e"/>')
        else:
            ratio = (wt / max_week) ** 0.58
            bh = max(8, round(ratio * chart_h))
            by = chart_bottom - bh
            bars_svg.append(f'<rect x="{bx:.1f}" y="{by}" width="{cell:.1f}" height="{bh}" rx="1" fill="url(#barGrad)"/>')
            bars_svg.append(f'<rect x="{bx:.1f}" y="{by}" width="{cell:.1f}" height="2" fill="#dcfce7"/>')

    hm_y = 246
    hm_svg = []
    best_highlight = ""

    def level_color(c: int) -> str:
        if c == 0:
            return "#131b15"
        if c <= 2:
            return "#14532d"
        if c <= 6:
            return "#16a34a"
        if c <= 19:
            return "#4ade80"
        return "#bbf7d0"

    month_labels_svg = []
    seen_months: set[tuple[int, int]] = set()
    for wi, wk in enumerate(weeks):
        wx = grid_x + wi * step
        days = wk["contributionDays"]
        if days:
            first_dt = datetime.strptime(days[0]["date"], "%Y-%m-%d")
            ym = (first_dt.year, first_dt.month)
            if ym not in seen_months and wi < num_weeks - 1:
                seen_months.add(ym)
                month_labels_svg.append(
                    f'<text class="mono" x="{wx:.1f}" y="416" font-size="11" fill="{TEXT_MUTED}">{months_pt[first_dt.month - 1]}</text>'
                )
        for d in days:
            wd = d["weekday"]
            cy = hm_y + wd * (cell + 4)
            cnt = d["contributionCount"]
            hm_svg.append(f'<rect x="{wx:.1f}" y="{cy:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="2" fill="{level_color(cnt)}"/>')
            if d["date"] == best_date_str and best_count > 0:
                best_highlight = (
                    f'<rect x="{wx - 1.8:.1f}" y="{cy - 1.8:.1f}" width="{cell + 3.6:.1f}" height="{cell + 3.6:.1f}" '
                    f'rx="2.5" fill="none" stroke="#ffffff" stroke-width="1.8"/>'
                )

    streak_text = f"{max_streak}d"
    total_fmt = f"{total:,}".replace(",", ".")

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Atividade no GitHub: {total_fmt} contribuições nos últimos 12 meses, {active_days} dias ativos, pico de {best_count} em {best_label}.">
  <title>Atividade no GitHub — Pedro Moreira</title>
  <defs>
    <style>
      .sans {{ font-family: {FONT_SANS}; }}
      .mono {{ font-family: {FONT_MONO}; }}
      text {{ white-space: pre; }}
    </style>
    <linearGradient id="barGrad" x1="0" y1="1" x2="0" y2="0">
      <stop offset="0" stop-color="#14532d"/>
      <stop offset="0.6" stop-color="#22c55e"/>
      <stop offset="1" stop-color="#86efac"/>
    </linearGradient>
  </defs>

  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="4" fill="{BG_CARD}" stroke="{LINE}"/>

  <!-- Clean editorial data header -->
  <text class="mono" x="32" y="38" font-size="11.5" font-weight="700" fill="{GREEN}" letter-spacing="1.8">04 / ATIVIDADE NO GITHUB</text>
  <text class="mono" x="32" y="62" font-size="12.5" fill="{TEXT_MUTED}">Série temporal dos últimos 12 meses  ·  atualizado em {escape(updated_label)}</text>

  <!-- Inline KPI metrics on top right -->
  <g transform="translate(596, 18)">
    <rect x="0" y="0" width="136" height="58" rx="3" fill="{BG_BASE}" stroke="{LINE_DIM}"/>
    <text class="mono" x="14" y="20" font-size="10.5" fill="{TEXT_MUTED}">CONTRIBUIÇÕES</text>
    <text class="mono" x="14" y="46" font-size="22" font-weight="700" fill="{TEXT_PRI}">{escape(total_fmt)}</text>

    <rect x="146" y="0" width="128" height="58" rx="3" fill="{BG_BASE}" stroke="{LINE_DIM}"/>
    <text class="mono" x="160" y="20" font-size="10.5" fill="{TEXT_MUTED}">DIAS ATIVOS</text>
    <text class="mono" x="160" y="46" font-size="22" font-weight="700" fill="{TEXT_PRI}">{active_days}</text>

    <rect x="284" y="0" width="136" height="58" rx="3" fill="{BG_BASE}" stroke="{LINE_DIM}"/>
    <text class="mono" x="298" y="20" font-size="10.5" fill="{TEXT_MUTED}">PICO DIÁRIO</text>
    <text class="mono" x="298" y="46" font-size="22" font-weight="700" fill="{GREEN}">{best_count}</text>

    <rect x="430" y="0" width="142" height="58" rx="3" fill="{BG_BASE}" stroke="{LINE_DIM}"/>
    <text class="mono" x="444" y="20" font-size="10.5" fill="{TEXT_MUTED}">SEQUÊNCIA MAX</text>
    <text class="mono" x="444" y="46" font-size="22" font-weight="700" fill="{TEXT_PRI}">{escape(streak_text)}</text>
  </g>

  <line x1="32" y1="92" x2="{w-32}" y2="92" stroke="{LINE}"/>

  <!-- Chart subtle scientific gridlines -->
  <g stroke="{LINE_DIM}" stroke-width="1" stroke-dasharray="3 4">
    <line x1="84" y1="116" x2="1152" y2="116"/>
    <line x1="84" y1="170" x2="1152" y2="170"/>
  </g>
  <line x1="84" y1="224" x2="1152" y2="224" stroke="{LINE}"/>
  <text class="mono" x="72" y="120" font-size="10" fill="{TEXT_MUTED}" text-anchor="end">MAX</text>
  <text class="mono" x="72" y="174" font-size="10" fill="{TEXT_MUTED}" text-anchor="end">50%</text>
  <text class="mono" x="72" y="227" font-size="10" fill="{TEXT_MUTED}" text-anchor="end">0</text>

  <!-- Weekly volume bars -->
  {"".join(bars_svg)}

  <!-- Heatmap axis labels -->
  <text class="mono" x="72" y="276" font-size="10.5" fill="{TEXT_MUTED}" text-anchor="end">SEG</text>
  <text class="mono" x="72" y="315" font-size="10.5" fill="{TEXT_MUTED}" text-anchor="end">QUA</text>
  <text class="mono" x="72" y="354" font-size="10.5" fill="{TEXT_MUTED}" text-anchor="end">SEX</text>

  <!-- Daily heatmap -->
  {"".join(hm_svg)}
  {best_highlight}

  <!-- Month labels -->
  {"".join(month_labels_svg)}

  <!-- Footer legend inside chart -->
  <line x1="32" y1="434" x2="{w-32}" y2="434" stroke="{LINE_DIM}"/>
  <text class="mono" x="32" y="460" font-size="11.5" fill="{TEXT_MUTED}">1 CÉLULA = 1 DIA</text>
  <rect x="192" y="449" width="12" height="12" rx="2" fill="none" stroke="#ffffff" stroke-width="1.6"/>
  <text class="mono" x="212" y="460" font-size="11.5" fill="{TEXT_SEC}">PICO: {best_count} CONTRIBUIÇÕES EM {escape(best_label)}</text>

  <text class="mono" x="984" y="460" font-size="11" fill="{TEXT_MUTED}" text-anchor="end">MENOS</text>
  <rect x="996" y="450" width="12" height="12" rx="2" fill="#131b15"/>
  <rect x="1014" y="450" width="12" height="12" rx="2" fill="#14532d"/>
  <rect x="1032" y="450" width="12" height="12" rx="2" fill="#16a34a"/>
  <rect x="1050" y="450" width="12" height="12" rx="2" fill="#4ade80"/>
  <rect x="1068" y="450" width="12" height="12" rx="2" fill="#bbf7d0"/>
  <text class="mono" x="1090" y="460" font-size="11" fill="{TEXT_MUTED}">MAIS</text>
</svg>'''


def build_section_label(index: str, title: str, right: str) -> str:
    w, h = 1200, 34
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(title)}">
  <title>{escape(title)}</title>
  <defs>
    <style>
      .mono {{ font-family: {FONT_MONO}; }}
      text {{ white-space: pre; }}
    </style>
  </defs>
  <text class="mono" x="2" y="21" font-size="12" font-weight="700" fill="{GREEN}" letter-spacing="1.8">{escape(index)} / {escape(title)}</text>
  <text class="mono" x="{w-2}" y="21" font-size="11.5" fill="{TEXT_MUTED}" text-anchor="end">{escape(right)}</text>
  <line x1="0" y1="31" x2="{w}" y2="31" stroke="{LINE}" stroke-width="1"/>
</svg>'''


def build_project_card(category: str, name: str, line1: str, line2: str, stack: str) -> str:
    w, h = 592, 152
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(name)}: {escape(line1)} {escape(line2)}">
  <title>{escape(name)}</title>
  <defs>
    <style>
      .sans {{ font-family: {FONT_SANS}; }}
      .mono {{ font-family: {FONT_MONO}; }}
      text {{ white-space: pre; }}
    </style>
  </defs>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="4" fill="{BG_CARD}" stroke="{LINE}"/>
  <rect x="1" y="1" width="{w-2}" height="3" fill="{GREEN_MID}" opacity="0.75"/>

  <text class="mono" x="24" y="30" font-size="11" font-weight="700" fill="{GREEN}" letter-spacing="1.4">{escape(category)}</text>
  <text class="mono" x="{w-24}" y="32" font-size="16" fill="{GREEN}" text-anchor="end">↗</text>

  <text class="mono" x="24" y="58" font-size="18" font-weight="700" fill="{TEXT_PRI}">{escape(name)}</text>

  <text class="sans" x="24" y="84" font-size="13.5" fill="{TEXT_SEC}">{escape(line1)}</text>
  <text class="sans" x="24" y="103" font-size="13.5" fill="{TEXT_SEC}">{escape(line2)}</text>

  <line x1="24" y1="120" x2="{w-24}" y2="120" stroke="{LINE_DIM}"/>
  <text class="mono" x="24" y="139" font-size="11.5" fill="{TEXT_MUTED}">{escape(stack)}</text>
</svg>'''


def build_footer(wolf_b64: str) -> str:
    """Original minimalist closing card: binary wolf on LEFT facing right toward clean contact block."""
    w, h = 1200, 276
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Contato: pedromoreiralonga999@gmail.com — Pedro Moreira de Souza">
  <title>Contato — Pedro Moreira de Souza</title>
  <defs>
    <style>
      .sans {{ font-family: {FONT_SANS}; }}
      .mono {{ font-family: {FONT_MONO}; }}
      .serif {{ font-family: {FONT_SERIF}; }}
      text {{ white-space: pre; }}
      .blink {{ animation: blink 1.1s steps(1) infinite; }}
      @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
      @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
    </style>
    <radialGradient id="wg" cx="25%" cy="52%" r="34%">
      <stop offset="0" stop-color="#16a34a" stop-opacity="0.14"/>
      <stop offset="1" stop-color="{BG_BASE}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="cf"><rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="4"/></clipPath>
  </defs>

  <g clip-path="url(#cf)">
    <rect width="{w}" height="{h}" fill="{BG_BASE}"/>
    <rect width="{w}" height="{h}" fill="url(#wg)"/>

    <!-- Left: binary (1 & 0) wolf facing right -->
    <image x="28" y="16" width="470" height="246" href="data:image/png;base64,{wolf_b64}"/>

    <!-- Vertical editorial separator -->
    <line x1="536" y1="32" x2="536" y2="244" stroke="{LINE}" stroke-width="1"/>

    <!-- Right: clean Swiss-aligned contact & signature -->
    <rect x="576" y="46" width="44" height="3" fill="{GREEN}"/>
    <text class="mono" x="632" y="52" font-size="11.5" fill="{GREEN}" letter-spacing="1.8">CONTATO DIRETO</text>

    <text class="serif" x="576" y="106" font-size="36" fill="{TEXT_PRI}">Aberto para projetos, ideias</text>
    <text class="serif" x="576" y="148" font-size="36" fill="{TEXT_PRI}">e oportunidades em tech.<tspan class="blink" fill="{GREEN}">_</tspan></text>

    <rect x="576" y="174" width="388" height="38" rx="3" fill="{BG_CARD}" stroke="{GREEN_MID}" stroke-opacity="0.6"/>
    <text class="mono" x="594" y="198" font-size="14.5" font-weight="700" fill="{GREEN}">pedromoreiralonga999@gmail.com  ↗</text>

    <text class="mono" x="576" y="242" font-size="12" fill="{TEXT_MUTED}">© 2026 Pedro Moreira de Souza  ·  github.com/PedroM-K</text>
  </g>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="4" fill="none" stroke="{LINE}"/>
</svg>'''


def main() -> None:
    parser = argparse.ArgumentParser(description="Gera os SVGs do perfil GitHub PedroM-K.")
    parser.add_argument("--activity-only", action="store_true", help="Regenera apenas assets/activity.svg (sem Pillow).")
    args = parser.parse_args()

    contrib_path = ROOT / "scripts" / "contributions.json"
    if args.activity_only:
        svg = build_activity(contrib_path)
        (ASSETS / "activity.svg").write_text(svg, encoding="utf-8", newline="\n")
        print("Gerado: assets/activity.svg")
        return

    mascot_b64 = render_binary_dither_mascot(ASSETS / "avatar.png", size=204)
    wolf_b64 = render_binary_stipple_wolf(ROOT / "scripts" / "wolf_source.jpg", box_w=470, box_h=246)

    files: dict[str, str] = {
        "banner.svg": build_banner(mascot_b64),
        "about.svg": build_about(),
        "link-1.svg": build_link_chip("01", "E-mail", "pedromoreiralonga999"),
        "link-2.svg": build_link_chip("02", "LinkedIn", "/in/pedromoreira-sec"),
        "link-3.svg": build_link_chip("03", "Repositórios", "10 projetos autorais"),
        "link-4.svg": build_link_chip("04", "Favoritos", "Stars no GitHub"),
        "activity.svg": build_activity(contrib_path),
        "projects-header.svg": build_section_label("05", "PROJETOS EM DESTAQUE", "CLIQUE PARA ABRIR NO GITHUB"),
        "proj-1.svg": build_project_card(
            "CIBERSEGURANÇA",
            "malware-triage",
            "Workstation de triagem estática de malware e análise binária",
            "(PE, ZIP/JAR, scripts e detecção com regras YARA-X).",
            "Python · FastAPI · YARA-X · Docker",
        ),
        "proj-2.svg": build_project_card(
            "WEB · TEMPO REAL",
            "codice-do-aventureiro-online",
            "Grimório e ficha digital interativa em tempo real para",
            "D&D 5.5e (SRD 5.2), com modos Mestre e Jogadores.",
            "TypeScript · React · Supabase · Tailwind",
        ),
        "proj-3.svg": build_project_card(
            "DESKTOP · CLOUD",
            "Shadowrun-Anarchy-Cloud",
            "Gerenciador de fichas para Shadowrun: Anarchy com contas",
            "na nuvem, campanhas por convite e versão desktop.",
            "JavaScript · Electron · Supabase · PWA",
        ),
        "proj-4.svg": build_project_card(
            "WEB · COMUNIDADE",
            "compendio-o-chamado",
            "Compêndio estático em HTML, CSS e JS puro para regras,",
            "trilhas e itens da mesa O Chamado RPG no GitHub Pages.",
            "HTML · CSS · JavaScript · GitHub Pages",
        ),
        "footer.svg": build_footer(wolf_b64),
    }

    # Remove old SVGs from the lndsmedia-inspired layout
    for old in ASSETS.glob("*.svg"):
        if old.name not in files:
            old.unlink()

    for name, content in files.items():
        (ASSETS / name).write_text(content, encoding="utf-8", newline="\n")
        print(f"Gerado: assets/{name}")


if __name__ == "__main__":
    main()
