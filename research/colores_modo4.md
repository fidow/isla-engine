# Colores de entrada en modo 4

[Ramas de paleta y límite de activación](fidelidad/mirador.md#33--fondos-color-e-iluminación).

`python research/colores_modo4.py` lee los bloques EN de los ocho discos y coteja sus instrucciones con los listados y [la tabla editable](../game/colores_modo4.json). En 68 salas aparecen 189 llamadas a `RoomColor`. Cada una va precedida de una comparación de la variable 49 con 4 y un salto de seis bytes si la comparación falla. Se conservan el orden y los dos argumentos de cada llamada. Las claves del JSON son las 68 salas físicas y una variante de la sala 58.

## El claro 215

En LF 58 los cambios de 0007, 0014 y 0021 son comunes. Los índices 8 y 14 toman el color 15 y el 4 toma el 5. En 070A, si la sala lógica difiere de 215, el guion salta a 07A0. Solo dentro de esa rama del claro 215, después de iniciar SC 8 en 0779, vuelve a comprobar el modo en 077C y en 0783 sustituye el índice 4 por el color 15. La clave `0215` contiene solo ese último par y se aplica después de `0058`. Los ajustes `SetPalColor` de 075E–0773 son operaciones distintas.

## Uso en el motor

Con F8 abierto, C alterna el modo de color global. El generador de recursos comienza con los índices de 0 a 15 y asigna a cada destino el número de origen de cada par. Por ejemplo, `[5,8]` muestra el color 5 donde la imagen contiene el índice 8. Se consulta una sola vez por píxel. `Screen::background` establece la tabla del fondo y `Screen::tile` la usa en las capas. Los índices superiores a 15 quedan intactos. Las pruebas locales de la grieta y los retratos conservan su propio interruptor.

El verificador compara los bloques BM de las seis salas siguientes con la extracción y los PNG de los fondos con los usados por el proyecto. Los recuentos se refieren a las imágenes enteras antes del desplazamiento de cámara y de superponer objetos.

| LF | Recorrido de dibujo | Índices de destino en orden | Píxeles por índice |
|---|---|---|---|
| 9 | Pasillo del barco, `isla.hpp` y `costa.hpp` | 8 | 0 |
| 43 | Exterior del gimnasio, `gimnasio.hpp` | 7, 8, 1 | 0, 0, 0 |
| 49 | Duelo de camino con un pirata, `camino.hpp` | 8, 1, 0 | 0, 0, 9.756 |
| 60 | Interior del gimnasio, `gimnasio.hpp` | 7, 8 | 0, 0 |
| 69 | Santuario, `isla.hpp` y `costa.hpp` | 8, 4 | 0, 0 |
| 90 | Caras del inicio histórico, `sala90.hpp` | 8, 1 | 0, 64.000 |

En 9, 43, 60 y 69 la tabla se aplica sin cambio visible en esta copia. Tampoco contienen esos índices los PNG de objetos disponibles para esas cuatro salas. En 49 el índice 0 pasa al color 3. En 90 hay que distinguir el saludo de las caras. SC 152 carga la sala y en 0032 cambia el índice 1 a 0. Tras el saludo, en 0059 o 0062 lo deja en 1 o vuelve a 3 según el modo. Durante el saludo el motor rellena la pantalla con el color 0. Los tres cambios de SC 152 quedan fuera del recuento de entradas.

Las seis asociaciones parciales corresponden al tratamiento del color de sala. Quedan fuera la carga y liberación de recursos, la iluminación, los colores propios de actores y textos y la emulación de la tarjeta gráfica. El cotejo de datos tampoco mide la fidelidad visual de cada escena.
