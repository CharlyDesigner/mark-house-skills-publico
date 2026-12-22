# Recetas y trampas

## Medir la lámina
- Escala: `px_por_unidad = alto_en_px / alto_del_modelo`. Con el piso en y=0, `y = (piso_px - y_px) / escala`, `x = (x_px - centro_px) / escala`.
- La cámara de `--ficha` ve 2.9 unidades de alto centradas en y=1.24. Si tu personaje es más alto, cambia `ENC`.
- En 3/4 las láminas generadas no siempre giran 45°, y las cuatro vistas rara vez coinciden entre sí. Manda el frente; el perfil define la profundidad; la vista 3/4 solo confirma.

## Formas (SDF → malla)
- `malla(f, min, max, paso)`: paso .036 para cuerpos, .017 para manos y accesorios. El costo crece al cubo: acota la caja.
- Deja un margen de al menos un paso alrededor o la malla sale con hoyos.
- Simetría: usa `Math.abs(x)` dentro de la función. Para lo asimétrico (mechón, muesca) usa `x` sin valor absoluto.
- Muesca o corte: `smax(cuerpo, -herramienta, k)`. Pliegue suave entre dos volúmenes: `smin` con `k` chico (.04).
- Ropa: el mismo cuerpo engordado (`f - .03`), recortado con `smax`. El borde necesita grosor o se ve de papel.
- Pegar algo a la superficie: `enFrente(f, x, y)` da el punto y la normal.
- Correas y cintas: puntos sobre la superficie + normal, y una sección rectangular a lo largo. Resuelve la línea en pantalla (recta de frente) y luego proyéctala; si interpolas en 3D sale curva.

## Cara
- La boca va en el shader del cuerpo (`boca`): se anima con `open`, `smile` y `mw` sin tocar la malla. Desplázala un poco según la vista para que el interior parezca hondo.
- Ojos: esfera aplastada con el iris dibujado en el shader. Párpados: dos medias esferas que giran.
- Lentes: tubo sobre la curva del armazón; el puente y las patas aparte. Sin cristal o con uno casi invisible.

## Gesto con objeto
- El objeto va como hijo de la muñeca (`BR.bs[4]`). Pasa su punta a `ik.mjs` con `{"punta":[x,y,z]}`.
- **Trayectoria** (escribir, dibujar): da 25–30 puntos; el script encadena soluciones para que no salte. Interpola los ángulos entre puntos y sube la rigidez de los resortes de ese brazo, o el trazo se redondea.
- **Trazo en el aire**: tubo con `setDrawRange` que crece con el avance. Guarda los puntos reales de la punta en coordenadas de la escena, no los teóricos: así la pintura siempre sale del pincel.
- Si `ik.mjs` avisa error alto, el punto está fuera de alcance: acércalo o cambia la inclinación del objeto antes de deformar el brazo.
- Si el gesto se sale del cuadro, mueve la cámara con un resorte; no achiques el gesto.
- Objetos luminosos: `MeshBasicMaterial` con color mayor a 1 (el bloom hace el resto) + un `PointLight` tenue que pinte la cara.

## Varios personajes en una escena
1. Convierte cada personaje en función: `function crear(slot){ const scene = slot; … return {slot, step, pose, OCC, saltar} }`. Cada uno con su material, sus resortes y sus esferas; comparten luz, piso, fondo y proceso final.
2. Constrúyelo con el `slot` en el origen y **después** colócalo, gira y escala: el esqueleto se enlaza en coordenadas del mundo.
3. Lo que guardes en coordenadas del mundo (trazos) conviértelo a las del slot con `scene.worldToLocal`.
4. El piso recibe las esferas de todos: 7 × n en los arreglos del shader **y** en su `customProgramCacheKey`.
5. Un director con un solo reloj: entradas a destiempo (~.5 s), saludo encimado, un gesto a la vez con acercamiento de cámara, los demás voltean a verlo, y un final todos juntos.
6. Encuadre: en 9:16 el ancho manda. Acercarte a quien actúa evita que se vean chicos.
7. Carga: crea uno por vez con una pausa entre cada uno para que el aviso de carga se pinte.

## Trampas

| Síntoma | Causa y arreglo |
|---|---|
| A un personaje le falta la pupila o sale con el shader de otro | three.js reutiliza programas si el material se ve igual → `customProgramCacheKey` con todo lo que cambia |
| `Cannot read properties of undefined (reading 'toArray')` | Lo mismo, con arreglos de distinto tamaño (`occ[7]` y `occ[21]`) → agrega el tamaño a la clave |
| El video sale acelerado | El bucle en vivo corrió junto con el de grabación → `window.PRUEBA` antes de cargar (los scripts ya lo hacen) |
| Tirón al aparecer un objeto con luz | Cambió el número de luces y se recompiló todo → deja la luz siempre en la escena y anima su intensidad |
| Negros azulados o deslavados | Sumar un valor constante en el tono → no sumes, multiplica |
| Manchas negras o `NaN` | `pow` de un negativo en el shader → usa productos o `max(x,0.)` |
| Reflejo del piso con grano | Muestreo aleatorio → desenfoca el reflejo en dos pasadas a un cuarto de tamaño |
| La mano barre medio cuadro al subir | El brazo sube extendido → dobla el codo un instante al subir y al bajar |
| El codo tiembla | Resorte blando persiguiendo una onda rápida → `k` ≈ 330 |
| La pierna asoma por el zapato | Más ancha que el cuello del zapato → afínala en el tobillo |
| Una pieza desaparece solo en vivo, no en las pruebas | División entre `d` = 0 (dos cuadros con el mismo tiempo) → `Math.max(d,1e-4)` |
| Anillos o bolitas en mechones y colas | Distancia a puntos sueltos, o radio interpolado con curva → `mechon` de `formas.js` |
| Se abre un hueco entre el torso y las piernas | Piernas sueltas → `ponerPantalon` |
| `Identifier 'x' has already been declared` al juntar personajes | Dos páginas con las mismas constantes → cada personaje dentro de su `crear(slot)` |
| Los resortes explotan en equipos lentos | Paso muy grande → subpasos de 1/240 s y tope de .05 s por cuadro |
| El MP4 pesa de más | El grano fino no se comprime → `hqdn3d` (un caso real: 57 → 8 MB) |
