"""Render dos Shorts novos: previews e frames vão para uma pasta temporária (fora do git); wav de ../musica, mp4 para ../videos."""
import os
import subprocess
import sys
import tempfile

import cairosvg
from mochi_cena import FPS
from mochi_kit import MOCHI_VF

DIR = os.path.dirname(os.path.abspath(__file__))
TMP = os.environ.get("MOCHI_TMP", os.path.join(tempfile.gettempdir(), "mochi_tmp"))


def render(name, frame_svg, total):
    os.makedirs(TMP, exist_ok=True)
    if len(sys.argv) > 1:
        for s in sys.argv[1:]:
            cairosvg.svg2png(bytestring=frame_svg(float(s)).encode(), write_to=os.path.join(TMP, f"prev_{name}_{s}.png"))
        print(TMP)
        return
    frames = os.path.join(TMP, f"frames_{name}")
    os.makedirs(frames, exist_ok=True)
    for n in range(int(FPS * total)):
        cairosvg.svg2png(bytestring=frame_svg(n / FPS).encode(), write_to=os.path.join(frames, f"f{n:04d}.png"))
    out = os.path.join(DIR, "..", "videos", f"mochi_{name}.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS),
                    "-i", os.path.join(frames, "f%04d.png"), "-i", os.path.join(DIR, "..", "musica", f"musica_{name}.wav"),
                    "-vf", MOCHI_VF, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", out], check=True)
    print(os.path.abspath(out))
