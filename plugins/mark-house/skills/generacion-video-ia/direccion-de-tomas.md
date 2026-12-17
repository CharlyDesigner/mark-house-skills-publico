# Dirección de tomas para modelos de video

Resumen propio de ideas de la skill `video` de Serge Shima, [smixs/visual-skills](https://github.com/smixs/visual-skills), **CC BY 4.0** (adaptado y traducido), más lecciones de uso.

## Antes del prompt
- Escena = deseo del personaje + obstáculo + espacio claro + mirada dirigida + ritmo de corte.
- Cada toma cumple al menos una función: cambiar la emoción, avanzar la acción o subir la presión. "Se ve bonita" no es función.
- Cada toma trae tres detalles físicos: presión del ambiente (luz del refri, lluvia en un vidrio), microacción del cuerpo (aprieta la mandíbula) y un sonido o motivo que se repite.
- El movimiento de cámara responde "¿qué cambió?". Si nada cambió, cámara quieta.
- Nombra la **imagen final** de cada clip: el modelo la usa como destino.

## Ritmo
Gancho → contexto → presión → grieta → aceleración → impacto → después. Tomas cada vez más cortas, **pausa**, golpe. La pausa pesa más que los cortes rápidos.

## Prompt
- Orden: sujeto, acción, lugar, cámara, luz, estilo, sonido, duración y formato. Lo primero pesa más.
- Prohibido lo vago: cinematic, epic, stunning, high quality.
- Referencias con papel explícito: "solo apariencia", "solo escenario", y qué ignorar. Más referencias no es más control.
- Desde keyframe: 20–40 palabras, solo movimiento, y qué se conserva (silueta, etiqueta). No describas lo que ya se ve.
- Identidad completa repetida en **cada** clip: el modelo no recuerda el anterior.
- Varios personajes: amarra cada uno a su referencia y pide rasgos, peinado y ropa distintos, o salen gemelos.

## Lecciones de uso
| Problema | Arreglo |
|---|---|
| Pediste vertical y devolvió 16:9 | Algunos modos de imagen a video ignoran el formato. Mide con `ffprobe` el **primer** clip antes del lote; prueba la variante con referencias |
| Con referencias cambia el encuadre | "keep the same camera angle and positions of image 1" |
| Una sola toma continua en vez de montaje | Pide cortes visibles, cada uno con ángulo distinto, o genera clips separados |
| Movimiento rápido que se derrite | Genera lento y acelera en edición |
| Música no deseada | Genera sin audio o quítala al editar |
| Lip-sync extraño en personaje estilizado | Avatar dedicado, o títere por parches (`animacion-con-codigo`) |
| La luz cambia entre clips | Repite textual fuente dominante y dirección |
