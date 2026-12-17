# Metricool MCP: publicar, detener y verificar (probado en noviembre 2026)

Herramientas: `createScheduledPost`, `updateScheduledPost` y `getScheduledPosts`. No hay herramienta para borrar.

## Imagen desde Google Drive
Metricool solo lee un archivo de Drive si está compartido como **"Cualquier persona con el enlace"**. Si no lo está, `createScheduledPost` responde: *"Metricool can't access the Google Drive file … Make sure it is shared as 'Anyone with the link'"*.

Receta probada:
1. Sube el PNG a Drive (`create_file` con `disableConversionToGoogleType: true`).
2. Compártelo: `share_file(fileId, permissionId: "anyoneWithLink", role: "reader")`.
3. Pasa en `media` la URL `https://drive.google.com/file/d/<id>/view?usp=drivesdk`.
4. Metricool copia el archivo a `static.metricool.com/...` y la respuesta trae la copia. Después de publicar puedes quitar el enlace público en Drive: el post ya no depende de él. Avísale al usuario que el archivo quedó compartido por enlace.

## "Publícalo ahora"
- La fecha no puede quedar en el pasado. Programa **3 minutos adelante**, en la zona horaria de `getBrandSettings`, con `autoPublish: true` y `draft: false`.
- Solo pon los `providers` que el usuario pidió. Un post de imagen va a `facebook` e `instagram` con tipo `POST`; TikTok y YouTube necesitan video, así que no se incluyen.
- Si la imagen la hizo una IA, declara `instagramData.isAiGenerated: true`.
- Verifica después de la hora: `getScheduledPosts` en una ventana que cubra esa hora. Cada red debe decir `status: "PUBLISHED"` y traer su `publicUrl`. Entrégale esos enlaces al usuario.

## Detener un post ya programado
No hay borrado. Usa `updateScheduledPost` con `draft: true` y una fecha lejana, y cambia el texto a algo como "BORRADOR — NO PUBLICAR" para que se note en el calendario.
- El update **cambia el `id`** y conserva el `uuid`. Para la siguiente edición usa el `id` nuevo que devuelve la respuesta.
- Manda el post completo: el update reemplaza todo.
- Para publicar la versión buena, actualiza ese mismo borrador (nueva `media`, texto, fecha 3 min adelante, `draft: false`) en vez de crear otro. Así no queda basura en el calendario.

## Aprobación
Publicar es irreversible. Muestra la imagen y el copy, y espera un "ok" explícito antes de programar con `autoPublish`. Si el usuario interrumpe o pide cambios mientras hay un post programado a minutos, lo primero es pasarlo a borrador.
