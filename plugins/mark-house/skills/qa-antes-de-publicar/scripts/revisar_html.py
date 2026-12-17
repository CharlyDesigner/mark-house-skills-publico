#!/usr/bin/env python3
"""Revisa una página (archivo o URL) en varios anchos: desborde horizontal, textos cortados o
descentrados en botones, áreas táctiles chicas, imágenes rotas y errores de consola. Guarda capturas.

  python3 revisar_html.py index.html [--anchos 360,390,834,1440] [--salida capturas]

Sale con código 1 si encuentra problemas. Requiere: pip install playwright  y Chrome (CHROME_PATH opcional).
"""
import argparse
import os
import pathlib
import shutil
import sys

from playwright.sync_api import sync_playwright

JS = r"""(tactil) => {
  const r = [], nom = e => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') +
    ' "' + (e.getAttribute('aria-label') || e.textContent || '').trim().slice(0, 40) + '"';
  const vis = e => { const b = e.getBoundingClientRect(), s = getComputedStyle(e);
    return b.width > 0 && b.height > 0 && s.visibility !== 'hidden' && s.opacity !== '0'; };
  const de = document.documentElement;
  if (de.scrollWidth > de.clientWidth + 1) {
    r.push(`scroll horizontal: ${de.scrollWidth}px en ${de.clientWidth}px`);
    for (const e of document.body.querySelectorAll('*'))
      if (vis(e) && e.getBoundingClientRect().right > de.clientWidth + 1 && !e.children.length) {
        r.push('  se sale: ' + nom(e)); if (r.length > 8) break; }
  }
  for (const e of document.querySelectorAll('button, a[href], [role=button], [role=tab], input, select')) {
    if (!vis(e)) continue;
    const b = e.getBoundingClientRect();
    const enTexto = e.tagName === 'A' && getComputedStyle(e).display === 'inline';
    if (tactil && !enTexto && !['checkbox', 'radio'].includes(e.type) && (b.width < 44 || b.height < 44))
      r.push(`área táctil ${Math.round(b.width)}x${Math.round(b.height)} (<44): ${nom(e)}`);
    if (e.matches('button, [role=button]') && e.textContent.trim()) {
      const g = document.createRange(); g.selectNodeContents(e); const t = g.getBoundingClientRect();
      if (t.left < b.left - 1 || t.right > b.right + 1 || t.top < b.top - 1 || t.bottom > b.bottom + 1)
        r.push('texto fuera del botón: ' + nom(e));
      else if (getComputedStyle(e).textAlign === 'center' && Math.abs((t.left + t.right) - (b.left + b.right)) > 6)
        r.push('contenido descentrado: ' + nom(e));
    }
  }
  for (const i of document.images) if (i.complete && !i.naturalWidth) r.push('imagen rota: ' + i.src.slice(0, 80));
  return r;
}"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pagina")
    ap.add_argument("--anchos", default="360,390,834,1440")
    ap.add_argument("--salida", default="capturas")
    a = ap.parse_args()
    url = a.pagina if "://" in a.pagina else pathlib.Path(a.pagina).resolve().as_uri()
    pathlib.Path(a.salida).mkdir(parents=True, exist_ok=True)
    exe = os.environ.get("CHROME_PATH") or next(
        (p for p in map(shutil.which, ("google-chrome", "chromium", "chrome")) if p), None)
    total = 0
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=exe, args=["--no-sandbox"] if sys.platform == "linux" else [])
        for w in map(int, a.anchos.split(",")):
            pg = b.new_page(viewport={"width": w, "height": 844 if w < 1000 else 900})
            consola = []
            pg.on("console", lambda m: consola.append(m.text) if m.type == "error" else None)
            pg.on("pageerror", lambda e: consola.append(str(e)))
            pg.goto(url, wait_until="load")
            pg.wait_for_timeout(400)
            fallas = pg.evaluate(JS, w < 1000) + [f"consola: {c[:140]}" for c in consola]
            pg.screenshot(path=f"{a.salida}/{w}.png", full_page=True)
            pg.close()
            total += len(fallas)
            print(f"\n{w}px: {'ok' if not fallas else str(len(fallas)) + ' avisos'}")
            for f in fallas:
                print("  -", f)
        b.close()
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
