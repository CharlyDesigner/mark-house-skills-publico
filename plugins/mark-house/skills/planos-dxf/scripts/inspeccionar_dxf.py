#!/usr/bin/env python3
"""Resumen de un DXF antes de tocarlo: versión, unidades, capas, textos, extensión y entidades perdidas.

  python3 inspeccionar_dxf.py plano.dxf [--textos]

"Entidades perdidas" = las que quedan muy lejos del resto. Una sola línea estirada hace que todo
el plano se imprima diminuto al "ajustar a la página". Requiere: pip install ezdxf
"""
import argparse
import collections
import statistics

from ezdxf import bbox, recover

UNIDADES = {0: "sin unidad", 1: "pulgadas", 4: "milímetros", 5: "centímetros", 6: "metros"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dxf")
    ap.add_argument("--textos", action="store_true")
    a = ap.parse_args()
    doc, audit = recover.readfile(a.dxf)
    u = doc.header.get("$INSUNITS", 0)
    print(f"Versión {doc.dxfversion} · unidades: {UNIDADES.get(u, u)} · errores de auditoría: {len(audit.errors)}")
    for lay in doc.layouts:
        cuenta = collections.Counter((e.dxf.layer, e.dxftype()) for e in lay)
        print(f"\n== {lay.name} ({len(lay)} entidades)")
        for (capa, tipo), n in sorted(cuenta.items()):
            print(f"  {capa:24} {tipo:14} {n}")
    cajas = []
    for e in doc.modelspace():
        c = bbox.extents([e], fast=True)
        if c.has_data:
            cajas.append((e, c))
    if cajas:
        total = bbox.extents([e for e, _ in cajas], fast=True)
        print(f"\nExtensión del modelo: {total.size.x:.2f} x {total.size.y:.2f}")
        sospechosas = []
        for eje in ("x", "y"):
            v = [getattr(c.center, eje) for _, c in cajas]
            q = statistics.quantiles(v, n=20) if len(v) > 1 else [v[0], v[0]]
            margen = max(q[-1] - q[0], 1e-6) * 1.5
            for e, c in cajas:
                if getattr(c.extmin, eje) < q[0] - margen or getattr(c.extmax, eje) > q[-1] + margen:
                    sospechosas.append(e)
        for e in {s.dxf.handle: s for s in sospechosas}.values():
            print(f"  ⚠ posible entidad perdida: {e.dxftype()} capa {e.dxf.layer} handle {e.dxf.handle}")
    if a.textos:
        print("\nTextos:")
        for lay in doc.layouts:
            for e in lay.query("TEXT MTEXT"):
                t = e.plain_text() if e.dxftype() == "MTEXT" else e.dxf.text
                print(f"  {lay.name} ({e.dxf.insert.x:.2f}, {e.dxf.insert.y:.2f}) {t[:100]!r}")


if __name__ == "__main__":
    main()
