# Presentación musical de la sala 10

SC 1 selecciona el tema 110 para AdLib en 04B7. En 0765–07AE prepara una pantalla de 320 × 200, llama a SC 152 y después a SC 149 en 077F, antes de recuperar el área de juego de 320 × 144. La opción nativa `--prologue` y F6 comienzan en SC 149. La sala 90 se eliminó del arranque y está fuera del alcance de esta revisión.

La [comparación de la presentación](fidelidad/sonidos.md#r73--presentación-musical) incluye el reloj de las 17 cartelas, los 19 textos y nueve imágenes de fondo con sus máscaras. La sonda se reproduce con `python -B research/reloj_prologo.py --comparar build/isla-windows-x64/Release/prueba_isla.exe`.

## Imagen y cartelas

[La portada](../game/cinematics/portada.hpp) muestra el lado derecho del fondo en la marca musical 8. En la 12 empieza el barrido de LS 204. La variable 294 avanza diez píxeles cada cinco unidades de 1/60 s. Cada una de las once instancias de LS 203 espera a que el barrido pase su posición y anima el brillo durante 18 ciclos. Se pueden omitir los destellos con `--reduce-flashes` o la preferencia web de movimiento reducido.

La cámara vuelve a la isla en el paso 280 una vez terminado el barrido y superada la marca 26. Las tres nubes de LS 202 avanzan un píxel cada nueve fotogramas del motor, detrás de la máscara. El título OC 113 aparece en (48, 24) en la marca 61. La parte de cielo que lo rodea sigue animada.

[Las 17 cartelas](../game/dialogues/prologo.json) incluyen tres alternativas para el crédito de programación. [La secuencia](../game/cinematics/prologo.hpp) combina la espera mínima de cada texto a 30 Hz con las marcas musicales de entrada y salida. Se puede contrastar el JSON con el listado de LF_0010 mediante `python research/prologo.py --check`. La opción `--write` sobrescribe las ediciones. El análisis distingue tres ramas musicales. El motor reproduce la rama AdLib en VGA.

## Reloj del tema 110

En el controlador descomprimido, 12AE5 y 12AEB inicializan los contadores 016A y 016C. En 12E09 se incrementa 016C y en 12E0D se compara con 120. Al alcanzar ese valor, 12E14 lo pone a cero y 12E1A incrementa 016A. Véanse [el reloj](reloj_ad.py) y [el controlador](controlador_ad.py).

Para una marca T se necesitan ceil(120 × T × 256 / 193) interrupciones. Cada una equivale a 2521 / 1193182 segundos. La marca se observa al reanudarse el guion. El reloj avanza con las cesiones y con el intervalo de cinco unidades de LS 204 mientras está activo.

[El generador](../tools/recursos.py) ordena los instantes distintos de inicio y fin de las notas del tema. Tras 40 pulsos iniciales, cada intervalo positivo aporta max(1, intervalo // 2). Los 32706 pulsos resultantes corresponden a 91661 ms, o 2750 fotogramas. La conversión se aplica a los 20 temas AD. La consulta de SC 149 detecta el final en el paso 2752. El controlador y las notas del 110 coinciden en 2584 ataques y liberaciones. La equivalencia acústica requiere una grabación de referencia de la tarjeta.

## Pruebas

[Las pruebas nativas](../tests/isla.cpp) recorren las cartelas y los cambios de imagen. Con la web servida en el puerto 8138, `python tests/prologo.py` comprueba la salida de audio del navegador, el logotipo, la isla y el título, y compara el guardado antes y después de la reproducción completa y de una interrupción con Esc. F6 y el botón Presentación suspenden la partida. Al volver se recupera el estado del sintetizador, aunque se descarta la cola de muestras ya generadas.
