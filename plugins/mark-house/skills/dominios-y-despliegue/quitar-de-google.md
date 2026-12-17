# Quitar una página o producto de Google

1. **Elimina la causa.** La URL debe responder `404` o `410`, o llevar `noindex`. Compruébalo: `curl -sSI <url>`. Las tiendas alojadas suelen dar 404 solas al archivar el producto; una redirección a la portada **no** cuenta como eliminada.
2. **No la bloquees en robots.txt**: si Google no puede leerla, no ve el 404 ni el `noindex`.
3. **Search Console**: verifica el dominio por DNS. Antes pregunta si una agencia anterior ya tiene acceso.
4. **Retiradas → Nueva solicitud**, URL exacta (y sus variantes). Oculta en horas o días, pero es **temporal, unos 6 meses**. Lo permanente es el paso 1.
5. Si no eres dueño del sitio: herramienta pública de contenido obsoleto, o solicitud legal si aplica.
6. **Otros lugares**: marketplaces, feed de Shopping, redes, imágenes y resúmenes de terceros se quitan por separado.

Para alguien no técnico, entrega una guía con requisitos, pasos numerados, qué debe ver en cada uno y una tabla "si sale esto, haz esto".
