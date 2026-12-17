#!/usr/bin/env python3
"""Acomoda un PDF de media carta 2 por hoja carta horizontal, a doble cara, para cortar al centro y apilar.

  python3 imponer.py agenda.pdf agenda_2por_hoja.pdf

Orden "cortar y apilar": tras cortar, pones el montón izquierdo sobre el derecho y queda en orden.
Imprimir: tamaño real (100 %), doble cara, voltear por el BORDE CORTO. Requiere: pip install pypdf
"""
import math
import sys

from pypdf import PdfReader, PdfWriter, Transformation


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    r = PdfReader(sys.argv[1])
    pgs = list(r.pages)
    w, h = float(pgs[0].mediabox.width), float(pgs[0].mediabox.height)
    hojas = math.ceil(len(pgs) / 4)          # 4 páginas por hoja física
    hojas_izq = hojas                        # montón izquierdo: primeras 2*hojas páginas
    out = PdfWriter()

    def cara(izq, der):
        p = out.add_blank_page(w * 2, h)
        for i, x in ((izq, 0), (der, w)):
            if i < len(pgs):
                p.merge_transformed_page(pgs[i], Transformation().translate(x, 0))

    for s in range(hojas):
        a, b = 2 * s, 2 * (hojas_izq + s)    # frente de cada montón
        cara(a, b)
        cara(b + 1, a + 1)                   # reverso: los lados se intercambian al voltear
    out.write(sys.argv[2])
    print(f"{len(pgs)} páginas -> {hojas} hojas carta a doble cara ({len(out.pages)} caras)")


if __name__ == "__main__":
    main()
