# La llave de la cabeza de mono

Véanse las [mediciones y limitaciones de esta revisión](fidelidad/isla.md#santuario-y-cabeza).

La [sonda de entregas](entregas_isla.py) comprueba [la devolución de la llave según el estado de la boca 156](fidelidad/isla.md#entregas-y-respuestas-de-inventario).

Las referencias a los guiones proceden de la copia local y de `src/salas/DISK_0006/LE/LF_0012` y `LF_0069`. Las posiciones son hexadecimales. Los números de guion local se interpretan en la sala activa.

## Camino hasta SC91

1. En la sala 12, OC138 008B–00A2 comprueba primero el estado 1 de 147. Con 156 a 1 pasa a la sala 65 por 731. En otro caso ejecuta la acción 10 de 160. OC160 001B–0030, si 156 vale cero, coloca al protagonista en la sala 69, en (186,120), mirando a la derecha, y activa el seguimiento de cámara. LS202 y LS203 de la sala 12 cambian las zonas 9 a 12 y la clase de 160 al abrir y cerrar el acceso exterior.
2. EN de la sala 69 aplica `RoomColor(5,8)` y `RoomColor(3,4)` en modo de vídeo 4. En 001A–0029 precarga el traje 78 y SC91 si el propietario de 277 es el protagonista. La precarga no ejecuta SC91. EX contiene solo el fin. También existe una carga de la sala 69 desde SC1 0B35 con el parámetro 408, para recoger 738 en 0B37.
3. La única llamada directa encontrada a SC91 es OC744 009C. La cabecera de la oreja asigna el verbo 8 a 0095. Si el otro objeto es 277 comienza la escena. En otro caso llama a SC3 en 00A2. La sugerencia de 0036 es el verbo 9, mirar. El punto de aproximación de la oreja es (367,98). OC733 permite volver a la explanada sin usar la llave.
4. SC93 de la sala 20 retira 321 en 0033 y entrega 277 en 00BE. SC91 conserva la llave. La posible devolución pertenece a LS203 de la sala 25, que en 0036–007A solo la retira si 156 vale 1.

## Cadencia de la llave

SC91 abre una escena, asigna la clase 152 a 160, ordena girar al frente con 246 y espera al actor antes de vestirlo con el traje 78. El paso cero de la tabla es el comienzo de la pose 6. El desplazamiento y el giro previos no tienen una duración fija en este bloque.

SC1 de la sala 10 fija `VAR_TIMER_NEXT = 6` en 0760. A 30 Hz la adaptación usa tres pasos por `breakHere` y reanuda las esperas de 120 y 30 unidades después de 63 y 18 pasos. Las esperas de la tabla se han contado en los listados y en los bytes de SC91.

| Pose | Orden | Intervalo de `breakHere` | Cantidad | `delay` adicional | Inicio a 30 Hz |
|---|---|---|---:|---:|---:|
| 6 | 0017 | 001B–0034 | 26 | 0 | 0 |
| 7 | 0035 | 0039–003E | 6 | 0 | 78 |
| 8 | 003F | 0043–0049 | 7 | 0 | 96 |
| 9 | 004A | Ninguno | 0 | 120 | 117 |
| 10 | 0052 | 0056–0059 | 4 | 0 | 180 |
| 11 | 005A | 005E–0062 | 5 | 30 | 192 |

Las acciones frontales 26, 30 y 34 de `assets/animations/0078.json` tienen 26, 6 y 7 celdas, incluidas las repeticiones. La acción 38 repite 28, 28, 29, 29, 27, 27. La 42 termina con el cuerpo 30 y la cabeza 31. La 46 solo modifica la segunda capa, pasa de 31 a 35 y conserva el cuerpo 30. La espera de 0063 mantiene la pose final.

En el paso 225, SC91 0067–007C recupera el traje 1, vuelve a la sala 12 en (876,80), mira a la izquierda con 248 y sigue al actor con la cámara. Tras `delay(30)` en 007F, dibuja 151, 152, 153, 154, 155 y 156 en los pasos 243, 246, 249, 252, 255 y 258. Cede también después de 156 y termina en el paso 261.

## Cierre y reapertura en depuración

En **F8 → Llave → 5**, la opción **F8 → I → 7 → F8** muestra LS201 y a continuación LS200. El modo de prueba concatena ambos bucles para recuperar la vista inicial. El orden conjunto es una decisión del depurador. Cada objeto ocupa tres pasos del motor a 30 Hz. En la partida normal SC91 sigue encargándose de la apertura.

El verificador descomprime las siete imágenes y sus máscaras de DISK06. Los objetos 150 a 152 cubren 64 × 48 píxeles desde (784, 56). Los cuatro siguientes cubren 48 × 40 desde (792, 64). Los colores de 150 coinciden con el fondo. Su máscara cambia seis píxeles en las columnas 817, 820 y 821 de las filas 102 y 103. Por ello la prueba dibuja la capa 150 sin cambiar el fondo de la sala.

## Alcance comprobado

* **SC91 y LS200 de la sala 12.** Los 23 bytes de SC91 entre 0083 y 0099 coinciden con todo LS200 salvo su instrucción de fin. SC91 contiene el bucle directamente. La cobertura parcial de LS200 en `game/puzzles/explanada.hpp` representa esta equivalencia. No se halló una llamada local separada a LS200 desde la explanada.
* **LS201 de la sala 12.** Dibuja 155 a 150 en orden decreciente, con una cesión por objeto. No hay una invocación directa desde los listados locales de la sala 12. Las llamadas literales a 201 en guiones globales se sitúan en otros contextos. SC60 187F procede de la casa de la sala 37, SC89 079A y 0C04 transcurren en la sala 81 y SC137 0BE2 se ejecuta tras cargar la sala 86. LS201 de la propia sala 69 es una respuesta sobre el peso de los ídolos. La búsqueda no descarta llamadas indirectas, pero tampoco justifica añadir un cierre jugable de la boca.
* **EN de la sala 69.** Los recursos de la adaptación se preparan en la compilación. Quedan fuera la precarga condicional del original y su variante de paleta de vídeo 4. La ruta de `game/cinematics/playa.hpp` comprueba la selección de 277 y el estado de la llave para iniciar la escena. Usar otro objeto sobre 744 produce la [respuesta de SC3](santuario.md). El regreso en C++ proyecta (876,80) al mapa transitable.

Desde la raíz, `python -B research/oreja.py` contrasta las ramas, los literales de llamada, las pistas editables y los bytes de la copia en `MONKEY`. El cálculo es estático y no mide el tiempo del ejecutable original.
