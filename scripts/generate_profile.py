"""
Gerador de assets SVG para o perfil GitHub de Pedro Moreira de Souza (PedroM-K).
Estética: matte charcoal, barras metálicas cromadas, tipografia binária (1 e 0) verde e mascote dithered/binário.

Uso:
  python scripts/generate_profile.py
"""

from __future__ import annotations

import base64
import io
import json
from datetime import datetime
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

# Palette — Matte Monochrome + Cool-Green Brushed Chrome + Phosphor Emerald
BG_DARK = "#0a0d0b"
BG_CARD = "#0f1310"
BG_CELL_L = "#171d18"
BG_CELL_R = "#101411"
BORDER = "#313d34"
BORDER_DIM = "#212a23"
ACCENT = "#4ade80"       # Crisp phosphor green
ACCENT_MID = "#22c55e"   # Emerald green
ACCENT_DIM = "#166534"   # Deep circuit green
TEXT_PRI = "#e8f2ea"
TEXT_SEC = "#b7c9bc"
TEXT_MUTED = "#7b8f80"

FONT_SANS = "Verdana, Geneva, 'DejaVu Sans', Tahoma, sans-serif"
FONT_MONO = "'Consolas', 'Courier New', Courier, monospace"

SILVER_DEFS = """
    <linearGradient id="chrome" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#f2faf4"/>
      <stop offset="0.46" stop-color="#bfd0c3"/>
      <stop offset="0.50" stop-color="#76877b"/>
      <stop offset="0.60" stop-color="#d7e6db"/>
      <stop offset="1" stop-color="#8b9c90"/>
    </linearGradient>
    <linearGradient id="silver" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#edf7ef"/>
      <stop offset="0.50" stop-color="#c6d6ca"/>
      <stop offset="1" stop-color="#9aaea0"/>
    </linearGradient>"""


def load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    candidates = [
        Path("C:/Windows/Fonts") / name,
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"),
    ]
    for p in candidates:
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def generate_binary_text_mask(text: str, box_w: int, box_h: int) -> str:
    """Renders serif display text via Pillow and converts active cells into dense, crisp '1' and '0' bits."""
    img = Image.new("L", (box_w, box_h), 0)
    draw = ImageDraw.Draw(img)
    font = load_font("georgiab.ttf", 128)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = (box_w - tw) // 2 - bbox[0]
    ty = (box_h - th) // 2 - bbox[1]
    draw.text((tx, ty), text, fill=255, font=font)

    bits = []
    px = img.load()
    step_x, step_y = 5, 6
    for row_idx, y in enumerate(range(3, box_h - 2, step_y)):
        for col_idx, x in enumerate(range(2, box_w - 2, step_x)):
            val = px[x, y]
            if val > 65:
                bit = "1" if ((row_idx * 31 + col_idx * 17 + (row_idx ^ col_idx)) % 5) in (0, 2, 3) else "0"
                op = "1" if val > 150 else "0.7"
                bits.append(
                    f'<text x="{x}" y="{y+2.5}" font-family="{FONT_MONO}" font-size="6.4" '
                    f'font-weight="700" fill="#ffffff" fill-opacity="{op}" text-anchor="middle">{bit}</text>'
                )
    return "".join(bits)


def render_binary_dither_mascot(avatar_path: Path, size: int = 434) -> str:
    """
    Transforms the green pixel-art mascot into a tactile Bayer-dithered + binary (1/0)
    green-and-black editorial print on a dark studio charcoal backdrop, matching lndsmedia's
    right-column portrait craft.
    """
    src_img = ImageOps.fit(Image.open(avatar_path).convert("RGB"), (size, size), method=Image.Resampling.NEAREST)
    src_px = src_img.load()

    # Canvas: matte dark studio charcoal with subtle green undertone
    canvas = Image.new("RGB", (size, size), (36, 42, 37))
    draw = ImageDraw.Draw(canvas)

    # Subtle Bayer 4x4 halftone texture on the studio background
    bayer4 = [
        [0, 8, 2, 10],
        [12, 4, 14, 6],
        [3, 11, 1, 9],
        [15, 7, 13, 5],
    ]
    cpx = canvas.load()
    # First pass: classify mascot pixels vs background, apply crisp 2px Bayer dither on mascot
    cell = 2
    for y in range(0, size, cell):
        for x in range(0, size, cell):
            r, g, b = src_px[x, y]
            # Mascot green pixels have significantly higher G than R and B
            is_mascot = (g > 75) and (g - max(r, b) > 25)
            # Dark eye cutouts inside mascot bounding box (center region)
            if is_mascot:
                # Compute brightness for shading (top highlights brighter, bottom deeper emerald)
                lum = int(min(255, max(0, (g - 55) * 1.35)))
                bx = (x // cell) & 3
                by = (y // cell) & 3
                thresh = (bayer4[by][bx] + 0.5) * 16.0
                if lum > thresh + 42:
                    col = (134, 239, 172)   # Bright mint highlight (#86efac)
                elif lum > thresh - 24:
                    col = (34, 197, 94)     # Core emerald (#22c55e)
                else:
                    col = (14, 34, 20)      # Deep dither shadow
                for dy in range(cell):
                    for dx in range(cell):
                        if x + dx < size and y + dy < size:
                            cpx[x + dx, y + dy] = col
            else:
                # Check if this pixel is an eye cutout (surrounded by mascot horizontally)
                # Mascot eyes sit roughly in x: 150..284, y: 165..245
                if 155 <= x <= 280 and 165 <= y <= 245 and r < 45 and g < 45 and b < 45:
                    col = (10, 14, 11)
                    for dy in range(cell):
                        for dx in range(cell):
                            if x + dx < size and y + dy < size:
                                cpx[x + dx, y + dy] = col

    # Second pass: overlay crisp binary '1' and '0' micro-bits inside the mascot & faintly in background
    bit_font = load_font("consolab.ttf", 10)
    bg_font = load_font("consola.ttf", 9)
    step_x, step_y = 10, 11
    for row_i, y in enumerate(range(4, size - 8, step_y)):
        for col_i, x in enumerate(range(4, size - 8, step_x)):
            r, g, b = src_px[min(size - 1, x + 3), min(size - 1, y + 4)]
            is_mascot = (g > 75) and (g - max(r, b) > 25)
            bit = "1" if ((row_i * 29 + col_i * 13 + (row_i ^ col_i)) % 5) in (0, 2, 4) else "0"
            if is_mascot:
                # Crisp contrasting binary bits embedded into the dithered silhouette
                if g > 185:
                    draw.text((x, y), bit, fill=(220, 252, 231), font=bit_font)  # Bright mint-white
                elif g > 140:
                    draw.text((x, y), bit, fill=(10, 28, 16), font=bit_font)     # Dark etched bit
                else:
                    draw.text((x, y), bit, fill=(74, 222, 128), font=bit_font)   # Phosphor green bit
            else:
                # Ultra-subtle dark matrix bits on the studio backdrop (keeps focus 100% on mascot)
                if not (155 <= x <= 280 and 165 <= y <= 245):
                    if (row_i + col_i) % 2 == 0:
                        draw.text((x, y), bit, fill=(46, 56, 48), font=bg_font)

    buf = io.BytesIO()
    canvas.save(buf, format="PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def build_banner() -> str:
    w, h = 1200, 296
    # Dense PCB-style circuit traces in deep charcoal-green & emerald
    traces = [
        ("M0 34 L184 34 L224 74 L430 74", "#1f3326", 1.2, 6.2, "-1.4s"),
        ("M0 68 L112 68 L168 124 L356 124 L394 86 L540 86", "#274532", 1.2, 7.5, "-4.1s"),
        ("M0 112 L94 112 L144 162 L292 162", "#1c3b28", 1.3, 5.4, "-2.3s"),
        ("M0 174 L148 174 L208 114 L388 114", "#244d33", 1.3, 6.8, "-0.6s"),
        ("M0 214 L236 214 L276 174 L468 174", "#1e3024", 1.2, 5.9, "-3.5s"),
        ("M1200 42 L1012 42 L958 96 L784 96", "#1f3326", 1.2, 6.6, "-2.1s"),
        ("M1200 94 L1068 94 L1004 158 L812 158", "#244d33", 1.3, 7.2, "-4.9s"),
        ("M1200 148 L982 148 L930 96 L748 96", "#274532", 1.2, 5.8, "-1.0s"),
        ("M1200 198 L1042 198 L986 142 L842 142", "#1e3024", 1.2, 6.4, "-3.1s"),
        ("M1200 228 L918 228 L874 184 L710 184", "#1c3b28", 1.2, 7.9, "-5.2s"),
    ]
    traces_svg = []
    for path, stroke, sw, dur, begin in traces:
        end_xy = path.split("L")[-1].strip().split()
        traces_svg.append(
            f'<path d="{path}" fill="none" stroke="{stroke}" stroke-width="{sw}"/>'
            f'<circle cx="{end_xy[0]}" cy="{end_xy[1]}" r="3.5" fill="#0a0e0b" stroke="{stroke}" stroke-width="1.3"/>'
            f'<circle r="2.6" fill="#86efac">'
            f'<animateMotion dur="{dur}s" begin="{begin}" repeatCount="indefinite" path="{path}"/>'
            f"</circle>"
        )

    vias = []
    for x0, y0, n, dx, dy in [
        (560, 42, 6, 11, 0),
        (560, 56, 6, 11, 0),
        (688, 44, 5, 10, -8),
        (960, 62, 6, 11, 0),
        (190, 212, 5, 11, 0),
        (482, 206, 5, 10, 8),
    ]:
        for i in range(n):
            vias.append(
                f'<circle cx="{x0 + i*dx}" cy="{y0 + i*dy}" r="3.2" fill="none" stroke="#3c664a" stroke-width="1.1" opacity="0.65"/>'
            )

    bin_mask = generate_binary_text_mask("Pedro Moreira", 1060, 150)

    marquee_chunk = (
        "bem-vindo ao meu github   +   cibersegurança &amp; dados   +   "
        "engenharia de software   +   python · sql · typescript · react · docker   +   "
        "aberto a oportunidades em tech   +   malware-triage · códice do aventureiro · music-discord   +   "
    )
    marquee_full = marquee_chunk * 2

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Pedro Moreira — Engenharia de Software, Cibersegurança e Dados, github.com/PedroM-K">
  <title>Pedro Moreira — Engenharia de Software, Cibersegurança &amp; Dados</title>
  <defs>
    <style>
      .b {{ font-family: {FONT_SANS}; }}
      .m {{ font-family: {FONT_MONO}; }}
      text {{ white-space: pre; }}
      .mq {{ animation: mq 32s linear infinite; }}
      .sw {{ animation: sw 6s ease-in-out infinite; }}
      @keyframes mq {{ 0% {{ transform: translateX(0); }} 100% {{ transform: translateX(-1820px); }} }}
      @keyframes sw {{ 0%, 58% {{ transform: translateX(-220px); }} 100% {{ transform: translateX(1260px); }} }}
      @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
    </style>
    {SILVER_DEFS}
    <radialGradient id="calm" cx="50%" cy="46%" r="54%">
      <stop offset="0" stop-color="#0a0e0b" stop-opacity="0.72"/>
      <stop offset="0.75" stop-color="#0a0e0b" stop-opacity="0.25"/>
      <stop offset="1" stop-color="#0a0e0b" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="ink" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#dcfce7"/>
      <stop offset="0.52" stop-color="#4ade80"/>
      <stop offset="1" stop-color="#22c55e"/>
    </linearGradient>
    <linearGradient id="sheen" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="0.5" stop-color="#ffffff" stop-opacity="0.8"/>
      <stop offset="1" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <filter id="glow" x="-15%" y="-25%" width="130%" height="150%">
      <feGaussianBlur stdDeviation="7" result="b"/>
    </filter>
    <mask id="nm">
      <g transform="translate(70, 42)">
        {bin_mask}
      </g>
    </mask>
    <clipPath id="clipAll"><rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="6"/></clipPath>
    <clipPath id="clipMq"><rect x="0" y="258" width="{w}" height="38"/></clipPath>
  </defs>

  <g clip-path="url(#clipAll)">
    <rect width="{w}" height="{h}" fill="#0a0e0b"/>
    <g stroke="#141e17" stroke-width="1">
      <line x1="0" y1="24" x2="{w}" y2="24"/>
      <line x1="0" y1="54" x2="{w}" y2="54"/>
      <line x1="0" y1="136" x2="{w}" y2="136"/>
      <line x1="0" y1="186" x2="{w}" y2="186"/>
      <line x1="0" y1="238" x2="{w}" y2="238"/>
    </g>

    {"".join(traces_svg)}
    {"".join(vias)}

    <ellipse cx="600" cy="126" rx="640" ry="136" fill="url(#calm)"/>

    <!-- Binary (1 & 0) serif display title with phosphor green glow & light sheen -->
    <g filter="url(#glow)" opacity="0.52">
      <rect x="70" y="42" width="1060" height="150" fill="#16a34a" mask="url(#nm)"/>
    </g>
    <g mask="url(#nm)">
      <rect x="70" y="42" width="1060" height="150" fill="url(#ink)"/>
      <g transform="skewX(-22)">
        <rect class="sw" x="0" y="42" width="170" height="150" fill="url(#sheen)"/>
      </g>
    </g>

    <text class="m" x="600" y="226" font-size="16" fill="#bfd4c4" text-anchor="middle">Engenharia de Software   ·   Cibersegurança &amp; Dados   ·   github.com/PedroM-K</text>

    <!-- Bottom marquee bar -->
    <rect x="0" y="258" width="{w}" height="38" fill="#18211b"/>
    <rect x="0" y="258" width="{w}" height="1.5" fill="url(#chrome)"/>
    <g clip-path="url(#clipMq)">
      <g class="mq">
        <text class="m" x="0" y="282" font-size="14.5" fill="#d9f5e1">{marquee_full}</text>
      </g>
    </g>
  </g>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="6" fill="none" stroke="#47634f" stroke-opacity="0.7"/>
</svg>'''


def build_profile(artwork_b64: str) -> str:
    w, h = 1200, 756
    lw = 712
    rx = 730
    rw = 470

    def detail_rows(y_start: int, rows: list[tuple[str, str]], row_h: int = 32) -> str:
        out = []
        y = y_start
        for idx, (k, v) in enumerate(rows):
            if idx > 0:
                out.append(f'<line x1="12" y1="{y}" x2="{lw-12}" y2="{y}" stroke="{BORDER_DIM}" stroke-width="1"/>')
            out.append(f'<rect x="12" y="{y+2}" width="136" height="{row_h-4}" fill="{BG_CELL_L}"/>')
            out.append(f'<rect x="150" y="{y+2}" width="{lw-162}" height="{row_h-4}" fill="{BG_CELL_R}"/>')
            out.append(f'<text class="b" x="22" y="{y + row_h//2 + 5}" font-size="13.5" font-weight="700" fill="{TEXT_SEC}">{escape(k)}</text>')
            out.append(f'<text class="b" x="162" y="{y + row_h//2 + 5}" font-size="13.5" fill="{TEXT_PRI}">{escape(v)}</text>')
            y += row_h
        return "".join(out)

    details = [
        ("Status:", "Aberto a oportunidades (estágio / júnior)"),
        ("Curso:", "Engenharia de Software"),
        ("Foco:", "Cibersegurança e Dados"),
        ("Local:", "Brasil"),
        ("Autor:", "Pedro Moreira de Souza"),
    ]
    interests = [
        ("Segurança", "Triagem estática de malware (PE, ZIP/JAR), regras YARA-X"),
        ("Dados", "Modelagem, PostgreSQL, Supabase, análise e visualização"),
        ("Linguagens", "Python, TypeScript, JavaScript, Java, SQL"),
        ("Web & App", "React, Vite, Tailwind CSS, Node.js, Electron, Docker"),
        ("Projetos", "Ferramentas de segurança, bots Discord e sistemas de RPG"),
    ]

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Perfil de Pedro Moreira de Souza: estudante de Engenharia de Software focado em cibersegurança e dados.">
  <title>Perfil — Pedro Moreira de Souza</title>
  <defs>
    <style>
      .b {{ font-family: {FONT_SANS}; }}
      .m {{ font-family: {FONT_MONO}; }}
      text {{ white-space: pre; }}
      .pulse {{ animation: pulse 2.2s ease-in-out infinite; }}
      @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.3; }} }}
      @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
    </style>
    {SILVER_DEFS}
  </defs>

  <!-- LEFT: Network status banner -->
  <rect x="0.5" y="0.5" width="{lw-1}" height="52" fill="{BG_CARD}" stroke="{ACCENT_MID}" stroke-width="1.3"/>
  <text class="b" x="{lw/2}" y="32" font-size="16" font-weight="700" fill="{TEXT_PRI}" text-anchor="middle">Pedro está aberto a oportunidades em tecnologia</text>

  <!-- LEFT: Blurbs Window -->
  <g transform="translate(0, 68)">
    <rect x="0.5" y="0.5" width="{lw-1}" height="240" fill="{BG_CARD}" stroke="{BORDER}"/>
    <rect x="1" y="1" width="{lw-2}" height="32" fill="url(#silver)"/>
    <line x1="1" y1="33" x2="{lw-1}" y2="33" stroke="#000000" stroke-opacity="0.5"/>
    <text class="b" x="14" y="22" font-size="14.5" font-weight="700" fill="#060a07">Sobre Pedro</text>

    <text class="b" x="18" y="60" font-size="14" font-weight="700" fill="{ACCENT}">Sobre mim:</text>
    <text class="b" x="18" y="83" font-size="13.5" fill="{TEXT_PRI}">Estudante de Engenharia de Software focado em aprender construindo</text>
    <text class="b" x="18" y="103" font-size="13.5" fill="{TEXT_PRI}">projetos práticos — de ferramentas de cibersegurança e análise de</text>
    <text class="b" x="18" y="123" font-size="13.5" fill="{TEXT_PRI}">dados até sistemas interativos de RPG criados para jogar com amigos.</text>

    <text class="b" x="18" y="160" font-size="14" font-weight="700" fill="{ACCENT}">O que eu busco:</text>
    <text class="b" x="18" y="183" font-size="13.5" fill="{TEXT_PRI}">Minha primeira oportunidade na área de tecnologia, onde eu possa</text>
    <text class="b" x="18" y="203" font-size="13.5" fill="{TEXT_PRI}">contribuir com código limpo, curiosidade técnica e vontade real de</text>
    <text class="b" x="18" y="223" font-size="13.5" fill="{TEXT_PRI}">entender como os sistemas funcionam por baixo dos panos.</text>
  </g>

  <!-- LEFT: Details Window -->
  <g transform="translate(0, 324)">
    <rect x="0.5" y="0.5" width="{lw-1}" height="208" fill="{BG_CARD}" stroke="{BORDER}"/>
    <rect x="1" y="1" width="{lw-2}" height="32" fill="url(#silver)"/>
    <line x1="1" y1="33" x2="{lw-1}" y2="33" stroke="#000000" stroke-opacity="0.5"/>
    <text class="b" x="14" y="22" font-size="14.5" font-weight="700" fill="#060a07">Detalhes</text>
    {detail_rows(40, details, 32)}
  </g>

  <!-- LEFT: Stacks & Interests Window -->
  <g transform="translate(0, 548)">
    <rect x="0.5" y="0.5" width="{lw-1}" height="208" fill="{BG_CARD}" stroke="{BORDER}"/>
    <rect x="1" y="1" width="{lw-2}" height="32" fill="url(#silver)"/>
    <line x1="1" y1="33" x2="{lw-1}" y2="33" stroke="#000000" stroke-opacity="0.5"/>
    <text class="b" x="14" y="22" font-size="14.5" font-weight="700" fill="#060a07">Stacks &amp; Interesses</text>
    {detail_rows(40, interests, 32)}
  </g>

  <!-- RIGHT: Portrait / Binary Dithered Mascot Card -->
  <g transform="translate({rx}, 0)">
    <rect x="0.5" y="0.5" width="{rw-1}" height="755" fill="{BG_CARD}" stroke="{BORDER}"/>
    <rect x="1" y="1" width="{rw-2}" height="32" fill="url(#silver)"/>
    <line x1="1" y1="33" x2="{rw-1}" y2="33" stroke="#000000" stroke-opacity="0.5"/>
    <text class="b" x="14" y="22" font-size="14.5" font-weight="700" fill="#060a07">Pedro Moreira</text>

    <!-- Dithered + Binary (1/0) mascot frame -->
    <rect x="16" y="48" width="438" height="438" fill="#18201a" stroke="#c6d6ca" stroke-width="2"/>
    <image x="18" y="50" width="434" height="434" href="data:image/png;base64,{artwork_b64}" style="image-rendering: pixelated; image-rendering: crisp-edges;"/>

    <!-- Metadata below artwork -->
    <text class="b" x="20" y="528" font-size="18" font-weight="700" fill="{TEXT_PRI}">Engenharia de Software</text>
    <text class="b" x="20" y="554" font-size="14" fill="{TEXT_SEC}">Cibersegurança &amp; Dados</text>
    <text class="b" x="20" y="576" font-size="14" fill="{TEXT_MUTED}">Brasil</text>

    <!-- Online badge -->
    <rect x="20" y="596" width="144" height="30" rx="2" fill="#0d1f14" stroke="{ACCENT_MID}" stroke-opacity="0.55"/>
    <circle cx="36" cy="611" r="4.5" fill="{ACCENT}" class="pulse"/>
    <text class="b" x="50" y="616" font-size="13.5" font-weight="700" fill="{ACCENT}">Online agora!</text>

    <!-- Right-side compact stats -->
    <line x1="20" y1="648" x2="{rw-20}" y2="648" stroke="{BORDER_DIM}"/>
    <g class="m" font-size="13">
      <text x="20" y="676" fill="{TEXT_MUTED}">Repositórios autorais:</text>
      <text x="{rw-20}" y="676" fill="{TEXT_PRI}" font-weight="700" text-anchor="end">11</text>

      <text x="20" y="702" fill="{TEXT_MUTED}">Foco atual:</text>
      <text x="{rw-20}" y="702" fill="{TEXT_PRI}" font-weight="700" text-anchor="end">malware-triage</text>

      <text x="20" y="728" fill="{TEXT_MUTED}">GitHub:</text>
      <text x="{rw-20}" y="728" fill="{ACCENT}" font-weight="700" text-anchor="end">@PedroM-K</text>
    </g>
  </g>
</svg>'''


def build_silver_bar(title: str, right_hint: str = "") -> str:
    w, h = 1200, 40
    right_el = (
        f'<text class="m" x="{w-14}" y="25" font-size="12" fill="#233026" text-anchor="end">{escape(right_hint)}</text>'
        if right_hint
        else ""
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(title)}">
  <title>{escape(title)}</title>
  <defs>
    <style>
      .b {{ font-family: {FONT_SANS}; }}
      .m {{ font-family: {FONT_MONO}; }}
      text {{ white-space: pre; }}
    </style>
    {SILVER_DEFS}
  </defs>
  <rect width="{w}" height="{h}" rx="3" fill="url(#silver)"/>
  <rect x="0" y="{h-1}" width="{w}" height="1" fill="#000000" fill-opacity="0.5"/>
  <text class="b" x="14" y="26" font-size="16" fill="#060a07" font-weight="700">{escape(title)}</text>
  {right_el}
</svg>'''


def pixel_grid(pattern: list[str], x0: int, y0: int, cell: int = 4, color: str = ACCENT_MID) -> str:
    rects = []
    for r, row in enumerate(pattern):
        for c, ch in enumerate(row):
            if ch == "#":
                rects.append(f'<rect x="{x0 + c*cell}" y="{y0 + r*cell}" width="{cell}" height="{cell}" fill="{color}"/>')
    return "".join(rects)


def build_contact_btn(label: str, pattern: list[str], delay: str) -> str:
    w, h = 296, 66
    icon = pixel_grid(pattern, 18, 19, cell=4, color=ACCENT_MID)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(label)}">
  <title>{escape(label)}</title>
  <defs>
    <style>
      .b {{ font-family: {FONT_SANS}; }}
      text {{ white-space: pre; }}
      .hop {{ animation: hop 5s ease-in-out infinite; }}
      @keyframes hop {{ 0%, 12%, 100% {{ transform: none; }} 6% {{ transform: translateY(-5px); }} }}
      @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
    </style>
  </defs>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" fill="{BG_CARD}" stroke="{BORDER}"/>
  <g class="hop" style="animation-delay:{delay}">
    {icon}
  </g>
  <text class="b" x="62" y="39" font-size="16.5" fill="{TEXT_PRI}" font-weight="700">{escape(label)}</text>
</svg>'''


def build_project_row(name: str, desc: str, stack: str) -> str:
    w, h = 1200, 84
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(name)}: {escape(desc)}">
  <title>{escape(name)}</title>
  <defs>
    <style>
      .b {{ font-family: {FONT_SANS}; }}
      .m {{ font-family: {FONT_MONO}; }}
      text {{ white-space: pre; }}
    </style>
  </defs>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" fill="{BG_CARD}" stroke="{BORDER}"/>
  <rect x="1" y="1" width="4" height="{h-2}" fill="{ACCENT_MID}"/>
  <text class="m" x="24" y="34" font-size="17" font-weight="700" fill="{TEXT_PRI}">{escape(name)}</text>
  <text class="b" x="24" y="60" font-size="13.5" fill="{TEXT_SEC}">{escape(desc)}</text>
  <text class="m" x="{w-64}" y="47" font-size="12.5" fill="{TEXT_MUTED}" text-anchor="end">{escape(stack)}</text>
  <text class="m" x="{w-24}" y="48" font-size="18" font-weight="700" fill="{ACCENT}" text-anchor="end">→</text>
</svg>'''


def build_activity(contrib_path: Path) -> str:
    """Builds a retro chrome media-player activity card from real GitHub GraphQL contribution data."""
    w, h = 1200, 610
    data = json.loads(contrib_path.read_text(encoding="utf-8"))
    cal = data["data"]["viewer"]["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"]
    total = cal["totalContributions"]

    all_days = [d for wk in weeks for d in wk["contributionDays"]]
    active_days = sum(1 for d in all_days if d["contributionCount"] > 0)
    best_day = max(all_days, key=lambda d: d["contributionCount"])
    best_count = best_day["contributionCount"]
    best_date_str = best_day["date"]

    # Longest streak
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

    # Layout metrics for 53 weeks inside LCD 2 (x=24..1176)
    num_weeks = len(weeks)
    grid_x = 96
    cell = 15
    gap = 4.6
    step = cell + gap

    # Equalizer bars (top of LCD 2: y=204..304, max_h=96)
    week_totals = [sum(d["contributionCount"] for d in wk["contributionDays"]) for wk in weeks]
    max_week = max(week_totals) or 1
    eq_bottom = 304
    eq_max_h = 92
    eq_svg = []
    for wi, wt in enumerate(week_totals):
        bx = grid_x + wi * step
        if wt == 0:
            bh = 4
            cap_col = "#2b4232"
            fill_ref = "#142118"
        else:
            # Square-root scaling keeps both moderate and peak weeks clearly readable
            ratio = (wt / max_week) ** 0.55
            bh = max(10, round(ratio * eq_max_h))
            cap_col = "#dcfce7"
            fill_ref = "url(#eqBar)"
        by = eq_bottom - bh
        eq_svg.append(f'<rect x="{bx:.1f}" y="{by}" width="{cell}" height="{bh}" rx="1.2" fill="{fill_ref}"/>')
        eq_svg.append(f'<rect x="{bx:.1f}" y="{by}" width="{cell}" height="2.6" rx="1" fill="{cap_col}"/>')

    # Heatmap 53x7 (y=322..468)
    hm_y = 322
    hm_svg = []
    best_highlight = ""

    def level_color(c: int) -> str:
        if c == 0:
            return "#141c16"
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
                    f'<text class="m" x="{wx:.1f}" y="486" font-size="11.5" fill="{TEXT_MUTED}">{months_pt[first_dt.month - 1]}</text>'
                )
        for d in days:
            wd = d["weekday"]  # 0=Sun .. 6=Sat
            cy = hm_y + wd * (cell + 4)
            cnt = d["contributionCount"]
            col = level_color(cnt)
            hm_svg.append(f'<rect x="{wx:.1f}" y="{cy}" width="{cell}" height="{cell}" rx="2.2" fill="{col}"/>')
            if d["date"] == best_date_str and best_count > 0:
                best_highlight = (
                    f'<rect x="{wx - 1.8:.1f}" y="{cy - 1.8}" width="{cell + 3.6}" height="{cell + 3.6}" '
                    f'rx="3" fill="none" stroke="#ffffff" stroke-width="2"/>'
                )

    streak_text = f"{max_streak} dia" if max_streak == 1 else f"{max_streak} dias"
    total_fmt = f"{total:,}".replace(",", ".")

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Atividade de Pedro: {total_fmt} contribuições nos últimos 12 meses, {active_days} dias ativos, melhor dia {best_count} em {best_label}, maior sequência {streak_text}.">
  <title>Atividade de Pedro — Histórico de Commits</title>
  <defs>
    <style>
      .b {{ font-family: {FONT_SANS}; }}
      .m {{ font-family: {FONT_MONO}; }}
      text {{ white-space: pre; }}
      .pulse {{ animation: pulse 2.2s ease-in-out infinite; }}
      @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
      @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
    </style>
    <linearGradient id="shell" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#e5efe7"/>
      <stop offset="0.06" stop-color="#c9d7cc"/>
      <stop offset="0.88" stop-color="#9fb0a3"/>
      <stop offset="1" stop-color="#7c8e80"/>
    </linearGradient>
    <linearGradient id="btnMetal" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#f7fcf8"/>
      <stop offset="0.5" stop-color="#c8d6cb"/>
      <stop offset="1" stop-color="#8b9c8f"/>
    </linearGradient>
    <linearGradient id="eqBar" x1="0" y1="1" x2="0" y2="0">
      <stop offset="0" stop-color="#14532d"/>
      <stop offset="0.55" stop-color="#22c55e"/>
      <stop offset="1" stop-color="#86efac"/>
    </linearGradient>
    <linearGradient id="prog" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#16a34a"/>
      <stop offset="1" stop-color="#4ade80"/>
    </linearGradient>
  </defs>

  <!-- Outer brushed metallic chrome shell -->
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="14" fill="url(#shell)" stroke="#5b6e60"/>
  <rect x="2" y="2" width="{w-4}" height="{h-4}" rx="12.5" fill="none" stroke="#ffffff" stroke-opacity="0.35"/>

  <!-- Classic title bar + horizontal grip lines -->
  <text class="b" x="28" y="34" font-size="18.5" font-weight="700" fill="#090f0a">Atividade de Pedro</text>
  <g stroke="#7c8f81" stroke-width="1.5">
    <line x1="232" y1="22" x2="1168" y2="22"/>
    <line x1="232" y1="27" x2="1168" y2="27"/>
    <line x1="232" y1="32" x2="1168" y2="32"/>
  </g>
  <g stroke="#e8f3ea" stroke-width="1" opacity="0.65">
    <line x1="232" y1="23.2" x2="1168" y2="23.2"/>
    <line x1="232" y1="28.2" x2="1168" y2="28.2"/>
    <line x1="232" y1="33.2" x2="1168" y2="33.2"/>
  </g>

  <!-- LCD Panel 1: Header & KPI Stats -->
  <rect x="24" y="52" width="1152" height="108" rx="6" fill="#070a08" stroke="#425246" stroke-width="1.5"/>
  <polygon points="48,74 48,86 60,80" fill="{ACCENT}" class="pulse"/>
  <text class="m" x="68" y="84.5" font-size="12.5" font-weight="700" fill="{ACCENT}" letter-spacing="1.4">NOW PLAYING</text>
  <text class="m" x="48" y="121" font-size="27" font-weight="700" fill="#f0fdf4">histórico de commits</text>
  <text class="m" x="48" y="144" font-size="12.5" fill="{TEXT_MUTED}">últimos 12 meses   ·   atualizado em {escape(updated_label)}</text>

  <!-- Vertical dividers -->
  <g stroke="#1b291f" stroke-width="1">
    <line x1="448" y1="70" x2="448" y2="142"/>
    <line x1="636" y1="70" x2="636" y2="142"/>
    <line x1="812" y1="70" x2="812" y2="142"/>
    <line x1="986" y1="70" x2="986" y2="142"/>
  </g>

  <!-- 4 KPI Columns -->
  <text class="m" x="470" y="84" font-size="12" fill="{ACCENT_MID}" letter-spacing="1.2">CONTRIBUIÇÕES</text>
  <text class="m" x="470" y="132" font-size="33" font-weight="700" fill="#f0fdf4">{escape(total_fmt)}</text>

  <text class="m" x="658" y="84" font-size="12" fill="{ACCENT_MID}" letter-spacing="1.2">DIAS ATIVOS</text>
  <text class="m" x="658" y="132" font-size="33" font-weight="700" fill="#f0fdf4">{active_days}</text>

  <text class="m" x="834" y="84" font-size="12" fill="{ACCENT_MID}" letter-spacing="1.2">MELHOR DIA</text>
  <text class="m" x="834" y="132" font-size="33" font-weight="700" fill="{ACCENT}">{best_count}</text>

  <text class="m" x="1008" y="84" font-size="12" fill="{ACCENT_MID}" letter-spacing="1.2">MAIOR SEQUÊNCIA</text>
  <text class="m" x="1008" y="132" font-size="31" font-weight="700" fill="#f0fdf4">{escape(streak_text)}</text>

  <!-- LCD Panel 2: Equalizer + Heatmap -->
  <rect x="24" y="174" width="1152" height="360" rx="6" fill="#070a08" stroke="#425246" stroke-width="1.5"/>

  <!-- Equalizer spectrum bars -->
  {"".join(eq_svg)}

  <!-- Weekday labels -->
  <text class="m" x="84" y="352" font-size="11.5" fill="{TEXT_MUTED}" text-anchor="end">SEG</text>
  <text class="m" x="84" y="390" font-size="11.5" fill="{TEXT_MUTED}" text-anchor="end">QUA</text>
  <text class="m" x="84" y="428" font-size="11.5" fill="{TEXT_MUTED}" text-anchor="end">SEX</text>

  <!-- Heatmap squares -->
  {"".join(hm_svg)}
  {best_highlight}

  <!-- Month labels -->
  {"".join(month_labels_svg)}

  <!-- Bottom LCD Legend -->
  <text class="m" x="96" y="514" font-size="12" fill="{TEXT_MUTED}">1 QUADRADO = 1 DIA</text>
  <rect x="292" y="502" width="14" height="14" rx="2" fill="none" stroke="#ffffff" stroke-width="1.8"/>
  <text class="m" x="316" y="514" font-size="12" fill="#e8f2ea">MELHOR DIA: {best_count} EM {escape(best_label)}</text>

  <text class="m" x="942" y="514" font-size="11.5" fill="{TEXT_MUTED}" text-anchor="end">MENOS</text>
  <rect x="954" y="503" width="13" height="13" rx="2" fill="#141c16"/>
  <rect x="973" y="503" width="13" height="13" rx="2" fill="#14532d"/>
  <rect x="992" y="503" width="13" height="13" rx="2" fill="#16a34a"/>
  <rect x="1011" y="503" width="13" height="13" rx="2" fill="#4ade80"/>
  <rect x="1030" y="503" width="13" height="13" rx="2" fill="#bbf7d0"/>
  <text class="m" x="1054" y="514" font-size="11.5" fill="{TEXT_MUTED}">MAIS</text>

  <!-- Bottom Chrome Media Transport Controls -->
  <!-- Prev button -->
  <circle cx="52" cy="572" r="17" fill="url(#btnMetal)" stroke="#4c5c50" stroke-width="1.3"/>
  <rect x="44" y="565" width="3" height="14" fill="#0d140f"/>
  <polygon points="58,565 58,579 48,572" fill="#0d140f"/>

  <!-- Play button -->
  <circle cx="96" cy="572" r="18.5" fill="url(#btnMetal)" stroke="#4c5c50" stroke-width="1.4"/>
  <polygon points="91,563 91,581 106,572" fill="#0d140f"/>

  <!-- Next button -->
  <circle cx="140" cy="572" r="17" fill="url(#btnMetal)" stroke="#4c5c50" stroke-width="1.3"/>
  <polygon points="133,565 133,579 143,572" fill="#0d140f"/>
  <rect x="144" y="565" width="3" height="14" fill="#0d140f"/>

  <!-- Scrubber progress track -->
  <rect x="192" y="568.5" width="760" height="7" rx="3.5" fill="#141c16" stroke="#5b6e60" stroke-width="0.8"/>
  <rect x="192" y="568.5" width="602" height="7" rx="3.5" fill="url(#prog)"/>
  <circle cx="794" cy="572" r="8.5" fill="{ACCENT}" stroke="#0b120d" stroke-width="2"/>

  <text class="m" x="1172" y="577" font-size="14" fill="#1c2920" text-anchor="end">github.com/PedroM-K</text>
</svg>'''


def render_binary_stipple_wolf(wolf_path: Path, box_w: int = 720, box_h: int = 440) -> str:
    """Converts the high-contrast wolf engraving into a luminous green binary (1/0) stippled PNG with transparency."""
    src = Image.open(wolf_path).convert("L")
    # Crop tight around non-black bounding box with small padding
    bbox = src.point(lambda p: 255 if p > 35 else 0).getbbox()
    if bbox:
        src = src.crop(bbox)

    # Fit inside box_w x box_h preserving aspect ratio
    src.thumbnail((box_w, box_h), Image.Resampling.LANCZOS)
    sw, sh = src.size
    ox = (box_w - sw) // 2
    oy = (box_h - sh) // 2

    canvas = Image.new("RGBA", (box_w, box_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    px = src.load()
    font = load_font("consolab.ttf", 7)

    # Sample on a tight 5x6 grid so every fur contour reads sharply as tiny '1' and '0' bits
    step_x, step_y = 5, 6
    for row_i, y in enumerate(range(0, sh, step_y)):
        for col_i, x in enumerate(range(0, sw, step_x)):
            v = px[x, y]
            if v > 48:
                # Diagonal gradient from mint-white (top-left head) -> emerald -> deep green (bottom-right tail/paws)
                t = ((x / max(1, sw)) * 0.65 + (y / max(1, sh)) * 0.35)
                r = int(218 * (1 - t) + 22 * t)
                g = int(252 * (1 - t) + 197 * t)
                b = int(231 * (1 - t) + 94 * t)
                alpha = int(min(255, max(75, v * 1.15)))
                bit = "1" if ((row_i * 31 + col_i * 17 + (row_i ^ col_i)) % 5) in (0, 2, 3) else "0"
                draw.text((ox + x, oy + y), bit, fill=(r, g, b, alpha), font=font)

    buf = io.BytesIO()
    canvas.save(buf, format="PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def build_footer(wolf_b64: str) -> str:
    w, h = 1200, 500
    # Dense PCB-style circuit traces in deep emerald & charcoal
    traces = [
        ("M0 36 L146 36 L192 82 L396 82 L442 36 L680 36", "#1d3826", 1.2, 7.2, "-1.5s"),
        ("M0 78 L98 78 L142 122 L310 122", "#22452f", 1.2, 5.8, "-3.1s"),
        ("M0 132 L212 132 L264 80 L488 80 L542 134 L742 134", "#192d20", 1.2, 8.4, "-4.4s"),
        ("M0 398 L168 398 L216 350 L446 350 L494 398 L720 398", "#1d3826", 1.2, 7.6, "-2.0s"),
        ("M0 448 L268 448 L314 402 L580 402", "#22452f", 1.2, 6.4, "-0.9s"),
        ("M1200 44 L1030 44 L978 96 L790 96", "#22452f", 1.2, 6.8, "-2.8s"),
        ("M1200 118 L1088 118 L1036 170 L892 170", "#1a3022", 1.2, 5.5, "-1.2s"),
        ("M1200 434 L1018 434 L966 382 L764 382", "#1d3826", 1.2, 7.1, "-3.9s"),
    ]
    traces_svg = []
    for path, stroke, sw, dur, begin in traces:
        end_xy = path.split("L")[-1].strip().split()
        traces_svg.append(
            f'<path d="{path}" fill="none" stroke="{stroke}" stroke-width="{sw}"/>'
            f'<circle cx="{end_xy[0]}" cy="{end_xy[1]}" r="3.4" fill="#0a0e0b" stroke="{stroke}" stroke-width="1.3"/>'
            f'<circle r="2.5" fill="#86efac">'
            f'<animateMotion dur="{dur}s" begin="{begin}" repeatCount="indefinite" path="{path}"/>'
            f"</circle>"
        )

    vias = []
    for x0, y0, n, dx, dy in [
        (760, 48, 4, 11, -7),
        (610, 116, 4, 11, -7),
        (560, 418, 4, 11, -7),
        (586, 434, 4, 11, -7),
        (672, 162, 4, 10, 7),
    ]:
        for i in range(n):
            vias.append(
                f'<circle cx="{x0 + i*dx}" cy="{y0 + i*dy}" r="3.2" fill="none" stroke="#3c664a" stroke-width="1.1" opacity="0.65"/>'
            )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Vamos construir algo juntos. Contato: pedromoreiralonga999@gmail.com">
  <title>Contato — Pedro Moreira de Souza</title>
  <defs>
    <style>
      .b {{ font-family: {FONT_SANS}; }}
      .m {{ font-family: {FONT_MONO}; }}
      .s {{ font-family: Georgia, 'Times New Roman', serif; }}
      text {{ white-space: pre; }}
      .blink {{ animation: blink 1.1s steps(1) infinite; }}
      @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
      @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
    </style>
    <radialGradient id="wolfGlow" cx="68%" cy="52%" r="42%">
      <stop offset="0" stop-color="#16a34a" stop-opacity="0.16"/>
      <stop offset="65%" stop-color="#14532d" stop-opacity="0.04"/>
      <stop offset="100%" stop-color="#0a0e0b" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="clipFooter"><rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="8"/></clipPath>
  </defs>

  <g clip-path="url(#clipFooter)">
    <rect width="{w}" height="{h}" fill="#0a0e0b"/>
    <rect width="{w}" height="{h}" fill="url(#wolfGlow)"/>

    <!-- Subtle horizontal PCB bus lines -->
    <g stroke="#131c15" stroke-width="1">
      <line x1="0" y1="56" x2="{w}" y2="56"/>
      <line x1="0" y1="164" x2="{w}" y2="164"/>
      <line x1="0" y1="336" x2="{w}" y2="336"/>
      <line x1="0" y1="422" x2="{w}" y2="422"/>
    </g>

    {"".join(traces_svg)}
    {"".join(vias)}

    <!-- Right-side luminous green binary-stippled wolf -->
    <image x="456" y="34" width="720" height="440" href="data:image/png;base64,{wolf_b64}"/>

    <!-- Left-side editorial CTA typography -->
    <text class="m" x="58" y="142" font-size="13.5" font-weight="700" fill="{ACCENT}" letter-spacing="2.6">ENTRE EM CONTATO</text>

    <text class="s" x="56" y="218" font-size="60" font-weight="700" fill="#f0fdf4">Vamos fazer</text>
    <text class="s" x="56" y="286" font-size="60" font-weight="700" fill="#f0fdf4">algo juntos.</text>
    <rect class="blink" x="424" y="242" width="6" height="48" fill="{ACCENT}"/>

    <text class="m" x="58" y="344" font-size="17" fill="#e8f2ea" font-weight="700">pedromoreiralonga999@gmail.com  →</text>

    <text class="m" x="58" y="458" font-size="13" fill="{TEXT_MUTED}">Pedro Moreira de Souza   ·   Brasil   ·   github.com/PedroM-K</text>
  </g>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="8" fill="none" stroke="#47634f" stroke-opacity="0.7"/>
</svg>'''


def main() -> None:
    avatar_path = ASSETS / "avatar.png"
    artwork_b64 = render_binary_dither_mascot(avatar_path, size=434)
    contrib_path = ROOT / "scripts" / "contributions.json"
    wolf_b64 = render_binary_stipple_wolf(ROOT / "scripts" / "wolf_source.jpg", box_w=720, box_h=440)

    icon_mail = [
        "#######",
        "##...##",
        "#.#.#.#",
        "#..#..#",
        "#.....#",
        "#.....#",
        "#######",
    ]
    icon_linkedin = [
        "##.....",
        "##.....",
        ".......",
        "##.####",
        "##.#..#",
        "##.#..#",
        "##.#..#",
    ]
    icon_repos = [
        "###....",
        "#######",
        "#.....#",
        "#.##..#",
        "#.....#",
        "#.....#",
        "#######",
    ]
    icon_stars = [
        "...#...",
        "..###..",
        "#######",
        ".#####.",
        "..###..",
        ".##.##.",
        "#.....#",
    ]

    files: dict[str, str] = {
        "banner.svg": build_banner(),
        "profile.svg": build_profile(artwork_b64),
        "bar-contact.svg": build_silver_bar("Contato & Links"),
        "contact-1.svg": build_contact_btn("Enviar E-mail", icon_mail, "0.00s"),
        "contact-2.svg": build_contact_btn("LinkedIn", icon_linkedin, "0.35s"),
        "contact-3.svg": build_contact_btn("Ver Repositórios", icon_repos, "0.70s"),
        "contact-4.svg": build_contact_btn("Ver Favoritos", icon_stars, "1.05s"),
        "activity.svg": build_activity(contrib_path),
        "bar-projects.svg": build_silver_bar("Projetos em Destaque", "repositórios públicos"),
        "lab-malware-triage.svg": build_project_row(
            "malware-triage",
            "Workstation de triagem estática de malware e análise binária (PE, ZIP/JAR, scripts e YARA-X).",
            "Python · FastAPI · YARA-X · Docker",
        ),
        "lab-codice-online.svg": build_project_row(
            "codice-do-aventureiro-online",
            "Grimório e ficha digital interativa em tempo real para D&D 5.5e (SRD 5.2), modo Mestre e Jogadores.",
            "TypeScript · React · Supabase",
        ),
        "lab-music-discord.svg": build_project_row(
            "music-discord",
            "Bot de música para Discord com painel web em tempo real, reprodução de trechos exatos e persistência.",
            "TypeScript · Discord.js · WebSockets",
        ),
        "lab-shadowrun-cloud.svg": build_project_row(
            "Shadowrun-Anarchy-Cloud",
            "Gerenciador de fichas de Shadowrun: Anarchy com contas na nuvem, campanhas por convite e app desktop.",
            "JavaScript · Electron · Supabase",
        ),
        "footer.svg": build_footer(wolf_b64),
    }

    for name, content in files.items():
        (ASSETS / name).write_text(content, encoding="utf-8", newline="\n")
        print(f"Gerado: assets/{name}")


if __name__ == "__main__":
    main()
