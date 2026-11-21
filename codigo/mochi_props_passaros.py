"""Adereços do Short 'passaros': janela com céu, ramo com folhas, pássaros e a cauda do Mochi animada."""
import math

from mochi_kit import mochi
from mochi_kit2 import STYLES, _tail

INK = "#2B2B2B"


def mochi_cauda(expr, ang, mouth_open=0.0, blink=False):
    """O mesmo Mochi (mochi_kit), só com a cauda a rodar em torno da base (a abanar)."""
    s = STYLES["B"]
    o = f'stroke="{s["outline"]}" stroke-width="{s["ow"]}" stroke-linejoin="round"'
    tail = _tail(s, o)
    svg = mochi(expr, blink, mouth_open=mouth_open)
    if tail not in svg:
        return svg
    return svg.replace(tail, f'<g transform="rotate({ang:.1f} 262 306)">{tail}</g>')


def janela(x0, y0, x1, y1):
    """Janela com céu, nuvens e caixilho. Devolve (fundo, caixilho): o fundo vai antes dos pássaros, o caixilho depois."""
    w, h = x1 - x0, y1 - y0
    bg = (f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="#BFE3F6"/>'
          f'<rect x="{x0}" y="{y0 + h * 0.62:.0f}" width="{w}" height="{h * 0.38:.0f}" fill="#CDE9D2"/>'
          f'<ellipse cx="{x0 + w * 0.25:.0f}" cy="{y0 + h * 0.2:.0f}" rx="120" ry="40" fill="#FFFFFF" opacity="0.9"/>'
          f'<ellipse cx="{x0 + w * 0.34:.0f}" cy="{y0 + h * 0.17:.0f}" rx="80" ry="36" fill="#FFFFFF" opacity="0.9"/>'
          f'<ellipse cx="{x0 + w * 0.7:.0f}" cy="{y0 + h * 0.3:.0f}" rx="100" ry="34" fill="#FFFFFF" opacity="0.8"/>')
    fr = (f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="none" stroke="#FFFFFF" stroke-width="22"/>'
          f'<rect x="{x0 - 11}" y="{y0 - 11}" width="{w + 22}" height="{h + 22}" fill="none" stroke="{INK}" stroke-width="6"/>'
          f'<rect x="{x0 + 11}" y="{y0 + 11}" width="{w - 22}" height="{h - 22}" fill="none" stroke="{INK}" stroke-width="4"/>'
          f'<line x1="{(x0 + x1) / 2:.0f}" y1="{y0}" x2="{(x0 + x1) / 2:.0f}" y2="{y1}" stroke="#FFFFFF" stroke-width="16"/>'
          f'<path d="M{x0 + 30} {y0 + 60} L{x0 + 120} {y0 + 30} M{x0 + 40} {y0 + 130} L{x0 + 190} {y0 + 40}" stroke="#FFFFFF" stroke-width="10" '
          f'stroke-linecap="round" opacity="0.55"/>')
    return bg, fr


def galho(x_right, y):
    """Ramo com folhas que entra pela direita e acaba à esquerda, a olhar para dentro da janela."""
    out = (f'<path d="M{x_right + 40} {y + 30} Q{x_right - 250} {y + 16} {x_right - 520} {y - 6}" fill="none" stroke="#7A4B27" '
           f'stroke-width="22" stroke-linecap="round"/>'
           f'<path d="M{x_right + 40} {y + 30} Q{x_right - 250} {y + 16} {x_right - 520} {y - 6}" fill="none" stroke="#9B6538" '
           f'stroke-width="8" stroke-linecap="round"/>')
    for dx, dy, r in [(-60, 40, 20), (-200, 40, -30), (-330, 30, 20), (-450, 8, -25), (-130, -4, -40)]:
        cx, cy = x_right + dx, y + dy
        out += (f'<ellipse cx="{cx}" cy="{cy}" rx="22" ry="44" fill="#5DAA5B" stroke="{INK}" stroke-width="4" '
                f'transform="rotate({r + 60} {cx} {cy})"/>')
    return out


def passaro(flap=0.0, sitting=False, face=-1, tilt=0.0, color="#5A8BCC"):
    """Pássaro de ~120 px, centrado em (0,0) (os pés em y=+62). face=-1 olha para a esquerda. flap: -1..1 (asa)."""
    wing_rot = -50 * flap if not sitting else 0
    out = f'<g transform="scale({-face},1) rotate({tilt:.1f})">'
    if sitting:
        out += f'<path d="M-8 52 L-8 70 M12 52 L12 70" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'
    out += (f'<path d="M48 10 L96 -6 L88 26 Z" fill="{color}" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'   # cauda
            f'<ellipse cx="0" cy="12" rx="60" ry="50" fill="{color}" stroke="{INK}" stroke-width="6"/>'
            f'<ellipse cx="-14" cy="30" rx="34" ry="26" fill="#F7EBD0"/>'
            f'<circle cx="-34" cy="-18" r="30" fill="{color}" stroke="{INK}" stroke-width="6"/>'
            f'<circle cx="-42" cy="-24" r="7" fill="#fff"/><circle cx="-44" cy="-23" r="4" fill="{INK}"/>'
            f'<path d="M-62 -18 L-92 -10 L-62 -4 Z" fill="#F6C343" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
            f'<g transform="rotate({wing_rot:.0f} 10 6)"><ellipse cx="14" cy="10" rx="36" ry="22" fill="#3F6FB0" stroke="{INK}" stroke-width="5" '
            f'transform="rotate({-18 if sitting else -30} 14 10)"/></g></g>')
    return out
