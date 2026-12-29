# L38 · El vigía tras las tres pruebas

[La comparación de la carta](partida_web_carta.py) usa dos partidas obtenidas con
acciones de teclado y ratón. El [motor](partida_web_vigia.cpp) parte de cada
estado de historia, sin inyectar posiciones durante el recorrido. Se cotejan
los píxeles VGA de 320 × 144, los pies y el rumbo del protagonista, la orientación
del vigía, la voz, los ciclos del mensaje y el retorno a la espera.

| Orden y acción en el original | Ciclos | Coincidencias |
|---|---:|---:|
| Tesoro, ídolo, esgrima. Entrada desde el mapa sin la carta | 42 | 42 |
| Clic derecho en (103,83) con el puesto vacío | 33 | 33 |
| Esgrima, tesoro, ídolo. Entrada desde el mapa con la carta | 42 | 42 |
| Clic derecho en el vigía, pregunta sobre la gobernadora | 115 | 115 |
| Segundo clic, respuesta recordada | 94 | 94 |

**Ausencia y reaparición confirmadas.** Con tres pruebas, antes de recibir
el objeto 940, el actor 2 pasa de la sala 38 a la 0 y no queda dibujado.
Un clic en el hueco mueve al protagonista hasta (154,106) sin iniciar la
conversación. Con 940 el actor sigue en (107,106) en la sala 38. La primera
visita usa el regreso por el muelle tras la despedida de Elaine. La segunda
sale del agua después de la última prueba y ya incluye la carta.

**Corregida la llegada antes de LS 202.** El último paso de marcha hasta
(154,106) aún carece de texto. El motor iniciaba el diálogo en ese mismo
paso y perdía la pausa de llegada. Ahora espera la consulta siguiente de
SC 2. La [regresión nativa](../tests/costa.cpp) prueba también la
restauración entre la pregunta y la segunda conversación.

- Tomando como cero el primer movimiento, la llegada ocupa el ciclo 18.
  Habla Guybrush del 19 al 43, hay un ciclo de silencio y el vigía contesta
  del 45 al 92, con nueva página en el 57. La variable 3 vuelve a cero en
  el 94.
- Ya en el lugar, la segunda conversación muestra sus tres páginas en
  los ciclos 0, 18 y 37. Termina la voz en el 70 y la variable 3 se libera
  en el 71.

**Qué se ha medido.** En los 326 ciclos se conserva la alineación nominal.
La [lectura de la sala](partida_web_vigia.py) compara por separado la
página interna de la copia y la pantalla tres refrescos después. Al acabar
la conversación, la primera puede seguir a medio dibujar. La salida puede
incluir el cursor. Se exige igualdad de toda la ventana en al menos una
de las dos lecturas del mismo ciclo. La comprobación de la variable 3
abarca las tres órdenes en el mirador. Al entrar desde el mapa su primera
lectura aún conserva el rótulo anterior. La mochila y las opciones situadas
bajo la ventana quedan fuera de esta comparación de imagen.

## Salidas y seguimiento del tendero

**Corregidas las salidas y la descripción de 498.** Al regresar desde
el muelle y desde el mapa, el protagonista completaba la última zancada
en Isla y ya aparecía la sala siguiente o el texto de Mirar. En la copia
se ve todavía el cuerpo parado en el destino. [La orden se ejecuta en
la consulta posterior](../game/rooms/costa.hpp), como ocurre al hablar.

[El recorrido](partida_web_salidas.py) utiliza las dos entradas de una partida
antes de las pruebas. Se toma como ciclo cero el primer cambio de posición.
La [prueba de costa](../tests/costa.cpp) repite las seis órdenes
guardando y restaurando en los dos puntos de partida.

| Punto de partida | Escaleras, 494 | Camino, 496 | Mirar al vigía, 498 |
|---|---:|---:|---:|
| Muelle, (244,106) | 30 | 19 | 11 |
| Mapa, (242,134) | 17 | 32 | 19 |
| Últimos pies antes de ejecutar la orden | (256,166) | (312,73) | (154,106) |

En ambos casos de Mirar, la frase empieza al ciclo siguiente y dura 32.
El registro prolonga la toma hasta 70 ciclos para comprobar el final de
la voz. Coinciden los 238 estados e imágenes de las seis órdenes sin
ajustar el reloj.

**SC 64.** Un séptimo recorrido repite el [seguimiento desde la tienda](auditoria_seguimiento.py).
Durante los 64 ciclos del mirador el actor 11 ya está en la sala 85.
Guybrush entra por las escaleras, llega a (244,106), reanuda la marcha
en el ciclo 45 y sigue visible en (312,73) en el 63. Coinciden las 64
páginas completas. La orden de salir se alinea al primer desplazamiento
observado tras la parada. En la sonda nativa, el tendero espera en el
mapa y permanece seleccionado el tema de seguimiento. La [audición
de 114](auditoria_sonido_mezcla.md#r198) se contrasta por separado.

## Reproducción

Los dos estados iniciales se generan con [partida_completa_vga.py](partida_completa_vga.py).
El [controlador](partida_vga.py) usa la copia local. Para repetir solo las
mediciones después de crear la partida `sin_carta` se añade `--reusar`
a la comparación de la carta.

```powershell
cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /I. /Ibuild research/partida_web_vigia.cpp /Fobuild/partida_web_vigia.obj /Febuild/partida_web_vigia.exe /link /STACK:33554432
python -B -X utf8 research/partida_completa_vga.py --ruta tripulacion --orden CMO --estados --hasta fin_tesoro_mapa --salida build/partidas/antes
python -B -X utf8 research/partida_completa_vga.py --ruta herman --orden MCO --estados --recargas --hasta fin_inmersion --salida build/partidas/despues
python -B -X utf8 research/partida_web_carta.py --motor build/partida_web_vigia.exe --antes build/partidas/antes --despues build/partidas/despues
```

El informe queda en `build/partida_web_carta/carta.json`. Las [ramas
anteriores](partida_web_vigia.md) y el [arranque automático](partida_web_inicio.md)
tienen ensayos independientes.

Para las salidas se reutiliza el directorio `despues`. La prueba de
[ventas de la tienda](auditoria_comercio.md) genera `ventas_espada.estado`
en el directorio que se indique a `--tienda`.

```powershell
python -B -X utf8 research/partida_web_salidas.py --motor build/partida_web_vigia.exe --estados build/partidas/despues --tienda build/partidas
```

El segundo informe queda en `build/partida_web_salidas/salidas.json`.
