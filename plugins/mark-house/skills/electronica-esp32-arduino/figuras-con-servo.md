# Figura o display que se mueve (animatrónico sencillo)

Lecciones de una figura de ~1 m con un brazo que saluda.

## Diseño
- Empieza con **un solo servo** que mueva antebrazo y mano como una pieza rígida. Dos articulaciones duplican peso, cables y fallas.
- Doble cara: espeja la silueta, pero **vuelve a voltear logos y textos** para que se lean.
- Arte para imprenta: PDF 1:1, línea de corte vectorial en su propia capa (`CutContour`), PNG transparente a 150 dpi y plano de medidas.
- Pieza móvil ligera. El par necesario ≈ peso (kg) × distancia del eje al centro de gravedad (cm), en kg·cm; elige un servo con al menos el doble.

## Estructura
- El plástico corrugado **se aplasta** donde aprieta un tornillo: refuerza el montaje con discos de triplay o PVC.
- Si el brazo se dobla, agrega una **espina rígida** a lo largo. Si pesa, un **contrapeso** detrás del eje.
- Servo atornillado a una placa, nunca solo con silicón caliente: se despega con el calor y la vibración.

## Código y fallas
| Síntoma | Causa |
|---|---|
| El brazo se cae en reposo | `detach()` apaga el par. Déjalo conectado |
| Gira sin parar o solo hacia un lado | Servo de **rotación continua** (360°) en lugar de posicional, falta de tierra común o pilas débiles |
| Tiembla o la placa se reinicia | Caída de voltaje: fuente propia y capacitor |
| Golpea al llegar | Mueve por pasos con aceleración suave y límites de ángulo por código |

Prueba para saber qué servo tienes: manda 90°, 0°, 90°, 180° con 2 s entre cada uno. El posicional se detiene en cada ángulo; el continuo gira y en 90° se para.

## Operación
- Con baterías, calcula horas = capacidad ÷ consumo promedio, y mide con el mecanismo andando.
- Cerca del público: sin filos, sin puntos que pellizquen y con interruptor accesible.
- Máquina de humo o niebla: aparte de la electrónica, con ventilación y lejos de sensores de humo.
