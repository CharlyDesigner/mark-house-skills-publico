# Personaje que habla sin generar video: títere por parches (sin probar de punta a punta)

Para cuando el lip-sync con IA se ve raro o sale caro, y el personaje es una sola imagen.

1. **Variantes**: edita la MISMA imagen cambiando solo la boca: reposo, A, E/I, O/U, M/B/P, F/V. Más una con ojos cerrados y 1–2 poses de brazo. Prompt: `Keep everything exactly the same, change only the mouth to ...`.
2. **Alinea** cada variante con la base (OpenCV ECC sobre el contorno de la cabeza) y recorta **solo el parche** con máscara suave. Nunca cambies la imagen completa: vibra el fondo.
3. **Boca desde el texto**: el español es casi fonético; convierte letras a formas y repártelas en el tiempo de cada palabra.

| Letras | Forma |
|---|---|
| a | A |
| e, i, y | E/I |
| o, u | O/U |
| m, b, p, v | M/B/P (en español la v suena b) |
| f | F/V |
| otras consonantes | la de la vocal siguiente, a medio abrir |
| silencio | reposo |

4. **Reglas**: sostén vocales, marca rápido las consonantes, mínimo 2 cuadros por forma, adelanta la boca 1–2 cuadros y vuelve a reposo entre frases.
5. **Cuerpo**: respiración, parpadeo cada 2–4 s, aplastar/estirar al golpe, la cabeza llega un poco después que el torso.
6. **Edición**: alternar 2 escenas fijas con cortes cada 0.5–1.6 s, uno por palabra clave, se siente más vivo que mover la cámara.

Prueba con **un** personaje y 3 segundos antes de gastar en los demás.
