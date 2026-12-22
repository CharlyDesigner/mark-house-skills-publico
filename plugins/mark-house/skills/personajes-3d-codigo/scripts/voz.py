#!/usr/bin/env python3
"""Junta las voces de los personajes y saca lo que necesita la animación.

    python3 voz.py guion.json salida        ->  salida.wav  salida.json  salida.ass

  .wav   mezcla con la voz al frente: música ~17 LU abajo al hablar y ~8 LU abajo en las pausas
  .json  volumen de cada voz a 120 Hz: mueve la boca (P3D.voz o video.mjs --voz)
  .ass   subtítulos palabra por palabra (video.mjs --subs)

guion.json:
{ "dur": 12, "tam": "1080x1920", "musica": "musica.mp3",
  "letra": "Poppins", "color": "#ffc65c",
  "voces": [ { "quien": "Nombre", "archivo": "v1.mp3", "inicio": 0.4, "pausa_max": 0.2,
               "texto": ["Primera frase|", "segunda,| tercera."] } ] }

"texto": un elemento por tramo entre pausas del audio (el script imprime cuántos encontró). "|" corta el subtítulo.
Si no coinciden, reparte las palabras por largo y avisa. Requiere numpy y ffmpeg. Rutas relativas al guion.
"""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np

SR = 48000

def leer(ruta):
    r = subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", str(ruta), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
    if r.returncode or not r.stdout:
        sys.exit(f"No pude leer {ruta}: {r.stderr.decode()[:300]}")
    return np.frombuffer(r.stdout, np.float32).astype(np.float64)

def filtro(x, af):
    r = subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", af, "-f", "f32le", "-ar", str(SR), "-ac", "1", "-"],
                       input=x.astype(np.float32).tobytes(), capture_output=True)
    if r.returncode: sys.exit(r.stderr.decode()[:400])
    y = np.frombuffer(r.stdout, np.float32); z = np.zeros(len(x)); n = min(len(x), len(y)); z[:n] = y[:n]
    return z

def lufs(x):
    r = subprocess.run(["ffmpeg", "-nostdin", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", "ebur128", "-f", "null", "-"], input=x.astype(np.float32).tobytes(), capture_output=True)
    return float(re.findall(r"I:\s+(-?[\d.]+)", r.stderr.decode())[-1])

def media(a, n):
    c = np.concatenate([[0], np.cumsum(a)]); q = np.arange(len(a))
    return (c[np.minimum(q + n, len(a))] - c[np.maximum(q - n, 0)]) / (2 * n)

def mezclar(voz, mus, frases, bajo=17, solo=8, obj=-14.3):
    """bajo / solo: LU de la música por debajo de la voz al hablar / en pausas largas."""
    hab = (media(np.abs(voz), int(.02 * SR)) > .01).astype(float)
    # sin graves de cuarto, comprimida y con presencia: tiene que entenderse en la bocina de un celular
    v = filtro(voz, "highpass=f=90,acompressor=threshold=-24dB:ratio=4.5:attack=4:release=90:makeup=1,equalizer=f=300:t=q:w=1:g=-2,equalizer=f=3000:t=q:w=.9:g=4")
    v *= 10 ** ((-16 - lufs(v[hab > .5])) / 20)
    t, g = [], []
    for a, b in frases:                                                                  # cada frase al mismo volumen
        z = v[int(a * SR):int(b * SR)]
        if len(z) < .45 * SR: continue                                                   # muy corta para medirla
        k = 10 ** (np.clip(-16 - lufs(z), -6, 8) / 20); t += [a - .04, b + .04]; g += [k, k]
    if t: v = v * np.interp(np.arange(len(v)) / SR, t, g)
    x = v
    if mus is not None:
        act = hab.copy(); on = np.flatnonzero(hab); j = np.flatnonzero(np.diff(on) > 1)
        for a, b in zip(on[j], on[j + 1]):
            if b - a < .9 * SR: act[a:b] = 1                                             # la música no sube entre frase y frase
        act = np.clip(media(act, int(.18 * SR)) * 2, 0, 1)                               # baja antes de que empiece la voz
        m = mus * 10 ** ((-16 - lufs(mus)) / 20)
        m = (filtro(m, "equalizer=f=2200:t=q:w=.6:g=-6") * act + m * (1 - act)) * 10 ** (-(solo + (bajo - solo) * act) / 20)
        x = v + m; h = (act > .9) & (hab > .5); p = act < .1
        print(f"voz sobre música al hablar: {lufs(v[h]) - lufs(m[h]):.1f} LU" + (f" · en pausas: {lufs(v[h]) - lufs(m[p]):.1f} LU" if p.sum() > SR else ""))
    x = x * 10 ** ((obj - lufs(x)) / 20)
    for _ in range(2):
        x = filtro(x, "alimiter=limit=.80:attack=3:release=60:level=0:latency=1"); x = x * min(10 ** ((obj - lufs(x)) / 20), .89 / (np.abs(x).max() + 1e-9))
    return x

def tramos(y, umbral=-46, hueco=.12):
    h = SR // 100
    on = [20 * np.log10(np.sqrt(np.mean(y[i:i + h] ** 2)) + 1e-9) > umbral for i in range(0, len(y) - h, h)]
    S, i = [], 0
    while i < len(on):
        if not on[i]:
            i += 1; continue
        j = i
        while j < len(on) and any(on[j:j + int(hueco * 100)]):
            j += 1
        S.append((i / 100, j / 100)); i = j
    return [s for s in S if s[1] - s[0] > .06]

def apretar(y, pausa_max):
    """Recorta silencios largos de las voces generadas y devuelve dónde quedó cada tramo."""
    S = tramos(y)
    if not S:
        sys.exit("Una de las voces viene en silencio.")
    out, pos, info = [], 0., []
    for k, (a, b) in enumerate(S):
        if k:
            g = min(a - S[k - 1][1], pausa_max); out.append(np.zeros(int(g * SR))); pos += g
        s = y[max(0, int((a - .02) * SR)):int((b + .03) * SR)].copy(); f = min(int(.008 * SR), len(s) // 2)
        s[:f] *= np.linspace(0, 1, f); s[-f:] *= np.linspace(1, 0, f)
        out.append(s); info.append((pos + .02, pos + len(s) / SR - .03)); pos += len(s) / SR
    return np.concatenate(out), info

def palabras(texto, info, t0, nombre):
    if len(texto) != len(info):
        print(f"  ! {nombre}: {len(texto)} textos y {len(info)} tramos; reparto por largo (revisa el tiempo de las palabras)")
        texto, info = [" ".join(texto)], [(info[0][0], info[-1][1])]
    W = []
    for s, (a, b) in zip(texto, info):
        ws = s.split()
        peso = [len(w.strip("|")) + 1.2 + (4 if w.strip("|")[-1:] in ".!?:…" else 2 if w.strip("|")[-1:] == "," else 0) for w in ws]
        p = a
        for w, l in zip(ws, peso):
            d = (b - a) * l / sum(peso); W.append((w, t0 + p, t0 + p + d)); p += d
    return W

def ass(grupos, g):
    an, al = map(int, g.get("tam", "1080x1920").split("x")); k = min(an, al) / 1080
    c = g.get("color", "#ffc65c").lstrip("#"); on = f"&H{c[4:6]}{c[2:4]}{c[0:2]}&"
    h = lambda t: f"{int(t // 3600)}:{int(t // 60 % 60):02d}:{t % 60:05.2f}"
    L = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {an}", f"PlayResY: {al}", "WrapStyle: 0", "", "[V4+ Styles]",
         "Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV",
         f"Style: S,{g.get('letra', 'Poppins')},{round(66 * k)},&H00FFFFFF,&H26160C0A,&H00000000,-1,1,{7 * k:.1f},0,2,{round(90 * k)},{round(90 * k)},{round(al * .19)}",
         "", "[Events]", "Format: Layer,Start,End,Style,Text"]
    for i, (quien, W) in enumerate(grupos):
        sig = grupos[i + 1][1][0][1] - .06 if i + 1 < len(grupos) else 1e9
        fin = min(W[-1][2] + .25, sig)
        for n, (_, a, b) in enumerate(W):
            ini = a - .06 if n == 0 else a; hasta = W[n + 1][1] if n + 1 < len(W) else fin
            if hasta - ini < .01: continue
            txt = " ".join(f"{{\\c{on}}}{w}{{\\c&HFFFFFF&}}" if m == n else w for m, (w, _, _) in enumerate(W))
            L.append(f"Dialogue: 0,{h(max(0, ini))},{h(hasta)},S,{{\\fs{round(34 * k)}\\b0}}{quien}{{\\r}}\\N{txt}")
    return "\n".join(L) + "\n"

def main():
    if len(sys.argv) != 3: sys.exit(__doc__)
    ruta, sal = Path(sys.argv[1]), sys.argv[2]
    g = json.loads(ruta.read_text(encoding="utf-8")); N = int(g["dur"] * SR); voz = np.zeros(N)
    env, grupos, tiempos = {}, [], []
    for v in g["voces"]:
        y, info = apretar(leer(ruta.parent / v["archivo"]), v.get("pausa_max", .2))
        y *= 10 ** (-19 / 20) / np.sqrt(np.mean(y[np.abs(y) > .01] ** 2) + 1e-12)      # todas las voces al mismo volumen
        t0 = v["inicio"]; i = int(t0 * SR); n = max(0, min(len(y), N - i)); voz[i:i + n] += y[:n]
        tiempos.append((t0, min(g["dur"], t0 + len(y) / SR)))
        print(f"{v['quien']:12} {t0:6.2f} -> {t0 + len(y) / SR:6.2f} s · {len(info)} tramos")
        if t0 + len(y) / SR > g["dur"]: print("  ! se corta: no cabe en la duración")
        e = env.setdefault(v["quien"], np.zeros(int(g["dur"] * 120) + 1)); h = SR // 120
        for k in range(len(y) // h):
            j = int(t0 * 120) + k
            if j < len(e): e[j] = max(e[j], min(1, (np.sqrt(np.mean(y[k * h:(k + 1) * h + h // 2] ** 2)) / .16) ** .8))
        if v.get("texto"):
            a = []
            for w, x, z in palabras(v["texto"], info, t0, v["archivo"]):
                a.append((w.strip("|"), x, z))
                if w.endswith("|"): grupos.append((v["quien"], a)); a = []
            if a: grupos.append((v["quien"], a))
    m = None
    if g.get("musica"):
        m = leer(ruta.parent / g["musica"]); m = np.tile(m, N // len(m) + 1)[:N]
    x = mezclar(voz, m, sorted(tiempos)); f = min(N, int(.6 * SR)); x[-f:] *= np.linspace(1, 0, f)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-ac", "2", sal + ".wav"], input=x.astype(np.float32).tobytes(), check=True)
    grupos.sort(key=lambda q: q[1][0][1])
    Path(sal + ".json").write_text(json.dumps({k: [round(float(q), 3) for q in e] for k, e in env.items()}, ensure_ascii=False), encoding="utf-8")
    Path(sal + ".ass").write_text(ass(grupos, g), encoding="utf-8")
    print("listo:", sal + ".wav", sal + ".json", sal + ".ass")

main()
