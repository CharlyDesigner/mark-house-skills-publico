#!/usr/bin/env python3
"""HTML a PDF vectorial con Chrome, respetando @page, fondos y fuentes; avisa de contenido cortado.

  python3 html_a_pdf.py catalogo.html catalogo.pdf --ancho 5.5in --alto 8.5in

Marca cada hoja con la clase .pagina (alto fijo, overflow:hidden): si el contenido se desborda, lo dice.
Requiere: pip install playwright  y Chrome/Chromium (CHROME_PATH si no está en la ruta usual).
"""
import argparse
import os
import pathlib
import shutil
import sys

from playwright.sync_api import sync_playwright


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html")
    ap.add_argument("pdf")
    ap.add_argument("--ancho", default="8.5in")
    ap.add_argument("--alto", default="11in")
    a = ap.parse_args()
    exe = os.environ.get("CHROME_PATH") or next(
        (p for p in map(shutil.which, ("google-chrome", "chromium", "chrome")) if p), None)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=exe, args=["--no-sandbox"] if sys.platform == "linux" else [])
        pg = b.new_page()
        pg.goto(pathlib.Path(a.html).resolve().as_uri(), wait_until="load")
        pg.emulate_media(media="print")
        pg.evaluate("document.fonts.ready.then(() => true)")
        malas = pg.evaluate("""() => [...document.querySelectorAll('.pagina')].map((e, i) =>
            [i + 1, e.scrollHeight - e.clientHeight, e.scrollWidth - e.clientWidth]).filter(r => r[1] > 1 || r[2] > 1)""")
        pg.pdf(path=a.pdf, width=a.ancho, height=a.alto, print_background=True, prefer_css_page_size=True)
        b.close()
    for n, dy, dx in malas:
        print(f"⚠ página {n}: contenido desbordado ({dy}px abajo, {dx}px a la derecha)")
    print(f"{a.pdf} listo")
    sys.exit(1 if malas else 0)


if __name__ == "__main__":
    main()
