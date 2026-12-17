---
name: dominios-y-despliegue
description: 'Pone en línea un proyecto en un subdominio o VPS y resuelve por qué no abre - averiguar quién controla el DNS, crear el registro correcto, Nginx, HTTPS, servicio con reinicio, snapshot previo y verificación - además de quitar páginas de Google y responder a un aviso de brecha del hosting. Úsala cuando digan "conecta este subdominio", "súbelo a mi VPS", "no abre mi dominio", "agregué el DNS y no pasa nada", "DNS_PROBE", "no sale el certificado", "quita este producto de Google" o "mi hosting me mandó un correo de seguridad". Para correo usa correo-con-dominio-propio.'
argument-hint: "[dominio o proyecto y dónde corre]"
---

# Dominios y despliegue

## 1. ¿Quién manda en el DNS?
Es la causa número uno de "lo agregué y no pasa nada". La zona válida es la de los **nameservers**, no la del panel donde compraste o donde está el servidor.
```bash
dig +short NS midominio.com
dig +short A app.midominio.com @1.1.1.1
# sin dig, o con DNS bloqueado:
curl -s -H 'accept: application/dns-json' 'https://cloudflare-dns.com/dns-query?name=app.midominio.com&type=A'
```
Un mismo dominio puede aparecer en dos paneles; el que no corresponde a los NS está **inactivo** y lo que agregues ahí no hace nada.

| Resultado | Qué hacer |
|---|---|
| No existe el registro | Crea `A app → IP` en el panel de los NS |
| Apunta a otra IP | Corrige el A; busca un AAAA viejo que desvíe por IPv6 |
| Apunta bien y no abre | Firewall, Nginx o servicio caído: paso 3 |
| Abre en un dispositivo y en otro no | Caché de DNS: espera el TTL |

## 2. Antes de tocar el servidor
- Inventario en solo lectura: qué corre, en qué puertos, cuánta RAM y disco queda.
- **Snapshot o respaldo**. Ojo: algunos proveedores guardan **uno solo** y el nuevo reemplaza al anterior; avisa antes.
- No toques servicios ajenos al proyecto. Pide permiso para lo que cambie producción.

## 3. Despliegue
1. DNS primero. El certificado solo se emite cuando el nombre ya resuelve al servidor.
2. App escuchando en `127.0.0.1:<puerto>`, como servicio (systemd, PM2 o Docker) con reinicio automático y usuario propio.
3. Nginx como proxy; para WebSocket, cabeceras `Upgrade`/`Connection` y tiempo de lectura largo.
4. `nginx -t` antes de recargar. HTTPS con Certbot y renovación probada (`certbot renew --dry-run`).
5. Variables en `.env` fuera de git con permisos 600.

## 4. Verifica desde afuera
```bash
curl -sSI https://app.midominio.com | head -5
curl -sS https://app.midominio.com/salud
```
Reinicia el servicio y comprueba que vuelve solo. Revisa también desde un celular con datos. "Desplegado" significa que lo viste abrir, no que el comando terminó.

Conectores del hosting: pueden manejar el VPS y **no** el DNS si la zona está en otro proveedor. Compruébalo antes de prometerlo.

## 5. Otros casos
- Quitar una página o producto de Google: [quitar-de-google.md](quitar-de-google.md).
- Aviso de brecha del proveedor: [aviso-de-brecha.md](aviso-de-brecha.md).
