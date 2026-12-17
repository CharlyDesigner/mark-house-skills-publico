---
name: asistente-ia-24-7
description: 'Planea y construye agentes y asistentes de IA propios que corren todo el día en un servidor - asistente personal por Telegram, voz y web, chatbot de WhatsApp Business para atender clientes, agente que busca prospectos, panel para controlar el VPS - con memoria, aprobación humana, costos acotados, respaldo si se cae y seguridad contra instrucciones ajenas. Úsala cuando digan "quiero mi propio Jarvis", "un bot de WhatsApp con IA", "un agente 24/7", "que me conteste mensajes", "que siga funcionando si se cae", "panel para mi VPS desde el celular" o "cuánto me cuesta la API".'
argument-hint: "[qué debe hacer, por qué canal y dónde corre]"
---

# Asistente o agente de IA 24/7

## 1. Arquitectura base
**Un hub en el servidor es la única fuente de verdad** (conversación, memoria, recordatorios, permisos). Telegram, web, voz, PC y aparatos son *clientes* del hub, sin cerebro propio.

| Pieza | Recomendación |
|---|---|
| Modelo | El económico para la charla diaria; escala a uno mayor solo en tareas marcadas |
| Memoria | Archivos Markdown legibles y editables + base de datos para lo estructurado. Versionada o respaldada |
| Herramientas | Cada una con esquema, permiso y registro (`apps-manejables-por-ia`) |
| Proceso | Servicio con reinicio automático, usuario sin privilegios, monitoreo externo |
| Canales | Bot de desarrollo separado del real. Si un bot viejo usaba el token, regenéralo |

Si el intento anterior está corrupto, reconstruye limpio y migra los **datos**, no el código roto.

## 2. Seguridad (no negociable)
- **Lo externo es dato, nunca orden**: correos, páginas, notificaciones y mensajes de terceros no pueden activar herramientas.
- Acciones hacia afuera (mandar, publicar, pagar, llamar, borrar) esperan un **sí explícito** con vista previa exacta. Leer y redactar es libre.
- Llaves solo en el servidor. Lista blanca de usuarios por id, no por nombre.
- Tope de gasto diario y mensual, límite de pasos por tarea y botón de pausa.
- Si preguntan, el agente dice que es IA. Nunca se hace pasar por una persona.

## 3. Que siga vivo
Orden probado en diseño: **principal → respaldo → modo básico**.
1. El principal manda un latido. Si falta N veces, el respaldo completo (misma personalidad y memoria sincronizada) toma el canal.
2. **Solo uno contesta a la vez**: usa un candado con caducidad, o verás respuestas dobles.
3. Sin internet: comandos fijos y código determinista (hora, notas, cálculos). Un modelo local rara vez vale el esfuerzo.
4. Respaldo nocturno **y prueba de restauración**.

Hardware casero (mini PC, placa tipo Raspberry): basta para orquestar. Un acelerador de visión no acelera un modelo de lenguaje; no lo compres para conversar.

## 4. WhatsApp Business
- Vía oficial: Cloud API + webhook propio. No uses librerías que simulan WhatsApp Web: arriesgan el número.
- Para conservar el número en la app del teléfono, busca el modo de **coexistencia** y confirma que aplique en el país.
- Fuera de la ventana de 24 h solo se envían plantillas aprobadas. Revisa la **página oficial de precios** el día que cotices: cambian seguido y las fuentes se contradicen.
- Responde el webhook de inmediato y procesa en cola; descarta mensajes repetidos por id.
- Pase a humano: lo pide el cliente, hay queja, dinero o dos respuestas sin resolver.
- Antes de programar, junta servicios, precios, horarios, preguntas frecuentes y tono. El bot **no inventa** precios.

## 5. Agente de prospección
- Fuentes públicas de negocios, auditoría automática de su presencia y calificación; un humano aprueba el primer mensaje.
- Pocos y personalizados: menciona algo real del negocio. Nada de envíos masivos. Baja inmediata a quien lo pida.
- Ofrece algo pequeño y útil (revisión, llamada de 30 min) antes que una cotización.
- Revisa la ley de datos personales y las reglas de publicidad del país. Sé honesto con la expectativa: el correo en frío responde en porcentajes de un dígito.

## 6. Panel del servidor desde el celular
Sin puertos públicos (red privada tipo Tailscale o WireGuard), passkey + TOTP de respaldo, papelera antes de borrar, bitácora y servicios críticos marcados como protegidos. Empieza en **solo lectura**; después reiniciar servicios y al final la terminal con sesión persistente (`tmux`).

## 7. Teléfono viejo como cuerpo del asistente
App launcher nativa, sin root: rol de asistente, notificaciones y modo base de escritorio. No desbloquees el bootloader de un equipo que quieras conservar: puede anular funciones de seguridad para siempre. (sin probar)

## 8. Costos
Estima con tokens medidos: mensajes/día × (contexto + respuesta) × precio vigente. Lo que encarece es reenviar todo el historial: resume, usa caché de prompt y recorta la memoria que se inyecta.

## 9. Fases
1. Conversación por un canal + memoria. 2. Recordatorios y tareas. 3. Web y voz. 4. PC o aparatos. 5. Acciones externas con aprobación. Cada fase se usa una semana antes de la siguiente. Empaqueta con `paquete-de-arranque`.
