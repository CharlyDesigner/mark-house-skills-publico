#!/usr/bin/env python3
"""Audio y datos de sincronía para un video de motion graphics hecho con Canvas.

Dos modos:
  python3 preparar_audio.py analizar musica.mp3
      Tempo, rejilla de tiempos, energía de graves por tiempo (para hallar el downbeat
      y el drop) y energía cada 0.25 s (para hallar el golpe final).
  python3 preparar_audio.py armar proyecto.json
      Extiende la música por compases, coloca las voces, calcula el tiempo de cada
      palabra, sintetiza SFX, aplica ducking y el silencio antes del clímax, y escribe
      mezcla.wav (sin normalizar) y data.js (window.DATA) para la animación.

Requiere: pip install librosa soundfile scipy numpy
Ver el formato de proyecto.json en la skill (SKILL.md, sección "proyecto.json").
"""
import json, re, sys, pathlib
import numpy as np


def cargar(ruta, sr):
    import librosa
    y, _ = librosa.load(ruta, sr=sr, mono=True)
    return y.astype(np.float64)


# ------------------------------------------------------------------ analizar
def analizar(ruta):
    import librosa
    sr = 44100
    y = cargar(ruta, sr)
    oenv = librosa.onset.onset_strength(y=y, sr=sr)
    tempo, beats = librosa.beat.beat_track(onset_envelope=oenv, sr=sr, units='time', start_bpm=120, tightness=400)
    tempo = float(np.atleast_1d(tempo)[0])
    beat = float(np.median(np.diff(beats))) if len(beats) > 2 else 60 / tempo
    print(f'duración {len(y)/sr:.2f} s · tempo {60/beat:.2f} BPM · beat {beat:.5f} s · compás {4*beat:.4f} s')
    S = np.abs(librosa.stft(y, n_fft=2048, hop_length=512))
    fr = librosa.fft_frequencies(sr=sr, n_fft=2048)
    low = S[fr < 150].sum(0)
    tt = librosa.frames_to_time(np.arange(S.shape[1]), sr=sr, hop_length=512)
    print('\ntiempo  graves  (sube de golpe = entra el kick / drop; el más fuerte suele ser downbeat)')
    for b in beats:
        i = np.searchsorted(tt, b)
        print(f'{b:6.2f}  {low[i:i+4].max():7.0f}')
    h = int(sr * 0.25)
    rms = librosa.feature.rms(y=y, frame_length=h, hop_length=h)[0]
    print('\nenergía cada 0.25 s (busca el golpe final / acorde largo)')
    print(' '.join(f'{i*0.25:.2f}:{v/rms.max():.2f}' for i, v in enumerate(rms)))


# ------------------------------------------------------------------ armar
def armar(ruta_cfg):
    import librosa, soundfile as sf
    from scipy.signal import butter, sosfilt
    cfg = json.loads(pathlib.Path(ruta_cfg).read_text(encoding='utf-8'))
    base = pathlib.Path(ruta_cfg).resolve().parent
    SR, FPS = 48000, cfg.get('fps', 30)
    BEAT = cfg['beat']; BAR = 4 * BEAT
    T0 = cfg['downbeat'] - cfg.get('compas_del_downbeat', 0) * BAR
    bar = lambda n: T0 + n * BAR
    DUR = bar(cfg['compases_total'])
    N = int(round(DUR * SR))
    s = lambda t: int(round(t * SR))

    # música + extensión por compases: inserta orig[desde:hasta] justo en 'hasta'
    m = cargar(str(base / cfg['musica']), SR)
    xf = int(0.012 * SR)
    # quitar: borra orig[desde:hasta] (p. ej. saltar del inicio al final de una canción larga)
    for q in sorted(cfg.get('quitar', []), key=lambda e: -e['desde']):
        a, b = s(q['desde']), s(q['hasta'])
        f = np.linspace(0, np.pi / 2, xf)
        m = np.concatenate([m[:a - xf], m[a - xf:a] * np.cos(f) + m[b:b + xf] * np.sin(f), m[b + xf:]])
    for ext in sorted(cfg.get('extender', []), key=lambda e: -e['hasta']):
        a, b = s(ext['desde']), s(ext['hasta'])
        parts = [m[:b], m[a:b], m[b:]]
        out = parts[0]
        for p in parts[1:]:
            f = np.linspace(0, np.pi / 2, xf)
            out = np.concatenate([out[:-xf], out[-xf:] * np.cos(f) + p[:xf] * np.sin(f), p[xf:]])
        m = out
    musica = np.pad(m, (0, max(0, N - len(m))))[:N]

    # voces: una frase por archivo
    voz = np.zeros(N); palabras = []
    for i, v in enumerate(cfg['voces']):
        raw = cargar(str(base / v['archivo']), SR)
        if 'golpe_compas' in v:   # que la palabra en 'golpe_seg' del archivo caiga en el compás
            inicio = bar(v['golpe_compas']) - v['golpe_seg']
        else:
            inicio = v['inicio']
        y = raw / (np.sqrt(np.mean(raw[np.abs(raw) > 0.01] ** 2)) + 1e-9) * 0.16
        a = s(inicio); voz[a:a + len(y)] += y[:max(0, N - a)]
        palabras += tiempos_palabras(raw, SR, v['texto'], inicio, i)

    # SFX sintetizados
    sfx = np.zeros(N); rng = np.random.default_rng(7)
    def poner(sig, t, g):
        a = s(t); b = min(N, a + len(sig)); sfx[a:b] += sig[:b - a] * g
    def impacto(d=1.6):
        t = np.arange(int(d * SR)) / SR; f = 32 + 70 * np.exp(-t * 18)
        cuerpo = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.2)
        ruido = sosfilt(butter(2, 900, 'lp', fs=SR, output='sos'), rng.standard_normal(len(t))) * np.exp(-t * 14)
        return cuerpo + 0.5 * ruido
    def whoosh(d=0.45):
        n = int(d * SR); t = np.arange(n) / SR; nz = rng.standard_normal(n); out = np.zeros(n)
        for j in range(0, n, 512):
            fc = 300 + 5000 * j / n
            sos = butter(2, [fc * 0.6, min(fc * 1.6, SR / 2 - 10)], 'bp', fs=SR, output='sos')
            out[j:j + 512] = sosfilt(sos, nz[j:j + 512])
        return out * (t / d) ** 2
    def blip(f=1800, d=0.05):
        t = np.arange(int(d * SR)) / SR; return np.sin(2 * np.pi * f * t) * np.exp(-t * 70)
    S_ = cfg.get('sfx', {})
    for e in S_.get('impactos', []): poner(impacto(e.get('dur', 1.6)), bar(e['compas']), e.get('g', 0.5))
    for c in S_.get('whooshes', []):
        w = whoosh(); poner(w, bar(c) - len(w) / SR, S_.get('g_whoosh', 0.18))
    for e in S_.get('blips', []): poner(blip(e.get('f', 1800)), bar(e['compas']) + e.get('tiempo', 0) * BEAT, e.get('g', 0.1))

    # ducking (música baja bajo la voz, release suave)
    env = np.convolve(np.abs(voz), np.ones(int(0.03 * SR)) / int(0.03 * SR), 'same')
    ult = np.maximum.accumulate(np.where(env > 0.01, np.arange(N), -10 ** 9))
    duck = np.clip(1 - (np.arange(N) - ult) / (0.25 * SR), 0, 1)
    k = 10 ** (cfg.get('duck_db', -7) / 20)
    mus = musica * (1 - (1 - k) * duck)
    mezcla = mus * cfg.get('g_musica', 0.85) + voz + sfx
    if 'silencio_antes_de_compas' in cfg:   # 0.1 s de silencio total antes del clímax
        t = bar(cfg['silencio_antes_de_compas']); a, b, r = s(t - 0.1), s(t - 0.005), int(0.004 * SR)
        mask = np.ones(N); mask[a:b] = 0; mask[a - r:a] = np.linspace(1, 0, r); mask[b:b + r] = np.linspace(0, 1, r)
        mezcla *= mask
    mezcla = mezcla / np.max(np.abs(mezcla)) * 0.89
    fo = int(0.25 * SR); mezcla[-fo:] *= np.linspace(1, 0, fo) ** 2
    sf.write(str(base / 'mezcla.wav'), np.stack([mezcla, mezcla], 1).astype(np.float32), SR)

    # datos por cuadro
    F = int(round(DUR * FPS)); hop = SR // FPS
    def por_cuadro(sig):
        o = np.array([np.sqrt(np.mean(sig[f * hop:(f + 1) * hop] ** 2)) for f in range(F)])
        return np.round(o / (o.max() + 1e-9), 3).tolist()
    graves = sosfilt(butter(4, 140, 'lp', fs=SR, output='sos'), musica)
    Sp = np.abs(librosa.stft(musica, n_fft=2048, hop_length=hop)); fr = librosa.fft_frequencies(sr=SR, n_fft=2048)
    edges = np.geomspace(45, 14000, 17)
    spec = np.array([[Sp[(fr >= edges[q]) & (fr < edges[q + 1]), min(f, Sp.shape[1] - 1)].mean() for q in range(16)] for f in range(F)])
    spec = 20 * np.log10(spec + 1e-6); spec = np.clip((spec - (spec.max() - 60)) / 60, 0, 1)
    data = {'fps': FPS, 'frames': F, 'duration': DUR, 'bar': BAR, 'beat': BEAT, 't0': T0,
            'rms': por_cuadro(musica), 'low': por_cuadro(graves), 'voice': por_cuadro(voz),
            'spec': np.round(spec, 2).tolist(), 'words': palabras}
    (base / 'data.js').write_text('window.DATA=' + json.dumps(data, ensure_ascii=False) + ';', encoding='utf-8')
    print(f'duración {DUR:.3f} s · {F} cuadros · T0 {T0:.3f} · compás {BAR:.4f}')
    for w in palabras: print(f"{w['line']} {w['s']:6.2f}-{w['e']:6.2f} {w['w']}")


def tiempos_palabras(raw, sr, texto, inicio, linea):
    """Tiempo de cada palabra de una voz TTS cuyo texto se conoce (sin transcribir).
    1) tramos con voz por umbral ABSOLUTO (-38 dBFS; top_db relativo de librosa no ve
       las pausas de TTS), 2) reparte palabras por largo sobre el tiempo hablado,
    3) ancla cada pausa a la palabra con puntuación más cercana."""
    hp = 240
    db = 20 * np.log10(np.array([np.sqrt(np.mean(raw[j:j + hp] ** 2)) for j in range(0, len(raw), hp)]) + 1e-9)
    on = db > -38; segs = []; j = 0
    while j < len(on):
        if on[j]:
            k = j
            while k < len(on) and on[k]: k += 1
            if segs and (j * hp / sr - segs[-1][1]) < 0.12: segs[-1] = (segs[-1][0], k * hp / sr)
            else: segs.append((j * hp / sr, k * hp / sr))
            j = k
        else: j += 1
    segs = [x for x in segs if x[1] - x[0] > 0.05]
    toks = texto.split()
    w8 = np.array([len(re.sub(r'[^\wáéíóúñü]', '', t, flags=re.I)) + 1.2 for t in toks])
    hablado = sum(b - a for a, b in segs)
    cum = np.concatenate([[0], np.cumsum(w8)]) / w8.sum() * hablado
    def at(x):
        acc = 0
        for a, b in segs:
            if x <= acc + (b - a) + 1e-9: return a + (x - acc)
            acc += b - a
        return segs[-1][1]
    huecos = np.cumsum([b - a for a, b in segs])[:-1]
    anclas = {0: 0.0, len(toks): hablado}
    for g in huecos:
        cands = [b for b in range(1, len(toks)) if re.search(r'[,.:;?…!]$', toks[b - 1]) and b not in anclas]
        if cands:
            b = min(cands, key=lambda b: abs(cum[b] - g))
            if abs(cum[b] - g) < 0.8: anclas[b] = g
    ks = sorted(anclas); c0 = cum.copy()
    for a, b in zip(ks[:-1], ks[1:]):
        for j in range(a, b + 1):
            cum[j] = anclas[a] + (c0[j] - c0[a]) / (c0[b] - c0[a]) * (anclas[b] - anclas[a])
    return [{'w': t, 's': round(inicio + at(cum[k] + 1e-6), 3), 'e': round(inicio + at(cum[k + 1] - 1e-6), 3), 'line': linea}
            for k, t in enumerate(toks)]


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] not in ('analizar', 'armar'):
        sys.exit(__doc__)
    analizar(sys.argv[2]) if sys.argv[1] == 'analizar' else armar(sys.argv[2])
