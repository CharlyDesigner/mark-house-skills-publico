# Me llegó un aviso de brecha del hosting

1. **Desconfía del correo, no del hecho**: entra escribiendo la dirección del proveedor, sin usar los enlaces. Busca confirmación en su página de estado o soporte; si no la encuentras, dilo.
2. **Aclara qué se afectó**: el panel de clientes del proveedor no es lo mismo que tu servidor o tu sitio. Lee qué datos menciona.
3. **Acciones, en orden**
   - Contraseña nueva y única del panel + verificación en dos pasos. Cámbiala también donde la reutilizaste.
   - Revisa usuarios, llaves SSH (`authorized_keys`) y tokens de API que no reconozcas. Revoca y crea nuevos.
   - Cambia contraseñas de cPanel, FTP, bases de datos y correos. Actualiza el `.env` o `wp-config.php` **al mismo tiempo** para no tirar el sitio.
   - Revisa tareas cron, archivos modificados recientemente y administradores nuevos del sitio.
   - Baja un respaldo limpio y guárdalo fuera del proveedor.
4. Vigila cargos y correos de phishing que aprovechen la noticia.
5. Si guardas datos de clientes y hay indicios de que se expusieron, consulta la obligación legal de avisarles.
