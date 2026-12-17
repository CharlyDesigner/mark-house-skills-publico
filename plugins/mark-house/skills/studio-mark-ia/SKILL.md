---
name: studio-mark-ia
description: 'Cómo generar imagen, video, voz y música con Studio Mark IA desde Claude por su conector MCP - flujo recomendado, elección de modelo, voces de catálogo TTS en español de México con estilo libre, música con Suno, costos medidos, límites de ritmo, descarga de resultados y cómo encadenarlo con un video hecho por código. Úsala cuando digan "hazlo con Studio Mark IA", "genera la voz en mi estudio", "música en Studio Mark", "voz en off para el video", "usa mis créditos del estudio" o cuando las herramientas Studio_Mark_IA estén conectadas y la tarea pida voz, música, imagen o video generados.'
argument-hint: "[qué generar: voz, música, imagen o video]"
---

# Studio Mark IA por MCP

Estudio web de generación con IA (imagen, video, audio, 3D) con conector MCP. Cada generación gasta créditos reales: di modelo, opciones y costo aproximado antes de crear, salvo que el usuario ya lo haya pedido explícito.

## Flujo
1. `guia_del_estudio` una vez si no conoces el estudio (límites y tareas).
2. `recomendar_modelo` con la tarea (`voz`, `musica`, `imagen_a_video`…) o `listar_modelos` por tipo. No inventes ids.
3. Crear: `crear_voz`, `crear_musica`, `crear_imagen`, `crear_video`, `avatar_que_habla`… → devuelven `jobIds`.
4. `esperar_generacion` con los `jobIds` (espera hasta 25 s por llamada; repite si sigue en proceso). Puedes pasar varios a la vez.
5. Descarga las `resultUrls` **el mismo día**: son URLs firmadas que caducan ~24 h después. Desde el workspace funciona `curl -sS -o archivo "URL"` (pon la URL entre comillas).
6. Opcional: `marcar_revision` (approved / retouch / redo) para dejar registro de lo que se usó.

## Voz (TTS)
| Modelo | Cuándo |
|---|---|
| `gemini-3-8-flash-tts` | Default. 70 voces, español de México natural, campo `estilo` en texto libre (tono, emoción, velocidad). |
| `gemini-3-8-flash-lite-tts` | Mismas voces, más barato. |
| `gemini-3-1-flash-tts` / `gemini-2-5-pro-tts` | 30 voces clásicas con `tono` y `velocidad` de lista. |

- `listar_voces` (gratis) da las voces por uso: locución comercial, narrador, profesional, podcast, maestro, asistente, etc. **Puck** funcionó como voz masculina joven y segura para el narrador; **Achird** con estilo "asistente de IA amigable y alegre, voz masculina joven, brillante y un poco más aguda, con un toque digital" funcionó como voz de un personaje (contrasta bien con Puck en diálogos).
- Solo voces de catálogo: el estudio no clona voces de personas.
- **Una frase por llamada** para colocar cada una en su compás, o **una sola llamada con todo el guion** (frases separadas por línea en blanco) y cortarla con `silencedetect`: menos llamadas, misma voz en todas las frases y funcionó igual de bien. Pon puntuación donde quieres pausas (la voz las respeta y los subtítulos se anclan a ellas).
- `estilo` que funcionó: `"Hombre joven mexicano, voz segura y cálida con energía de creador de contenido; <intención de la frase>, ritmo ágil y claro."` Repite la primera parte en todas las frases para que suenen a la misma persona; cambia solo la intención.
- Costo medido: 0.11–0.18 créditos por frase de 50–95 caracteres (≈ 2.6 créditos por 1000 caracteres). ~14 caracteres por segundo de voz. Tarda 10–30 s.
- Sale WAV con ~0.2–0.3 s de silencio al inicio y al final; mide las pausas con `silencedetect` antes de colocarla.

## Música (Suno)
- `crear_musica` con `modelo: "suno"` y una descripción: `Instrumental, sin voz ni letra`, género, **BPM exacto**, compás 4/4, estructura (intro corta con riser, drop, final con golpe y cola), sensación y "espacio en los medios para voz en off".
- Devuelve **2 variantes MP3** (han salido de ~30 s, ~90 s, 102 s y 132 s) en 30–60 s. El costo no viene en la respuesta (`creditsConsumed: null`): revísalo en el panel.
- No siempre respeta el BPM: pidiendo 120 han salido 120, 123, 126 y ~161. Mide ambas con `motion-graphics-canvas` (`preparar_audio.py analizar`) y quédate con la de rejilla estable.
- Si necesitas más duración, extiende por compases (repite un tramo de 2–4 compases con kick); si sobra, quita el tramo intermedio y salta al final de la canción (`quitar` en `preparar_audio.py`). No pidas otra canción.

## Límites y errores
- Más de ~6 creaciones seguidas devuelve "Enviaste varias generaciones seguidas. Espera unos segundos": manda las siguientes después de unos segundos (sin bucles). Máx. 8 en proceso y 60 llamadas por minuto.
- No sube archivos que solo existen en el chat. Para referencias usa `listar_activos` o `crear_activo_desde_url` con una URL https pública.
- **Verifica siempre la duración del WAV** (`ffprobe`) antes de usarlo: `gemini-3-8-flash-lite-tts` con **Zeno** devolvió `success` con un WAV de 0.08 s (vacío) y sí cobró (0.56 créditos). En `gemini-3-8-flash-tts`, Zeno falló 7 de 7 veces (por frase y con el guion completo), sin cobrar.
- Si una voz falla dos veces, cambia de voz o de modelo en vez de seguir reintentando. Respaldo que funcionó para locución comercial masculina: `gemini-3-1-flash-tts` + **Charon** (culto y grave), `tono: "anuncio"`, `velocidad: "natural"` → 2.06 créditos por ~390 caracteres (≈ 6.7 por 1000), 28.5 s de voz. Ojo: los modelos 3.1/2.5 tienen su propia lista de 30 voces (no incluye Zeno); consúltala con `listar_voces`.
- Fallas pasajeras: `esperar_generacion` puede responder "Bad Gateway" (vuelve a llamarla, no repitas la creación) y una voz puede fallar con "La generación no está bien configurada en el servidor": un reintento único funcionó. Si falla dos veces, avisa al usuario.
- Avatar que habla cobra 3–27 créditos por segundo de audio: di el costo antes.
- Lote en paralelo: pueden fallar algunas sin aviso (6 de 8 salieron). Compara cuántas pediste contra cuántas llegaron y repite **solo** las faltantes.
- Copia la URL que devuelve la herramienta; si la armas a mano con otro `jobId` baja un archivo diminuto. Revísalo con `ffprobe`.
- Video vertical: mide el primer clip. Una variante de imagen a video devolvió 16:9 pidiendo 9:16; la variante con referencias sí respetó el formato.
- Presupuesto: avisa **antes** de rebasar el tope acordado, no al final.
- Personaje propio en una escena: `crear_imagen` con el modelo de edición y `referencias: ["<nombre de listar_personajes>", ...]` (2 vistas del mismo personaje funcionan bien). Medido: 18 créditos por imagen en 2K 4:5. Para dejar zonas vacías donde irá texto por código, ver `generacion-imagen-ia`.

## Encadenar con video por código
Voz + música del estudio → `motion-graphics-canvas` (rejilla de compases, tiempos de palabra, ducking, render) → `postproduccion` si hace falta montaje con otros clips.
