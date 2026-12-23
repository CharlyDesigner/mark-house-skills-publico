---
name: personajes-3d-codigo
description: 'Modela y anima personajes o mascotas 3D con puro código en Three.js (sin Blender ni GLB) a partir de una lámina de referencia - medir la hoja, formas con campos de distancia, manos con dedos y esqueleto, materiales tipo vinil, ojos y boca en shader, gestos con cinemática inversa, resortes, piso con reflejo, comparación vista por vista contra la referencia, video MP4 cuadro por cuadro, escenas con varios personajes, avatares de personas con cabello y ropa, y personajes que hablan (boca con la voz, subtítulos y mezcla). Úsala cuando pidan "modela mi mascota en 3D con código", "que mi personaje salude en 3D", "anima al personaje en Three.js", "personaje 3D para la web", "modélame a mí en 3D", "que mi mascota hable", "que se parezca a la referencia". Para Blender o GLB usa produccion-3d; para escenas y productos usa escenas-3d-web.'
argument-hint: "[personaje y lámina de referencia]"
---

# Personajes 3D con puro código

Entrega: una página HTML autocontenida e interactiva (se gira, saluda, salta) y, si lo piden, un MP4. Parte **siempre** de `${CLAUDE_SKILL_DIR}/scripts/plantilla.html`, que ya trae luz, material, manos, animación, reflejo y bloom probados. No empieces de cero.

## Flujo

1. **Referencia.** Sin lámina no hay parecido. Lo mínimo: frente, 3/4, perfil y espalda en T-pose, fondo liso, mismo tamaño. Si solo hay una imagen, propón generar la hoja (`diseno-de-personajes`, `generacion-imagen-ia`), **di el costo y espera el sí**. Una hoja buena cambia más el resultado que tres rondas de ajustes.
2. **Mide antes de modelar.** Piso en y=0 y una escala fija (px de la lámina por unidad). Anota: alto total, ancho del cuerpo a varias alturas, centro y tamaño de ojos y boca, hombro, largo de brazo, pies, y los hex. De perfil: la profundidad, que es lo que más se inventa.
3. **Modela** en la sección 4 de la plantilla: primero la silueta del cuerpo; luego cara, manos y pies; accesorios al final.
4. **Compara vista por vista** (abajo) hasta que las diferencias grandes desaparezcan. Corrige por orden: silueta → posición de la cara → manos → detalles.
5. **Anima** en la sección 5: entrada, saludo y **un gesto propio** que cuente quién es.
6. **Revisa cuadros**, prueba en vivo, graba y entrega con notas honestas de lo que falta.

Enseña un avance al terminar el paso 4: corregir proporciones después de animar cuesta doble.

## Comandos

Desde un proyecto con `npm i -D playwright three@0.160.0` (`npx playwright install chromium` la primera vez); `comparar.py` pide `pip install opencv-python-headless numpy`.

```bash
S=${CLAUDE_SKILL_DIR}/scripts
cp $S/plantilla.html personaje.html
node $S/cuadros.mjs personaje.html fotos --ficha 0,45,90,180           # T-pose, casi sin perspectiva
python3 $S/comparar.py lamina.png fotos/ficha-0.png comp.png --caja x0,y0,x1,y1
node $S/cuadros.mjs personaje.html fotos --tiempos 0.5,0.9,1.9,3,5.9   # momentos de la animación
node $S/ik.mjs '[[0.95,1.95,0.45]]'                                    # ángulos para llevar la mano a un punto
node $S/video.mjs personaje.html saludo.mp4 --seg 8                    # 1080x1920 a 30 fps
python3 $S/voz.py guion.json voz                                       # voces → mezcla, boca y subtítulos
python3 $S/juntar.py escena.html a.html b.html c.html --nombres Ana,Beto,Caro   # varias páginas → una escena
```

- `comparar.py` da la coincidencia de silueta y, por altura, cuánto sobra o falta de cada lado. Marca con `<--` lo que pasa de 2 %. Mira también la imagen: el número no ve la cara. Si toma la sombra del piso como parte del cuerpo, sube `--tol`.
- `ik.mjs` acepta `"palma":[x,y,z]`: además de llegar al punto, orienta la palma (mano en el oído, en la cadera, sosteniendo algo).
- `juntar.py` entrega una página que se revisa y graba con los mismos comandos; los gestos y la cámara se cambian en su sección DIRECTOR.
- `video.mjs` sin GPU tarda 0.4–2.5 s por cuadro a 1080x1920: lánzalo en segundo plano y antes revisa 6–10 cuadros sueltos. Mientras graba **no renderices nada más**: compartir el procesador lo hizo 5 veces más lento. Con 2 núcleos sí conviene partir el video en dos mitades, cada una en su proceso.

## Reglas que hacen que se vea bien

| Tema | Regla |
|---|---|
| Formas | Une piezas con `smin` y separa con `smax`. Una malla por pieza de material distinto; brazo, palma y dedos en **una sola** malla |
| Manos | 3 dedos + pulgar, gordos y juntos en la base. Reutiliza la misma mano en toda la familia de personajes |
| Color de marca | Tono propio que comprime solo los brillos (ya incluido). ACES lava los colores saturados |
| Volumen | Oclusión con 7 esferas (cuerpo, manos, codos, pies): da contacto y peso casi gratis |
| Ojos | Brillo pegado a la pupila, parpadeo irregular y mirada que se mueve antes que la cabeza |
| Movimiento | Todo pasa por resortes. Anticipación antes de subir la mano, muñeca retrasada respecto al codo, cuerpo que se ladea al lado contrario |
| Caída y salto | Se estira en el aire, se aplasta al caer y conserva volumen |
| Gesto propio | Ventana `g = ss(a,b,cy)*(1-ss(c,d,cy))` y mezcla cada ángulo con `mix`; los ángulos salen de `ik.mjs`, no al tanteo |

**Animal con cola, orejas, aletas o accesorios colgantes**: `cadena`, `curva` y `correa` de `formas.js`, y la sección «Animales» de [recetas.md](recetas.md).

**Persona, cabello, ropa, voz o subtítulos**: lee antes [personas-y-voz.md](personas-y-voz.md) (`formas.js`, `voz.py`).

Detalle de modelado, accesorios, trazos en el aire, escenas con varios personajes y **la tabla de trampas**: [recetas.md](recetas.md). Léela antes de agregar materiales, un gesto con objeto o un segundo personaje.

## Antes de entregar

- [ ] Comparación de las 4 vistas mirada por ti, no solo el número
- [ ] Cuadros de la entrada, el saludo, el gesto y el cierre del ciclo: nada atraviesa el cuerpo ni se sale del encuadre en 9:16 y en 16:9
- [ ] Página en vivo sin errores: carga, arrastrar, los dos botones
- [ ] Video: revisa cuadros del MP4 final, no de la página
- [ ] Con voz: voz 15 LU o más sobre la música, medido por separado, y la persona avisada de escucharlo en su celular
- [ ] Di qué no probaste (casi siempre: rendimiento en un celular real) y qué quedó distinto a la lámina

Personajes originales o del propio usuario. Si piden uno con dueño, propón uno original.
