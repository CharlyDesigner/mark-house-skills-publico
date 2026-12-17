---
name: estudio-material-webgpu
description: 'Crea objetos 3D blandos que se agarran, estiran y tiemblan en el navegador - gelatina, cera, hielo, miel, goma, fruta - en un único HTML autocontenido con WebGPU/WGSL y física de cuerpo blando XPBD tetraédrica, refracción, absorción por grosor e interfaz editorial. Úsala cuando pidan "algo que se pueda agarrar y estirar en 3D", "estudio de material", "gelatina interactiva", "física suave en la web" o una demo táctil de un material, aunque no mencionen WebGPU. Para escenas 3D rígidas usa escenas-3d-web.'
argument-hint: "[material y forma]"
---

# Estudio de material en WebGPU

Esta skill captura la receta completa (física + render + interacción + UI) detrás de los "estudios de material" interactivos: una rebanada de gelatina/dulce fotorrealista, agarrable y estirable, simulada en tiempo real con WebGPU nativo. Es una plantilla generalizable: sirve para sandía, mango, gomitas, miel, cera, hielo, chocolate — cualquier "candy caro fotografiado en estudio" que tiemble de verdad.

No es un renderizado estático, un video ni una imitación 2D con CSS. Es simulación real: si el usuario pide algo así, entra directo a construir con esta receta en lugar de improvisar un enfoque distinto (canvas 2D, three.js con rigid body, sprites animados, etc.).

## Cuándo NO aplica
Si piden un dashboard, un sitio, una landing, o una animación puramente decorativa sin física real, esto es overkill — usa el enfoque normal. Esta skill es específicamente para el género "objeto gomoso/gelatinoso fotorrealista, interactivo, con física volumétrica".

## Entregable
Un único archivo `.html` autocontenido (HTML + CSS + JS + WGSL embebidos, sin dependencias externas, sin build step). Publícalo como Artifact (hand-built HTML page) salvo que el usuario pida el archivo suelto.

## Arquitectura en 4 capas

1. **Malla volumétrica** — tetraedros que definen el objeto (no solo la superficie).
2. **Física XPBD en CPU** (JS puro, Float32Array) — cuerpo blando co-rotacional + volumen + contacto + agarre.
3. **Render WebGPU/WGSL multi-pass** — sombra, grosor (back-faces), color con refracción/absorción/Fresnel.
4. **Interacción + UI editorial** — pointer capture, arrastre por raycast a un plano, panel de controles minimalista.

Construye en ese orden: primero que la física se vea bien con un material "placeholder" (gris sólido sin shaders lujosos), luego el render bonito encima. Si inviertes el orden, terminas puliendo luces sobre una física que tiembla mal.

---

## 1. Malla volumétrica (tetraédrica)

- Genera la forma (cuña, gajo, cubo redondeado, lo que sea) como una nube de puntos en capas radiales/longitudinales y tetraedriza con un patrón regular (o Delaunay simple para formas irregulares). Guarda por vértice una **región de material** (0 = núcleo/carne, 1 = capa intermedia, 2 = cáscara/piel) para poder variar rigidez y color.
- Guarda también las **coordenadas de reposo** (`rest`) de cada vértice, en un espacio local a la forma (radio, ángulo, altura, por ejemplo). Este espacio de reposo es la clave: como se recalcula la posición pero las coordenadas de reposo no cambian con la deformación, puedes definir el patrón de color/rayas/vetas en el shader en función de `rest` y hace que las texturas "viajen" con la carne cuando se estira, en vez de deslizarse sobre la superficie.
- Elementos extra pegados a la superficie (semillas, burbujas, vetas) se guardan con **coordenadas baricéntricas dentro de su tetraedro** — así se mueven y rotan exactamente con la malla deformable sin ser parte de la simulación.
- Verifica el volumen de cada tetraedro al construir la malla; si sale negativo, voltea el orden de sus índices (evita elementos invertidos desde el inicio).

## 2. Física de cuerpo blando: XPBD tetraédrico co-rotacional

Esta es la parte que hace que "se sienta gomoso" en vez de "gelatina de presentación". El patrón (basado en Müller et al., posiciones basadas en restricciones extendidas):

**Paso fijo con sub-pasos** — nunca simules con el delta-time crudo del frame:
```js
step() {
  const sub = this.substeps; // 8–12 funciona bien
  const dt = this.stepDt / sub; // stepDt = 1/60 fijo
  for (let s = 0; s < sub; s++) this.substep(dt);
}
```
Un acumulador en el loop de render alimenta pasos de tamaño fijo (máximo ~3 pasos por frame para no explotar si el tab estuvo en background).

**Cada sub-paso**, en este orden:
1. Integra gravedad + arrastre de aire, guarda `prev`, adelanta posiciones (`x += v*dt`).
2. Si hay agarre activo, resuelve la restricción de agarre (soft, con compliance, nunca posición dura — así el "pellizco" se siente suave y no como teletransporte).
3. **Restricción por tetraedro (elasticidad co-rotacional)**: para cada tet, calcula el centroide ponderado por masa, encuentra la rotación que mejor alinea la forma de reposo con la forma actual (iteración corta tipo Procrustes con cuaternión warm-started desde el frame anterior — 2 iteraciones bastan), y tira de las 4 esquinas hacia esa forma de reposo *rotada*, con una fracción de corrección derivada de una compliance (rigidez) en escala logarítmica: `compliance = exp(lerp(log(blando), log(firme), firmeza))`. Esto es lo que permite que se doble y tuerza sin romperse Y que vuelva a su forma — porque persigue una rotación, no una posición fija.
4. **Restricción de volumen** por tetraedro (gradientes tipo Müller: productos cruzados de las aristas desde cada vértice). Si el volumen cae muy por debajo del reposo (< 25%), aplica corrección rígida sin compliance — es tu defensa anti-colapso/anti-inversión.
5. **Contacto con el piso**: proyecta cualquier vértice que penetre de vuelta a `y = suelo`, con fricción de Coulomb posicional (estática si el deslizamiento es pequeño, cinética si no) — nunca fricción "infinita" que ancle el material.
6. Recalcula velocidades desde `(x - prev) / dt`, con un límite de velocidad máxima (evita que un solver inestable dispare partículas).
7. **Amortiguamiento por arista** sobre velocidad *relativa* a lo largo de cada arista (no sobre la velocidad absoluta) — así el objeto puede caer y rebotar libremente pero su tembleque interno se apaga con el tiempo. Tasa de amortiguamiento derivada del slider de "amortiguación" del usuario.

**Asentamiento natural**: cuando la energía cinética cae por debajo de un umbral y no se está agarrando, aplica un multiplicador de velocidad ligeramente menor a 1 para barrer el último jitter residual — sin esto, el material "vibra para siempre" a baja amplitud y nunca se ve realmente quieto.

**Red de seguridad**: si cualquier posición deja de ser finita (NaN/Infinity), resetea la simulación suavemente en vez de dejar que la malla se destruya en pantalla.

**Rigidez por región**: pondera la compliance de cada tetraedro según su región de material (cáscara ~3× más firme que la carne) para que el objeto entero se sienta flexible pero con una "piel" que se resiste más.

**Agarre (grab)**: al hacer pointerdown sobre la malla, encuentra los vértices dentro de un radio del punto de impacto (peso suave tipo smoothstep por distancia, no binario), y si no cae ninguno cerca, agarra el vértice más cercano igual (nunca dejes un clic sin efecto). Mueve el objetivo del agarre con el puntero sobre un plano perpendicular a la cámara pasando por el punto de agarre original; limita el alcance máximo (nunca estiramiento infinito) y nunca dejes que el parche agarrado se hunda en el piso.

## 3. Render WebGPU/WGSL: que parezca dulce de verdad, no vidrio ni plástico

Pipeline multi-pasada por frame:
1. **Sombra** (depth-only desde la luz clave) para sombra de contacto suave.
2. **Grosor / back-faces**: renderiza las caras traseras del objeto a una textura de profundidad — esto te da, por cada píxel visible, "cuánto material atraviesa el rayo de vista" (grosor). Sin esto no hay absorción creíble.
3. **Escena base** (piso, semillas, burbujas) a una textura de color+profundidad — necesaria porque el material principal la va a *refractar y muestrear*.
4. **Pasada principal (el shader del material)**:
   - Deriva la **región de material por fragmento desde las coordenadas de reposo** (mismo truco que en la malla): radio y ángulo en espacio de reposo dan capas concéntricas (núcleo/capa intermedia/cáscara) con un borde ruidoso (fbm) para que no se vea un anillo perfecto de CAD.
   - **Absorción dependiente del grosor** (ley de Beer-Lambert): `color_transmitido = color_detras * exp(-sigma * grosor)`, con un `sigma` (coeficiente de absorción) distinto por región/material — así los bordes delgados dejan pasar luz y el centro grueso se ve denso y saturado.
   - **Refracción real**: dobla el rayo de vista con `refract()` usando un índice de refracción (~1.3–1.5 para gelatina/dulce), encuentra dónde "sale" del objeto y muestrea la textura de escena en esa UV proyectada (mezclada parcialmente con la UV sin refractar para que no se vea como un lente de ojo de pez). Toma varias muestras en un pequeño disco (5–7 taps) para simular difusión interna — cada tap se atenúa con su propia distancia recorrida.
   - **Iluminación interna tipo wrap** (`(NdotL + k) / (1+k)`) para que la luz "envuelva" el material en vez de cortar en un borde duro típico de plástico.
   - **Glow de borde**: cuando la luz clave está detrás del material, los bordes delgados deben brillar (usa el grosor pequeño + el mismo sigma para atenuar poco).
   - **Fresnel + especular GGX** encima de todo, con F0 bajo (dieléctrico, ~0.03–0.045) — nunca satures el highlight, la nota del brief es "colores ricos sin sobreexponer reflejos".
   - Detalles opcionales baratos: chispas puntuales (hash por celda + highlight power alto) para "cristales de azúcar", motas/vetas con ruido, franjas irregulares con `sin()` modulado por fbm en vez de franjas perfectas.
5. **Composición/resolve** (MSAA → canvas).

Regla de oro: **cada material (carne, capa pálida, piel) necesita su propio sigma de absorción, su propia rugosidad y su propio F0** — mézclalos por los pesos de región del paso 4, nunca uses un solo material para todo el objeto o se ve "todo de vidrio" o "todo de plástico opaco" (defecto explícito a evitar).

## 4. Interacción

- **Pointer Capture siempre**: `canvas.setPointerCapture(e.pointerId)` en pointerdown para que el arrastre no se rompa si el cursor sale del canvas.
- **Raycast a plano, no a malla**: al agarrar, define un plano perpendicular a la cámara que pasa por el punto de impacto; en cada pointermove, intersecta el rayo del mouse/touch actual con ese plano para obtener el nuevo objetivo de agarre. Es mucho más estable y barato que re-raycastear contra la malla deformada cada frame.
- **Segundo puntero = torsión** (touch) o **rueda del mouse = torsión** cuando se está agarrando; si no se está agarrando, la rueda controla zoom.
- **Sin agarre activo → arrastrar = orbitar cámara** (azimut/elevación acotados con clamps, nunca cámara libre que se pueda voltear).
- Cursor dinámico (`grab` / `grabbing` / `orbit`) según hover y estado — se actualiza solo cuando el puntero está "sucio" (dirty flag), no cada frame.
- Doble click / doble tap → resetea la cámara a un ángulo por defecto.

## 5. Reglas de rendimiento (no negociables)

- **Nunca reconstruyas geometría ni recompiles shaders durante el arrastre.** Todos los buffers de posición se reescriben con `device.queue.writeBuffer` sobre buffers ya creados; nunca `createBuffer` en el loop.
- Paso de simulación fijo (1/60) desacoplado del framerate real vía acumulador; limita el `dt` del frame (p. ej. a 0.1s) para que un tab en background no cause una explosión al volver.
- Respeta `prefers-reduced-motion`: reduce o anula el "caída inicial" y la fuerza del botón "empujón".
- Si `navigator.gpu` no existe o falla `requestAdapter`/`requestDevice`, muestra un mensaje de fallback claro ("este espécimen necesita WebGPU") — nunca sustituyas silenciosamente un render falso (ni CSS 3D, ni canvas 2D pretendiendo ser lo mismo).
- Expón un pequeño hook de depuración en `window` (p. ej. `window.__sim = { sim, state, ... }`) — ayuda a verificar el estado durante pruebas manuales.

## 6. Estilo editorial de la interfaz

El "look" que hace que esto se sienta como producto pulido y no como demo técnica:

- Paleta neutra tipo papel (`--bg` beige/gris claro, `--ink` casi negro, `--muted`/`--faint` grises), acentos de color solo para el estado "en vivo" (verde) o error (rojo óxido).
- Tipografía serif itálica grande para el título (dos líneas, ligera sangría en la segunda), sans-serif pequeño en mayúsculas con letter-spacing amplio para kickers/labels ("ESTUDIOS DE MATERIAL / N.º 00X").
- Sin gradientes decorativos, sin sombras de UI, bordes de 1px, mucho espacio en blanco.
- Layout fijo en 4 esquinas: título arriba-izquierda, indicador de estado arriba-derecha (punto que respira con `@keyframes` cuando está "live"), panel de controles derecha (swatches de color, sliders con valor numérico tabular, checkboxes cuadrados custom, botón pausar), pista + lecturas en vivo (masa/volumen/energía cinética derivadas de la simulación, con unidades explícitas como "ilustrativas") abajo-izquierda, sección `<details>` colapsable "Dentro del experimento" abajo-derecha explicando la física.
- Media query para pantallas angostas: todo el layout fijo colapsa a un stack vertical normal (no controles flotando sobre el objeto en móvil).
- El canvas aparece con opacity 0→1 al terminar de cargar (`body.ready canvas`), nunca un salto brusco.

## 7. Checklist de validación antes de entregar

- Arrastrar desde la punta, una esquina, el centro de la carne y la cáscara — todos deben deformar localmente, no mover el objeto entero como rígido.
- Estirar fuerte y soltar: debe temblar y asentarse en <2–3s, sin "snap" instantáneo ni oscilación infinita.
- Repetir soltar/agarrar 10+ veces seguidas sin que el volumen colapse permanentemente ni el color se corrompa.
- Verificar los tres presets de color/paleta, ambos sliders, los dos botones, ambos checkboxes, pausar/reanudar, ¼ velocidad.
- Sin WebGPU disponible → mensaje claro, no crash silencioso ni pantalla en blanco.
- Elementos pegados (semillas/burbujas/vetas) viajan con la superficie, nunca flotan fijos en el espacio ni se separan.

## Adaptar a otro material

Para cambiar de sandía a otra cosa (mango, gomita, miel, cera, hielo, chocolate): solo cambian (a) la forma de la malla, (b) el número de regiones y sus colores/sigma/rugosidad, (c) el patrón de superficie en el shader (franjas → vetas, motas → burbujas, etc.), y (d) el copy editorial (título, kicker, leyenda). La malla tetraédrica, el solver XPBD, el pipeline de render multi-pasada y la interacción **no cambian** — es la misma máquina con distinta piel.

Relacionadas: `escenas-3d-web` (captura y FPS), `revision-visual`.
