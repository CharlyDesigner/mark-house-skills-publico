---
name: overlays-para-stream
description: 'Diseña y construye paquetes de overlays para transmitir en vivo con OBS - escenas, marcos, chat, metas, alertas y transiciones hechas en HTML como fuentes de navegador - con un núcleo único que maneja las conexiones, temas completos que cambian con un clic, stingers y control por obs-websocket. Úsala cuando digan "overlays para mi stream", "escenas de OBS", "alertas animadas", "cambiar de tema en vivo", "pantalla de inicio o BRB", "marco para mi VTuber", "OBS o la alternativa" o "mi overlay consume mucho CPU".'
argument-hint: "[plataforma, estilo y qué escenas]"
---

# Overlays para stream

**Por qué OBS**: su API `obs-websocket` permite crear escenas, agregar y acomodar fuentes y cambiar transiciones por código. Antes de recomendar otro programa, comprueba que su API cree elementos y no solo los prenda o apague.

## Arquitectura
| Pieza | Responsabilidad |
|---|---|
| **Núcleo** (fuente oculta) | Único con conexiones (alertas, chat, OBS), estado y cola de eventos. Publica por un *bus* (`BroadcastChannel` o WebSocket local) |
| Páginas (fuentes de navegador) | Solo dibujan lo que llega por el bus. Ninguna abre su propia conexión |
| **Dock** | Botones del streamer: escena, tema, probar alerta, pausar |
| Configuración | JSON como fuente de verdad y un generador que produce el `.js` que cargan OBS y el dock (evita `fetch` sobre archivos locales) |

- Un archivo para posiciones, uno para nombres de escenas y fuentes, uno para puertos y rutas: mover la cámara = una edición.
- Los tokens viven en un archivo ignorado por git que **solo carga el Núcleo**. El usuario los pega; Claude no los lee ni los pide.
- El Núcleo arbitra la cola: una alerta a la vez, con prioridad (raid > suscripción > follow).

## Motor de temas
```
temas/<id>/
  tema.json     nombre, paleta, fuentes, textos, qué fondo/alerta/stinger usa, fechas de activación
  tema.css      variables bajo [data-tema="<id>"]
  fondo.js      iniciar(canvas, opciones) / detener()
  alerta.js     mostrar(evento, contenedor) -> Promise que resuelve al terminar
  stinger.webm  transición con alfa y su milisegundo de corte
  sonidos/  assets/  fuentes/
```
- Todos los CSS van en un solo archivo: cambiar de tema = cambiar un atributo en `<html>`, sin parpadeo. Las escenas de OBS **no se duplican**; solo cambia su piel.
- Si a un tema le falta algo, usa el tema base y avisa en el panel de salud.
- **OBS no dispara el stinger si la escena no cambia.** Para cubrir un cambio de tema, pon una fuente "Stinger" en una capa global: reproduce la transición y en su punto de corte las páginas cambian.
- Al cambiar de escena, pon antes la transición del tema activo (`SetCurrentSceneTransition`).

## Diseño
- Temas **originales**: nada de personajes, logos ni símbolos de series o juegos. Traduce el ánimo (noche con lluvia, pergamino y tinta, cuaderno gótico), no la obra.
- Enseña un prototipo animado con 2–4 direcciones antes de construir; una captura fija no comunica un overlay. "Se ve como lo mismo con otra piel" = cambia composición y movimiento, no solo color.
- 1920×1080, margen seguro del 5 %, textos que se lean en celular y centro libre para el juego.
- Escenas mínimas: inicio, conversación, juego, ya vuelvo y despedida. Cada alerta con modo de prueba.

## Rendimiento
- Un `<canvas>` por página; se detiene con `obsSourceActiveChanged`. Anima `transform` y `opacity`, no filtros ni sombras grandes.
- Compara el CPU y los cuadros perdidos en el panel de estadísticas de OBS **antes y después**.
- Si se grabó bien y se ve mal en vivo, es el bitrate o la red, no el overlay.

## Verifica
- [ ] `?demo=` por escena y por alerta, capturado sin OBS con Chrome headless.
- [ ] Cambio de tema en menos de 1 s y cubierto por la transición; sobrevive a reiniciar OBS.
- [ ] Ráfaga de 10 eventos: ni se enciman ni se pierden.
- [ ] Sin internet, las pantallas no muestran errores.

Probado: prototipo de 4 temas con alertas y transiciones en navegador. El cambio de temas dentro de OBS con esta estructura está (sin probar).
