# L38 y L96 · Entrada del jugador durante el comienzo

## Guardar y recuperar

**Corregido y contrastado.** [La sonda de F5](partida_web_guardado.py)
abre el menú de la copia en ejecución, graba mediante una ranura libre,
espera al muelle de la sala 33 y carga la partida desde ese menú. El
control intermedio exige haber cambiado de sala y llegar a (346,133)
con cámara 184. El ensayo se hace en una copia temporal.

| Pantalla al pulsar F5 | Bytes de la copia | Primera posición tras cargar | Pista y primer puntero | Ciclos hasta salir de la sala |
|---|---:|---|---|---:|
| Descenso del mirador, antes del saludo | 19.275 | (257,92) | 108, 153 | 608 |
| Cartela de la primera parte | 19.254 | (256,166) | 104, 153 | 92 |

Se conserva la última lectura de cada valor de VAR 11. Durante la
restauración, el número de sala puede cambiar antes de que se haya
recuperado la posición del actor. Al terminar la secuencia de botones
del menú, Guybrush ya había llegado a (154,106) y el contador de mensaje
marcaba 159 en el mirador. En la cartela, volver a iniciar 104 desde
el comienzo da otros 92 ciclos, aunque ya había sonado parte del tema
al abrir F5. En ambos casos se conservan el inventario vacío y el regreso
al mismo punto del muelle.

[El registro de apertura](../game/partida_inicio.hpp) reconstruye la marcha,
las poses y las páginas a partir de los pasos de la secuencia y de las
duraciones que se habían fijado para el texto. Las partidas de exploración
mantienen su formato. La [carga interna](../game/partida.hpp) reproduce
la fase exacta de la cartela. Al cargar como jugador, vuelve a iniciarse
la pista y se restablece la duración de la cartela, igual que con F5.
La aplicación mantiene sus propios mandos de guardado y carga.

**Prueba del motor.** En [costa](../tests/costa.cpp), `openingSave` cubre
las 25 páginas tanto a velocidad fija como al cambiarla entre mensajes,
además de los pasos 0, 48, 108 y 158 de la marcha, el salto y los pasos
127 y 275 de la cartela. Contrasta posiciones, rumbos, texto, animación,
registros de azar, pista, contadores y todos los píxeles antes y después
de una carga interna. El ensayo también rechaza registros incoherentes.
La tabla anterior corresponde a la partida original. La prueba nativa
verifica los efectos observados y la continuidad propia, sin comparar
los formatos binarios ni las interfaces de los dos menús.

## Pulsaciones

**Corregido y contrastado.** [La sonda de controles](partida_web_controles.py)
ensaya 11 variantes en cada una de las 25 páginas y en la cartela,
286 observaciones en total.

| Acción | Saludo de la sala 38 | Cartela de la sala 96 |
|---|---|---|
| Esperar, Intro o punto | Continúa el mensaje | Continúa la cartela |
| Botón izquierdo o derecho durante 6 o 24 refrescos | Continúa el mensaje | Continúa la cartela |
| Botones en ambos órdenes, con 9 refrescos entre pulsaciones | Continúa el mensaje | Continúa la cartela |
| Ambos botones pulsados a la vez o Escape | Entra en 96 | Entra en 33 |

La prueba compara sala, hablante y contador de texto a igualdad de
avance de VAR 11. Para los dos saltos se espera el cambio de sala.
En [Isla](../game/rooms/costa.hpp) se acumulan las pulsaciones del ciclo
en curso. [Mirador](../tests/mirador.cpp) comprueba que un solo clic
no recorta ninguna página. [Costa](../tests/costa.cpp) prueba también
la combinación de botones y que no se arrastre hasta la sala siguiente.
La frontera exacta entre dos muestreos depende de la fase del dispositivo
de entrada. Las cifras de 6, 9 y 24 corresponden a refrescos del núcleo,
no a pasos del motor.

## Reproducción

```powershell
python -B -X utf8 research/partida_web_guardado.py
python -B -X utf8 research/partida_web_controles.py
```

Los resultados quedan en `build/partida_web_guardado/guardado.json` y
`build/partida_web_controles/controles.json`. Los dos ensayos requieren la
copia local y el [controlador](partida_vga.py). Las once acciones
de la cartela en distintos momentos y la duración audible se miden en el
[estudio de sonido](auditoria_sonido_rutas.md#l96). La comparación de
la imagen y la primera marcha se encuentra en [arranque](partida_web_inicio.md).
