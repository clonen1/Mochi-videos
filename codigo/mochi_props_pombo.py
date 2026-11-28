"""O POMBO RIVAL (personagem recorrente) e os adereços do Short 'pombo': telhado ao pôr do sol e almofada.

Como reutilizar o pombo:
    from mochi_props_pombo import pombo
    f'<g transform="translate(x,y) scale(k)">{pombo("parado", t)}</g>'

(0,0) é o ponto onde os pés tocam no chão (no 'pousado', a base da barriga). Altura ~290 px, olha para a esquerda.
    pose : "parado" (respira) | "andar" (passo e cabeça a abanar) | "voar" (asas a bater) |
           "convencido" (peito cheio, queixo no ar, asa na anca) | "pousado" (aninhado, sem patas)
    expr : "normal" | "convencido" (pálpebra a meio) | "feliz" (olho fechado ^) | "surpreso"
           (None = a expressão natural da pose)
    face : -1 olha para a esquerda (por defeito), 1 para a direita
    tufo : ângulo extra das três penas da cabeça (a imagem de marca dele), em graus
    bico : abertura do bico, 0 a 1
"""
import math

OUT = "#4E3226"          # contorno castanho escuro
OW = 7
FEET = "#EE8F86"


def _defs():
    return ('<defs>'
            '<linearGradient id="pbBody" gradientUnits="userSpaceOnUse" x1="-60" y1="-270" x2="60" y2="-30">'
            '<stop offset="0" stop-color="#BCC4DA"/><stop offset="0.55" stop-color="#939DBB"/><stop offset="1" stop-color="#6F7898"/></linearGradient>'
            '<linearGradient id="pbNeck" gradientUnits="userSpaceOnUse" x1="-100" y1="-165" x2="10" y2="-125">'
            '<stop offset="0" stop-color="#4FB9A0"/><stop offset="0.55" stop-color="#6F8FC4"/><stop offset="1" stop-color="#9A6FBE"/></linearGradient>'
            '<linearGradient id="pbWing" x1="0" y1="0" x2="0.6" y2="1">'
            '<stop offset="0" stop-color="#AEB6CD"/><stop offset="1" stop-color="#747D9E"/></linearGradient>'
            '<radialGradient id="pbBelly" cx="0.4" cy="0.35" r="0.8">'
            '<stop offset="0" stop-color="#E4E3EE" stop-opacity="0.95"/><stop offset="1" stop-color="#E4E3EE" stop-opacity="0"/></radialGradient>'
            '</defs>')


def _leg(hx, hy, fx, fy):
    """Pata: da barriga (hx,hy) ao pé (fx,fy), com três dedos virados para a frente (esquerda)."""
    d = (f"M{hx:.1f} {hy:.1f} L{fx:.1f} {fy - 6:.1f} M{fx:.1f} {fy - 6:.1f} L{fx - 30:.1f} {fy:.1f} "
         f"M{fx:.1f} {fy - 6:.1f} L{fx - 18:.1f} {fy + 3:.1f} M{fx:.1f} {fy - 6:.1f} L{fx + 16:.1f} {fy + 1:.1f}")
    return (f'<path d="{d}" fill="none" stroke="{OUT}" stroke-width="17" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="{FEET}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>')


def _folded_wing():
    return (f'<path d="M-28 -132 C20 -158 96 -128 142 -66 C96 -52 40 -48 4 -64 C-30 -80 -44 -112 -28 -132 Z" fill="url(#pbWing)" '
            f'stroke="{OUT}" stroke-width="6" stroke-linejoin="round"/>'
            f'<path d="M38 -112 Q52 -86 40 -64 M68 -102 Q82 -82 74 -62" fill="none" stroke="#4A5270" stroke-width="11" stroke-linecap="round"/>'
            f'<path d="M-14 -132 Q20 -140 52 -126" fill="none" stroke="#D9DEEC" stroke-width="6" stroke-linecap="round" opacity="0.8"/>')


def _hip_wing():
    """Asa dobrada como um braço na anca (pose 'convencido')."""
    return (f'<path d="M-6 -140 C60 -150 104 -112 92 -84 C82 -62 40 -68 -8 -60 C-20 -58 -24 -70 -12 -76 L30 -90 '
            f'C46 -98 40 -112 22 -112 C-14 -112 -28 -134 -6 -140 Z" fill="url(#pbWing)" stroke="{OUT}" stroke-width="6" stroke-linejoin="round"/>'
            f'<path d="M50 -130 Q76 -118 84 -98" fill="none" stroke="#4A5270" stroke-width="10" stroke-linecap="round"/>')


def _flying_wing(ang, far=False):
    """Asa aberta, a rodar no ombro (ang positivo = ponta para cima)."""
    fill = "#6F7898" if far else "url(#pbWing)"
    k = 0.88 if far else 1.0
    return (f'<g transform="translate({22 if far else -2},{-132 if far else -122}) rotate({-ang:.1f}) scale({k})">'
            f'<path d="M-30 -6 C20 -52 110 -62 196 -40 C180 -26 168 -22 150 -22 C170 -8 150 4 118 0 C132 16 104 28 76 18 '
            f'C54 34 6 34 -22 18 C-38 8 -40 2 -30 -6 Z" fill="{fill}" stroke="{OUT}" stroke-width="6" stroke-linejoin="round"/>'
            f'<path d="M40 -20 Q70 -30 108 -30 M30 2 Q62 -4 92 -8" fill="none" stroke="#4A5270" stroke-width="9" stroke-linecap="round"/></g>')


def _eye(expr, x, y, blink):
    if blink or expr == "feliz":
        up = -16 if expr == "feliz" else 12
        return (f'<path d="M{x - 19} {y + 3} Q{x} {y + 3 + up} {x + 19} {y + 3}" fill="none" stroke="{OUT}" stroke-width="7" '
                f'stroke-linecap="round"/>')
    if expr == "surpreso":
        return (f'<circle cx="{x}" cy="{y}" r="25" fill="#FFFFFF" stroke="{OUT}" stroke-width="5"/>'
                f'<circle cx="{x - 2}" cy="{y}" r="8" fill="#201512"/>')
    out = (f'<circle cx="{x}" cy="{y}" r="22" fill="#FFB02E" stroke="{OUT}" stroke-width="5"/>'
           f'<circle cx="{x - 3}" cy="{y + 3}" r="11" fill="#201512"/><circle cx="{x - 7}" cy="{y - 1}" r="4" fill="#FFFFFF"/>')
    if expr == "convencido":
        # pálpebra pesada a cobrir a metade de cima + sobrancelha arqueada
        out += (f'<path d="M{x - 23} {y + 1} A23 23 0 0 1 {x + 23} {y - 3} Z" fill="#A7B0CA" stroke="{OUT}" stroke-width="5" stroke-linejoin="round"/>'
                f'<path d="M{x - 24} {y - 30} Q{x} {y - 46} {x + 24} {y - 30}" fill="none" stroke="{OUT}" stroke-width="7" stroke-linecap="round"/>')
    return out


def _head_front(expr, hx, hy, rot, blink, tufo, bico):
    """Cara (olho, bico, tufo) centrada na cabeça, que roda em torno de si."""
    op = 14 * max(0.0, min(1.0, bico))
    out = f'<g transform="translate({hx:.1f},{hy:.1f}) rotate({rot:.1f})">'
    # tufo de três penas (imagem de marca)
    out += (f'<g transform="translate(10,-54) rotate({tufo:.1f})">'
            f'<path d="M-6 6 C-22 -18 -14 -40 6 -46 C2 -32 4 -20 8 -8 C12 -30 30 -42 46 -36 C32 -28 24 -16 20 -2 '
            f'C32 -14 46 -16 56 -6 C40 -4 28 2 18 12 Z" fill="#8F99B8" stroke="{OUT}" stroke-width="6" stroke-linejoin="round"/></g>')
    # bico: mandíbula de baixo, de cima e a carúncula branca
    out += (f'<g transform="rotate({-op:.1f} -52 12)"><path d="M-54 14 Q-76 16 -88 20 Q-72 32 -50 24 Z" fill="#D9A03C" stroke="{OUT}" '
            f'stroke-width="5" stroke-linejoin="round"/></g>'
            f'<path d="M-52 -8 Q-82 -4 -106 18 Q-100 24 -92 19 Q-72 20 -52 18 Z" fill="#F2BC4B" stroke="{OUT}" stroke-width="5" stroke-linejoin="round"/>'
            f'<path d="M-52 -10 Q-70 -14 -78 -2 Q-66 8 -52 3 Z" fill="#F7F3EE" stroke="{OUT}" stroke-width="4" stroke-linejoin="round"/>')
    out += _eye(expr, -18, -8, blink)
    if expr in ("convencido", "feliz"):   # sorriso de canto
        out += f'<path d="M-50 27 Q-38 36 -24 27 M-24 27 Q-21 25 -20 21" fill="none" stroke="{OUT}" stroke-width="5" stroke-linecap="round"/>'
    out += '<ellipse cx="6" cy="24" rx="16" ry="9" fill="#F59AA8" opacity="0.55"/>'
    return out + "</g>"


def pombo(pose="parado", t=0.0, expr=None, face=-1, tufo=0.0, bico=0.0, blink=False):
    """Devolve o pombo como grupo SVG (ver a documentação no topo do ficheiro)."""
    expr = expr or {"convencido": "convencido", "pousado": "convencido"}.get(pose, "normal")
    breath = math.sin(t * 2 * math.pi * 0.8)
    hx, hy, rot = -58.0, -214.0 + 2 * breath, 0.0       # centro da cabeça
    bob, lean = 0.0, 0.0
    legs_back, legs_front = "", ""
    if pose == "parado":
        legs_back = _leg(34, -62, 40, -4)
        legs_front = _leg(-6, -56, -8, 0)
    elif pose == "andar":
        ph = t * 2 * math.pi * 2.2
        bob = -7 * abs(math.sin(ph))
        hx += 16 * math.sin(ph * 2)                       # cabeça de pombo: para a frente e para trás
        rot = 4 * math.sin(ph * 2)
        s1, s2 = math.sin(ph), -math.sin(ph)
        legs_back = _leg(30, -62 + bob, 34 + 34 * s2, -4 - 20 * max(0.0, math.cos(ph + math.pi)))
        legs_front = _leg(-4, -56 + bob, -6 + 34 * s1, -20 * max(0.0, math.cos(ph)))
    elif pose == "convencido":
        hx, hy, rot = -44.0, -232.0 + 3 * breath, 13.0    # queixo no ar
        lean = 3.0
        legs_back = _leg(40, -62, 54, -4)
        legs_front = _leg(-10, -56, -26, 0)
    elif pose == "pousado":
        hx, hy, rot = -52.0, -184.0 + 3 * breath, 7.0
        bob = 34.0
    elif pose == "voar":
        hx, hy, rot = -88.0, -190.0, -4.0
        bob = -7 * math.sin(t * 2 * math.pi * 3.2 - 1.2)
        legs_back = _leg(44, -66 + bob, 70, -36 + bob)
        legs_front = _leg(14, -60 + bob, 38, -28 + bob)

    puff = 1.07 if pose in ("convencido", "pousado") else 1.0
    brx, bry = 98 * puff, 76 * puff + 1.5 * breath
    bcx, bcy = 6.0, -118.0 + bob
    if pose == "pousado":
        bcy, brx, bry = -80.0, 120.0, 80.0 + 1.5 * breath
    hyy = hy if pose == "pousado" else hy + bob

    tail = f"M{bcx + 54:.0f} {bcy - 30:.0f} L{bcx + 168:.0f} {bcy + 26:.0f} Q{bcx + 172:.0f} {bcy + 56:.0f} {bcx + 142:.0f} {bcy + 56:.0f} L{bcx + 44:.0f} {bcy + 44:.0f} Z"
    if pose == "pousado":
        tail = "M62 -108 L180 -62 Q188 -34 156 -32 L66 -22 Z"
    neck = (f"M{hx - 46:.1f} {hyy + 12:.1f} C{hx - 40:.1f} {hyy + 56:.1f} {bcx - 104:.1f} {bcy - 44:.1f} {bcx - 88:.1f} {bcy + 8:.1f} "
            f"L{bcx + 52:.1f} {bcy - 38:.1f} C{hx + 70:.1f} {bcy - 72:.1f} {hx + 52:.1f} {hyy + 46:.1f} {hx + 54:.1f} {hyy:.1f} Z")
    shapes = [
        f'<ellipse cx="{bcx:.1f}" cy="{bcy:.1f}" rx="{brx:.1f}" ry="{bry:.1f}" transform="rotate({(-14 if pose == "voar" else 12) if pose != "pousado" else 0} {bcx} {bcy:.1f})"',
        f'<path d="{neck}"',
        f'<circle cx="{hx:.1f}" cy="{hyy:.1f}" r="60"',
    ]
    out = _defs() + f'<g transform="scale({-face},1) rotate({lean:.1f})">'
    if pose == "voar":
        flap = math.sin(t * 2 * math.pi * 3.2)
        out += _flying_wing(30 + 52 * flap, far=True)
    out += legs_back
    out += f'<path d="{tail}" fill="#69718F" stroke="{OUT}" stroke-width="{OW}" stroke-linejoin="round"/>'
    out += f'<path d="M{bcx + 140:.0f} {bcy + (16 if pose != "pousado" else 22):.0f} L{bcx + 128:.0f} {bcy + 50:.0f}" stroke="#3F4560" stroke-width="14" stroke-linecap="round"/>'
    # contorno único da silhueta: primeiro os traços, depois os preenchimentos por cima
    out += "".join(f'{s} fill="{OUT}" stroke="{OUT}" stroke-width="{OW * 2}" stroke-linejoin="round"/>' for s in shapes)
    out += "".join(f'{s} fill="url(#pbBody)"/>' for s in shapes)
    out += f'<ellipse cx="{bcx - 34:.1f}" cy="{bcy + 18:.1f}" rx="54" ry="42" fill="url(#pbBelly)"/>'
    # gola irisada no pescoço
    ny = (hyy + bcy) / 2
    out += (f'<path d="M{hx - 38:.1f} {hyy + 42:.1f} Q{hx + 6:.1f} {hyy + 66:.1f} {hx + 56:.1f} {hyy + 34:.1f} '
            f'Q{hx + 66:.1f} {ny + 8:.1f} {hx + 74:.1f} {ny + 18:.1f} Q{hx + 14:.1f} {ny + 52:.1f} {hx - 40:.1f} {ny + 26:.1f} '
            f'Q{hx - 34:.1f} {ny:.1f} {hx - 38:.1f} {hyy + 42:.1f} Z" fill="url(#pbNeck)"/>'
            f'<path d="M{hx - 26:.1f} {ny + 18:.1f} Q{hx + 10:.1f} {ny + 30:.1f} {hx + 44:.1f} {ny + 14:.1f}" fill="none" stroke="#D8F5EE" '
            f'stroke-width="5" stroke-linecap="round" opacity="0.6"/>')
    out += legs_front
    if pose == "voar":
        out += _flying_wing(22 + 55 * math.sin(t * 2 * math.pi * 3.2))
    elif pose == "convencido":
        out += _hip_wing()
    elif pose == "pousado":
        out += f'<g transform="translate(2,30)">{_folded_wing()}</g>'
    else:
        out += f'<g transform="translate(0,{bob:.1f})">{_folded_wing()}</g>'
    out += _head_front(expr, hx, hyy, rot, blink, tufo, bico)
    return out + "</g>"


def pena(ang=0.0, k=1.0):
    """Pena solta do pombo."""
    return (f'<g transform="rotate({ang:.0f}) scale({k:.2f})"><path d="M-34 0 Q-6 -20 34 -4 Q6 16 -34 0 Z" fill="#AEB6CD" '
            f'stroke="{OUT}" stroke-width="4" stroke-linejoin="round"/><path d="M-40 1 Q0 -3 26 -4" fill="none" stroke="{OUT}" '
            f'stroke-width="3" stroke-linecap="round"/></g>')


# ---------------------------------------------------------------- cenário

W, H = 1080, 1920


def ceu(t, horizon=1250):
    """Céu quente de fim de tarde, sol a pôr-se, raios e nuvens (o movimento fecha o loop em 10 s)."""
    w = 2 * math.pi / 10
    out = ('<defs>'
           '<linearGradient id="skyP" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6A5A9E"/>'
           '<stop offset="0.28" stop-color="#B8689A"/><stop offset="0.52" stop-color="#EE7F78"/>'
           '<stop offset="0.68" stop-color="#FBA662"/><stop offset="0.82" stop-color="#FFD27E"/><stop offset="1" stop-color="#FFE3A6"/></linearGradient>'
           '<radialGradient id="glowP" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#FFF2B8" stop-opacity="0.95"/>'
           '<stop offset="0.45" stop-color="#FFD279" stop-opacity="0.45"/><stop offset="1" stop-color="#FFC46A" stop-opacity="0"/></radialGradient>'
           '<linearGradient id="sunP" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFF6C9"/>'
           '<stop offset="1" stop-color="#FFB454"/></linearGradient>'
           '</defs>'
           f'<rect width="{W}" height="{H}" fill="url(#skyP)"/>')
    sx, sy = 810, 1010
    out += f'<circle cx="{sx}" cy="{sy}" r="{560 + 14 * math.sin(w * t * 2):.0f}" fill="url(#glowP)"/>'
    for i in range(11):
        a = math.pi * (1.02 + i * 0.096) + 0.025 * math.sin(w * t + i)
        da = 0.022
        out += (f'<polygon points="{sx},{sy} {sx + 950 * math.cos(a - da):.0f},{sy + 950 * math.sin(a - da):.0f} '
                f'{sx + 950 * math.cos(a + da):.0f},{sy + 950 * math.sin(a + da):.0f}" fill="#FFF0BE" opacity="0.09"/>')
    out += f'<circle cx="{sx}" cy="{sy}" r="165" fill="url(#sunP)"/>'
    for x, y, k, c, op, ph in [(180, 650, 1.1, "#FFB3A0", 0.75, 0.0), (880, 590, 0.8, "#F59AA6", 0.7, 2.0),
                               (500, 800, 0.9, "#FFC59A", 0.65, 4.0), (700, 150, 1.2, "#9A74AE", 0.55, 1.0),
                               (120, 170, 0.9, "#A57BB0", 0.5, 3.0), (940, 1040, 1.0, "#F58F72", 0.6, 5.0)]:
        cx = x + 26 * math.sin(w * t + ph)
        out += (f'<g transform="translate({cx:.1f},{y}) scale({k})" fill="{c}" opacity="{op}">'
                '<ellipse cx="0" cy="0" rx="190" ry="26"/><ellipse cx="-50" cy="-20" rx="90" ry="32"/>'
                '<ellipse cx="50" cy="-14" rx="76" ry="26"/><ellipse cx="90" cy="14" rx="130" ry="18"/></g>')
    return out


def _skyline(base, tops, color, windows=None):
    """Fila de casas genéricas (telhados de duas águas, planos, chaminés)."""
    out = ""
    for i, (x, w_, h_, kind) in enumerate(tops):
        y = base - h_
        if kind == "bico":
            d = f"M{x} {H} L{x} {y} L{x + w_ / 2} {y - 62} L{x + w_} {y} L{x + w_} {H} Z"
        else:
            d = f"M{x} {H} L{x} {y} L{x + w_} {y} L{x + w_} {H} Z"
        out += f'<path d="{d}" fill="{color}"/>'
        if i % 2 == 0:
            out += f'<rect x="{x + w_ * 0.72:.0f}" y="{y - 52}" width="26" height="64" fill="{color}"/>'
        if windows and i % 3 != 1:
            for j in range(2):
                out += f'<rect x="{x + 28 + j * 52}" y="{y + 34}" width="22" height="30" rx="4" fill="{windows}" opacity="0.8"/>'
    return out


def cidade():
    """Silhuetas genéricas ao fundo, em duas camadas, com antenas."""
    far = [(-30, 190, 120, "bico"), (150, 140, 180, "reto"), (280, 210, 100, "bico"), (480, 150, 140, "reto"),
           (620, 190, 80, "bico"), (800, 150, 130, "reto"), (940, 180, 150, "bico")]
    near = [(-60, 230, 70, "reto"), (160, 200, 20, "bico"), (350, 170, 60, "reto"), (510, 240, 0, "bico"),
            (740, 190, 40, "reto"), (920, 220, 50, "bico")]
    out = _skyline(1250, far, "#B8607A") + _skyline(1330, near, "#7E4468", windows="#FFD27E")
    for x, y in [(245, 1070), (870, 1060), (1010, 1240)]:
        out += (f'<path d="M{x} {y + 90} L{x} {y} M{x - 34} {y + 8} L{x + 34} {y + 8} M{x - 26} {y + 26} L{x + 26} {y + 26} '
                f'M{x - 18} {y + 44} L{x + 18} {y + 44}" fill="none" stroke="#7E4468" stroke-width="6" stroke-linecap="round"/>')
    return out


def chamine(x, y_base, t):
    """Chaminé de tijolo com chapéu e um fio de fumo."""
    w_, h_ = 210, 430
    top = y_base - h_
    out = ""
    for i in range(4):
        p = ((t / 10) * 4 + i / 4) % 1
        out += (f'<circle cx="{x + 105 - 90 * p + 14 * math.sin(p * 7):.0f}" cy="{top - 70 - 190 * p:.0f}" r="{18 + 34 * p:.0f}" '
                f'fill="#FFE6D6" opacity="{0.36 * math.sin(math.pi * p):.2f}"/>')
    out += (f'<defs><linearGradient id="chP" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#8E4436"/>'
            f'<stop offset="1" stop-color="#D4704C"/></linearGradient></defs>'
            f'<rect x="{x}" y="{top}" width="{w_}" height="{h_ + 20}" fill="url(#chP)" stroke="{OUT}" stroke-width="7"/>')
    for r in range(9):
        yy = top + 44 + r * 46
        out += f'<path d="M{x + 4} {yy} L{x + w_ - 4} {yy}" stroke="#F2B592" stroke-width="5" opacity="0.55"/>'
        off = 38 if r % 2 else 88
        for j in range(3):
            xx = x + off + j * 100 - (30 if r % 2 else 0)
            if x + 8 < xx < x + w_ - 8:
                out += f'<path d="M{xx} {yy - 44} L{xx} {yy}" stroke="#F2B592" stroke-width="5" opacity="0.55"/>'
    out += (f'<rect x="{x - 22}" y="{top - 34}" width="{w_ + 44}" height="44" rx="10" fill="#B9806A" stroke="{OUT}" stroke-width="7"/>'
            f'<rect x="{x + 66}" y="{top - 90}" width="78" height="60" rx="10" fill="#C9603F" stroke="{OUT}" stroke-width="7"/>'
            f'<rect x="{x + w_ - 18}" y="{top + 8}" width="12" height="{h_}" fill="#FFC58A" opacity="0.55"/>')
    return out


def telhado(ridge):
    """Telhado em primeiro plano: cumeeira horizontal em 'ridge' (onde se sentam) e fiadas de telhas para baixo."""
    out = ('<defs><linearGradient id="tileP" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#EC8A55"/><stop offset="1" stop-color="#B34E35"/></linearGradient>'
           '<linearGradient id="roofShade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3A1530" stop-opacity="0"/>'
           '<stop offset="1" stop-color="#3A1530" stop-opacity="0.55"/></linearGradient></defs>'
           f'<rect x="0" y="{ridge + 20}" width="{W}" height="{H - ridge - 20}" fill="#8E3B2C"/>')
    rows = []
    y, tw, th = ridge + 26, 108, 82
    while y < H + 40:
        rows.append((y, tw, th))
        y += th * 0.82
        tw *= 1.09
        th *= 1.09
    # de baixo para cima: cada fiada de cima tapa o topo da de baixo
    for i in range(len(rows) - 1, -1, -1):
        y, tw, th = rows[i]
        x = -tw * (0.5 if i % 2 else 0.0) - 10
        while x < W + tw:
            out += (f'<path d="M{x:.0f} {y - 14:.0f} L{x + tw:.0f} {y - 14:.0f} L{x + tw:.0f} {y + th * 0.62:.0f} '
                    f'Q{x + tw:.0f} {y + th:.0f} {x + tw / 2:.0f} {y + th:.0f} Q{x:.0f} {y + th:.0f} {x:.0f} {y + th * 0.62:.0f} Z" '
                    f'fill="url(#tileP)" stroke="#6E2B22" stroke-width="5" stroke-linejoin="round"/>'
                    f'<path d="M{x + tw * 0.8:.0f} {y + 6:.0f} Q{x + tw * 0.86:.0f} {y + th * 0.7:.0f} {x + tw * 0.56:.0f} {y + th * 0.86:.0f}" '
                    f'fill="none" stroke="#FFC183" stroke-width="7" stroke-linecap="round" opacity="0.5"/>')
            x += tw
    out += f'<rect x="0" y="{ridge + 20}" width="{W}" height="{H - ridge - 20}" fill="url(#roofShade)"/>'
    # cumeeira: telhas redondas em fila
    x = -40
    while x < W + 40:
        out += (f'<rect x="{x}" y="{ridge - 14}" width="150" height="58" rx="29" fill="#E57E4C" stroke="#6E2B22" stroke-width="6"/>'
                f'<path d="M{x + 28} {ridge - 1} L{x + 116} {ridge - 1}" stroke="#FFD096" stroke-width="9" stroke-linecap="round" opacity="0.75"/>')
        x += 134
    return out


def almofada(squash=0.0):
    """Almofada fofa com borlas; (0,0) é o centro da base. squash 0..1 afunda-a. O topo fica a ~-92*(1-0.3*squash)."""
    sy = 1 - 0.3 * squash
    sx = 1 + 0.07 * squash
    out = ('<defs><linearGradient id="cushP" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5FC4BC"/>'
           '<stop offset="1" stop-color="#25757F"/></linearGradient></defs>'
           f'<g transform="scale({sx:.3f},{sy:.3f})">'
           f'<path d="M-250 -14 Q-226 -52 -236 -94 Q-120 -120 0 -108 Q120 -120 236 -94 Q226 -52 250 -14 Q130 14 0 4 Q-130 14 -250 -14 Z" '
           f'fill="url(#cushP)" stroke="{OUT}" stroke-width="7" stroke-linejoin="round"/>'
           f'<path d="M-214 -80 Q-110 -100 0 -90 Q110 -100 214 -80" fill="none" stroke="#B9F0E6" stroke-width="9" stroke-linecap="round" opacity="0.75"/>'
           f'<path d="M-222 -30 Q-110 -12 0 -20 Q110 -12 222 -30" fill="none" stroke="#F6C343" stroke-width="7" stroke-dasharray="18 14" stroke-linecap="round"/>')
    for x, y, s in [(-250, -14, -1), (250, -14, 1), (-236, -94, -1), (236, -94, 1)]:
        out += (f'<path d="M{x} {y} l{s * 26} {18} l{-s * 22} {12} Z" fill="#F6C343" stroke="{OUT}" stroke-width="5" stroke-linejoin="round"/>'
                f'<circle cx="{x}" cy="{y}" r="11" fill="#F6C343" stroke="{OUT}" stroke-width="5"/>')
    return out + "</g>"


def foco_de_sol(x, y, k=1.0):
    """O 'lugar bom': mancha de luz quente à volta da almofada."""
    return ('<defs><radialGradient id="spotP" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#FFF3B0" stop-opacity="0.85"/>'
            '<stop offset="0.6" stop-color="#FFD76E" stop-opacity="0.38"/><stop offset="1" stop-color="#FFD76E" stop-opacity="0"/></radialGradient></defs>'
            f'<ellipse cx="{x}" cy="{y}" rx="{360 * k:.0f}" ry="{110 * k:.0f}" fill="url(#spotP)"/>')
