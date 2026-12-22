#!/usr/bin/env python3
"""
Compara la silueta de un render contra una vista de la lámina de referencia.

  python3 comparar.py <referencia.png> <render.png> <salida.png> [--caja x0,y0,x1,y1] [--tol 40] [--tol-render 40]

--caja recorta UNA vista de la lámina. El fondo se toma del borde de cada imagen, así que cada una debe
tener fondo liso (los renders de `cuadros.mjs --ficha` ya lo traen). Iguala la altura de ambas siluetas y reporta:
coincidencia (IoU) y, por altura, cuánto sobra (+) o falta (-) de cada lado, en % de la altura total.
La imagen de salida trae: referencia | render | contornos (verde = referencia, magenta = render).
Requiere: pip install opencv-python-headless numpy
"""
import argparse
import sys

import cv2
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("ref"); ap.add_argument("render"); ap.add_argument("salida")
ap.add_argument("--caja"); ap.add_argument("--tol", type=float, default=40)
ap.add_argument("--tol-render", type=float, default=40)
a = ap.parse_args()
ALTO = 800


def cargar(ruta, caja=None):
    im = cv2.imread(ruta)
    if im is None:
        sys.exit(f"No se pudo leer {ruta}")
    if caja:
        x0, y0, x1, y1 = map(int, caja.split(","))
        im = im[y0:y1, x0:x1]
    return im


def silueta(im, tol):
    borde = np.concatenate([im[:4].reshape(-1, 3), im[-4:].reshape(-1, 3), im[:, :4].reshape(-1, 3), im[:, -4:].reshape(-1, 3)])
    fondo = np.median(borde, axis=0)
    m = (np.linalg.norm(im.astype(np.float32) - fondo, axis=2) > tol).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    n, et, est, _ = cv2.connectedComponentsWithStats(m)
    if n < 2:
        sys.exit("No encontré silueta: revisa --tol o la caja")
    m = (et == 1 + est[1:, cv2.CC_STAT_AREA].argmax()).astype(np.uint8)
    cont, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    m = cv2.drawContours(np.zeros_like(m), cont, -1, 1, -1)  # rellena huecos (dientes, ojos blancos…)
    return m


def normalizar(im, m):
    ys, xs = np.where(m)
    y0, y1 = ys.min(), ys.max() + 1
    k = ALTO / (y1 - y0)
    cx = (xs.min() + xs.max() + 1) / 2
    ancho = int(np.ceil((xs.max() - xs.min() + 1) * k / 2)) + 20
    M = np.float32([[k, 0, ancho - cx * k], [0, k, 20 - y0 * k]])
    t = (ancho * 2, ALTO + 40)
    f = tuple(int(v) for v in np.median(im[:4].reshape(-1, 3), axis=0))
    return (cv2.warpAffine(im, M, t, flags=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC, borderValue=f),
            cv2.warpAffine(m, M, t, flags=cv2.INTER_NEAREST))


def centrar(im, w, valor):
    p = (w - im.shape[1]) // 2
    return cv2.copyMakeBorder(im, 0, 0, p, w - im.shape[1] - p, cv2.BORDER_CONSTANT, value=valor)


ref, ren = cargar(a.ref, a.caja), cargar(a.render)
(ir, mr), (ie, me) = normalizar(ref, silueta(ref, a.tol)), normalizar(ren, silueta(ren, a.tol_render))
w = max(ir.shape[1], ie.shape[1])
ir, ie = centrar(ir, w, (255, 255, 255)), centrar(ie, w, (0, 200, 0))
mr, me = centrar(mr, w, 0), centrar(me, w, 0)
print(f"coincidencia (IoU): {(mr & me).sum() / (mr | me).sum():.3f}")
print("altura  izquierda  derecha   (% de la altura; + sobra en el render, - falta)")
for p in range(97, 0, -5):
    y = 20 + int(ALTO * (1 - p / 100))
    fr, fe = np.where(mr[y])[0], np.where(me[y])[0]
    if len(fr) and len(fe):
        i, d = (fr[0] - fe[0]) / ALTO * 100, (fe[-1] - fr[-1]) / ALTO * 100
        marca = "  <--" if max(abs(i), abs(d)) > 2 else ""
        print(f"{p:4d} %   {i:+6.1f}    {d:+6.1f}{marca}")
lienzo = np.full((ALTO + 40, w, 3), 245, np.uint8)
for m, c in ((mr, (60, 170, 30)), (me, (200, 0, 220))):
    cont, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(lienzo, cont, -1, c, 2, cv2.LINE_AA)
cv2.imwrite(a.salida, np.hstack([ir, ie, lienzo]))
print(f"imagen: {a.salida}")
