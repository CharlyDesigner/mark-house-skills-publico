#!/usr/bin/env python3
"""Render determinista de una página Canvas a cuadros JPEG.

La página debe exponer:
  window.ready      -> Promise que resuelve cuando fuentes y datos están listos
  window.drawFrame(i) -> dibuja el cuadro i en <canvas id="c">
  window.DATA.frames  -> número total de cuadros (lo escribe preparar_audio.py)

Uso:
  python3 render.py index.html                     # todos los cuadros -> frames/
  python3 render.py index.html --frames 30,120,500 --out prueba   # cuadros sueltos para revisar
  python3 render.py index.html --workers 4

Requiere: pip install playwright && python -m playwright install chromium
(o pasa --chrome /ruta/a/chrome). Probado: 1020 cuadros 1080x1920 en ~75 s con 2 workers.
"""
import argparse, asyncio, base64, os, pathlib, shutil


async def main(a):
    from playwright.async_api import async_playwright
    html = pathlib.Path(a.html).resolve()
    os.makedirs(a.out, exist_ok=True)
    async with async_playwright() as p:
        kw = {'args': ['--allow-file-access-from-files']}
        chrome = a.chrome or shutil.which('google-chrome') or shutil.which('chromium')
        if chrome: kw['executable_path'] = chrome
        br = await p.chromium.launch(**kw)
        probe = await br.new_page()
        await probe.goto(html.as_uri())
        total = await probe.evaluate('window.DATA.frames')
        w, h = await probe.evaluate("[document.getElementById('c').width, document.getElementById('c').height]")
        await probe.close()
        frames = [int(x) for x in a.frames.split(',')] if a.frames else list(range(total))
        errores = []

        async def worker(idxs, wid):
            pg = await br.new_page(viewport={'width': w, 'height': h})
            pg.on('pageerror', lambda e: errores.append(str(e)))
            await pg.goto(html.as_uri())
            await pg.evaluate('window.ready')
            for n, f in enumerate(idxs):
                url = await pg.evaluate(f"(drawFrame({f}), document.getElementById('c').toDataURL('image/jpeg', {a.calidad}))")
                pathlib.Path(a.out, f'{f:05d}.jpg').write_bytes(base64.b64decode(url.split(',', 1)[1]))
                if wid == 0 and n % 60 == 0: print(f'{f}/{total}', flush=True)

        await asyncio.gather(*[worker(frames[i::a.workers], i) for i in range(a.workers)])
        await br.close()
        if errores: raise SystemExit('Errores en la página:\n' + '\n'.join(sorted(set(errores))))
        print(f'listo: {len(frames)} cuadros en {a.out}/')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('html')
    ap.add_argument('--frames')
    ap.add_argument('--workers', type=int, default=os.cpu_count() or 2)
    ap.add_argument('--out', default='frames')
    ap.add_argument('--calidad', default='0.96')
    ap.add_argument('--chrome')
    asyncio.run(main(ap.parse_args()))
