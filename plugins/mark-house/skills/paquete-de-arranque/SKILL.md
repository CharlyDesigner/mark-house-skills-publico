---
name: paquete-de-arranque
description: 'Convierte una idea de producto ya platicada en un paquete completo para que Claude Code la construya por fases sin perder contexto - especificación, CLAUDE.md, arquitectura, diseño con tokens, roadmap con criterio de "terminado", prompts listos para pegar por fase, modelo y esfuerzo recomendados y memoria del proyecto dentro del repo. Incluye guía para elegir stack (web, PWA, Electron, Tauri, Python, Rust). Úsala cuando digan "pásame todo para Claude Code", "dame el prompt maestro", "arma el plan del proyecto", "qué modelo uso en cada fase", "que no gaste tantos límites", "en qué lo programo" o al cerrar una lluvia de ideas de app o SaaS.'
argument-hint: "[idea o proyecto a empaquetar]"
---

# Paquete de arranque para Claude Code

Para demos de venta por giro usa `kit-demo-cliente`; para entregar un rediseño, `entrega-de-diseno`.

## 1. Cierra las decisiones
Resuelve con `interrogar-plan` y escribe cada una con su porqué: para quién es, qué dolor quita, qué hace la v0.1 y **qué no hace**, quién paga qué, dónde corre y qué existe ya que se pueda reutilizar. Lo que decidiste tú sin confirmar va en "Supuestos", no escondido.

Si se inspira en un producto existente: toma el concepto, no el código, textos, nombre ni diseño. Revisa la licencia antes de bifurcar o usar dependencias (GPL/AGPL condiciona tu producto).

## 2. Elige el stack
Ver [elegir-stack.md](elegir-stack.md). Regla corta: lo más aburrido que cumpla y lo que el usuario ya opera.

## 3. Contenido del paquete
```
<proyecto>/
  CLAUDE.md                 reglas cortas: stack, comandos, convenciones, qué no tocar
  README.md                 qué hay y por dónde empezar
  PROMPT-FASE-0.md          lo primero que se pega
  docs/01-vision.md         problema, usuario, alcance y fuera de alcance
  docs/02-arquitectura.md   módulos, datos, contratos, seguridad
  docs/03-diseno.md         pantallas, tokens, estados; capturas en docs/diseno/
  docs/04-roadmap.md        fases con criterio de "terminado"
  docs/05-prompts.md        un prompt por fase
  docs/ESTADO.md            bitácora: qué quedó, qué sigue, decisiones
  datos-ejemplo/            contenido real validado contra su esquema
```
- **El repo es la memoria.** Cada sesión empieza leyendo `docs/ESTADO.md` y termina actualizándolo. Sirve para trabajar desde cualquier máquina.
- `CLAUDE.md` corto: lo largo va en `docs/` y se lee cuando toca.
- Si especificación y diseño chocan, di cuál manda (en lo visual, el diseño).
- Los agentes no abren enlaces privados: exporta el diseño a HTML estático y PNG dentro del paquete.

## 4. Fases
- Fase 0: esqueleto que corre, pruebas y despliegue mínimo. Cada fase entrega **algo que se usa**.
- Criterio verificable: "crear, cerrar, abrir y ver la nota sin internet", no "persistencia lista".
- Primero el riesgo: lo que podría hacer inviable el proyecto se prueba en la fase 0 o 1.
- Primero que funcione a mano; la IA después, sobre los mismos comandos (`apps-manejables-por-ia`).

Plantilla por fase:
```text
Lee CLAUDE.md, docs/ESTADO.md y docs/04-roadmap.md (fase N). Solo trabaja en la fase N.
Entra en modo plan: archivos que tocarás, riesgos y cómo lo vas a probar. Espera mi OK.
No hagas: [lo que tienta y no toca].
Terminado cuando: [criterio]. Muéstrame la evidencia (pruebas, capturas), actualiza
docs/ESTADO.md, haz commit y detente.
```

## 5. Modelo y esfuerzo
| Trabajo | Familia | Esfuerzo |
|---|---|---|
| Arquitectura, seguridad, pagos, sincronización, errores difíciles | Opus | alto |
| Construir una fase con plan aprobado | Opus o Sonnet | medio–alto |
| Pantallas repetitivas, textos, ajustes | Sonnet | medio |
| Tareas mecánicas en lote | Haiku (subagentes) | bajo |

Los nombres y valores por defecto cambian: verifica la documentación vigente. Claude Code no cambia de modelo solo; el corte entre fases es el momento de usar `/model`.

## 6. Cuidar los límites de uso
1. Una fase (o función) por sesión; al cerrar, sesión nueva.
2. Planea con el modelo fuerte, construye con el mediano.
3. Pasa archivos con `@ruta`, no "revisa todo el proyecto".
4. Pega solo el error y 20 líneas alrededor, no el log completo.
5. Tras **dos intentos fallidos**, detente y cambia de enfoque (`depurar-sistematico`).
6. Commit antes de cada petición grande.
7. Pide cambios puntuales, no reescrituras. Revisa `/context`.

**Trabajar lejos de la computadora**: una sesión en la nube sobre el repo sigue corriendo al cerrar la app, pero termina al acabar la tarea o espera si necesita permiso. Para algo que corra 24/7 hace falta un proceso propio: ver `asistente-ia-24-7`.

## 7. Antes de entregar
- [ ] JSON y datos de ejemplo validados; scripts ejecutados al menos en seco.
- [ ] Capturas del diseño revisadas (`revision-visual`).
- [ ] Sin llaves, IPs ni datos de clientes; `.env.example` sin valores.
- [ ] Supuestos, preguntas abiertas y cosas sin probar a la vista.
- [ ] El primer prompt se entiende solo, sin la conversación.
