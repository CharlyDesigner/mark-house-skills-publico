#!/usr/bin/env python3
"""Cuadros + mezcla -> MP4 por destino, en dos pasadas con bitrate objetivo.

  python3 exportar.py frames/ mezcla.wav --nombre MiVideo [--fps 30]

Sale:
  MiVideo_9x16.mp4      máster para Shorts / Reels / Facebook (12 Mbps)
  MiVideo_WhatsApp.mp4  estados de WhatsApp (3.4 Mbps, ~15 MB en 34 s)
El audio se normaliza a -14 LUFS / -1.5 dBTP antes de codificar.
Por qué dos pasadas y no CRF: el grano de película cambia en cada cuadro y con
CRF 17 un video de 34 s pesó 163 MB. Con bitrate objetivo el peso es predecible.
"""
import argparse, os, pathlib, subprocess, tempfile

DESTINOS = [('9x16', '12M', '256k'), ('WhatsApp', '3400k', '160k')]


def run(cmd):
    subprocess.run(cmd, check=True)


def main(a):
    frames = str(pathlib.Path(a.frames) / '%05d.jpg')
    tmp = tempfile.mkdtemp()
    audio = os.path.join(tmp, 'mezcla_norm.wav')
    run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', a.mezcla,
         '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', audio])
    nulo = 'NUL' if os.name == 'nt' else '/dev/null'
    for sufijo, vb, ab in DESTINOS:
        log = os.path.join(tmp, 'pass_' + sufijo)
        base = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-framerate', str(a.fps), '-i', frames]
        venc = ['-c:v', 'libx264', '-preset', 'slow', '-b:v', vb, '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-passlogfile', log]  # mismas opciones en las dos pasadas
        run(base + venc + ['-pass', '1', '-an', '-f', 'mp4', nulo])
        out = f'{a.nombre}_{sufijo}.mp4'
        run(base + ['-i', audio] + venc + ['-pass', '2', '-c:a', 'aac', '-b:a', ab,
                                           '-movflags', '+faststart', '-shortest', out])
        mb = os.path.getsize(out) / 1e6
        print(f'{out}: {mb:.1f} MB')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('frames'); ap.add_argument('mezcla')
    ap.add_argument('--nombre', default='video'); ap.add_argument('--fps', type=int, default=30)
    main(ap.parse_args())
