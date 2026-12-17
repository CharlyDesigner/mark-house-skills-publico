# Aparato de voz ESP32-S3 con servidor propio

Arquitectura: el aparato es un *walkie-talkie* (micrófono, bocina, pantalla, botón). **La inteligencia, la memoria y las llaves viven en el servidor.** Probado con un kit comercial de chatbot (S3 N16R8, códec + doble micrófono, ST7789) y el firmware abierto Xiaozhi.

## Flasheo y portal: el orden importa
1. Los kits pueden llegar sin firmware (pantalla negra y ninguna red WiFi propia). Instala el controlador serie y usa el flasheador web del fabricante en Chrome.
2. Elige la versión correcta, no la que sale por defecto, y marca **Erase Flash**.
3. Conecta la **PC** a la red que crea el aparato; el celular se cambia solo a una con internet. Abre `http://192.168.4.1`.
4. **Primero guarda la URL de OTA** de tu servidor. **Después** el WiFi (solo 2.4 GHz). Al revés, arranca contra el servidor de fábrica, muestra un código que tu servidor no conoce y hay que borrar y volver a flashear.

## Vincular
- Código de un solo uso con caducidad (10 min), aceptado desde el panel web ya autenticado. Token por aparato, revocable.
- No pruebes el endpoint de OTA con la identidad del aparato real: puede regenerarle el token.

## "Conectando… → en espera"
El canal de voz no se mantuvo; el micrófono casi nunca es el culpable. Revisa en orden:
1. ¿Está vinculado y activo?
2. ¿Llega la petición del WebSocket con respuesta `101`? En Nginx: HTTP/1.1, cabeceras `Upgrade`/`Connection` y `proxy_read_timeout` largo.
3. ¿El servidor cerró por "nadie habló"? Compara el pico de volumen con el umbral del detector: ≥ 3 veces es holgado, cerca de 1 es justo.
4. ¿Te corta al hacer pausas? Sube el silencio de fin de frase (≈ 2500 ms; baja a ~1800 si se siente lento).

Habla a 10–20 cm del micrófono y prefiere botón de hablar a escucha permanente: menos falsos disparos, menos consumo y más privacidad.

## Respalda antes de experimentar
Antes de usar la placa en otra cosa, lee **toda** la flash con `esptool read_flash 0 <tamaño>`:
- Léela dos veces y compara el hash. Guarda también la tabla de particiones.
- El respaldo incluye la partición NVS, o sea **WiFi y tokens**: solo en repositorio privado o disco cifrado.
- Prueba la restauración una vez, mientras la placa todavía coincide con el respaldo.
- No desvincules el aparato en el servidor mientras tanto: el respaldo conserva el token viejo.

## Carcasa impresa en 3D
Capas atornilladas en vez de clips (la resina se rompe), paredes de 2–3 mm, holgura de 0.2 mm, cámara separada para bocina y micrófono, y frente desmontable. Mide los componentes reales antes de modelar.
