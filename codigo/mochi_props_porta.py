"""Adereços do Short 'porta': porta de madeira que fecha e abre (visão de frente, dobradiça à direita)."""
import math

INK = "#2B2B2B"


def porta(open_amt, w=480, h=1140):
    """Porta com a base centrada em (0,0)=base da dobradiça (canto inferior direito). Estende-se para a esquerda.
    open_amt: 0 fechada, 1 aberta (a porta abre em direção a quem vê e fica estreita junto à dobradiça)."""
    a = math.radians(78) * open_amt
    ca, sa = math.cos(a), math.sin(a)

    def P(u, v):  # u: 0 dobradiça..1 aresta livre; v: 0 cima..1 baixo
        x = -w * u * ca
        sv = 1 + 0.12 * sa * u
        y = -h / 2 + (v - 0.5) * h * sv
        return f"{x:.1f},{y:.1f}"

    def poly(u0, v0, u1, v1, fill, sw=6):
        pts = " ".join([P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)])
        return f'<polygon points="{pts}" fill="{fill}" stroke="{INK}" stroke-width="{sw}" stroke-linejoin="round"/>'

    # vão da porta (interior iluminado)
    out = (f'<rect x="{-w - 14}" y="{-h - 14}" width="{w + 28}" height="{h + 14}" fill="#5B3A22" stroke="{INK}" stroke-width="7"/>'
           f'<rect x="{-w}" y="{-h}" width="{w}" height="{h}" fill="#FBE3A6"/>'
           f'<rect x="{-w}" y="{-h * 0.12:.0f}" width="{w}" height="{h * 0.12:.0f}" fill="#EBC99B"/>')
    out += poly(0, 0, 1, 1, "#B9784A", 7)
    out += poly(0.1, 0.07, 0.9, 0.45, "#C98C5C", 5)
    out += poly(0.1, 0.52, 0.9, 0.93, "#C98C5C", 5)
    hx, hy = P(0.88, 0.52).split(",")
    out += f'<circle cx="{hx}" cy="{hy}" r="{max(4, 18 * ca):.0f}" fill="#F6C343" stroke="{INK}" stroke-width="5"/>'
    return out


def lagrima(y_off=0.0):
    return ""


def nuvem(t, x=0, y=0):
    """Nuvem de chuva só para o Mochi (cerca de 330x150), com gotas a cair."""
    out = (f'<g transform="translate({x},{y})">'
           f'<ellipse cx="-70" cy="0" rx="80" ry="52" fill="#9AA6B8" stroke="{INK}" stroke-width="6"/>'
           f'<ellipse cx="20" cy="-30" rx="95" ry="62" fill="#A9B4C6" stroke="{INK}" stroke-width="6"/>'
           f'<ellipse cx="90" cy="8" rx="75" ry="46" fill="#9AA6B8" stroke="{INK}" stroke-width="6"/>'
           f'<rect x="-120" y="-10" width="270" height="44" rx="22" fill="#9AA6B8"/>')
    for i in range(7):
        u = (t * 1.6 + i / 7) % 1
        out += (f'<line x1="{-110 + i * 38}" y1="{40 + u * 150:.0f}" x2="{-116 + i * 38}" y2="{62 + u * 150:.0f}" '
                f'stroke="#5A8BCC" stroke-width="7" stroke-linecap="round" opacity="{1 - u:.2f}"/>')
    return out + "</g>"
