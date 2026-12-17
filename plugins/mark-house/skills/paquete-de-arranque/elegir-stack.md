# Elegir stack

| Necesidad | Primera opción | Cuándo no |
|---|---|---|
| App personal instalable, sin conexión | **PWA** (Vite + IndexedDB) | Necesitas Bluetooth/USB en iOS, widgets o procesos en segundo plano |
| La misma en tienda Android | PWA empaquetada con Capacitor | Juegos o gráficos pesados |
| Asistente o pantalla de inicio en Android | Kotlin + Jetpack Compose | iOS: el sistema no permite launchers |
| Escritorio ligero, arranque inmediato | **Tauri 2** (Rust + web) | El equipo depende de módulos nativos de Node |
| Escritorio con mucho código Node ya hecho | Electron | Importan peso y memoria |
| Panel o SaaS web | Node + TypeScript + Postgres (SQLite al inicio) | Hosting compartido sin procesos persistentes |
| Sitio de cliente administrable | WordPress + plugin PHP propio | App con lógica en tiempo real |
| Entrenar o experimentar con modelos | Python | — |
| Cálculo pesado propio (vectorizar, audio, video) | Rust o C, llamado desde tu app | La espera es de una API externa |
| Microcontroladores para principiantes | Arduino/C++ | Ya dominan Rust embebido |

## ¿Conviene reescribir en Rust?
Mide dónde se va el tiempo. Si el proceso pasa casi todo el rato **esperando** a una API, una base de datos o la red, cambiar de lenguaje no se nota. Sí se nota en arranque, memoria, binarios sin dependencias y bucles de cómputo.

## Trampas
- Hosting compartido: los módulos nativos de Node pueden no compilar. Busca una alternativa en JS puro o usa un VPS.
- Proyecto en disco externo: formato NTFS o ext4. En exFAT fallan los enlaces simbólicos de pnpm.
- PWA de un solo archivo: no puede traer service worker, así que "instalable" no significa "sin conexión".
- Audio, voz o IA pesada: hazla en el servidor, o precalcula y guarda el resultado.
