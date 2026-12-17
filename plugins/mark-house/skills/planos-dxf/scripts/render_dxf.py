#!/usr/bin/env python3
"""Dibuja un DXF (todo o una ventana) a PNG o PDF para revisarlo sin abrir un CAD.

  python3 render_dxf.py plano.dxf salida.png                     todo el modelo
  python3 render_dxf.py plano.dxf zona.png --caja 0,0,12,8        ventana x0,y0,x1,y1
  python3 render_dxf.py plano.dxf lamina.pdf --escala 100         PDF a escala 1:100 (dibujo en metros)

Requiere: pip install ezdxf matplotlib
"""
import argparse

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ezdxf import bbox, recover
from ezdxf.addons.drawing import Frontend, RenderContext
from ezdxf.addons.drawing.config import BackgroundPolicy, ColorPolicy, Configuration
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend

MM_POR_UNIDAD = {1: 25.4, 4: 1.0, 5: 10.0, 6: 1000.0}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dxf")
    ap.add_argument("salida")
    ap.add_argument("--caja")
    ap.add_argument("--escala", type=float, help="denominador: 100 = 1:100")
    ap.add_argument("--dpi", type=int, default=150)
    ap.add_argument("--negro", action="store_true", help="todo en negro")
    a = ap.parse_args()
    doc, _ = recover.readfile(a.dxf)
    msp = doc.modelspace()
    if a.caja:
        x0, y0, x1, y1 = map(float, a.caja.split(","))
    else:
        c = bbox.extents(msp, fast=True)
        m = max(c.size.x, c.size.y) * 0.02
        x0, y0, x1, y1 = c.extmin.x - m, c.extmin.y - m, c.extmax.x + m, c.extmax.y + m
    w, h = x1 - x0, y1 - y0
    if a.escala:
        mm = MM_POR_UNIDAD.get(doc.header.get("$INSUNITS", 6), 1000.0)
        tam = (w * mm / a.escala / 25.4, h * mm / a.escala / 25.4)
    else:
        k = 16 / max(w, h)
        tam = (w * k, h * k)
    fig = plt.figure(figsize=tam)
    ax = fig.add_axes([0, 0, 1, 1])
    cfg = Configuration(background_policy=BackgroundPolicy.WHITE,
                        color_policy=ColorPolicy.BLACK if a.negro else ColorPolicy.COLOR)
    Frontend(RenderContext(doc), MatplotlibBackend(ax), config=cfg).draw_layout(msp, finalize=False)
    ax.set_axis_off()
    ax.set_aspect("auto")          # la proporción ya la fija el tamaño de la hoja
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    fig.set_size_inches(*tam)
    fig.savefig(a.salida, dpi=a.dpi, facecolor="white")
    print(f"{a.salida}: hoja {tam[0] * 25.4:.1f} x {tam[1] * 25.4:.1f} mm")


if __name__ == "__main__":
    main()
