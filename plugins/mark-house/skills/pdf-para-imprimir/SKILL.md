---
name: pdf-para-imprimir
description: 'Diseña y exporta PDFs listos para imprenta o impresora de casa desde HTML con Chrome - catálogos de productos con precios y QR, agendas y planners fechados, menús, carteles, hojas milimétricas, cuestionarios y documentos largos ilustrados - con página exacta, fuentes incrustadas, doble cara que sí coincide, 2 por hoja para cortar y revisión visual. Incluye scripts probados de HTML a PDF (avisa si algo se desborda) e imposición a doble cara. Úsala cuando digan "hazme un catálogo en PDF", "una agenda para imprimir", "que se pueda imprimir a doble cara", "media carta", "a escala real", "un PDF ilustrado sobre..." o "me salió cortado al imprimir".'
argument-hint: "[qué documento, tamaño y cómo se va a imprimir]"
---

# PDF para imprimir

## 1. Decide antes de diseñar
| Pregunta | Por qué importa |
|---|---|
| ¿Tamaño final y papel en que se imprime? | Media carta en hoja carta = 2 por hoja; cambia toda la retícula |
| ¿Una o dos caras? | A doble cara, el margen de encuadernación y las pestañas se **alternan** izquierda/derecha |
| ¿Se escribe encima? | Menos líneas y casillas; más espacio en blanco |
| ¿Vectorial o imagen? | Texto, tablas, retículas y mockups en SVG: siempre vectorial |
| ¿Precios y contacto vigentes? | Lo propuesto se marca en la respuesta, **nunca** se disfraza de dato real en el PDF |

## 2. Técnica
- HTML con una sección `.pagina` por hoja: alto fijo, `overflow:hidden`, `break-after:page` (menos la última).
```css
@page { size: 5.5in 8.5in; margin: 0 }
* { print-color-adjust: exact; -webkit-print-color-adjust: exact }
.pagina { width: 5.5in; height: 8.5in; overflow: hidden; display: flex; flex-direction: column; break-after: page }
.pagina:last-child { break-after: auto }
.pagina .nota-final { margin-top: auto }
```
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/html_a_pdf.py doc.html doc.pdf --ancho 5.5in --alto 8.5in
```
El script sale con código 1 y dice qué página se desborda.
- **Fuentes locales**: `npm pack @fontsource/<fuente>` y `@font-face` con ruta relativa. Las remotas fallan sin red y el PDF sale con otra letra.
- Muchas páginas parecidas (agenda de un año, fichas): un **generador** en Python con plantillas compartidas, no archivos a mano. Cambiar el tema = cambiar el generador.
- Vertical y horizontal en el mismo documento: renderiza por separado y une con `pypdf`.
- QR: genera SVG o PNG grande y **escanéalo** antes de entregar. Para chat: enlace con texto prellenado.

## 3. Doble cara y 2 por hoja
- Página derecha (impar): margen de encuadernación a la izquierda. Página izquierda (par): a la derecha. Pestañas siempre en el borde exterior.
- Retículas y milimétricas: centradas, iguales en ambas caras.
- Media carta sobre carta, para cortar y apilar:
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/imponer.py agenda.pdf agenda_2por_hoja.pdf
```
| Hoja | Opción de la impresora |
|---|---|
| Vertical normal | Doble cara, voltear por el **borde largo** |
| Horizontal 2 por hoja (salida de `imponer.py`) | Doble cara, voltear por el **borde corto** |

Siempre "Tamaño real / 100 %". "Ajustar a la página" destruye cualquier escala. Pide imprimir **una** hoja de prueba.

## 4. Catálogo de productos
- Media carta vertical: se lee en celular y caben 2 por hoja.
- Portada → cómo pedir y contenido → una página por categoría → servicios sin producto → contraportada con QR, horario, dirección y notas (moneda, impuestos, mayoreo desde N piezas, vigencia, diseños ilustrativos).
- Se ve editorial, no app: sin barras de pestañas, botones ni sombras fuertes. Encabezado con sección y pie con número de página y contacto.
- Mínimos: notas de 9.5 px, precios en el peso más grueso, color brillante solo de fondo y su versión oscura para texto.
- Mockups propios en SVG (taza, termo, playera) con arte original: nítidos y sin líos de derechos.

## 5. Documento largo ilustrado
- Esqueleto y fuentes primero; redacta por capítulos. Índice con números de página reales.
- Distingue hecho, versión y leyenda. Si el pedido trae un dato equivocado, corrígelo con tacto y sigue.
- Imágenes libres con autor, licencia y enlace: ver [imagenes-libres.md](imagenes-libres.md).

## 6. Revisa antes de entregar
- [ ] `pdftoppm -r 70` + hoja de contacto (`revision-visual`): nada cortado, encimado ni con huecos grandes.
- [ ] `pdftotext`: precios, nombres y fechas correctos; nada de lo que el cliente pidió quitar.
- [ ] `pdffonts`: todas incrustadas (columna `emb` = yes).
- [ ] `pdfinfo`: tamaño de página y número de páginas.
- [ ] La respuesta trae cómo imprimirlo y la lista de supuestos.
