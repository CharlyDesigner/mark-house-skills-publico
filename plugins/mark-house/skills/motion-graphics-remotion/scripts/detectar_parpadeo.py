#!/usr/bin/env python3
"""
Encuentra cuadros que parpadean en un video ya renderizado.

  python3 detectar_parpadeo.py video.mp4 [umbral=5]

Un cuadro "malo" es uno que se parece poco a sus dos vecinos mientras los vecinos
sí se parecen entre ellos (A, B, A): así se ven los cuadros corruptos (mosaico,
negro, imagen sin cargar). Los cortes y movimientos rápidos no cuentan porque ahí
los vecinos también son distintos. Imprime los peores cuadros con su segundo y
sale con código 1 si hay alguno sobre el umbral. Requiere ffmpeg y numpy.
"""
import subprocess
import sys

import numpy as np

if len(sys.argv) < 2:
    sys.exit(__doc__)
video = sys.argv[1]
umbral = float(sys.argv[2]) if len(sys.argv) > 2 else 5.0
W, H = 108, 192
fps_txt = subprocess.run(
    ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", video],
    capture_output=True, text=True).stdout.strip().split(",")[0].split("\n")[0] or "30/1"
num, den = (fps_txt.split("/") + ["1"])[:2]
fps = float(num) / float(den)
crudo = subprocess.run(
    ["ffmpeg", "-v", "error", "-i", video, "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
    capture_output=True).stdout
cuadros = np.frombuffer(crudo, dtype=np.uint8).reshape(-1, H, W).astype(float)
res = []
for k in range(1, len(cuadros) - 1):
    a = np.abs(cuadros[k] - cuadros[k - 1]).mean()
    b = np.abs(cuadros[k] - cuadros[k + 1]).mean()
    c = np.abs(cuadros[k - 1] - cuadros[k + 1]).mean()
    res.append((min(a, b) - c, k))
res.sort(reverse=True)
malos = [r for r in res if r[0] > umbral]
print(f"{len(cuadros)} cuadros · {len(malos)} con parpadeo (umbral {umbral})")
for s, k in res[:10 if malos else 3]:
    print(f"  cuadro {k}  t={k / fps:.2f}s  puntaje={s:.1f}")
sys.exit(1 if malos else 0)
