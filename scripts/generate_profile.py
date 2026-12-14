"""
Gerador de assets SVG (Cyber / Security HUD) para o perfil GitHub de Pedro Moreira de Souza.
Execute `python scripts/generate_profile.py` para regenerar todos os SVGs em `assets/`.
"""

from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

# Design Tokens — Cyber / Security HUD
BG_DEEP = "#080c12"
BG_PANEL = "#0d131d"
BG_INSET = "#090e16"
BORDER = "#1e2d3d"
BORDER_HI = "#2a4158"
CYAN = "#22d3ee"
EMERALD = "#10b981"
AMBER = "#f59e0b"
VIOLET = "#a78bfa"
SKY = "#38bdf8"
ROSE = "#fb7185"
TEXT_PRI = "#eef4fa"
TEXT_SEC = "#94a3b8"
TEXT_MUTED = "#64748b"

FONT_SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, Helvetica, Arial, sans-serif"
FONT_MONO = "'JetBrains Mono', 'Cascadia Code', Consolas, 'Liberation Mono', 'Courier New', monospace"


def hud_corners(w: int, h: int, color: str = CYAN, size: int = 12, inset: int = 1) -> str:
    x0, y0 = inset, inset
    x1, y1 = w - inset, h - inset
    s = size
    return (
        f'<g fill="none" stroke="{color}" stroke-width="1.6" stroke-linecap="square" opacity="0.85">'
        f'<path d="M{x0} {y0+s} L{x0} {y0} L{x0+s} {y0}"/>'
        f'<path d="M{x1-s} {y0} L{x1} {y0} L{x1} {y0+s}"/>'
        f'<path d="M{x0} {y1-s} L{x0} {y1} L{x0+s} {y1}"/>'
        f'<path d="M{x1-s} {y1} L{x1} {y1} L{x1} {y1-s}"/>'
        f"</g>"
    )


def build_banner() -> str:
    w, h = 1200, 310
    traces_left = [
        ("M0 92 L120 92 L162 134 L276 134", 5.2, "-1.1s", CYAN),
        ("M0 156 L88 156 L124 192 L248 192", 6.4, "-3.2s", EMERALD),
        ("M0 218 L142 218 L178 182 L222 182", 4.8, "-2.0s", CYAN),
    ]
    traces_right = [
        ("M1200 92 L1080 92 L1038 134 L924 134", 5.6, "-0.8s", CYAN),
        ("M1200 156 L1112 156 L1076 192 L952 192", 6.1, "-4.0s", EMERALD),
        ("M1200 218 L1058 218 L1022 182 L978 182", 4.9, "-1.7s", CYAN),
    ]
    traces_svg = []
    for path, dur, begin, col in traces_left + traces_right:
        end_pt = path.split("L")[-1].strip().split()
        ex, ey = end_pt[0], end_pt[1]
        traces_svg.append(
            f'<path d="{path}" fill="none" stroke="{col}" stroke-opacity="0.22" stroke-width="1.5"/>'
            f'<circle cx="{ex}" cy="{ey}" r="3" fill="{col}" fill-opacity="0.45"/>'
            f'<circle r="2.8" fill="{col}" filter="url(#glow)">'
            f'<animateMotion dur="{dur}s" begin="{begin}" repeatCount="indefinite" path="{path}"/>'
            f"</circle>"
        )

    marquee_text = (
        "CIBERSEGURANÇA &amp; ANÁLISE ESTÁTICA   +   "
        "ENGENHARIA DE SOFTWARE   +   "
        "PYTHON · TYPESCRIPT · REACT · JAVA · SUPABASE · DOCKER   +   "
        "ABERTO A OPORTUNIDADES EM TECH   +   "
        "MALWARE TRIAGE · CÓDICE DO AVENTUREIRO · MUSIC DISCORD   +   "
    )
    marquee_full = marquee_text * 2

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Pedro Moreira de Souza — Engenharia de Software, Cibersegurança e Desenvolvimento Full-Stack">
  <title>Pedro Moreira de Souza — Engenharia de Software &amp; Cibersegurança</title>
  <defs>
    <style>
      .sans {{ font-family: {FONT_SANS}; }}
      .mono {{ font-family: {FONT_MONO}; }}
      text {{ white-space: pre; }}
      .pulse {{ animation: pulse 2.4s ease-in-out infinite; }}
      .marquee {{ animation: marquee 28s linear infinite; }}
      .sheen {{ animation: sheen 5.5s ease-in-out infinite; }}
      @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.25; }} }}
      @keyframes marquee {{ 0% {{ transform: translateX(0); }} 100% {{ transform: translateX(-1640px); }} }}
      @keyframes sheen {{ 0%, 60% {{ transform: translateX(-420px); }} 100% {{ transform: translateX(1100px); }} }}
      @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
    </style>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#070b11"/>
      <stop offset="50%" stop-color="#0c1320"/>
      <stop offset="100%" stop-color="#080d14"/>
    </linearGradient>
    <radialGradient id="halo" cx="50%" cy="46%" r="48%">
      <stop offset="0%" stop-color="{CYAN}" stop-opacity="0.14"/>
      <stop offset="55%" stop-color="{EMERALD}" stop-opacity="0.04"/>
      <stop offset="100%" stop-color="{BG_DEEP}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="titleGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="55%" stop-color="#d8f6ff"/>
      <stop offset="100%" stop-color="{CYAN}"/>
    </linearGradient>
    <linearGradient id="sheenGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="50%" stop-color="#ffffff" stop-opacity="0.38"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M 32 0 L 0 0 0 32" fill="none" stroke="#182636" stroke-width="0.8" stroke-opacity="0.45"/>
    </pattern>
    <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="#000000" fill-opacity="0.22"/>
    </pattern>
    <filter id="glow" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="2.5" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <clipPath id="clipAll"><rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="10"/></clipPath>
    <clipPath id="clipMarquee"><rect x="20" y="268" width="{w-40}" height="42"/></clipPath>
    <clipPath id="clipTitle"><rect x="260" y="88" width="680" height="86"/></clipPath>
  </defs>

  <g clip-path="url(#clipAll)">
    <rect width="{w}" height="{h}" fill="url(#bg)"/>
    <rect width="{w}" height="{h}" fill="url(#grid)"/>
    <rect width="{w}" height="{h}" fill="url(#halo)"/>
    <rect width="{w}" height="{h}" fill="url(#scan)"/>

    <!-- Top telemetry strip -->
    <rect x="0" y="0" width="{w}" height="38" fill="#0a1019" fill-opacity="0.92"/>
    <line x1="0" y1="38" x2="{w}" y2="38" stroke="{BORDER}" stroke-width="1"/>
    <circle cx="28" cy="19" r="4.5" fill="{EMERALD}" class="pulse"/>
    <text class="mono" x="44" y="23.5" font-size="12.5" fill="{EMERALD}" letter-spacing="1.4">SYS.ONLINE // PEDROM-K</text>
    <text class="mono" x="{w-24}" y="23.5" font-size="12" fill="{TEXT_MUTED}" text-anchor="end" letter-spacing="1.2">ENGENHARIA DE SOFTWARE · CIBERSEGURANÇA · BR</text>

    <!-- Circuit traces & animated packets -->
    {"".join(traces_svg)}

    <!-- Center hero title -->
    <text class="mono" x="600" y="90" font-size="12.5" fill="{CYAN}" text-anchor="middle" letter-spacing="3.5" opacity="0.9">PORTFÓLIO &amp; LABORATÓRIO TÉCNICO</text>
    <g clip-path="url(#clipTitle)">
      <text class="sans" x="600" y="154" font-size="62" font-weight="800" fill="url(#titleGrad)" text-anchor="middle" letter-spacing="5">PEDRO MOREIRA</text>
      <g transform="skewX(-20)">
        <rect class="sheen" x="260" y="92" width="140" height="78" fill="url(#sheenGrad)"/>
      </g>
    </g>

    <!-- Subtitle -->
    <text class="sans" x="600" y="194" font-size="17" fill="{TEXT_SEC}" text-anchor="middle">Construindo ferramentas de cibersegurança, aplicações web e sistemas interativos do zero</text>

    <!-- Status chips -->
    <g transform="translate(332, 214)">
      <rect x="0" y="0" width="166" height="28" rx="4" fill="#0d1b26" stroke="{CYAN}" stroke-opacity="0.45"/>
      <text class="mono" x="83" y="18.5" font-size="11.5" fill="{CYAN}" text-anchor="middle">CIBERSEGURANÇA</text>
      <rect x="180" y="0" width="168" height="28" rx="4" fill="#0d1f1a" stroke="{EMERALD}" stroke-opacity="0.45"/>
      <text class="mono" x="264" y="18.5" font-size="11.5" fill="{EMERALD}" text-anchor="middle">FULL-STACK DEV</text>
      <rect x="362" y="0" width="174" height="28" rx="4" fill="#171326" stroke="{VIOLET}" stroke-opacity="0.45"/>
      <text class="mono" x="449" y="18.5" font-size="11.5" fill="{VIOLET}" text-anchor="middle">SISTEMAS DE RPG</text>
    </g>

    <!-- Bottom marquee bar -->
    <rect x="0" y="268" width="{w}" height="42" fill="#090e16"/>
    <line x1="0" y1="268" x2="{w}" y2="268" stroke="{BORDER_HI}" stroke-width="1"/>
    <g clip-path="url(#clipMarquee)">
      <g class="marquee">
        <text class="mono" x="24" y="294" font-size="13" fill="{TEXT_SEC}" letter-spacing="0.8">{marquee_full}</text>
      </g>
    </g>
  </g>

  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="10" fill="none" stroke="{BORDER_HI}"/>
  {hud_corners(w, h, CYAN, 14, 1)}
</svg>'''


def build_profile() -> str:
    w, h = 1200, 266
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Sobre Pedro Moreira de Souza: estudante de Engenharia de Software focado em cibersegurança, análise estática de arquivos e desenvolvimento web.">
  <title>Sobre Mim — Pedro Moreira de Souza</title>
  <defs>
    <style>
      .sans {{ font-family: {FONT_SANS}; }}
      .mono {{ font-family: {FONT_MONO}; }}
      text {{ white-space: pre; }}
      .pulse {{ animation: pulse 2.2s ease-in-out infinite; }}
      @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.3; }} }}
      @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
    </style>
  </defs>

  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="10" fill="{BG_PANEL}" stroke="{BORDER}"/>
  {hud_corners(w, h, CYAN, 12, 1)}

  <!-- Left: About Me -->
  <text class="mono" x="34" y="38" font-size="12.5" fill="{CYAN}" letter-spacing="1.8">// SOBRE MIM</text>
  <line x1="34" y1="50" x2="670" y2="50" stroke="{BORDER}" stroke-width="1"/>

  <text class="sans" x="34" y="84" font-size="16" fill="{TEXT_PRI}" font-weight="600">Olá! Sou o Pedro, estudante de Engenharia de Software em busca da</text>
  <text class="sans" x="34" y="108" font-size="16" fill="{TEXT_PRI}" font-weight="600">minha primeira oportunidade na área de tecnologia.</text>

  <text class="sans" x="34" y="144" font-size="14.5" fill="{TEXT_SEC}">Aprendo melhor construindo projetos práticos — de ferramentas de triagem</text>
  <text class="sans" x="34" y="166" font-size="14.5" fill="{TEXT_SEC}">estática de malware e análise de arquivos até aplicações web em tempo real</text>
  <text class="sans" x="34" y="188" font-size="14.5" fill="{TEXT_SEC}">e sistemas interativos de RPG criados para jogar com meus amigos.</text>

  <text class="sans" x="34" y="226" font-size="14" fill="{TEXT_MUTED}">Foco em entender como sistemas funcionam por baixo dos panos e entregar</text>
  <text class="sans" x="34" y="246" font-size="14" fill="{TEXT_MUTED}">software limpo, seguro e bem estruturado.</text>

  <!-- Right: Telemetry box -->
  <rect x="704" y="22" width="466" height="222" rx="8" fill="{BG_INSET}" stroke="{BORDER}"/>
  <rect x="704" y="22" width="466" height="32" rx="8" fill="#111a27"/>
  <rect x="704" y="42" width="466" height="12" fill="#111a27"/>
  <line x1="704" y1="54" x2="1170" y2="54" stroke="{BORDER}"/>
  <circle cx="724" cy="38" r="4" fill="{EMERALD}" class="pulse"/>
  <text class="mono" x="738" y="42.5" font-size="12" fill="{TEXT_PRI}" letter-spacing="1.4">TELEMETRIA // PERFIL</text>

  <g class="mono" font-size="13">
    <text x="724" y="84" fill="{TEXT_MUTED}">STATUS</text>
    <text x="826" y="84" fill="{EMERALD}" font-weight="600">● Aberto a oportunidades</text>
    <line x1="724" y1="97" x2="1150" y2="97" stroke="{BORDER}" stroke-opacity="0.55"/>

    <text x="724" y="120" fill="{TEXT_MUTED}">CURSO</text>
    <text x="826" y="120" fill="{TEXT_PRI}">Engenharia de Software</text>
    <line x1="724" y1="133" x2="1150" y2="133" stroke="{BORDER}" stroke-opacity="0.55"/>

    <text x="724" y="156" fill="{TEXT_MUTED}">FOCO</text>
    <text x="826" y="156" fill="{CYAN}">Cibersegurança &amp; Full-Stack</text>
    <line x1="724" y1="169" x2="1150" y2="169" stroke="{BORDER}" stroke-opacity="0.55"/>

    <text x="724" y="192" fill="{TEXT_MUTED}">STACK</text>
    <text x="826" y="192" fill="{TEXT_PRI}">Python · TS · React · Java</text>
    <line x1="724" y1="205" x2="1150" y2="205" stroke="{BORDER}" stroke-opacity="0.55"/>

    <text x="724" y="228" fill="{TEXT_MUTED}">AUTOR</text>
    <text x="826" y="228" fill="{TEXT_SEC}">Pedro Moreira de Souza</text>
  </g>
</svg>'''


def build_section_bar(index: str, title: str, right_text: str, accent: str = CYAN) -> str:
    w, h = 1200, 44
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(title)}">
  <title>{escape(title)}</title>
  <defs>
    <style>
      .mono {{ font-family: {FONT_MONO}; }}
      text {{ white-space: pre; }}
    </style>
  </defs>
  <rect x="0.5" y="4.5" width="{w-1}" height="35" rx="6" fill="#0b111a" stroke="{BORDER}"/>
  <rect x="1" y="5" width="4" height="34" rx="2" fill="{accent}"/>
  <text class="mono" x="22" y="27" font-size="13.5" fill="{accent}" font-weight="700" letter-spacing="1.6">{escape(index)} //</text>
  <text class="mono" x="78" y="27" font-size="13.5" fill="{TEXT_PRI}" font-weight="700" letter-spacing="1.6">{escape(title)}</text>
  <text class="mono" x="{w-20}" y="26.5" font-size="11.5" fill="{TEXT_MUTED}" text-anchor="end" letter-spacing="1.1">{escape(right_text)}</text>
</svg>'''


def build_contact_btn(label: str, sub: str, accent: str, icon_svg: str, delay: str) -> str:
    w, h = 292, 74
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(label)}: {escape(sub)}">
  <title>{escape(label)}</title>
  <defs>
    <style>
      .sans {{ font-family: {FONT_SANS}; }}
      .mono {{ font-family: {FONT_MONO}; }}
      text {{ white-space: pre; }}
      .hop {{ animation: hop 4.8s ease-in-out infinite; }}
      @keyframes hop {{ 0%, 14%, 100% {{ transform: translateY(0); }} 7% {{ transform: translateY(-4px); }} }}
      @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
    </style>
  </defs>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="8" fill="{BG_PANEL}" stroke="{BORDER}"/>
  <rect x="1" y="1" width="3.5" height="{h-2}" rx="2" fill="{accent}" opacity="0.9"/>
  <rect x="18" y="17" width="40" height="40" rx="8" fill="{BG_INSET}" stroke="{accent}" stroke-opacity="0.4"/>
  <g class="hop" style="animation-delay:{delay}">
    {icon_svg}
  </g>
  <text class="sans" x="72" y="34" font-size="15.5" font-weight="700" fill="{TEXT_PRI}">{escape(label)}</text>
  <text class="mono" x="72" y="53" font-size="11.5" fill="{TEXT_MUTED}">{escape(sub)}</text>
</svg>'''


def build_arsenal() -> str:
    w, h = 1200, 224
    items = [
        ("PY", "Python", "Análise estática, FastAPI & CLI", CYAN),
        ("TS", "TypeScript", "Full-stack tipado & bots", SKY),
        ("RX", "React + Vite", "Interfaces reativas & UI", CYAN),
        ("JV", "Java / Spring", "APIs REST & Spring Boot", AMBER),
        ("ND", "Node.js", "Back-end, Express & WS", EMERALD),
        ("PG", "PostgreSQL", "Supabase, Auth & Realtime", EMERALD),
        ("DK", "Docker & Git", "Containers & versionamento", SKY),
        ("YR", "Segurança", "YARA-X, análise PE & triagem", ROSE),
    ]
    cards = []
    card_w, card_h = 276, 90
    gap_x, gap_y = 18, 16
    start_x, start_y = 21, 18
    for idx, (code, name, desc, color) in enumerate(items):
        col = idx % 4
        row = idx // 4
        x = start_x + col * (card_w + gap_x)
        y = start_y + row * (card_h + gap_y)
        cards.append(
            f'<g transform="translate({x}, {y})">'
            f'<rect x="0.5" y="0.5" width="{card_w-1}" height="{card_h-1}" rx="8" fill="{BG_INSET}" stroke="{BORDER}"/>'
            f'<rect x="14" y="18" width="42" height="42" rx="7" fill="{BG_PANEL}" stroke="{color}" stroke-opacity="0.55"/>'
            f'<text class="mono" x="35" y="44" font-size="14" font-weight="700" fill="{color}" text-anchor="middle">{code}</text>'
            f'<text class="sans" x="68" y="37" font-size="15.5" font-weight="700" fill="{TEXT_PRI}">{escape(name)}</text>'
            f'<text class="sans" x="68" y="57" font-size="12" fill="{TEXT_SEC}">{escape(desc)}</text>'
            f'<rect x="14" y="74" width="248" height="2.5" rx="1.2" fill="#131e2c"/>'
            f'<rect x="14" y="74" width="88" height="2.5" rx="1.2" fill="{color}" opacity="0.75"/>'
            f"</g>"
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Arsenal Técnico: Python, TypeScript, React, Java Spring, Node.js, PostgreSQL Supabase, Docker Git e Cibersegurança YARA-X">
  <title>Arsenal Técnico — Pedro Moreira</title>
  <defs>
    <style>
      .sans {{ font-family: {FONT_SANS}; }}
      .mono {{ font-family: {FONT_MONO}; }}
      text {{ white-space: pre; }}
    </style>
  </defs>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="10" fill="{BG_PANEL}" stroke="{BORDER}"/>
  {hud_corners(w, h, EMERALD, 12, 1)}
  {"".join(cards)}
</svg>'''


def build_project_card(
    tag: str,
    title: str,
    desc: str,
    pills: list[str],
    accent: str,
) -> str:
    w, h = 1200, 124
    pills_svg = []
    px = 28
    for p in pills:
        pw = max(66, len(p) * 8 + 22)
        pills_svg.append(
            f'<rect x="{px}" y="82" width="{pw}" height="24" rx="4" fill="{BG_INSET}" stroke="{accent}" stroke-opacity="0.4"/>'
            f'<text class="mono" x="{px + pw/2}" y="98" font-size="11.5" fill="{TEXT_SEC}" text-anchor="middle">{escape(p)}</text>'
        )
        px += pw + 10

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(title)}: {escape(desc)}">
  <title>{escape(title)}</title>
  <defs>
    <style>
      .sans {{ font-family: {FONT_SANS}; }}
      .mono {{ font-family: {FONT_MONO}; }}
      text {{ white-space: pre; }}
    </style>
  </defs>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="9" fill="{BG_PANEL}" stroke="{BORDER}"/>
  <rect x="1" y="1" width="5" height="{h-2}" rx="2.5" fill="{accent}"/>

  <!-- Tag + Title -->
  <rect x="28" y="18" width="76" height="22" rx="4" fill="{BG_INSET}" stroke="{accent}" stroke-opacity="0.55"/>
  <text class="mono" x="66" y="33" font-size="11.5" font-weight="700" fill="{accent}" text-anchor="middle">{escape(tag)}</text>
  <text class="sans" x="118" y="35" font-size="20" font-weight="700" fill="{TEXT_PRI}">{escape(title)}</text>

  <!-- Description -->
  <text class="sans" x="28" y="65" font-size="14.5" fill="{TEXT_SEC}">{escape(desc)}</text>

  <!-- Tech pills -->
  {"".join(pills_svg)}

  <!-- Right CTA -->
  <rect x="1048" y="41" width="124" height="42" rx="6" fill="{BG_INSET}" stroke="{accent}" stroke-opacity="0.55"/>
  <text class="mono" x="1110" y="66.5" font-size="12.5" font-weight="700" fill="{accent}" text-anchor="middle">ABRIR REPO →</text>
</svg>'''


def build_footer() -> str:
    w, h = 1200, 92
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Vamos construir algo juntos? Entre em contato: pedromoreiralonga999@gmail.com">
  <title>Contato — Pedro Moreira de Souza</title>
  <defs>
    <style>
      .sans {{ font-family: {FONT_SANS}; }}
      .mono {{ font-family: {FONT_MONO}; }}
      text {{ white-space: pre; }}
      .blink {{ animation: blink 1.1s steps(1) infinite; }}
      @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
      @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
    </style>
  </defs>
  <rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="10" fill="#090e16" stroke="{BORDER_HI}"/>
  {hud_corners(w, h, CYAN, 12, 1)}

  <text class="mono" x="34" y="38" font-size="15.5" font-weight="700" fill="{TEXT_PRI}" letter-spacing="1.2">&gt; VAMOS CONSTRUIR ALGO JUNTOS?<tspan class="blink" fill="{CYAN}">_</tspan></text>
  <text class="mono" x="34" y="64" font-size="13.5" fill="{CYAN}">pedromoreiralonga999@gmail.com</text>

  <text class="mono" x="{w-34}" y="42" font-size="12" fill="{TEXT_SEC}" text-anchor="end">github.com/PedroM-K</text>
  <text class="mono" x="{w-34}" y="64" font-size="11.5" fill="{TEXT_MUTED}" text-anchor="end">© 2026 Pedro Moreira de Souza</text>
</svg>'''


def main() -> None:
    files: dict[str, str] = {
        "banner.svg": build_banner(),
        "profile.svg": build_profile(),
        "bar-contact.svg": build_section_bar("01", "CONTATO & LINKS", "CANAL DIRETO", CYAN),
        "contact-1.svg": build_contact_btn(
            "E-mail",
            "pedromoreiralonga999",
            CYAN,
            f'<rect x="28" y="29" width="20" height="14" rx="2" fill="none" stroke="{CYAN}" stroke-width="1.8"/>'
            f'<path d="M29 31 L38 38 L47 31" fill="none" stroke="{CYAN}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
            "0.0s",
        ),
        "contact-2.svg": build_contact_btn(
            "LinkedIn",
            "/in/pedro-moreira",
            SKY,
            f'<rect x="28" y="27" width="20" height="20" rx="3" fill="none" stroke="{SKY}" stroke-width="1.8"/>'
            f'<text class="sans" x="38" y="42" font-size="12" font-weight="800" fill="{SKY}" text-anchor="middle">in</text>',
            "0.4s",
        ),
        "contact-3.svg": build_contact_btn(
            "Repositórios",
            "Projetos autorais",
            EMERALD,
            f'<path d="M32 31 L27 37 L32 43 M44 31 L49 37 L44 43 M40 29 L36 45" fill="none" stroke="{EMERALD}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>',
            "0.8s",
        ),
        "contact-4.svg": build_contact_btn(
            "Favoritos",
            "Stars no GitHub",
            AMBER,
            f'<polygon points="38,27 41,33.5 48,34.4 42.8,39.2 44.2,46 38,42.6 31.8,46 33.2,39.2 28,34.4 35,33.5" fill="none" stroke="{AMBER}" stroke-width="1.7" stroke-linejoin="round"/>',
            "1.2s",
        ),
        "bar-arsenal.svg": build_section_bar("02", "ARSENAL TÉCNICO", "STACKS & FERRAMENTAS", EMERALD),
        "arsenal.svg": build_arsenal(),
        "bar-projects.svg": build_section_bar("03", "PROJETOS EM DESTAQUE", "CLIQUE PARA ABRIR O REPOSITÓRIO", AMBER),
        "proj-malware-triage.svg": build_project_card(
            "SEC-01",
            "malware-triage",
            "Workstation de triagem estática de malware e análise binária (PE, ZIP/JAR, scripts e regras YARA-X).",
            ["Python", "FastAPI", "YARA-X", "Docker"],
            AMBER,
        ),
        "proj-codice-online.svg": build_project_card(
            "WEB-02",
            "codice-do-aventureiro-online",
            "Grimório e ficha digital interativa em tempo real para D&D 5.5e (SRD 5.2) com modo Mestre e Jogadores.",
            ["TypeScript", "React", "Supabase", "Tailwind"],
            CYAN,
        ),
        "proj-music-discord.svg": build_project_card(
            "BOT-03",
            "music-discord",
            "Bot de música para Discord com painel web em tempo real, reprodução de trechos exatos e persistência.",
            ["TypeScript", "Discord.js", "WebSockets", "Supabase"],
            EMERALD,
        ),
        "proj-shadowrun-cloud.svg": build_project_card(
            "APP-04",
            "Shadowrun-Anarchy-Cloud",
            "Gerenciador de fichas de Shadowrun: Anarchy com contas na nuvem, campanhas por convite e app desktop.",
            ["JavaScript", "Electron", "Supabase", "PWA"],
            VIOLET,
        ),
        "footer.svg": build_footer(),
    }

    for name, content in files.items():
        (ASSETS / name).write_text(content, encoding="utf-8", newline="\n")
        print(f"Gerado: assets/{name}")


if __name__ == "__main__":
    main()
