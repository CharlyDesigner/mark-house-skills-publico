---
name: planos-dxf
description: 'Crea, revisa y corrige planos arquitectónicos y estructurales en DXF editable más PDF a escala, por código con Python y ezdxf - plantas, fachadas, cortes, cimentación, instalaciones, cotas reales, capas, láminas con pie de plano, y despiece de maquetas para cortar a mano o en láser. Incluye scripts probados para inspeccionar un DXF, encontrar entidades perdidas que arruinan la escala y dibujarlo sin AutoCAD. Úsala cuando digan "hazme el plano", "en DXF para AutoCAD", "agrégale cotas o ejes", "ponlo a escala 1:100", "corrige este plano", "sale muy chiquito al imprimir", "haz la maqueta de esta casa" o suban un .dxf o .dwg.'
argument-hint: "[programa del proyecto o archivo .dxf]"
---

# Planos en DXF

Entrega siempre la pareja **DXF (editable) + PDF (imprimible)** que salen del mismo código, y di qué supusiste.

## 1. Antes de dibujar
- **Terreno primero**: medidas, frente, orientación, niveles y restricciones. Si los archivos se contradicen (20×30 en uno, 15×30 en otro), elige una y dilo arriba en la respuesta.
- Pregunta para qué es: ejercicio escolar, anteproyecto o trámite. El formato de trámite lo define el municipio y lo firma un perito.
- Si hay rúbrica o ejemplo del profesor, sus requisitos y su orden mandan sobre tu criterio.
- **DWG no se lee ni se escribe con ezdxf**: pide que exporten DXF 2018 desde su CAD y que lo regresen a DWG al final.
- Si suben un DXF: inspecciona y dibuja antes de editar.
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/inspeccionar_dxf.py plano.dxf --textos
python3 ${CLAUDE_SKILL_DIR}/scripts/render_dxf.py plano.dxf vista.png --caja 0,0,12,20
```

## 2. Base del archivo
```python
import ezdxf
doc = ezdxf.new("R2018", setup=True)
doc.units = ezdxf.units.M          # 1 unidad = 1 metro, escala real 1:1 en el modelo
msp = doc.modelspace()
for capa, color in {"A-MUROS": 7, "A-PUERTAS": 3, "A-VENTANAS": 5, "A-MOBILIARIO": 8,
                    "A-COTAS": 1, "A-EJES": 2, "A-TEXTO": 7, "E-CIMENTACION": 6}.items():
    doc.layers.add(capa, color=color)
```
| Elemento | Regla |
|---|---|
| Escala | Modelo en metros reales; la escala vive en la lámina (layout) o en el PDF. Así `DIST` en el CAD da la medida real |
| Cotas | `msp.add_linear_dim(...).render()` = cotas de verdad. Un estilo por escala (`ARQ_1_50`, `ARQ_1_100`) con `dimblk = "ARCHTICK"` y texto de 2–2.5 mm ya impreso |
| Muros y cortes | `add_hatch()` con ruta cerrada. Una polilínea sola no se ve rellena |
| Texto | `set_placement()` con `TextEntityAlignment`; fuente registrada como estilo. Diámetro = `%%c`, no `Ø` |
| Líneas discontinuas | Ajusta `$LTSCALE` (0.25 funcionó en metros); si no, se ven continuas |
| Ejes | Los mismos en todas las láminas: arquitectura, cimentación, cortes y fachadas |
| Código | Constantes arriba (muros, niveles, vanos) y una función por elemento. Planta, corte y fachada leen **los mismos números** |

## 3. Reglas de diseño que más se corrigieron
- Ningún mueble invade el abatimiento de una puerta ni tapa una ventana. En baños chicos, puerta corrediza.
- Dibuja mobiliario con símbolos reales; sin él no se nota que un cuarto no funciona.
- Cambiar una pieza obliga a revisar planta, corte, fachada, azotea, cuadro de áreas y pie de plano.
- Azoteas: pendiente 2 %, bajadas pluviales y pretil. Instalaciones: cuadro de símbolos, diámetros y notas.
- Cálculo estructural: muestra fórmula, sustitución y resultado; marca cada supuesto (capacidad del suelo, cargas, secciones) para que lo confirme un profesional. **No sustituye a un perito.**

## 4. Verifica
1. `doc.audit()` con 0 errores.
2. Dibuja cada lámina y **mira recortes ampliados**: textos encimados, cotas sobre muros, etiquetas fuera de lugar.
3. Suma de cotas parciales = cota total; planta = corte = fachada.
4. Imprimible: línea de control de 100 mm en cada lámina y la nota "imprimir al 100 %, no ajustar a la página".

**"Al imprimir sale chiquito"** → casi siempre es **una entidad estirada o perdida** lejos del dibujo: el CAD encuadra todo e incluye esa línea. `inspeccionar_dxf.py` la señala con su handle; bórrala o corrígela antes de tocar la escala.

## 5. Maqueta a escala
Ver [maqueta.md](maqueta.md): despiece, descuentos por grosor, numeración y revisión en 3D.

## Entrega
PDF + DXF, lista corta de supuestos, contradicciones encontradas en el original y qué no se probó (por ejemplo, abrirlo en AutoCAD).
