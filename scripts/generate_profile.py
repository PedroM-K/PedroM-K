"""
Gerador de assets SVG para o perfil GitHub de Pedro Moreira de Souza (PedroM-K).
Estética: matte charcoal, barras metálicas cromadas, tipografia dot-matrix e arte 1-bit dithered.

Uso:
  python scripts/generate_profile.py
  python scripts/generate_profile.py --photo caminho/da/foto.jpg
"""

from __future__ import annotations

import argparse
import base64
import io
import math
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

# Palette — Matte Monochrome + Metallic Chrome + Disciplined Accents
BG_DARK = "#0b0b0b"
BG_CARD = "#111111"
BG_CELL_L = "#1b1b1b"
BG_CELL_R = "#121212"
BORDER = "#3a3a3a"
BORDER_DIM = "#262626"
ACCENT = "#ee3a04"      # Vermilion orange
ONLINE = "#2dd4bf"      # Crisp teal (status only)
TEXT_PRI = "#ececec"
TEXT_SEC = "#c6c6c6"
TEXT_MUTED = "#8a8a8a"

FONT_SANS = "Verdana, Geneva, 'DejaVu Sans', Tahoma, sans-serif"
FONT_MONO = "'Consolas', 'Courier New', Courier, monospace"

SILVER_DEFS = """
    <linearGradient id="chrome" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#ffffff"/>
      <stop offset="0.46" stop-color="#cacaca"/>
      <stop offset="0.50" stop-color="#828282"/>
      <stop offset="0.60" stop-color="#e3e3e3"/>
      <stop offset="1" stop-color="#9a9a9a"/>
    </linearGradient>
    <linearGradient id="silver" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#f8f8f8"/>
      <stop offset="0.50" stop-color="#d6d6d6"/>
      <stop offset="1" stop-color="#b0b0b0"/>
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


def generate_dot_matrix_text_mask(text: str, box_w: int, box_h: int, step: int = 5) -> str:
    """Renders serif display text via Pillow and converts it into a crisp dot-matrix SVG mask."""
    img = Image.new("L", (box_w, box_h), 0)
    draw = ImageDraw.Draw(img)
    font = load_font("georgia.ttf", 122)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = (box_w - tw) // 2 - bbox[0]
    ty = (box_h - th) // 2 - bbox[1]
    draw.text((tx, ty), text, fill=255, font=font)

    dots = []
    px = img.load()
    r = 1.65
    for y in range(step // 2, box_h, step):
        for x in range(step // 2, box_w, step):
            val = px[x, y]
            if val > 95:
                op = "1" if val > 190 else "0.6"
                dots.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#ffffff" fill-opacity="{op}"/>')
    return "".join(dots)


def bayer_dither_to_png_b64(img: Image.Image, size: int = 128, is_photo: bool = False) -> str:
    """Applies crisp 4x4 Bayer ordered 1-bit dithering and returns base64 PNG."""
    bayer4 = [
        [0, 8, 2, 10],
        [12, 4, 14, 6],
        [3, 11, 1, 9],
        [15, 7, 13, 5],
    ]
    resample = Image.Resampling.LANCZOS if is_photo else Image.Resampling.NEAREST
    gray = ImageOps.fit(img.convert("L"), (size, size), method=resample)
    if is_photo:
        gray = ImageOps.autocontrast(gray, cutoff=2)
    out = Image.new("RGB", (size, size), (46, 46, 46))
    src = gray.load()
    dst = out.load()
    for y in range(size):
        for x in range(size):
            v = src[x, y]
            threshold = (bayer4[y & 3][x & 3] + 0.5) * 16.0
            if not is_photo and v == 58:
                dst[x, y] = (46, 46, 46)
            elif v > threshold:
                dst[x, y] = (238, 238, 238)
            else:
                dst[x, y] = (14, 14, 14)
    buf = io.BytesIO()
    out.save(buf, format="PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def render_icosahedron_artwork(size: int = 128) -> str:
    """Procedurally renders a dramatic chiaroscuro 3D icosahedron (D20), Bayer 1-bit dithered."""
    res = size * 2
    img = Image.new("L", (res, res), 58)  # Flat studio charcoal backdrop (sentinel=58)
    draw = ImageDraw.Draw(img)
    cx, cy = res / 2.0, res / 2.0

    # Golden ratio icosahedron vertices
    phi = (1.0 + math.sqrt(5.0)) / 2.0
    raw_verts = [
        (-1, phi, 0), (1, phi, 0), (-1, -phi, 0), (1, -phi, 0),
        (0, -1, phi), (0, 1, phi), (0, -1, -phi), (0, 1, -phi),
        (phi, 0, -1), (phi, 0, 1), (-phi, 0, -1), (-phi, 0, 1),
    ]
    verts = []
    # Rotate for iconic dramatic angle
    ax, ay, az = 0.42, 0.55, 0.18
    for vx, vy, vz in raw_verts:
        l = math.sqrt(vx * vx + vy * vy + vz * vz)
        vx, vy, vz = vx / l, vy / l, vz / l
        # Rot X
        vy, vz = vy * math.cos(ax) - vz * math.sin(ax), vy * math.sin(ax) + vz * math.cos(ax)
        # Rot Y
        vx, vz = vx * math.cos(ay) + vz * math.sin(ay), -vx * math.sin(ay) + vz * math.cos(ay)
        # Rot Z
        vx, vy = vx * math.cos(az) - vy * math.sin(az), vx * math.sin(az) + vy * math.cos(az)
        verts.append((vx, vy, vz))

    faces = [
        (0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11),
        (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
        (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9),
        (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1),
    ]

    # Key light from top-left-front + rim light from right
    light = (-0.52, -0.58, 0.63)
    rim = (0.78, 0.25, -0.57)
    scale = res * 0.40

    # Sort faces by average Z (painter's algorithm)
    face_list = []
    for i, j, k in faces:
        v0, v1, v2 = verts[i], verts[j], verts[k]
        ux, uy, uz = v1[0] - v0[0], v1[1] - v0[1], v1[2] - v0[2]
        wx, wy, wz = v2[0] - v0[0], v2[1] - v0[1], v2[2] - v0[2]
        nx = uy * wz - uz * wy
        ny = uz * wx - ux * wz
        nz = ux * wy - uy * wx
        nl = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
        nx, ny, nz = nx / nl, ny / nl, nz / nl
        # Only front-facing
        if nz > -0.05:
            avg_z = (v0[2] + v1[2] + v2[2]) / 3.0
            diff = max(0.0, nx * light[0] + ny * light[1] + nz * light[2])
            rim_v = max(0.0, nx * rim[0] + ny * rim[1] + nz * rim[2]) ** 2 * 0.45
            shade = int(min(252, max(16, 22 + diff * 225 + rim_v * 140)))
            pts = [(cx + v[0] * scale, cy + v[1] * scale) for v in (v0, v1, v2)]
            face_list.append((avg_z, pts, shade))

    face_list.sort(key=lambda t: t[0])
    for _, pts, shade in face_list:
        draw.polygon(pts, fill=shade, outline=20)

    # Crisp specular highlight lines on brightest edges
    for _, pts, shade in face_list:
        if shade > 165:
            draw.line([pts[0], pts[1], pts[2], pts[0]], fill=245, width=1)

    return bayer_dither_to_png_b64(img, size=size)


def build_banner() -> str:
    w, h = 1200, 296
    # Dense PCB-style circuit traces with 45-degree bends & via rings
    traces = [
        ("M0 34 L184 34 L224 74 L430 74", "#333333", 1.2, 6.2, "-1.4s"),
        ("M0 68 L112 68 L168 124 L356 124 L394 86 L540 86", "#444444", 1.2, 7.5, "-4.1s"),
        ("M0 112 L94 112 L144 162 L292 162", "#3a2525", 1.3, 5.4, "-2.3s"),
        ("M0 174 L148 174 L208 114 L388 114", "#4a2424", 1.3, 6.8, "-0.6s"),
        ("M0 214 L236 214 L276 174 L468 174", "#2e2e2e", 1.2, 5.9, "-3.5s"),
        ("M1200 42 L1012 42 L958 96 L784 96", "#333333", 1.2, 6.6, "-2.1s"),
        ("M1200 94 L1068 94 L1004 158 L812 158", "#4a2424", 1.3, 7.2, "-4.9s"),
        ("M1200 148 L982 148 L930 96 L748 96", "#3a3a3a", 1.2, 5.8, "-1.0s"),
        ("M1200 198 L1042 198 L986 142 L842 142", "#2f2f2f", 1.2, 6.4, "-3.1s"),
        ("M1200 228 L918 228 L874 184 L710 184", "#402626", 1.2, 7.9, "-5.2s"),
    ]
    traces_svg = []
    for path, stroke, sw, dur, begin in traces:
        end_xy = path.split("L")[-1].strip().split()
        traces_svg.append(
            f'<path d="{path}" fill="none" stroke="{stroke}" stroke-width="{sw}"/>'
            f'<circle cx="{end_xy[0]}" cy="{end_xy[1]}" r="3.5" fill="#0d0d0d" stroke="{stroke}" stroke-width="1.3"/>'
            f'<circle r="2.6" fill="#ececec">'
            f'<animateMotion dur="{dur}s" begin="{begin}" repeatCount="indefinite" path="{path}"/>'
            f"</circle>"
        )

    # Decorative via-hole rows (like real PCB silkscreen/vias in lndsmedia)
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
                f'<circle cx="{x0 + i*dx}" cy="{y0 + i*dy}" r="3.2" fill="none" stroke="#666666" stroke-width="1.1" opacity="0.65"/>'
            )

    dot_mask = generate_dot_matrix_text_mask("Pedro Moreira", 1040, 150, step=5)

    marquee_chunk = (
        "bem-vindo ao meu github   +   cibersegurança &amp; dados   +   "
        "engenharia de software   +   python · sql · typescript · react · docker   +   "
        "aberto a oportunidades em tech   +   malware-triage · códice do aventureiro · music-discord   +   "
    )
    marquee_full = marquee_chunk * 2

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Pedro Moreira — Engenharia de Software, Cibersegurança, github.com/PedroM-K">
  <title>Pedro Moreira — Engenharia de Software &amp; Cibersegurança</title>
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
      <stop offset="0" stop-color="#0d0d0d" stop-opacity="0.72"/>
      <stop offset="0.75" stop-color="#0d0d0d" stop-opacity="0.25"/>
      <stop offset="1" stop-color="#0d0d0d" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="ink" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#ffffff"/>
      <stop offset="0.6" stop-color="#ececec"/>
      <stop offset="1" stop-color="#cccccc"/>
    </linearGradient>
    <linearGradient id="sheen" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="0.5" stop-color="#ffffff" stop-opacity="0.75"/>
      <stop offset="1" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <filter id="glow" x="-15%" y="-25%" width="130%" height="150%">
      <feGaussianBlur stdDeviation="7" result="b"/>
    </filter>
    <mask id="nm">
      <g transform="translate(80, 42)">
        {dot_mask}
      </g>
    </mask>
    <clipPath id="clipAll"><rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="6"/></clipPath>
    <clipPath id="clipMq"><rect x="0" y="258" width="{w}" height="38"/></clipPath>
  </defs>

  <g clip-path="url(#clipAll)">
    <rect width="{w}" height="{h}" fill="#0d0d0d"/>
    <!-- Subtle horizontal bus lines -->
    <g stroke="#1b1b1b" stroke-width="1">
      <line x1="0" y1="24" x2="{w}" y2="24"/>
      <line x1="0" y1="54" x2="{w}" y2="54"/>
      <line x1="0" y1="136" x2="{w}" y2="136"/>
      <line x1="0" y1="186" x2="{w}" y2="186"/>
      <line x1="0" y1="238" x2="{w}" y2="238"/>
    </g>

    {"".join(traces_svg)}
    {"".join(vias)}

    <ellipse cx="600" cy="126" rx="640" ry="136" fill="url(#calm)"/>

    <!-- Dot-matrix serif display title with subtle crimson/rose backlight & metallic sheen -->
    <g filter="url(#glow)" opacity="0.55">
      <rect x="80" y="42" width="1040" height="150" fill="#a84a8e" mask="url(#nm)"/>
    </g>
    <g mask="url(#nm)">
      <rect x="80" y="42" width="1040" height="150" fill="url(#ink)"/>
      <g transform="skewX(-22)">
        <rect class="sw" x="0" y="42" width="170" height="150" fill="url(#sheen)"/>
      </g>
    </g>

    <text class="m" x="600" y="226" font-size="16" fill="#cfcfcf" text-anchor="middle">Engenharia de Software   ·   Cibersegurança &amp; Dados   ·   github.com/PedroM-K</text>

    <!-- Bottom marquee bar -->
    <rect x="0" y="258" width="{w}" height="38" fill="#232323"/>
    <rect x="0" y="258" width="{w}" height="1.5" fill="url(#chrome)"/>
    <g clip-path="url(#clipMq)">
      <g class="mq">
        <text class="m" x="0" y="282" font-size="14.5" fill="#efefef">{marquee_full}</text>
      </g>
    </g>
  </g>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="6" fill="none" stroke="#6a6a6a" stroke-opacity="0.6"/>
</svg>'''


def build_profile(artwork_b64: str) -> str:
    w, h = 1200, 756
    # Left column: x=0..712 (width 712), Right column: x=730..1200 (width 470)
    lw = 712
    rx = 730
    rw = 470

    def detail_rows(y_start: int, rows: list[tuple[str, str]], row_h: int = 34) -> str:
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
        ("Linguagens", "Python, TypeScript, JavaScript, Java"),
        ("Web & App", "React, Vite, Tailwind CSS, Node.js, Electron"),
        ("Dados & Ops", "PostgreSQL, Supabase, Docker, Git"),
        ("Projetos", "Ferramentas de segurança, bots Discord e sistemas de RPG"),
    ]

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Perfil de Pedro Moreira de Souza: estudante de Engenharia de Software focado em cibersegurança e desenvolvimento web.">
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
  <rect x="0.5" y="0.5" width="{lw-1}" height="52" fill="{BG_CARD}" stroke="{ONLINE}" stroke-width="1.3"/>
  <text class="b" x="{lw/2}" y="32" font-size="16" font-weight="700" fill="{TEXT_PRI}" text-anchor="middle">Pedro está aberto a oportunidades em tecnologia</text>

  <!-- LEFT: Blurbs Window -->
  <g transform="translate(0, 68)">
    <rect x="0.5" y="0.5" width="{lw-1}" height="240" fill="{BG_CARD}" stroke="{BORDER}"/>
    <rect x="1" y="1" width="{lw-2}" height="32" fill="url(#silver)"/>
    <line x1="1" y1="33" x2="{lw-1}" y2="33" stroke="#000000" stroke-opacity="0.5"/>
    <text class="b" x="14" y="22" font-size="14.5" font-weight="700" fill="#060606">Sobre Pedro</text>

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
    <text class="b" x="14" y="22" font-size="14.5" font-weight="700" fill="#060606">Detalhes</text>
    {detail_rows(40, details, 32)}
  </g>

  <!-- LEFT: Stacks & Interests Window -->
  <g transform="translate(0, 548)">
    <rect x="0.5" y="0.5" width="{lw-1}" height="208" fill="{BG_CARD}" stroke="{BORDER}"/>
    <rect x="1" y="1" width="{lw-2}" height="32" fill="url(#silver)"/>
    <line x1="1" y1="33" x2="{lw-1}" y2="33" stroke="#000000" stroke-opacity="0.5"/>
    <text class="b" x="14" y="22" font-size="14.5" font-weight="700" fill="#060606">Stacks &amp; Interesses</text>
    {detail_rows(40, interests, 32)}
  </g>

  <!-- RIGHT: Portrait / Artwork Card -->
  <g transform="translate({rx}, 0)">
    <rect x="0.5" y="0.5" width="{rw-1}" height="755" fill="{BG_CARD}" stroke="{BORDER}"/>
    <rect x="1" y="1" width="{rw-2}" height="32" fill="url(#silver)"/>
    <line x1="1" y1="33" x2="{rw-1}" y2="33" stroke="#000000" stroke-opacity="0.5"/>
    <text class="b" x="14" y="22" font-size="14.5" font-weight="700" fill="#060606">Pedro Moreira</text>

    <!-- Dithered 1-bit monochrome frame -->
    <rect x="16" y="48" width="438" height="438" fill="#181818" stroke="#ececec" stroke-width="2"/>
    <image x="18" y="50" width="434" height="434" href="data:image/png;base64,{artwork_b64}" style="image-rendering: pixelated; image-rendering: crisp-edges;"/>

    <!-- Metadata below artwork -->
    <text class="b" x="20" y="528" font-size="18" font-weight="700" fill="{TEXT_PRI}">Engenharia de Software</text>
    <text class="b" x="20" y="554" font-size="14" fill="{TEXT_SEC}">Cibersegurança &amp; Dados</text>
    <text class="b" x="20" y="576" font-size="14" fill="{TEXT_MUTED}">Brasil</text>

    <!-- Online badge -->
    <rect x="20" y="596" width="144" height="30" rx="2" fill="#0e1e1c" stroke="{ONLINE}" stroke-opacity="0.45"/>
    <circle cx="36" cy="611" r="4.5" fill="{ONLINE}" class="pulse"/>
    <text class="b" x="50" y="616" font-size="13.5" font-weight="700" fill="{ONLINE}">Online agora!</text>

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
        f'<text class="m" x="{w-14}" y="25" font-size="12" fill="#2a2a2a" text-anchor="end">{escape(right_hint)}</text>'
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
  <text class="b" x="14" y="26" font-size="16" fill="#060606" font-weight="700">{escape(title)}</text>
  {right_el}
</svg>'''


def pixel_grid(pattern: list[str], x0: int, y0: int, cell: int = 4, color: str = ACCENT) -> str:
    rects = []
    for r, row in enumerate(pattern):
        for c, ch in enumerate(row):
            if ch == "#":
                rects.append(f'<rect x="{x0 + c*cell}" y="{y0 + r*cell}" width="{cell}" height="{cell}" fill="{color}"/>')
    return "".join(rects)


def build_contact_btn(label: str, pattern: list[str], delay: str) -> str:
    w, h = 296, 66
    icon = pixel_grid(pattern, 18, 19, cell=4, color=ACCENT)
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
  <rect x="1" y="1" width="4" height="{h-2}" fill="{ACCENT}"/>
  <text class="m" x="24" y="34" font-size="17" font-weight="700" fill="{TEXT_PRI}">{escape(name)}</text>
  <text class="b" x="24" y="60" font-size="13.5" fill="{TEXT_SEC}">{escape(desc)}</text>
  <text class="m" x="{w-64}" y="47" font-size="12.5" fill="{TEXT_MUTED}" text-anchor="end">{escape(stack)}</text>
  <text class="m" x="{w-24}" y="48" font-size="18" font-weight="700" fill="{ACCENT}" text-anchor="end">→</text>
</svg>'''


def build_footer() -> str:
    w, h = 1200, 210
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Vamos construir algo. Contato: pedromoreiralonga999@gmail.com">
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
  </defs>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="6" fill="#0d0d0d" stroke="{BORDER}"/>
  <text class="s" x="48" y="84" font-size="44" fill="#f4f6f8">Vamos construir algo.</text>
  <rect class="blink" x="478" y="48" width="6" height="40" fill="{ACCENT}"/>
  <text class="m" x="48" y="130" font-size="17" fill="{TEXT_PRI}" font-weight="700">pedromoreiralonga999@gmail.com  →</text>
  <line x1="48" y1="158" x2="{w-48}" y2="158" stroke="{BORDER_DIM}"/>
  <text class="m" x="48" y="186" font-size="12.5" fill="{TEXT_MUTED}">Pedro Moreira de Souza  ·  Engenharia de Software  ·  github.com/PedroM-K</text>
  <text class="m" x="{w-48}" y="186" font-size="12.5" fill="{TEXT_MUTED}" text-anchor="end">© 2026</text>
</svg>'''


def encode_avatar_png_b64(img_path: Path, size: int = 434) -> str:
    """Encodes the avatar image cleanly at display size for embedding in profile.svg."""
    img = ImageOps.fit(Image.open(img_path).convert("RGB"), (size, size), method=Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def main() -> None:
    parser = argparse.ArgumentParser(description="Gera os SVGs do perfil GitHub PedroM-K.")
    parser.add_argument("--photo", type=Path, default=None, help="Foto opcional para o card de perfil.")
    parser.add_argument("--dither", action="store_true", help="Aplica dithering 1-bit monocromático na foto.")
    args = parser.parse_args()

    default_avatar = ASSETS / "avatar.png"
    target_photo = args.photo if (args.photo and args.photo.exists()) else (default_avatar if default_avatar.exists() else None)

    if target_photo and args.dither:
        artwork_b64 = bayer_dither_to_png_b64(Image.open(target_photo), size=128, is_photo=True)
        print(f"Usando imagem (dither 1-bit): {target_photo}")
    elif target_photo:
        artwork_b64 = encode_avatar_png_b64(target_photo, size=434)
        print(f"Usando avatar colorido: {target_photo}")
    else:
        artwork_b64 = render_icosahedron_artwork(size=128)

    # 7x7 pixel art icons (crisp 4px grid = 28x28)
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
        "footer.svg": build_footer(),
    }

    # Remove old unused SVGs from previous version
    for old in ASSETS.glob("*.svg"):
        if old.name not in files:
            old.unlink()

    for name, content in files.items():
        (ASSETS / name).write_text(content, encoding="utf-8", newline="\n")
        print(f"Gerado: assets/{name}")


if __name__ == "__main__":
    main()
