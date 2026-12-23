# Cocina del barco, sala 14

La versión 0.61.17 recupera el inicio del ciclo de la olla y el fuego y los cambios de paleta del vapor. Los desplazamientos de esta página son hexadecimales. Los [listados de referencia](cobertura.csv) se identifican por sala y bloque. Los cuatro guiones proceden de `src/salas/DISK_0005/LE/LF_0014`.

## Entrada y animación

En `RO/EN.sc`, la instrucción 001A inicia el guion local 200. En `RO/LS_0200.sc`, 0000 y 0007 dibujan las imágenes 177 y 179 antes de ceder el control en 000E. Las instrucciones 000F y 0016 dibujan 178 y 180 antes de la segunda espera en 001D. El salto de 001E repite el ciclo.

Al entrar, `Coast::arrive` pone a cero `galleyTick`. En la cocina, `Coast::step` llama a `Supplies::stepGalley`. En [receta.hpp](../game/puzzles/receta.hpp) la fase inicial y los pasos 1 a 3 muestran la primera pareja. Los pasos 4 a 6 muestran la segunda. El contador vuelve a 1 y sigue su propio ritmo aunque el actor inicie otra ruta. SC 105 vuelve a cargar la sala 14 en 023A. Al regresar a la cocina, tanto al saltar la secuencia como al terminarla, se reinicia el contador antes de mostrar al personaje dormido. Los puntos de dibujo son (176,96) y (184,112).

La correspondencia de EN es parcial. El inicio del ciclo no acredita la reproducción de las sustituciones de color del modo de vídeo 4, los cambios de clase de 001D a 0032 ni la precarga de recursos. El planificador mide tres pasos en cada cesión de LS 200. Las cuatro clases se prueban en [inventario de cocina](inventario_cocina.md).

## Paleta al terminar la receta

En `SC_0147.sc`, el argumento 255 restaura la correspondencia de los 256 índices (0000–001C). El argumento 254 asigna el mismo color a todos (001F–003B). Los demás valores seleccionan una entrada para sustituirla por el segundo argumento (003E).

Las nueve llamadas de `SC_0105.sc` producen los siguientes estados. Los números de color son índices decimales de [la paleta de la sala](../assets/palettes/0014.json).

| Ciclo de vapor | Llamadas a SC 147 | Color del índice 0 | Color de los índices 1 a 255 | Escala de la nube |
| --- | --- | --- | --- | --- |
| 0 | 0045 y 004E | 0 | 2 | 0 |
| 1 | 005D y 0066 | 2 | 10 | 32 |
| 2 | 0075 y 007E | 10 | 15 | 64 |
| 3 | 008D y 0096 | 0 | 2 | 96 |
| 4 | 00A5 | 0 | Cada índice recupera su color | 128 |

En los tres ciclos siguientes la escala pasa a 160, 192 y 255. [PassageScene](../game/puzzles/sopa.hpp) precalcula las cuatro paletas temporales para esta escena. Al terminar el dibujo restaura la referencia a la paleta de la sala. El motor puede avanzar varios pasos entre dos presentaciones, por lo que la pantalla puede omitir estados intermedios. El original cede tres pasos entre cada par de escalas.

La opción `--reduce-flashes` mantiene la paleta normal durante los cuatro ciclos. En la web [SDL_AppInit](../engine/platform/main.cpp) consulta `prefers-reduced-motion: reduce` al arrancar. La preferencia afecta a esta secuencia y se conserva al cambiar de partida durante la sesión.

## Comprobaciones

- `python research/sopa.py` contrasta el orden de las parejas, las llamadas y los cambios de escala con los listados locales.
- La prueba nativa `sopa` verifica los 256 índices en cada fase, el dibujo con y sin destellos, la restauración y el salto de escena.
- Con el juego en `http://127.0.0.1:8138/`, `python tests/fuego_cocina.py` compara las dos regiones de la cocina en el mismo fotograma. `python tests/receta.py` ejercita las dos preferencias de movimiento del navegador.

[Tiempos de LS 200 y de los cambios de paleta de SC 105](fidelidad/mar.md#r45-y-r83-travesía).
