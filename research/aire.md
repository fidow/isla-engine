# La cuerda y el aire bajo el muelle

Los guiones locales de la sala 42 se encuentran en `src/salas/DISK_0002/LE/LF_0042/RO`. Los desplazamientos están en hexadecimal. Las coordenadas, variables, colores y poses están en decimal.

## Destino y posición de la cuerda

EN (0054–0076) instala LS 204 como controlador de verbos, inicializa la variable 163 a 128 y sitúa al actor 11 con el traje 39 en (128,144). La elevación de 15 deja su anclaje en (128,129).

LS 204 solo cambia el destino cuando el tipo de entrada es 2, una acción en la escena. Si hay objeto, usa `getActorX` sobre el identificador que devuelve `findObject`. Si no hay objeto, solo el verbo 10, «Ir a», copia la X del cursor. Cuando LS 201 sigue activo, se vuelve a iniciar. En 0033 se reenvían los tres argumentos a SC 4, el controlador general.

[Fall](../game/cinematics/muelle.hpp) proyecta el punto de acceso de cada objeto en la franja transitable 74–184. LS 204 devuelve 184 para la escalera 585, cuya cabecera contiene (292,120), y 137 para el ídolo 586, con (137,127). La sonda de los 14 objetos devuelve Y igual a 128 en todos ellos. Con una orden de caminar sobre fondo libre se conserva la X del clic.

En LS 201 se parte de la X real del protagonista. Si el destino está a su izquierda y mira a la izquierda, se restan seis píxeles. Si está a su derecha y mira a la derecha, se suman seis. En los demás casos se conserva la X. A continuación se resta 128. Un resultado negativo orienta la cuerda a la izquierda y el resto a la derecha. La pose es `min(8, 1 + abs(desplazamiento) / 7)` con división entera. El [traje 39](../assets/animations/0039.json) usa los fotogramas 0–7 para las poses 1–8 en ambos sentidos. LS 203 detiene LS 201 y retira al actor 11 al recoger el ídolo.

## Temporizador y paleta

LS 205 encadena cinco esperas. Las posiciones de paleta son índices locales del [traje 38](../assets/animations/0038.json). El tiempo se cuenta desde la entrada en la sala.

| Tiempo nominal y paso medido | Tramo | Cambio |
| --- | --- | --- |
| 8 min · 14 403 | 0000–0008 | Aviso del protagonista sobre el aire. |
| 9 min · 16 206 | 0046–004A | El índice 12 pasa a 11 y el 4 a 1. |
| 9 min 30 s · 17 109 | 0054–0058 | El índice 12 pasa a 3. |
| 9 min 45 s · 17 562 | 005F–0063 | El índice 12 pasa a 9. |
| 10 min · 18 015 | 006A–0076 | Se desactiva la entrada y se detiene la acción. |

En 007B–00A6 el índice 12 recorre los colores 3, 11, 3 y 9 tres veces, con tres ciclos por color. Tras los 108 pasos el protagonista se orienta de frente, pasa un fotograma en la pose 5 y adopta la pose 9. El panel se activa y la paleta final asigna 2 al índice 4 y 10 al índice 12. La elevación sube de 1 a 23 y repite el descenso de 22 a 13 y el ascenso de 14 a 23, con dos ciclos por posición. [Air](../game/cinematics/aire.hpp) calcula esos cambios a 30 pasos por segundo.

## Panel final

En 00BA–016B LS 205 habilita seis verbos en dos columnas, fija la variable 111 en 1 e instala LS 211. Las filas están en Y igual a 153, 162 y 171. En X igual a 2 aparecen Flotar (1), Hinchar (2) y Pudrir (6). En X igual a 68 aparecen Pescar (10), Mirar (11) y Libro de pistas (13).

LS 211 llama a SC 11 y SC 12 para reiniciar la selección y actualizar la línea de acción. Para una pulsación de verbo, tipo 1, acepta los identificadores de 1 a 13 y resalta la acción con el color 11. Solo el 13 añade un mensaje centrado en (160,70) de color 15. Todas las pulsaciones de verbo llegan a la espera de 60 unidades en 005F. Después se recupera Flotar. El motor mantiene cada elección válida durante 33 pasos y limita las zonas de pulsación al ancho del texto. La sonda comprueba la secuencia de índices de color, el cambio de pose y 86 muestras de altura con el despachador original.

[Mediciones y pruebas de regresión de esta escena](fidelidad/pueblo.md#cuerda-aire-y-salida-del-agua).
