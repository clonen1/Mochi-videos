"""Foto de perfil nova do Mochi (visual B). Uso: python3 perfil_novo.py saida.png"""
import os, sys
import cairosvg
from mochi_kit import mochi

s = 3.2
tx = 540 - 190 * s
ty = 520 - 168 * s
sp = ""
for x, y, r in [(170, 230, 26), (900, 200, 20), (960, 700, 16), (130, 760, 18), (820, 120, 14)]:
    sp += (f'<path d="M{x} {y-r} Q{x} {y} {x+r} {y} Q{x} {y} {x} {y+r} Q{x} {y} {x-r} {y} Q{x} {y} {x} {y-r}Z" '
           'fill="#FFFFFF" opacity="0.9"/>')
svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1080">'
       '<defs><radialGradient id="g" cx="50%" cy="42%" r="70%"><stop offset="0" stop-color="#FFE9A8"/>'
       '<stop offset="1" stop-color="#FFB88A"/></radialGradient></defs>'
       '<rect width="1080" height="1080" fill="url(#g)"/>'
       '<circle cx="540" cy="520" r="400" fill="#FFF4D6" opacity="0.55"/>'
       + sp +
       f'<g transform="translate({tx:.0f},{ty:.0f}) scale({s})">{mochi("happy")}</g></svg>')
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "imagens", "mochi_perfil.png")
cairosvg.svg2png(bytestring=svg.encode(), write_to=out, output_width=1080, output_height=1080)
