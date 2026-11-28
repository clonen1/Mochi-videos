"""A Planta: a confidente silenciosa do Mochi (personagem recorrente, reutilizável).

Não tem cara nem boca: reage SÓ com pequenos movimentos de folhas. Marca registada: vaso de barro com uma faixa
creme com três pontinhos, folhas redondas em forma de gota e, desde "Chuva", uma folha nova clarinha e uma flor.

Uso:  planta(t, ...) devolve SVG com a origem no centro da BASE do vaso. Com escala 1 mede cerca de 190 x 460.
      Envolver em <g transform="translate(x,y) scale(s)">.
  murcha     0 viçosa .. 1 caída e amarelada
  atencao    0..1  as folhas de cima "arrebitam" (está a ouvir)
  aceno      -1..1 as folhas de cima baixam e sobem (sim com a cabeça)
  tremor     0..1  tremelique rápido (riso ou susto)
  toque      0..1  a folha de baixo estica-se com carinho (lado -1 esquerda, 1 direita)
  descanso   0..1  folhas recolhidas, a dormir
  folha_nova 0..1  rebento no topo a desenrolar-se
  flor       0..1  botão a abrir
  uid        prefixo dos gradientes (mudar se houver duas plantas no mesmo SVG)
"""
import math

OUT = "#6B3A18"        # contorno do vaso (castanho escuro)
LOUT = "#3F5A24"       # contorno das folhas


def _clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def _mix(c1, c2, u):
    a, b = (int(c1[i:i + 2], 16) for i in (1, 3, 5)), (int(c2[i:i + 2], 16) for i in (1, 3, 5))
    return "#" + "".join(f"{round(x + (y - x) * u):02X}" for x, y in zip(a, b))


def _defs(uid, murcha):
    c1 = _mix("#A6DD7C", "#C9C274", murcha)
    c2 = _mix("#5DAA55", "#98914A", murcha)
    return (f'<defs><linearGradient id="{uid}_folha" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c1}"/>'
            f'<stop offset="1" stop-color="{c2}"/></linearGradient>'
            f'<linearGradient id="{uid}_nova" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#E4F8A8"/>'
            f'<stop offset="1" stop-color="#92CF5C"/></linearGradient>'
            f'<linearGradient id="{uid}_vaso" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#E9915F"/>'
            f'<stop offset="0.45" stop-color="#D9754A"/><stop offset="1" stop-color="#A94F30"/></linearGradient>'
            f'<radialGradient id="{uid}_petala" cx="0.5" cy="0.6" r="0.7"><stop offset="0" stop-color="#FFF6EA"/>'
            f'<stop offset="1" stop-color="#F59DB4"/></radialGradient></defs>')


def _leaf(uid, x, y, ang, length, width, curl=0.0, fill="folha", petiole=22):
    """Folha em gota: nasce em (x, y), aponta para `ang` (graus, -90 é para cima). `curl` dobra a ponta para baixo."""
    if length < 3:
        return ""
    a = math.radians(ang)
    px, py = x + math.cos(a) * petiole, y + math.sin(a) * petiole
    down = 1 if math.cos(a) >= 0 else -1          # "para baixo" no referencial rodado
    L, W, c = length, width, curl * length * 0.28 * down
    d = (f"M0 0 C{L * 0.12:.1f} {-W:.1f} {L * 0.72:.1f} {-W * 1.05 + c * 0.35:.1f} {L:.1f} {c:.1f} "
         f"C{L * 0.74:.1f} {W * 0.95 + c * 0.55:.1f} {L * 0.14:.1f} {W:.1f} 0 0Z")
    return (f'<path d="M{x:.1f} {y:.1f} L{px:.1f} {py:.1f}" stroke="{LOUT}" stroke-width="9" stroke-linecap="round"/>'
            f'<g transform="translate({px:.1f},{py:.1f}) rotate({ang:.1f})">'
            f'<path d="{d}" fill="url(#{uid}_{fill})" stroke="{LOUT}" stroke-width="5" stroke-linejoin="round"/>'
            f'<path d="M8 0 Q{L * 0.5:.1f} {c * 0.15 - 3:.1f} {L * 0.84:.1f} {c * 0.75:.1f}" fill="none" stroke="#E8F7C0" '
            f'stroke-width="3.5" stroke-linecap="round" opacity="0.75"/></g>')


def _flower(uid, x, y, k):
    if k <= 0.01:
        return ""
    op = _clamp(k * 3)
    grow = _clamp(k * 2.2)
    opening = _clamp((k - 0.35) / 0.65)
    out = f'<g transform="translate({x:.1f},{y:.1f}) scale({0.35 + 0.65 * grow:.3f})" opacity="{op:.2f}">'
    for i in range(5):
        a = -90 + (i - 2) * (14 + 58 * opening)
        out += (f'<path transform="rotate({a:.1f})" d="M0 0 C10 -24 50 -22 {34 + 12 * opening:.0f} 0 C50 22 10 24 0 0Z" '
                f'fill="url(#{uid}_petala)" stroke="#A8476A" stroke-width="4" stroke-linejoin="round"/>')
    out += (f'<circle r="{7 + 9 * opening:.1f}" fill="#F6C343" stroke="#A86A1B" stroke-width="4"/>'
            f'<circle cx="-4" cy="-4" r="{3 * opening:.1f}" fill="#FFF3B0"/></g>')
    return out


def planta_vaso(uid="pl"):
    return ('<ellipse cx="0" cy="2" rx="86" ry="13" fill="#2A160A" opacity="0.18"/>'
            f'<path d="M-76 -128 L76 -128 L58 -10 Q55 2 40 2 L-40 2 Q-55 2 -58 -10 Z" fill="url(#{uid}_vaso)" stroke="{OUT}" stroke-width="6" stroke-linejoin="round"/>'
            '<path d="M-69 -82 L69 -82 L63 -44 L-63 -44 Z" fill="#FBE9CF"/>'
            '<circle cx="-24" cy="-63" r="6" fill="#D9754A"/><circle cx="0" cy="-63" r="6" fill="#D9754A"/><circle cx="24" cy="-63" r="6" fill="#D9754A"/>'
            f'<rect x="-88" y="-158" width="176" height="36" rx="12" fill="url(#{uid}_vaso)" stroke="{OUT}" stroke-width="6"/>'
            '<path d="M-74 -148 L20 -148" stroke="#F7B891" stroke-width="6" stroke-linecap="round" opacity="0.8"/>')


def planta(t, murcha=0.0, atencao=0.0, aceno=0.0, tremor=0.0, toque=0.0, lado=-1, descanso=0.0,
           folha_nova=0.0, flor=0.0, uid="pl"):
    w = _clamp(murcha)
    sway = math.sin(t * 1.3) * (1 - 0.5 * w)
    topx = 46 * w + 3 * sway
    topy = -338 + 62 * w + 14 * descanso
    c = (-10 + 4 * w, -270 + 10 * w)

    def stem(u):
        p0 = (0.0, -146.0)
        return tuple((1 - u) ** 2 * p0[i] + 2 * (1 - u) * u * c[i] + u * u * (topx, topy)[i] for i in range(2))

    out = _defs(uid, w) + planta_vaso(uid)
    out += f'<ellipse cx="0" cy="-157" rx="70" ry="9" fill="#5A3A22" stroke="{OUT}" stroke-width="4"/>'
    d = f"M0 -156 Q{c[0]:.1f} {c[1]:.1f} {topx:.1f} {topy:.1f}"
    out += (f'<path d="{d}" fill="none" stroke="{LOUT}" stroke-width="17" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="{_mix("#6FB257", "#9A9650", w)}" stroke-width="8" stroke-linecap="round"/>')
    # (u no caule, ângulo viçosa, ângulo murcha, comprimento, largura, fase, quanto é "folha de cima")
    leaves = [
        (0.20, -12, 30, 98, 36, 0.4, 0.2),
        (0.46, -158, -214, 100, 37, 1.9, 0.4),
        (0.62, -28, 36, 108, 40, 3.1, 0.6),
        (0.86, -146, -236, 96, 37, 4.4, 0.9),
        (1.00, -52, 50, 94, 35, 5.2, 1.0),
    ]
    for i, (u, a0, a1, ln, wd, ph, top) in enumerate(leaves):
        x, y = stem(u)
        left = math.cos(math.radians(a0)) < 0
        side = -1 if left else 1
        ang = a0 + (a1 - a0) * w
        ang += 2.2 * math.sin(t * 1.3 + ph)
        ang += -side * 20 * atencao * top                      # arrebita
        ang += side * 24 * aceno * top                         # acena
        ang += 9 * tremor * math.sin(t * 34 + ph * 2)
        ang += side * 30 * descanso * (0.5 + 0.5 * top)
        out += _leaf(uid, x, y, ang, ln * (1 - 0.08 * w), wd * (1 - 0.14 * w), 0.15 + 1.0 * w + 0.4 * descanso,
                     petiole=22 + 22 * w)
    # folha de baixo, a do carinho
    x, y = stem(0.10)
    k = _clamp(toque)
    base_a = (172 - 46 * w) if lado < 0 else (8 + 46 * w)
    reach_a = (212 if lado < 0 else -32)
    ang = base_a + (reach_a - base_a) * k + 2 * math.sin(t * 1.5) + 6 * tremor * math.sin(t * 31)
    out += _leaf(uid, x, y, ang, 86 + 50 * k, 32 + 4 * k, 0.2 + 0.8 * w * (1 - k) + 0.7 * k, petiole=22 + 34 * k)
    # rebento novo e flor
    if folha_nova > 0.01:
        n = _clamp(folha_nova)
        out += _leaf(uid, topx, topy, -112 + 4 * math.sin(t * 2.1) - 40 * (1 - n), 24 + 82 * n, 5 + 31 * n * n,
                     1.1 * (1 - n), "nova", petiole=12 + 24 * n)
    if flor > 0.01:
        fx, fy = topx + 56, topy - 72 - 24 * _clamp(flor)
        out += (f'<path d="M{topx:.1f} {topy:.1f} Q{topx + 50:.1f} {topy - 22:.1f} {fx:.1f} {fy:.1f}" fill="none" stroke="{LOUT}" '
                f'stroke-width="8" stroke-linecap="round" opacity="{_clamp(flor * 4):.2f}"/>')
        out += _flower(uid, fx + 2 * math.sin(t * 1.7), fy, flor)
    return out


if __name__ == "__main__":
    import sys

    import cairosvg
    states = [dict(), dict(murcha=1), dict(atencao=1), dict(toque=1), dict(descanso=1), dict(folha_nova=1, flor=1)]
    body = "".join(f'<g transform="translate({200 + 330 * i},560)">{planta(0.0, uid=f"p{i}", **s)}</g>' for i, s in enumerate(states))
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="2050" height="620"><rect width="2050" height="620" fill="#C9D3DE"/>{body}</svg>'
    cairosvg.svg2png(bytestring=svg.encode(), write_to=sys.argv[1])
