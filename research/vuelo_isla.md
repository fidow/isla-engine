# Vuelo sobre el mar y llegada a la isla

El tramo estudiado de [LF 19 SC 104](../src/salas/DISK_0005/LE/LF_0019/SC_0104.sc)
empieza en 005E y termina en 015F. Desde la raíz, `python research/vuelo_isla.py`
contrasta las instrucciones, recalcula la tabla y verifica los números de
inventario. Las filas representan las esperas del guion. El verificador
no mide los tiempos de reproducción ni compara capturas del juego.

## Sala 87

En 005E–007D se carga el mar, se asignan al actor 1 sonido 0 y traje 83,
se aplican las clases 150 y 148 al protagonista y se ejecuta la orden 250.
El actor se coloca en (164,80) y recibe la animación 6. El primer paso del
bucle sustituye esa posición antes de que haya una espera.

En 0080–008F las variables locales 0 a 3 empiezan en 95, 1, 0 y 3. En
cada vuelta, 0094 coloca al actor en la altura actual y 009A–00A5 calcula
la altura siguiente restando la mitad entera de la variable 2. La escala
aumenta en la cantidad de la variable 3. Si no supera 255, se incrementan
ambas variables auxiliares, se aplica la escala y se espera un ciclo en
00D5. La tabla muestra la altura colocada y la escala aplicada en esa espera.

| Ciclo | X | Y | Escala |
|---:|---:|---:|---:|
| 1 | 164 | 95 | 4 |
| 2 | 164 | 95 | 8 |
| 3 | 164 | 95 | 13 |
| 4 | 164 | 94 | 19 |
| 5 | 164 | 93 | 26 |
| 6 | 164 | 91 | 34 |
| 7 | 164 | 89 | 43 |
| 8 | 164 | 86 | 53 |
| 9 | 164 | 83 | 64 |
| 10 | 164 | 79 | 76 |
| 11 | 164 | 75 | 89 |
| 12 | 164 | 70 | 103 |
| 13 | 164 | 65 | 118 |
| 14 | 164 | 59 | 134 |
| 15 | 164 | 53 | 151 |
| 16 | 164 | 46 | 169 |
| 17 | 164 | 39 | 188 |
| 18 | 164 | 31 | 208 |
| 19 | 164 | 23 | 229 |
| 20 | 164 | 14 | 251 |

El intento 21 coloca al actor en (164,5), calcula −5 para la siguiente
altura y obtiene escala 274. En 00C1 salta directamente a 00DD. No llega
a la asignación de 255 en 00C4 ni a otra espera. La condición de altura
inferior a −50 de 00D6 tampoco causa la salida. En 00DD se detiene el sonido 30.

## Título de la tercera parte

La posibilidad de saltar el título comienza en 00DF. En el recorrido normal,
00E4 carga la sala 98. Su [entrada](../src/salas/DISK_0006/LE/LF_0098/RO/EN.sc)
llama a SC 17 con 1 y fija la pantalla en (0,200). SC 104 inicia la música
de `Var[83]` y en 00E9–00EF espera en cada ciclo mientras siga sonando.
[SC 1 de LF 10](../src/salas/DISK_0001/LE/LF_0010/SC_0001.sc), 041C–04A3,
selecciona 156 con `VAR_SOUNDCARD == 4` y 106 en el resto de los casos.
La duración del título depende de la música.

La [salida de 98](../src/salas/DISK_0006/LE/LF_0098/RO/EX.sc) restaura
(0,144) y llama a SC 17 con 2. El recorrido normal pasa por las cargas
de la sala 0 en 00F4 y 00F6. El salto de 00E1 va directamente a 00F6.

## Llegada a la playa

SC 104 recupera el traje 1, asigna sonido 0 y coloca al protagonista en
la sala 20 en (344,105) con clases 22 y 20. En 0114–0148 cambia el dueño
a 0 de los siguientes catorce objetos, en orden de ejecución.

`105, 95, 670, 449, 331, 81, 904, 91, 92, 108, 175, 183, 182, 951`

En 014C–015F activa el bit 398, cierra la escena, llama a SC 17 con 2,
ordena que la cámara siga al protagonista y fija el efecto de sala −32383.
La [entrada de la playa](../src/salas/DISK_0007/LE/LF_0020/RO/EN.sc)
consume el bit 398, asigna el traje 72 y la animación 6, selecciona el guion
de verbos 201 e inicia LS 202.

[Continuidad desde cubierta y contraste de los 60 pasos del bucle de vuelo](fidelidad/mar.md#r71-y-r125-mecha-lanzamiento-y-vuelo).
