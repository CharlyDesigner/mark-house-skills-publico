#!/usr/bin/env python3
"""
Une capturas por pantalla en una tira vertical para simular el scroll de un sitio
dentro de un mockup de celular o laptop.

  python3 tira_scroll.py salida.jpg ancho captura1.png captura2.png ...

Ejemplo: python3 tira_scroll.py public/img/laptop.jpg 1100 caps/desk-s00.png caps/desk-s04.png

Avisa si la tira pasa de 8000 px: en el render sin GPU (swiftshader) una imagen
que se muestra con más de ~8000 px de alto sale NEGRA. Elige menos capturas o
recorta. Requiere Pillow (pip install pillow).
"""
import sys
from PIL import Image

if len(sys.argv) < 4:
    sys.exit(__doc__)
salida, ancho, archivos = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
ims = []
for f in archivos:
    im = Image.open(f).convert("RGB")
    ims.append(im.resize((ancho, round(im.height * ancho / im.width))))
alto = sum(i.height for i in ims)
tira = Image.new("RGB", (ancho, alto))
y = 0
for im in ims:
    tira.paste(im, (0, y))
    y += im.height
tira.save(salida, quality=84)
print(f"{salida}: {ancho}x{alto}")
if alto > 8000:
    print("AVISO: más de 8000 px de alto; revisa que el alto mostrado en el video quede por debajo de ~8000 px.")
