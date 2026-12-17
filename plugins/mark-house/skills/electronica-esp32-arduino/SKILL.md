---
name: electronica-esp32-arduino
description: 'Guía proyectos de electrónica con ESP32-S3, Arduino y servos de principio a fin - elegir placa, cablear sin quemar nada (3.3 V contra 5 V, tierra común, divisores), subir código cuando el puerto falla, pantallas ST7789, audio I2S con códec I2C, sensores, figuras animadas con servo, baterías, respaldo de firmware y aparatos de voz conectados a un servidor propio. Úsala cuando digan "no me deja subir el código", "could not open COM", "no prende la pantalla", "NO ENCONTRADO en I2C", "el servo solo gira a un lado", "conecta mi ESP32 a mi servidor", "diagrama de conexión" o manden fotos de un circuito.'
argument-hint: "[placa, componentes y qué debe hacer]"
---

# Electrónica con ESP32 y Arduino

## 1. Identifica antes de programar
- Pide **foto de frente y de atrás** de cada placa y lee la serigrafía: modelo, voltaje, nombre de pines. No supongas que una pantalla es OLED o LCD.
- Fotos borrosas: recorta la zona y amplía ×2–×4 con LANCZOS antes de leer.
- Los pines que el usuario **ya cableó** mandan sobre tu ejemplo: ajusta el código a su cableado.
- Verifica versión de la placa contra la documentación: los pines cambian entre revisiones.

## 2. Reglas eléctricas
| Regla | Detalle |
|---|---|
| El ESP32 trabaja a **3.3 V** | Una señal de 5 V a un GPIO lo daña. TX de 5 V → divisor: 1 kΩ del lado de la señal y 2 kΩ a GND = 3.3 V en medio. Mide el punto medio **antes** de conectar |
| **Tierra común** | Todas las fuentes y placas comparten GND. Sin ella: lecturas locas y servos que giran a un solo lado |
| Servos con fuente propia | Nunca del pin 5 V de la placa. Positivo separado, GND común y capacitor de 470–1000 µF junto al servo |
| Dos portapilas | Positivo con negativo = **serie, se suman** los voltajes y puede quemar el servo. Un interruptor corta **solo el positivo** |
| LiPo | Siempre con módulo de carga/protección; nunca directo al pin de 3.3 V. Algunos módulos se apagan solos con consumo bajo: mal para modo de reposo |
| Segmentos LED | Resistencia de 220–330 Ω por segmento |
| Conecta y desconecta sin energía | Primero GND, al final positivo |

En el diagrama usa colores fijos: rojo positivo, gris/negro GND y un color por señal. Acompáñalo con una tabla pin ↔ pin.

## 3. No sube el código (ESP32-S3)
| Síntoma | Causa y arreglo |
|---|---|
| `Could not open COMx` | El puerto cambió de número al reiniciar, o el Monitor Serie lo tiene abierto. Cierra el monitor, mantén **BOOT**, toca **RESET**, suelta BOOT y elige el puerto nuevo |
| `Failed to set baud rate 115200` | Controlador o puerto trabado en Windows, no el ajuste del IDE: desinstala el dispositivo en el Administrador y reconecta |
| `No serial data received` | No entró a modo de carga (BOOT + RESET), o el cable es solo de corriente |
| El dispositivo sale con advertencia amarilla | Falta el controlador del chip serie (CP210x o CH34x) |
| Sube pero no imprime nada | `USB CDC On Boot: Enabled` si usas el USB nativo |
| Nada funciona | Exporta el binario `.merged.bin` y grábalo en la dirección `0x0` con el flasheador web oficial de Espressif |

Ajuste que funcionó en una S3 N16R8: USB Mode *Hardware CDC and JTAG*, CDC On Boot *Enabled*, 921600 baudios, PSRAM activada.

## 4. Pantalla, audio e I2C
- ST7789 por SPI: alimenta a 3.3 V. Si sale negra, revisa en orden: luz de fondo (BL), RST, DC, CS y resolución/rotación. Dibuja en un *sprite* y envíalo completo para evitar parpadeo.
- Audio con códec: son **dos** buses. I2C configura (SDA, SCL) e I2S lleva el sonido (MCLK, BCLK, WS, DIN, DOUT). Sin respuesta I2C, las barras de nivel que veas son **ruido**.
- "NO ENCONTRADO": baja I2C a 100 kHz, usa cables cortos, escanea direcciones y lee el nivel de las líneas en reposo:

| SDA/SCL en reposo | Dispositivos | Significa |
|---|---|---|
| Alguna en 0 | 0 | Cable suelto o módulo **sin alimentar** |
| Ambas en 1 | 0 | Hay pull-ups, pero nadie contesta: SDA/SCL cruzados, pin equivocado o falso contacto |
| Ambas en 1 | Aparecen las direcciones | I2C bien: si no hay sonido, revisa I2S (DIN/DOUT cruzados) y el pin que habilita el amplificador |

- **Diagnóstico en la propia pantalla**: si el usuario manda fotos en vez de texto del Monitor Serie, dibuja ahí el estado (pines, direcciones, niveles, error).

## 5. Dos placas que se hablan
Una lee sensores y la otra dibuja: UART con líneas de texto cortas, `D:<cm>,M:<0|1>\n`. El receptor **ignora campos desconocidos**, así agregas sensores sin romper el otro lado. Nada de `delay()`: todo con `millis()`.

## 6. Figuras que se mueven
Ver [figuras-con-servo.md](figuras-con-servo.md).

## 7. Aparato de voz conectado a tu servidor
Ver [aparato-de-voz.md](aparato-de-voz.md): flasheo, orden del portal, vinculación, diagnóstico y respaldo del firmware.

## 8. Entrega
- **Compila antes de entregar** (PlatformIO o `arduino-cli`) y reporta el uso de RAM y flash. Si no pudiste compilar, dilo: contar llaves no es compilar.
- Sketch con los pines arriba como constantes, tabla de conexiones, qué debe verse al encender y los 3 errores más probables.
- Un cambio a la vez: primero *blink*, luego pantalla, luego sensor. Un solo camino claro, sin cinco opciones.
