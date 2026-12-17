# De plano a maqueta (despiece a escala)

Probado con una casa completa a 1:100: más de 100 piezas, con medidas comprobadas contra el plano.

1. **Saca las alturas** de cortes y fachadas. Lo que el plano no diga (ventanas altas, tinacos) se supone y se anota en la portada.
2. **Define el material**: grosor real de muros, pisos y losas (por ejemplo 2 mm y 1.5 mm). Todas las uniones dependen de él.
3. **Convierte** a milímetros de maqueta: `mm = metros × 1000 / escala`. A 1:100, 1 m = 10 mm.
4. **Descuenta el grosor** en las esquinas: un muro corre completo y el otro topa. Escribe la regla una vez y aplícala por código.
5. **Numera** por grupo (B base, M muros, L losas, V volúmenes) y pon el mismo número en la planta de montaje.
6. **Láminas de corte**: piezas separadas, con número, hacia arriba y línea de control de 100 mm. PDF para cortar a mano y DXF **en milímetros** para láser, en capas `CORTE` y `GRABADO`.
7. **Comprueba por código**: medida de cada pieza en el PDF, vanos contra la planta, alturas contra los cortes, suma de piezas armadas = tamaño total y piezas que chocan en 3D.
8. **Tiras frágiles**: si entre un vano y la orilla quedan menos de ~1 mm, recorre o ensancha el vano y avísalo.

## Instrucciones para quien corta
- Imprimir al 100 % en el tamaño indicado; medir la línea de 100 mm **antes** de cortar.
- Medir el cartón: si no tiene el grosor supuesto, las uniones no cierran.
- Cortar primero la base y dos muros, y presentarlos en seco. Dejar la losa de cubierta al final.
