# Personas, ropa y personajes que hablan

## Avatar de una persona real
- Solo del propio usuario o con permiso claro de la persona. En estilo muñeco o vinil, nunca como si fuera una foto. Si sale su foto en la pieza, va **sin editar**.
- No clones su voz por tu cuenta. Si va a hablar, pide un audio grabado por la persona; mientras tanto puede saludar y reaccionar sin hablar.
- El parecido lo dan, en este orden: silueta del cabello, cejas, forma de la cara, nariz, ropa típica. Los ojos pueden ser simples.
- Primero la lámina de 4 vistas en estilo muñeco (di el costo y espera el sí); luego se modela contra ella como cualquier personaje.
- Cuenta con **3 a 5 pasadas**. Orden que funcionó: 1) proporciones y silueta, 2) cara de frente y perfil, 3) cabello, 4) ropa y uniones, 5) color y brillo. Compara cara y cuerpo por separado: en el cuadro completo la cara no se alcanza a juzgar.

## Formas (`scripts/formas.js`)
Pega lo que uses al final de la sección 3 de la plantilla.

| Función | Para qué | Detalle que importa |
|---|---|---|
| `rebanadas(filas, p)` | Cabeza, torso, casco de pelo desde medidas `[y, radio x, centro z, radio z]` | El centro z se mide de perfil: una nuca muy atrás deja la piel asomada bajo el pelo. `p` 2.15 da una cara menos ovalada |
| `mechon(puntos)` | Mechones, fleco, bigote, cola | 4–6 puntos `[x, y, z, radio]`, el último de radio .01–.02. Únelos con `smin` chico (.008–.018) para que se vea el surco |
| `contorno(pts)` | Cejas, logos, parches | Es 2D: súbele grosor con `smax` contra la distancia a la cara |
| `tabla(filas)` | Cualquier medida que cambia con la altura | Línea del pelo, ancho del zíper, vuelo de la chamarra |
| `ponerPantalon(malla, mat, yA, yB)` | Pantalón de una pieza | Arriba sigue al torso y abajo a los pies: sin hueco al ladear, aplastar o agacharse |

**Cabello**: casco con `rebanadas`, recortado por la línea del pelo de perfil (`smax`), más un volumen suave bajo el copete y encima los mechones. Los de adelante, grandes y pocos (5–8); los de atrás, delgados.

**Ropa**: el torso (`f`) engordado es la tela y `f` adelgazado la vacía; el frente abierto se corta con `smax`. Elástico y tejido van en el color y la normal del shader (`cos(ángulo*n)`), no en la malla. Cierre: tubo con puntos sacados con `enFrente`.

## Que hable
1. Genera o recibe **un archivo por frase** (di el costo antes). Una voz distinta por personaje, siempre la misma en todas las piezas.
2. Escribe `guion.json` (formato en la cabecera de `voz.py`) y corre:

```bash
python3 $S/voz.py guion.json voz
node $S/video.mjs personaje.html video.mp4 --seg 10 --voz voz.json --quien Nombre --audio voz.wav --subs voz.ass
```

3. La boca sigue el **volumen**, no las letras. En un muñeco basta, si el resorte es duro (`k` 900) y se cierra de verdad en las pausas. La plantilla ya lo hace con `P3D.voz`.
4. Los gestos caen en la palabra: toma los tiempos que imprime `voz.py`. Quien no habla mira a quien habla.
5. Varios personajes: cada uno con su propia lista dentro de `voz.json` y su propia variable `voz` en `crear(slot)`. `video.mjs` solo pasa una; las demás se cargan en la página.

### La voz manda sobre la música
El error más caro: una mezcla con el total correcto (−14 LUFS) donde la voz no se entiende. **El volumen total no dice nada de la voz.** Mide por separado:

| Medida | Objetivo |
|---|---|
| Música por debajo de la voz al hablar | 15–20 LU (con 6–7 la tapa) |
| Música por debajo de la voz en las pausas | 7–11 LU; nunca más fuerte que la voz |
| Diferencia entre frases | menos de 2 LU |
| Bocina de celular (400–4000 Hz), voz sobre música | más de 12 dB |

`voz.py` ya lo aplica e imprime las dos primeras. Si solo cambia el audio **no vuelvas a grabar**: `ffmpeg -i video.mp4 -i voz.wav -map 0:v -map 1:a -c:v copy -c:a aac nuevo.mp4`. Pide a la persona que lo escuche en su celular: tú solo mides.

## Dos piezas en colaboración (marca y persona)
Las dos se mencionan, pero cada una tiene **su** protagonista, color, música y cierre. Escribe un renglón por pieza antes de animar: quién habla, a quién, qué debe hacer quien lo ve. Si ese renglón sirve para las dos, todavía no son dos piezas.
Si el video arranca oscuro, entrega también una portada: el primer cuadro es lo que se ve en el perfil.
