"""Cenário e adereços do vídeo longo 'mudanca' (1920x1080): casa nova com caixas, luz dourada e fios de luzes."""
import math

from mochi_longo import FONT, H, INK, W, clamp, ease, lerp

LINE = "#5A3420"
WALL_Y = 740          # linha do rodapé
FLOOR = 915           # onde assentam os pés
CARD = ["#DCA86A", "#CE975A", "#E6B87C", "#C99055"]


def mix(c1, c2, u):
    u = clamp(u)
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{int(a[k] + (b[k] - a[k]) * u):02X}" for k in range(3))


def tri(tod, c0, c1, c2):
    """tod: 0 tarde dourada, 1 pôr do sol, 2 noite."""
    return mix(c0, c1, tod) if tod <= 1 else mix(c1, c2, tod - 1)


# ---------- sala ----------
def window(t, tod):
    x, y, w, h = 640, 190, 520, 420
    out = (f'<defs><linearGradient id="mu_ceu" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{tri(tod, "#8FC9EC", "#6E65A8", "#111838")}"/>'
           f'<stop offset="1" stop-color="{tri(tod, "#FFE2A0", "#FF9A66", "#35407A")}"/></linearGradient>'
           f'<clipPath id="mu_vid"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14"/></clipPath></defs>'
           f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="url(#mu_ceu)"/><g clip-path="url(#mu_vid)">')
    sy = 320 + 330 * clamp(tod / 1.25)
    if tod < 1.3:
        col = tri(tod, "#FFF0A8", "#FF8A4C", "#FF8A4C")
        out += f'<circle cx="1050" cy="{sy:.0f}" r="95" fill="{col}" opacity="0.22"/><circle cx="1050" cy="{sy:.0f}" r="52" fill="{col}"/>'
    night = clamp(tod - 1.2) / 0.8
    if night > 0:
        for i in range(34):
            sx_, sy_ = x + (i * 167) % w, y + (i * 97) % 270
            tw = 0.55 + 0.45 * math.sin(t * 2.2 + i * 1.7)
            out += f'<circle cx="{sx_}" cy="{sy_}" r="{2 + i % 3}" fill="#FFF7D0" opacity="{min(night, 1) * tw:.2f}"/>'
        my = lerp(520, 290, ease(min(night, 1)))
        out += (f'<circle cx="780" cy="{my:.0f}" r="76" fill="#FFF3C4" opacity="{0.18 * min(night, 1):.2f}"/>'
                f'<path d="M780 {my - 44:.0f} A44 44 0 1 0 822 {my + 14:.0f} A36 36 0 0 1 780 {my - 44:.0f} Z" fill="#FFF3C4" opacity="{min(night * 2, 1):.2f}"/>')
    if tod < 1.4:
        for i, (cx, cy, s) in enumerate(((720, 270, 1.0), (980, 235, 0.7))):
            dx = (t * (7 + 3 * i)) % 160 - 60
            col = tri(tod, "#FFFFFF", "#FFC4B0", "#8088B8")
            out += (f'<g transform="translate({cx + dx:.0f},{cy}) scale({s})" opacity="0.9"><ellipse rx="70" ry="22" fill="{col}"/>'
                    f'<circle cx="-18" cy="-14" r="28" fill="{col}"/><circle cx="24" cy="-10" r="22" fill="{col}"/></g>')
    # copas das árvores
    tc = tri(tod, "#86B873", "#6B6E62", "#1D2B3C")
    tc2 = tri(tod, "#6FA462", "#55584F", "#162231")
    for cx, cy, r in ((650, 585, 90), (770, 620, 100), (900, 640, 90), (1060, 610, 110), (1160, 575, 85)):
        sw = 4 * math.sin(t * 1.1 + cx)
        out += f'<circle cx="{cx + sw:.1f}" cy="{cy}" r="{r}" fill="{tc}"/>'
    for cx, cy, r in ((720, 650, 80), (990, 665, 95), (1140, 650, 70)):
        out += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{tc2}"/>'
    out += '</g>'
    frame = "#FFF8EA"
    out += (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="none" stroke="{LINE}" stroke-width="30"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="none" stroke="{frame}" stroke-width="18"/>'
            f'<path d="M{x + w / 2} {y} V{y + h} M{x} {y + h * 0.46:.0f} H{x + w}" stroke="{frame}" stroke-width="14"/>'
            f'<rect x="{x - 34}" y="{y + h + 8}" width="{w + 68}" height="30" rx="10" fill="{frame}" stroke="{LINE}" stroke-width="6"/>')
    # planta no parapeito (a que um dia há de ouvir o Mochi)
    sway = 3 * math.sin(t * 1.4)
    out += (f'<g transform="translate(1100,{y + h + 8})"><g transform="rotate({sway:.1f})">'
            f'<path d="M0 -50 Q-46 -66 -50 -110 Q-10 -104 0 -60 Q6 -116 40 -128 Q50 -84 8 -54 Q38 -76 62 -70 Q46 -40 6 -46 Z" fill="#6DA85C" stroke="{LINE}" stroke-width="4" stroke-linejoin="round"/></g>'
            f'<path d="M-34 -52 H34 L26 0 H-26 Z" fill="#D9774E" stroke="{LINE}" stroke-width="5" stroke-linejoin="round"/></g>')
    return out


def room(t, tod):
    """Parede, janela, porta e chão de madeira."""
    wall_a = tri(tod, "#FBE7C0", "#F0C39E", "#8D80A6")
    wall_b = tri(tod, "#F4D29C", "#D99B80", "#6A5F8C")
    fl_a = tri(tod, "#B87842", "#9C5C3E", "#5A4058")
    fl_b = tri(tod, "#D99A5C", "#BD7A50", "#755670")
    out = (f'<defs><linearGradient id="mu_par" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{wall_a}"/><stop offset="1" stop-color="{wall_b}"/></linearGradient>'
           f'<linearGradient id="mu_chao" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{fl_a}"/><stop offset="1" stop-color="{fl_b}"/></linearGradient></defs>'
           f'<rect width="{W}" height="{H}" fill="url(#mu_par)"/>')
    # riscas discretas e marcas de quadros que já lá não estão
    for i in range(14):
        out += f'<rect x="{40 + i * 142}" y="0" width="46" height="{WALL_Y}" fill="#FFFFFF" opacity="0.07"/>'
    out += ('<rect x="1330" y="250" width="190" height="140" rx="6" fill="#FFFFFF" opacity="0.17"/>'
            f'<circle cx="1425" cy="238" r="6" fill="{LINE}"/>'
            '<rect x="1560" y="300" width="110" height="110" rx="6" fill="#FFFFFF" opacity="0.14"/>'
            f'<circle cx="1615" cy="288" r="6" fill="{LINE}"/>')
    # porta
    door = tri(tod, "#E9F1EC", "#D8C4BC", "#8C86A8")
    out += (f'<rect x="90" y="230" width="300" height="{WALL_Y - 230}" rx="8" fill="#FFF8EA" stroke="{LINE}" stroke-width="6"/>'
            f'<rect x="112" y="252" width="256" height="{WALL_Y - 252}" rx="4" fill="{door}" stroke="{LINE}" stroke-width="5"/>'
            f'<rect x="142" y="286" width="196" height="170" rx="10" fill="none" stroke="{LINE}" stroke-width="4" opacity="0.55"/>'
            f'<rect x="142" y="490" width="196" height="214" rx="10" fill="none" stroke="{LINE}" stroke-width="4" opacity="0.55"/>'
            f'<circle cx="338" cy="478" r="13" fill="#F6C343" stroke="{LINE}" stroke-width="5"/>')
    out += window(t, tod)
    # tomada
    out += (f'<rect x="1795" y="640" width="52" height="52" rx="10" fill="#FFF8EA" stroke="{LINE}" stroke-width="5"/>'
            f'<circle cx="1812" cy="666" r="5" fill="{LINE}"/><circle cx="1830" cy="666" r="5" fill="{LINE}"/>')
    # rodapé e chão de madeira em perspetiva
    out += f'<rect x="0" y="{WALL_Y}" width="{W}" height="{H - WALL_Y}" fill="url(#mu_chao)"/>'
    ys = [WALL_Y, 772, 812, 862, 925, 1000, 1090]
    for r, (a, b) in enumerate(zip(ys, ys[1:])):
        out += f'<line x1="0" y1="{b}" x2="{W}" y2="{b}" stroke="#5A3420" stroke-width="3" opacity="0.32"/>'
        for k in range(7):
            xx = (k * 330 + r * 137) % 2100 - 60
            out += f'<line x1="{xx}" y1="{a}" x2="{xx + (xx - 960) * (b - a) / 900:.0f}" y2="{b}" stroke="#5A3420" stroke-width="3" opacity="0.28"/>'
    out += f'<rect x="-10" y="{WALL_Y - 22}" width="{W + 20}" height="26" fill="{tri(tod, "#FFF3DC", "#E9C7AE", "#8F82A8")}" stroke="{LINE}" stroke-width="4"/>'
    return out


def sunbeams(t, k):
    """Raios dourados da janela para o chão e pó a flutuar. k 0..1 = força."""
    if k <= 0.02:
        return ""
    out = (f'<defs><linearGradient id="mu_raio" x1="1" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE9A0" stop-opacity="0.75"/>'
           f'<stop offset="1" stop-color="#FFE9A0" stop-opacity="0"/></linearGradient></defs>'
           f'<polygon points="660,210 900,210 480,1000 60,1000" fill="url(#mu_raio)" opacity="{0.45 * k:.2f}"/>'
           f'<polygon points="930,220 1150,220 900,1060 520,1060" fill="url(#mu_raio)" opacity="{0.34 * k:.2f}"/>')
    for i in range(26):
        x = 220 + (i * 211) % 880 + 26 * math.sin(t * 0.5 + i)
        y = 260 + ((i * 137) + t * (9 + i % 5 * 3)) % 700
        out += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{2.5 + i % 3}" fill="#FFF6C8" opacity="{k * (0.45 + 0.4 * math.sin(t * 1.7 + i * 2)):.2f}"/>'
    return out


# ---------- fios de luzes ----------
SPANS = [((-30, 96), (610, 112), 96), ((610, 112), (1260, 62), 86), ((1260, 62), (1950, 112), 96)]
BULB_COLS = ["#FFD66B", "#FFB0A0", "#FFE9A8", "#A8E0C8"]


def _bulbs():
    out = []
    for (x0, y0), (x1, y1), sag in SPANS:
        for i in range(1, 9):
            u = i / 9
            out.append((lerp(x0, x1, u), lerp(y0, y1, u) + 4 * sag * u * (1 - u)))
    return out


BULBS = _bulbs()


def ambient(t, tod, lights=0.0):
    """Escurece a cena conforme a hora e desenha por cima o fio de luzes (apagado ou aceso)."""
    out = ""
    if tod > 0.55:
        if tod <= 1:
            col, op = "#7A2E4E", 0.10 * (tod - 0.55) / 0.45
        else:
            col, op = mix("#7A2E4E", "#101240", tod - 1), 0.10 + 0.30 * (tod - 1)
        op *= 1 - 0.42 * lights
        out += f'<rect width="{W}" height="{H}" fill="{col}" opacity="{op:.3f}"/>'
    if lights > 0.02:
        out += (f'<defs><radialGradient id="mu_quente" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#FFC65C" stop-opacity="0.30"/>'
                f'<stop offset="1" stop-color="#FFC65C" stop-opacity="0"/></radialGradient></defs>'
                f'<ellipse cx="960" cy="330" rx="1250" ry="620" fill="url(#mu_quente)" opacity="{lights:.2f}"/>')
    for (x0, y0), (x1, y1), sag in SPANS:
        out += f'<path d="M{x0} {y0} Q{(x0 + x1) / 2} {(y0 + y1) / 2 + 2 * sag} {x1} {y1}" fill="none" stroke="#3E3A2E" stroke-width="5"/>'
    n = len(BULBS)
    for i, (x, y) in enumerate(BULBS):
        k = clamp(lights * (n + 3) - i) if lights < 1 else 1.0
        col = BULB_COLS[i % 4]
        if k > 0.02:
            pul = 0.85 + 0.15 * math.sin(t * 2.3 + i * 1.9)
            for r, op in ((46, .07), (30, .13), (19, .24)):
                out += f'<circle cx="{x:.0f}" cy="{y + 20:.0f}" r="{r * pul:.1f}" fill="{col}" opacity="{op * k:.2f}"/>'
        body = mix("#B9B2A4", col, k)
        out += (f'<rect x="{x - 6:.0f}" y="{y - 2:.0f}" width="12" height="11" rx="3" fill="#3E3A2E"/>'
                f'<ellipse cx="{x:.0f}" cy="{y + 21:.0f}" rx="11" ry="15" fill="{body}" stroke="{LINE}" stroke-width="3"/>'
                f'<ellipse cx="{x - 3:.0f}" cy="{y + 16:.0f}" rx="3" ry="5" fill="#FFFFFF" opacity="{0.4 + 0.4 * k:.2f}"/>')
    return out


# ---------- caixas de cartão (origem: meio da base) ----------
def floor_shadow(x, y, w, op=0.2):
    return (f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{w * 0.62:.0f}" ry="{w * 0.075:.0f}" fill="#3A2410" opacity="{op * 0.6:.2f}"/>'
            f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{w * 0.54:.0f}" ry="{w * 0.05:.0f}" fill="#3A2410" opacity="{op:.2f}"/>')


def _label(w, h, txt, ly=0.55):
    if not txt:
        return ""
    size = min(34, (w * 0.7) / max(1, len(txt)) * 1.35)
    lw = len(txt) * size * 0.76 + 36
    return (f'<g transform="translate(0,{-h * (1 - ly):.0f}) rotate(-2)"><rect x="{-lw / 2:.0f}" y="-30" width="{lw:.0f}" height="56" rx="8" fill="#FFF8EA" stroke="{LINE}" stroke-width="4"/>'
            f'<text x="0" y="{size * 0.35 - 2:.0f}" font-family="{FONT}" font-weight="bold" font-size="{size:.0f}" fill="{LINE}" text-anchor="middle">{txt}</text></g>')


def box_front(w, h, label="", tone=0, ly=0.58):
    c = CARD[tone % 4]
    x = -w / 2
    return (f'<rect x="{x:.0f}" y="{-h}" width="{w}" height="{h}" rx="9" fill="{c}" stroke="{LINE}" stroke-width="6"/>'
            f'<rect x="{x + w - 30:.0f}" y="{-h + 5}" width="24" height="{h - 10}" fill="#8A5428" opacity="0.18"/>'
            f'<rect x="{x + 8:.0f}" y="{-h + 8}" width="7" height="{h - 18}" rx="3" fill="#FFE3B4" opacity="0.65"/>'
            f'<rect x="-30" y="{-h + 3}" width="60" height="{h * 0.27:.0f}" fill="#F0D8A4" opacity="0.9"/>'
            f'<path d="M{x + 36:.0f} -26 v-34 m-11 12 l11 -12 l11 12 M{x + 74:.0f} -26 v-34 m-11 12 l11 -12 l11 12" fill="none" stroke="{LINE}" stroke-width="5" stroke-linecap="round" opacity="0.6"/>'
            + _label(w, h, label, ly))


def box_closed(w, h, label="", tone=0):
    x = -w / 2
    return (f'<polygon points="{x},{-h} {x + 26},{-h - 30} {-x - 26},{-h - 30} {-x},{-h}" fill="#EBC58E" stroke="{LINE}" stroke-width="6" stroke-linejoin="round"/>'
            f'<polygon points="-30,{-h} -22,{-h - 30} 22,{-h - 30} 30,{-h}" fill="#F0D8A4"/>' + box_front(w, h, label, tone))


def box_back(w, h, flaps=1.0):
    """Interior de uma caixa aberta (desenhar ANTES do que está lá dentro)."""
    x = -w / 2
    fy = -h - 30 - 46 * flaps
    return (f'<polygon points="{x + 22},{-h - 30} {x + 44},{fy:.0f} {-x - 44},{fy:.0f} {-x - 22},{-h - 30}" fill="#C58E4E" stroke="{LINE}" stroke-width="5" stroke-linejoin="round"/>'
            f'<polygon points="{x},{-h} {x + 24},{-h - 32} {-x - 24},{-h - 32} {-x},{-h}" fill="#6E4526" stroke="{LINE}" stroke-width="6" stroke-linejoin="round"/>')


def box_flaps(w, h, flaps=1.0):
    """Abas laterais (desenhar DEPOIS da frente)."""
    x = -w / 2
    d = 62 * flaps
    return (f'<polygon points="{x},{-h} {x - d},{-h - 8 - 22 * flaps:.0f} {x - d + 30},{-h - 40 - 22 * flaps:.0f} {x + 24},{-h - 30}" fill="#E6B87C" stroke="{LINE}" stroke-width="5" stroke-linejoin="round"/>'
            f'<polygon points="{-x},{-h} {-x + d},{-h - 8 - 22 * flaps:.0f} {-x + d - 30},{-h - 40 - 22 * flaps:.0f} {-x - 24},{-h - 30}" fill="#CE975A" stroke="{LINE}" stroke-width="5" stroke-linejoin="round"/>')


def at(x, y, inner, rot=0.0, sx=1.0, sy=1.0):
    return f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.1f}) scale({sx:.3f},{sy:.3f})">{inner}</g>'


def box(x, y, w, h, label="", tone=0, shadow=True):
    return (floor_shadow(x, y + 2, w) if shadow else "") + at(x, y, box_closed(w, h, label, tone))


def flat_box(w=330):
    """Caixa rebentada, deitada no chão."""
    x = w / 2
    o = f'stroke="{LINE}" stroke-width="5" stroke-linejoin="round"'
    return (f'<polygon points="{-x},-30 {x},-30 {x - 26},-66 {-x + 26},-66" fill="#C58E4E" {o}/>'
            f'<polygon points="{-x},-30 {x},-30 {x + 40},22 {-x - 40},22" fill="#DCA86A" {o}/>'
            f'<polygon points="{-x},-30 {-x - 120},-6 {-x - 100},26 {-x - 40},22" fill="#CE975A" {o}/>'
            f'<polygon points="{x},-30 {x + 120},-6 {x + 100},26 {x + 40},22" fill="#E6B87C" {o}/>'
            '<rect x="-28" y="-28" width="56" height="48" fill="#F0D8A4" opacity="0.85"/>')


def scenery(left=True, right=True):
    """Pilhas de caixas encostadas à parede (fundo)."""
    out = ""
    if left:
        out += box(470, 800, 210, 130, "LIVROS", 1) + box(452, 668, 160, 100, "", 2, False)
    if right:
        out += (box(1765, 805, 260, 175, "COZINHA", 3) + box(1752, 628, 205, 135, "LOIÇA", 0, False) + box(1768, 492, 150, 95, "", 2, False)
                + box(1520, 790, 200, 120, "SALA", 2))
    return out


# ---------- transportadora (origem: meio da base) ----------
def carrier_back():
    return (f'<path d="M-170 -20 V-210 Q-170 -300 -80 -300 H80 Q170 -300 170 -210 V-20 Z" fill="#7FB0A8" stroke="{LINE}" stroke-width="8" stroke-linejoin="round"/>'
            f'<path d="M-48 -298 Q-48 -352 0 -352 Q48 -352 48 -298" fill="none" stroke="{LINE}" stroke-width="30" stroke-linecap="round"/>'
            f'<path d="M-48 -298 Q-48 -352 0 -352 Q48 -352 48 -298" fill="none" stroke="#F58F6C" stroke-width="16" stroke-linecap="round"/>'
            f'<path d="M-122 -40 V-188 Q-122 -250 -60 -250 H60 Q122 -250 122 -188 V-40 Z" fill="#26313A" stroke="{LINE}" stroke-width="7"/>')


def carrier_front(door=0.0):
    """Rebordo da frente e portinha de grades. door 0 fechada, 1 aberta."""
    out = (f'<rect x="-182" y="-46" width="364" height="48" rx="18" fill="#6A9C95" stroke="{LINE}" stroke-width="7"/>'
           '<rect x="-150" y="-30" width="300" height="12" rx="6" fill="#A9D2CB"/>'
           f'<circle cx="-146" cy="-190" r="8" fill="{LINE}"/><circle cx="146" cy="-190" r="8" fill="{LINE}"/>')
    sx = 1 - 0.82 * ease(door)
    bars = f'<path d="M0 -48 V-186 Q0 -246 60 -246 H184 Q244 -246 244 -186 V-48 Z" fill="none" stroke="{LINE}" stroke-width="17"/>'
    for i in range(1, 5):
        bars += f'<line x1="{i * 49}" y1="-244" x2="{i * 49}" y2="-50" stroke="{LINE}" stroke-width="14"/>'
    bars += f'<path d="M0 -48 V-186 Q0 -246 60 -246 H184 Q244 -246 244 -186 V-48 Z" fill="none" stroke="#D5DEE4" stroke-width="8"/>'
    for i in range(1, 5):
        bars += f'<line x1="{i * 49}" y1="-242" x2="{i * 49}" y2="-52" stroke="#D5DEE4" stroke-width="7"/>'
    out += f'<g transform="translate(-122,0) scale({sx:.3f},1)">{bars}</g>'
    return out


def eyes_dark(blink=False, look=0.0):
    if blink:
        return ('<path d="M-52 -150 q18 10 36 0 M16 -150 q18 10 36 0" fill="none" stroke="#FFD66B" stroke-width="6" stroke-linecap="round"/>')
    return (f'<circle cx="-34" cy="-150" r="21" fill="#FFF3C4"/><circle cx="34" cy="-150" r="21" fill="#FFF3C4"/>'
            f'<circle cx="{-34 + look * 9:.1f}" cy="-150" r="11" fill="#17202A"/><circle cx="{34 + look * 9:.1f}" cy="-150" r="11" fill="#17202A"/>'
            f'<circle cx="{-29 + look * 9:.1f}" cy="-156" r="4" fill="#fff"/><circle cx="{39 + look * 9:.1f}" cy="-156" r="4" fill="#fff"/>')


# ---------- abajur na cabeça (espaço do Mochi) ----------
ABAJUR = (f'<path d="M128 40 H252 L292 136 Q190 112 88 136 Z" fill="#F2D27A" stroke="{LINE}" stroke-width="7" stroke-linejoin="round"/>'
          '<path d="M150 46 L128 122 M190 44 V118 M230 46 L252 122" stroke="#D9AE4E" stroke-width="5"/>'
          f'<path d="M88 136 Q190 112 292 136" fill="none" stroke="#F58F6C" stroke-width="12" stroke-linecap="round"/>'
          f'<rect x="164" y="26" width="52" height="16" rx="6" fill="#8A8FA3" stroke="{LINE}" stroke-width="5"/>')


# ---------- manta velha ----------
def _plaid(d, uid):
    """Preenche a forma `d` com o xadrez desbotado da manta."""
    out = (f'<defs><clipPath id="{uid}"><path d="{d}"/></clipPath></defs>'
           f'<path d="{d}" fill="#5F93A6"/><g clip-path="url(#{uid})">')
    for i in range(-6, 7):
        out += f'<rect x="{i * 92 - 16}" y="-460" width="32" height="620" fill="#EAD9B8" opacity="0.55" transform="skewX(-14)"/>'
        out += f'<rect x="{i * 92 + 28}" y="-460" width="7" height="620" fill="#D9694F" opacity="0.8" transform="skewX(-14)"/>'
    for j in range(-8, 3):
        out += f'<rect x="-600" y="{j * 54}" width="1200" height="19" fill="#EAD9B8" opacity="0.45"/>'
        out += f'<rect x="-600" y="{j * 54 + 28}" width="1200" height="5" fill="#D9694F" opacity="0.75"/>'
    return out + f'</g><path d="{d}" fill="none" stroke="{LINE}" stroke-width="7" stroke-linejoin="round"/>'


def _patch(x, y, rot=-8):
    return (f'<g transform="translate({x},{y}) rotate({rot})"><rect x="-36" y="-22" width="72" height="44" rx="8" fill="#E8A04E" stroke="{LINE}" stroke-width="4"/>'
            '<rect x="-27" y="-14" width="54" height="28" rx="5" fill="none" stroke="#FFF3D6" stroke-width="4" stroke-dasharray="8 7"/></g>')


def _fringe(x0, x1, y, n=9):
    out = ""
    for i in range(n):
        x = lerp(x0, x1, i / (n - 1))
        out += f'<path d="M{x:.0f} {y} q{-4 + (i % 3) * 4} 14 {-2 + (i % 2) * 5} {20 + (i % 3) * 6}" fill="none" stroke="#EAD9B8" stroke-width="7" stroke-linecap="round"/>'
    return out


def blanket_heap(uid="mu_h"):
    """Manta enrodilhada (origem no meio da base, ~400x150)."""
    d = "M-200 0 Q-212 -60 -140 -76 Q-118 -150 -30 -122 Q40 -176 106 -112 Q196 -116 190 -48 Q230 -2 160 6 Q0 24 -200 0 Z"
    return (_fringe(-170, -60, 2, 6) + _plaid(d, uid)
            + f'<path d="M-140 -74 Q-70 -40 -20 -62 M106 -112 Q70 -70 14 -58 M-30 -122 Q-52 -96 -40 -84 M190 -48 Q130 -30 90 -40" fill="none" stroke="{LINE}" stroke-width="5" stroke-linecap="round"/>'
            + _patch(104, -44))


def blanket_flat(uid="mu_f"):
    """Manta estendida no chão, como um ninho (origem no meio, ~640x110)."""
    d = "M-300 -18 Q-250 -76 -120 -62 Q0 -96 130 -64 Q270 -78 310 -20 Q340 34 220 40 Q40 62 -190 42 Q-340 36 -300 -18 Z"
    return _fringe(-280, -170, 34, 6) + _fringe(180, 280, 32, 6) + _plaid(d, uid) + _patch(212, 0, 7)


def blanket_flap(uid="mu_p"):
    """Dobra da frente, que tapa as patas do Mochi quando ele se deita."""
    d = "M-250 6 Q-170 -30 -90 -6 Q10 -34 90 -4 Q190 -26 262 10 Q250 46 150 44 Q0 62 -160 46 Q-262 40 -250 6 Z"
    return _plaid(d, uid) + _patch(-168, 20, -10)


# ---------- portátil e ficha ----------
def laptop(glow=1.0):
    """Origem no meio da base."""
    return (f'<ellipse cx="0" cy="-110" rx="190" ry="130" fill="#CFE8F5" opacity="{0.14 * glow:.2f}"/>'
            f'<path d="M-135 -190 H135 Q148 -190 148 -176 V-20 H-148 V-176 Q-148 -190 -135 -190 Z" fill="#3A3F4E" stroke="{LINE}" stroke-width="6" stroke-linejoin="round"/>'
            '<rect x="-130" y="-174" width="260" height="140" rx="8" fill="#FFF8EF"/>'
            '<rect x="-112" y="-156" width="120" height="16" rx="8" fill="#E8744A"/>'
            '<rect x="-112" y="-124" width="64" height="62" rx="8" fill="#FFE3D0"/><rect x="-32" y="-124" width="64" height="62" rx="8" fill="#DCEFE2"/>'
            '<rect x="48" y="-124" width="64" height="62" rx="8" fill="#DCEAF5"/>'
            f'<path d="M-160 -20 H160 L180 2 H-180 Z" fill="#B8BCC6" stroke="{LINE}" stroke-width="6" stroke-linejoin="round"/>')


def tape(x, y, rot):
    return f'<rect x="{x - 30}" y="{y - 12}" width="60" height="24" fill="#F6E3A8" opacity="0.88" transform="rotate({rot} {x} {y})"/>'
