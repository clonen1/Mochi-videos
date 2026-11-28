"""Aspirador-robô (personagem recorrente) e cenário da lavandaria com luz de manhã.

aspirador(t, olhos="normal", look=(0, 0), luz=None, escova=None)
    Origem = ponto do chão por baixo do centro. Largura ~440, altura ~235 (antena ~300).
    Para alguém ir de boleia, os pés assentam em y = ASSENTO (relativo à origem).
    olhos: "normal" | "atento" (grandes, a focar) | "feliz" (arcos) | "fechado" | "turbo"
    look:  desvio das pupilas, cada eixo entre -1 e 1
    luz:   cor da luzinha da antena (por omissão depende dos olhos)
    escova: ângulo das escovas em graus (por omissão roda com t, em ciclo certo a cada 1 s)
Os ids dos gradientes começam por "asp_" (usar só um aspirador por SVG ou passar uid diferente).
"""
import math

LINE = "#5A3420"
ASSENTO = -150


def _escova(x, y, ang):
    out = f'<g transform="translate({x},{y}) scale(1,0.38)">'
    for i in range(5):
        a = math.radians(ang + i * 72)
        ex, ey = math.cos(a) * 62, math.sin(a) * 62
        mx, my = math.cos(a + 0.5) * 36, math.sin(a + 0.5) * 36
        out += (f'<path d="M0 0 Q{mx:.1f} {my:.1f} {ex:.1f} {ey:.1f}" fill="none" stroke="{LINE}" stroke-width="13" stroke-linecap="round"/>'
                f'<path d="M0 0 Q{mx:.1f} {my:.1f} {ex:.1f} {ey:.1f}" fill="none" stroke="#F6C343" stroke-width="6" stroke-linecap="round"/>')
    return out + f'<circle r="14" fill="#8A93A6" stroke="{LINE}" stroke-width="6"/></g>'


def _olhos(olhos, look, uid):
    lx, ly = look[0] * 9, look[1] * 7
    out = ""
    for sx in (-48, 48):
        if olhos == "feliz":
            out += (f'<path d="M{sx - 21} -48 Q{sx} -78 {sx + 21} -48" fill="none" stroke="#8FF3E0" '
                    f'stroke-width="11" stroke-linecap="round"/>')
        elif olhos == "fechado":
            out += f'<path d="M{sx - 20} -56 L{sx + 20} -56" stroke="#8FF3E0" stroke-width="9" stroke-linecap="round"/>'
        else:
            rx, ry = {"atento": (23, 25), "turbo": (24, 24)}.get(olhos, (19, 22))
            col = "#FFD667" if olhos == "turbo" else "#8FF3E0"
            out += (f'<ellipse cx="{sx + lx}" cy="{-56 + ly}" rx="{rx + 9}" ry="{ry + 5}" fill="{col}" opacity="0.18"/>'
                    f'<ellipse cx="{sx + lx}" cy="{-56 + ly}" rx="{rx}" ry="{ry}" fill="{col}"/>'
                    f'<circle cx="{sx + lx * 1.5}" cy="{-55 + ly * 1.5}" r="{9 if olhos == "atento" else 8}" fill="#17323F"/>'
                    f'<circle cx="{sx + lx * 1.5 + 6}" cy="{-65 + ly * 1.5}" r="5" fill="#FFFFFF"/>')
    return out


def aspirador(t, olhos="normal", look=(0, 0), luz=None, escova=None, uid="asp"):
    ang = (t * 360 * 2) % 360 if escova is None else escova
    luz = luz or {"atento": "#FF6B5E", "turbo": "#FFB02E", "feliz": "#6BE08A"}.get(olhos, "#6FD8FF")
    pulso = 0.5 + 0.5 * math.sin(2 * math.pi * 3 * t)
    o = f'stroke="{LINE}" stroke-width="8" stroke-linejoin="round"'
    out = (f'<defs><linearGradient id="{uid}_lado" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#5C7596"/>'
           f'<stop offset="0.35" stop-color="#93B0CF"/><stop offset="1" stop-color="#4E6584"/></linearGradient>'
           f'<radialGradient id="{uid}_topo" cx="0.36" cy="0.3" r="0.85"><stop offset="0" stop-color="#FFFFFF"/>'
           f'<stop offset="0.65" stop-color="#E6EEF4"/><stop offset="1" stop-color="#B9CAD9"/></radialGradient></defs>')
    for rx, ry, op in ((262, 52, .05), (238, 42, .08), (212, 33, .11)):
        out += f'<ellipse cx="0" cy="-12" rx="{rx}" ry="{ry}" fill="#3A2410" opacity="{op}"/>'
    # antena com luzinha (atrás, à esquerda)
    out += (f'<path d="M-150 -200 Q-172 -238 -178 -272" fill="none" stroke="{LINE}" stroke-width="9" stroke-linecap="round"/>'
            f'<circle cx="-179" cy="-282" r="{30 + 8 * pulso:.1f}" fill="{luz}" opacity="0.25"/>'
            f'<circle cx="-179" cy="-282" r="19" fill="{luz}" stroke="{LINE}" stroke-width="6"/>'
            f'<circle cx="-185" cy="-288" r="5.5" fill="#FFFFFF" opacity="0.9"/>')
    # corpo: lado e topo
    out += f'<path d="M-218 -165 L-218 -80 A218 66 0 0 0 218 -80 L218 -165 Z" fill="url(#{uid}_lado)" {o}/>'
    out += f'<path d="M-217 -100 A217 66 0 0 0 217 -100" fill="none" stroke="#F58F6C" stroke-width="13" opacity="0.95"/>'
    out += f'<ellipse cx="0" cy="-165" rx="218" ry="66" fill="url(#{uid}_topo)" {o}/>'
    out += ('<ellipse cx="0" cy="-168" rx="162" ry="44" fill="none" stroke="#A9BDD0" stroke-width="6"/>'
            f'<ellipse cx="96" cy="-178" rx="30" ry="12" fill="#F58F6C" stroke="{LINE}" stroke-width="5"/>'
            '<path d="M-175 -180 Q-130 -214 -50 -220" fill="none" stroke="#FFFFFF" stroke-width="9" stroke-linecap="round" opacity="0.9"/>')
    # cara: visor escuro na frente
    out += (f'<rect x="-112" y="-96" width="224" height="80" rx="38" fill="#22394A" stroke="{LINE}" stroke-width="7"/>'
            '<path d="M-86 -84 Q-30 -92 30 -86" fill="none" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round" opacity="0.28"/>')
    out += _olhos(olhos, look, uid)
    out += '<ellipse cx="-142" cy="-48" rx="17" ry="9" fill="#F7A9A0" opacity="0.85"/><ellipse cx="142" cy="-48" rx="17" ry="9" fill="#F7A9A0" opacity="0.85"/>'
    out += _escova(-178, -14, ang) + _escova(178, -14, -ang)
    return out


def coroa():
    """Coroa dourada no espaço do Mochi (pousa no alto da cabeça, entre as orelhas)."""
    return (f'<path d="M146 98 L138 40 L166 66 L190 24 L214 66 L242 40 L234 98 Q190 84 146 98 Z" fill="#F8C63D" stroke="{LINE}" '
            'stroke-width="6" stroke-linejoin="round"/>'
            '<path d="M149 86 Q190 73 231 86" fill="none" stroke="#FFE58A" stroke-width="6" stroke-linecap="round"/>'
            f'<circle cx="138" cy="38" r="8" fill="#FFE58A" stroke="{LINE}" stroke-width="4"/>'
            f'<circle cx="190" cy="22" r="9" fill="#FFE58A" stroke="{LINE}" stroke-width="4"/>'
            f'<circle cx="242" cy="38" r="8" fill="#FFE58A" stroke="{LINE}" stroke-width="4"/>'
            f'<ellipse cx="190" cy="68" rx="9" ry="11" fill="#D8343A" stroke="{LINE}" stroke-width="3.5"/>')


def capa(t):
    """Capa real (uma toalha) no espaço do Mochi; desenhar ANTES do Mochi."""
    w = 14 * math.sin(2 * math.pi * 2.5 * t)
    return (f'<path d="M128 238 Q40 258 {-34 + w:.0f} {350 - w:.0f} Q36 {330 + w:.0f} 82 378 Q140 350 200 376 Q276 346 322 {368 + w * 0.4:.0f} '
            f'Q316 280 252 238 Z" fill="#7B4FA6" stroke="{LINE}" stroke-width="7" stroke-linejoin="round"/>'
            f'<path d="M-10 {340 - w:.0f} Q40 {314 + w:.0f} 84 360 Q140 334 200 358 Q270 330 314 {348 + w * 0.4:.0f}" fill="none" stroke="#FFF3D6" stroke-width="12" stroke-linecap="round"/>')


# ---------- lavandaria ----------

WALL_END = 1340


def _garrafa(x, y, cor, h=110, w=62):
    return (f'<rect x="{x}" y="{y - h}" width="{w}" height="{h}" rx="18" fill="{cor}" stroke="{LINE}" stroke-width="5"/>'
            f'<rect x="{x + w * 0.28:.0f}" y="{y - h - 24}" width="{w * 0.44:.0f}" height="28" rx="7" fill="#FFF6EA" stroke="{LINE}" stroke-width="5"/>'
            f'<rect x="{x + 10}" y="{y - h * 0.66:.0f}" width="{w - 20}" height="{h * 0.36:.0f}" rx="9" fill="#FFF6EA" opacity="0.85"/>'
            f'<rect x="{x + 9}" y="{y - h + 10}" width="8" height="{h - 28}" rx="4" fill="#FFFFFF" opacity="0.4"/>')


def _mola(x, y, cor):
    return f'<rect x="{x - 7}" y="{y - 20}" width="14" height="38" rx="5" fill="{cor}" stroke="{LINE}" stroke-width="3.5"/>'


def _roupa(kind, x, y, ang):
    o = f'stroke="{LINE}" stroke-width="5" stroke-linejoin="round"'
    if kind == "camisola":
        body = (f'<path d="M-62 4 L-104 50 L-76 76 L-56 58 L-58 170 L58 170 L56 58 L76 76 L104 50 L62 4 L24 4 Q0 28 -24 4 Z" fill="#F58F6C" {o}/>'
                '<path d="M-55 108 L55 108 M-56 136 L56 136" stroke="#FFF6EA" stroke-width="12"/>')
        pegs = [(-46, 4), (46, 4)]
    elif kind == "toalha":
        body = (f'<path d="M-62 2 L62 2 L58 180 Q0 192 -58 180 Z" fill="#7FC6C0" {o}/>'
                '<path d="M-59 140 L59 140 M-58 158 L58 158" stroke="#FFF6EA" stroke-width="9"/>')
        pegs = [(-44, 2), (44, 2)]
    else:  # meia
        body = f'<path d="M-24 2 L24 2 L22 78 Q56 98 42 122 Q24 140 -8 118 Q-26 104 -22 78 Z" fill="#F6C343" {o}/><path d="M-23 24 L23 24" stroke="#FFF6EA" stroke-width="12"/>'
        pegs = [(0, 2)]
    return (f'<g transform="translate({x},{y}) rotate({ang:.2f})">{body}'
            + "".join(_mola(px, py, "#D9A066") for px, py in pegs) + '</g>')


def lavandaria_bg(t, total=10.0):
    """Parede de azulejos, janela com sol da manhã, prateleira, estendal e chão em perspetiva. Ciclo certo em `total` s."""
    w, h = 1080, 1920
    p = ['<defs><linearGradient id="lav_parede" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FDF0D5"/>'
         '<stop offset="1" stop-color="#F6DDB8"/></linearGradient>'
         '<linearGradient id="lav_ceu" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9FD6F2"/>'
         '<stop offset="1" stop-color="#FFE6AE"/></linearGradient>'
         '<linearGradient id="lav_chao" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#B96F4E"/>'
         '<stop offset="1" stop-color="#D89469"/></linearGradient>'
         '<linearGradient id="lav_raio" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFF4C2" stop-opacity="0.55"/>'
         '<stop offset="1" stop-color="#FFF4C2" stop-opacity="0"/></linearGradient></defs>',
         f'<rect width="{w}" height="{h}" fill="url(#lav_parede)"/>']
    # azulejos (parte de baixo da parede)
    ty0, s = 800, 108
    p.append(f'<rect x="0" y="{ty0}" width="{w}" height="{WALL_END - ty0}" fill="#E9F4EE"/>')
    cores = ["#A9D8CE", "#B4DED4", "#9FD1C8", "#BCE2D8"]
    for r in range(5):
        for c in range(10):
            x, y = c * s, ty0 + r * s
            p.append(f'<rect x="{x + 3}" y="{y + 3}" width="{s - 6}" height="{s - 6}" rx="10" fill="{cores[(c * 3 + r * 5) % 4]}"/>'
                     f'<path d="M{x + 14} {y + 38} L{x + 14} {y + 16} L{x + 40} {y + 16}" fill="none" stroke="#FFFFFF" stroke-width="6" stroke-linecap="round" opacity="0.55"/>')
    p.append(f'<rect x="0" y="{ty0 - 18}" width="{w}" height="24" fill="#F58F6C" stroke="{LINE}" stroke-width="4"/>')
    # janela com sol da manhã
    p.append(f'<rect x="66" y="560" width="330" height="200" rx="18" fill="url(#lav_ceu)"/>'
             '<circle cx="150" cy="628" r="70" fill="#FFF1B0" opacity="0.4"/><circle cx="150" cy="628" r="40" fill="#FFE27A"/>'
             '<path d="M66 730 Q140 680 220 724 Q300 672 396 718 L396 760 L66 760 Z" fill="#9CCB86"/>'
             f'<rect x="66" y="560" width="330" height="200" rx="18" fill="none" stroke="{LINE}" stroke-width="22"/>'
             '<rect x="66" y="560" width="330" height="200" rx="18" fill="none" stroke="#FFF9EE" stroke-width="12"/>'
             '<path d="M231 560 L231 760" stroke="#FFF9EE" stroke-width="12"/>'
             f'<rect x="46" y="760" width="370" height="24" rx="10" fill="#FFF9EE" stroke="{LINE}" stroke-width="5"/>')
    # prateleira com frascos e toalhas dobradas
    p.append(_garrafa(640, 690, "#6C9BD2", 112) + _garrafa(722, 690, "#F58F6C", 86, 70))
    for i, cor in enumerate(["#F7B6C8", "#FFF6EA", "#7FC6C0"]):
        p.append(f'<rect x="{834 + i * 5}" y="{650 - i * 38}" width="{170 - i * 10}" height="40" rx="18" fill="{cor}" stroke="{LINE}" stroke-width="5"/>')
    p.append(f'<rect x="600" y="690" width="440" height="26" rx="10" fill="#C98F5A" stroke="{LINE}" stroke-width="5"/>'
             f'<path d="M650 716 L650 760 L690 716 M990 716 L990 760 L950 716" fill="none" stroke="{LINE}" stroke-width="9" stroke-linejoin="round"/>')
    # estendal com roupa a abanar (à direita, por cima dos azulejos)
    sway = math.sin(2 * math.pi * 4 * t / total)
    sway2 = math.sin(2 * math.pi * 4 * t / total + 1.7)

    def linha(x):  # curva do fio
        u = (x - 570) / 530
        return 842 + 4 * 34 * u * (1 - u)

    p.append(f'<path d="M570 842 Q835 910 1100 842" fill="none" stroke="{LINE}" stroke-width="6"/>'
             f'<circle cx="570" cy="842" r="12" fill="#8A93A6" stroke="{LINE}" stroke-width="5"/>')
    p.append(_roupa("meia", 630, linha(630), 5 * sway) + _roupa("camisola", 790, linha(790), 3.5 * sway2)
             + _roupa("toalha", 975, linha(975), 3 * sway))
    # chão de tijoleira em perspetiva
    p.append(f'<rect x="0" y="{WALL_END}" width="{w}" height="{h - WALL_END}" fill="url(#lav_chao)"/>')
    ys = [WALL_END, 1385, 1445, 1522, 1618, 1736, 1880, 1990]
    for y in ys[1:]:
        p.append(f'<path d="M0 {y} L{w} {y}" stroke="#F3C9A6" stroke-width="5" opacity="0.65"/>')
    for i in range(-6, 7):
        p.append(f'<path d="M{540 + i * 130} {WALL_END} L{540 + i * 300} 1920" stroke="#F3C9A6" stroke-width="5" opacity="0.65"/>')
    p.append(f'<rect x="0" y="{WALL_END - 16}" width="{w}" height="24" fill="#FFF3DF" stroke="{LINE}" stroke-width="4"/>')
    return "".join(p)


def luz_manha(t, total=10.0):
    """Raios de sol vindos da janela e pó a flutuar (desenhar por cima do cenário e das personagens)."""
    p = ['<polygon points="80,570 380,570 1080,1500 1080,1800 520,1800" fill="url(#lav_raio)" opacity="0.38"/>',
         '<polygon points="70,640 200,760 420,1750 90,1750" fill="url(#lav_raio)" opacity="0.28"/>']
    for i in range(16):
        ph = 2 * math.pi * (t / total + i * 0.137)
        x = 140 + (i * 197) % 700 + 22 * math.sin(ph)
        y = 700 + (i * 131) % 760 + 28 * math.cos(ph)
        p.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{3 + i % 3}" fill="#FFF9D8" opacity="{0.35 + 0.3 * math.sin(ph * 2):.2f}"/>')
    return "".join(p)


def cesto():
    """Cesto de roupa. Origem no centro da base; ~230 x 200."""
    out = ('<ellipse cx="0" cy="0" rx="128" ry="22" fill="#3A2410" opacity="0.18"/>'
           f'<path d="M-70 -142 Q-84 -204 -26 -190 Q8 -224 44 -184 Q92 -192 76 -140 Z" fill="#F7B6C8" stroke="{LINE}" stroke-width="6"/>'
           f'<path d="M10 -156 Q40 -210 82 -168 L96 -126 L30 -130 Z" fill="#FFF6EA" stroke="{LINE}" stroke-width="6" stroke-linejoin="round"/>'
           f'<path d="M-110 -140 L110 -140 L86 -8 Q0 8 -86 -8 Z" fill="#D9A066" stroke="{LINE}" stroke-width="7" stroke-linejoin="round"/>')
    for i in range(-3, 4):
        out += f'<path d="M{i * 29} -132 L{i * 23} -10" stroke="#A9743F" stroke-width="8"/>'
    for y, hw in ((-100, 100), (-62, 94), (-30, 89)):
        out += f'<path d="M{-hw} {y} Q0 {y + 14} {hw} {y}" fill="none" stroke="#EBC08A" stroke-width="10"/>'
    out += (f'<rect x="-122" y="-154" width="244" height="28" rx="14" fill="#E8B87C" stroke="{LINE}" stroke-width="7"/>'
            # manga pendurada por fora
            f'<path d="M-92 -150 L-52 -150 L-60 -78 Q-78 -66 -96 -80 Z" fill="#6C9BD2" stroke="{LINE}" stroke-width="6" stroke-linejoin="round"/>')
    return out


def maquina(drum_ang, agit=0.0, led="#6BE08A"):
    """Máquina de lavar. Origem no centro da base; 440 de largura, tampo (onde se assenta) em y = -430."""
    o = f'stroke="{LINE}" stroke-width="8" stroke-linejoin="round"'
    out = ('<defs><linearGradient id="lav_maq" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FFFFFF"/>'
           '<stop offset="0.7" stop-color="#EEF1F5"/><stop offset="1" stop-color="#C6CEDA"/></linearGradient>'
           '<radialGradient id="lav_agua" cx="0.4" cy="0.35" r="0.75"><stop offset="0" stop-color="#BFE6F7"/>'
           '<stop offset="1" stop-color="#4F8DB4"/></radialGradient>'
           '<clipPath id="lav_vidro"><circle cx="0" cy="-172" r="108"/></clipPath></defs>')
    out += f'<rect x="-185" y="-30" width="60" height="30" rx="8" fill="#6B7385" {o}/><rect x="125" y="-30" width="60" height="30" rx="8" fill="#6B7385" {o}/>'
    out += f'<rect x="-220" y="-422" width="440" height="404" rx="30" fill="url(#lav_maq)" {o}/>'
    out += f'<rect x="-232" y="-446" width="464" height="40" rx="18" fill="#F8FAFC" {o}/>'
    out += ('<path d="M-212 -322 L212 -322" stroke="#B8C2D0" stroke-width="6"/>'
            f'<rect x="-190" y="-390" width="118" height="46" rx="12" fill="#DCE3EC" stroke="{LINE}" stroke-width="5"/>'
            f'<circle cx="40" cy="-366" r="30" fill="#DCE3EC" stroke="{LINE}" stroke-width="6"/>'
            f'<path d="M40 -366 L{40 + 22 * math.sin(agit * 2.2):.1f} {-366 - 22 * math.cos(agit * 2.2):.1f}" stroke="{LINE}" stroke-width="7" stroke-linecap="round"/>'
            f'<circle cx="125" cy="-366" r="12" fill="{led}" stroke="{LINE}" stroke-width="4"/>'
            f'<circle cx="170" cy="-366" r="12" fill="#F6C343" stroke="{LINE}" stroke-width="4"/>')
    out += (f'<circle cx="0" cy="-172" r="140" fill="#C3CCDA" {o}/>'
            f'<circle cx="0" cy="-172" r="108" fill="#33506B" {o}/>')
    out += '<g clip-path="url(#lav_vidro)">'
    out += f'<g transform="translate(0,-172) rotate({drum_ang % 360:.1f})">'
    for i, cor in enumerate(["#F58F6C", "#F6C343", "#F7B6C8", "#FFF6EA", "#7B4FA6"]):
        out += (f'<g transform="rotate({i * 72})"><path d="M20 -48 Q82 -64 80 -8 Q96 34 48 40 Q22 18 34 -8 Q4 -22 20 -48 Z" fill="{cor}" stroke="{LINE}" stroke-width="4"/></g>')
    out += '</g>'
    wob = 8 * math.sin(math.radians(drum_ang))
    out += f'<path d="M-120 {-150 + wob:.1f} Q-60 {-176 - wob:.1f} 0 {-150 + wob:.1f} Q60 {-124 + wob:.1f} 120 {-150 - wob:.1f} L120 -40 L-120 -40 Z" fill="url(#lav_agua)" opacity="0.62"/>'
    for i in range(7):
        a = math.radians(drum_ang * 0.7 + i * 51)
        out += f'<circle cx="{math.cos(a) * 78:.1f}" cy="{-172 + math.sin(a) * 78:.1f}" r="{7 + i % 3 * 4}" fill="#FFFFFF" opacity="0.6"/>'
    out += '</g>'
    out += ('<path d="M-76 -214 Q-48 -262 8 -264" fill="none" stroke="#FFFFFF" stroke-width="13" stroke-linecap="round" opacity="0.6"/>'
            f'<rect x="112" y="-198" width="26" height="64" rx="12" fill="#EEF1F5" stroke="{LINE}" stroke-width="5"/>')
    return out
