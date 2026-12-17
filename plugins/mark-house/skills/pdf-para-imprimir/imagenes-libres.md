# Imágenes libres en cantidad (Wikimedia Commons)

Receta usada para un documento con unas 40 imágenes (nov 2026). Las direcciones pueden cambiar: prueba con una antes del lote.

1. **Metadatos en lote**: una consulta a `https://commons.wikimedia.org/w/api.php` con varios `titles` unidos por `|`, `prop=imageinfo`, `iiprop=url|extmetadata`. Guarda autor, licencia y página de origen.
2. **Descarga la miniatura, no el original**: usa `iiurlwidth` y baja el `thumburl` que devuelve. Con muchos archivos, la API responde 429; la ruta directa se arma con el MD5 del nombre (espacios → `_`): `/wikipedia/commons/thumb/<h[0]>/<h[0:2]>/<nombre>/<ancho>px-<nombre>`.
3. `User-Agent` propio que identifique el proyecto y un contacto. El genérico se bloquea.
4. Ante 429: espera 15–20 s × número de intento. Nada de descargas en paralelo.
5. Revisa cada imagen: que sea lo que dice, que no traiga marca de agua y que su licencia permita el uso. CC BY y CC BY-SA exigen crédito.
6. Cierra el documento con una tabla de créditos: imagen, autor, licencia y enlace.

Si el entorno no tiene salida a internet, entrega la lista de archivos para que el usuario los baje.
