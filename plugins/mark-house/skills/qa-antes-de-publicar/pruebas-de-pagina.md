# Pruebas de una página o PWA

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/revisar_html.py index.html --anchos 360,390,834,1440 --salida capturas
```
Detecta scroll horizontal, texto que se sale o queda descentrado en botones, áreas táctiles de menos de 44 px, imágenes rotas y errores de consola. **Mira también las capturas**: no juzga jerarquía ni estética.

## Con Chrome por CDP
| Qué | Cómo |
|---|---|
| Zonas seguras de iPhone | `Emulation.setSafeAreaInsetsOverride` después de cargar; lee el padding calculado |
| ¿Se puede instalar? | `Page.getAppManifest` y `Page.getInstallabilityErrors`; ignora `in-incognito`, es del entorno |
| `start-url-not-valid` | Pasa con manifest en `data:`; pon `start_url` con la URL absoluta en tiempo de ejecución |
| Ícono en iOS | PNG con `apple-touch-icon`; el SVG no sirve |

## Casos que más fallan
- `localStorage` corrupto, lleno o bloqueado: debe abrir igual.
- Texto del usuario con `<img onerror>`: se muestra, no se ejecuta.
- Agregar un elemento con un filtro activo que lo oculta: el usuario cree que se perdió.
- Textos largos en español dentro de botones pensados en inglés.

## Comparar dos versiones (modelos, proveedores, refactor)
Misma suite con **selectores neutrales** (rol, `aria-label`, etiquetas), criterio por criterio. Corre la suite también contra lo tuyo y publica tus fallas: suele haberlas. Aclara si no compitieron en las mismas condiciones.
