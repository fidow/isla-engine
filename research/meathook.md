# La prueba de la jaula de Meathook

Los listados del interior están en `src/salas/DISK_0005/LE/LF_0037`. Los controles generales SC 17, SC 22 y SC 25 se encuentran en la sala 10 del primer disco. `python research/meathook.py` comprueba las condiciones, los siete grupos de diálogo de la retirada y las doce etiquetas y teclas del ave. También contrasta los libros de Meathook y la tienda vudú con la extracción.

## Acciones sobre la jaula

Al comenzar la prueba, LS 201 activa las clases 24 y 6 del objeto 486. Al acabar la preparación retira la 24 en 05CF. Si el jugador salta esa parte, LS 204 la retira en 0048. Con la clase 6 presente, el verbo predeterminado de OC 486 es abrir (1). Abrir inicia SC 49. Caminar (10) termina en 005D. En la rama genérica Meathook pide que se abra la puerta.

SC 49 interrumpe LS 201. La primera vez marca el bit 323 y muestra la sala 50. Las dos variantes convergen en 0105, sitúan al actor 5 en (376,76), retiran la clase 6 de 486 y cambian el nombre a «demonio asesino con alas». En 0133 se llama a SC 17 con argumento 7. El verbo predeterminado pasa a 18. Las doce acciones especiales comparten la rama de 005E de OC 486 y llevan al reclutamiento por LS 205.

## Panel especial

SC 22 crea los verbos en 0106–01E8, inicialmente apagados, y define los colores en 01FD–020F. La lista `birdVerbs` de `game/dialogues/meathook.json` sigue el orden de las columnas. Las dos etiquetas «Empujar» tienen identificadores distintos. En cada celda de la tabla figuran el identificador, la etiqueta y la tecla.

| Y | X = 2 | X = 48 | X = 100 |
|---|---|---|---|
| 153 | 18 Burlar (O) | 22 Mimar (W) | 26 Sentir (U) |
| 162 | 19 Divertir (C) | 23 Palmear (P) | 27 Enfadar (L) |
| 171 | 20 Empujar (S) | 24 Golpear (T) | 21 Palpar (N) |
| 180 | 28 Molestar (X) | 25 Tocar (G) | 29 Empujar (F) |

El modo 7 de SC 17 (017B–01CC) limpia la selección, apaga los identificadores 1–13 y enciende 18–29. LS 208 invierte ambas operaciones. Se ejecuta al comienzo del reclutamiento en LS 205 y al comienzo de la retirada en LS 207. En el motor, `House::birdPanel` limita el panel especial a la fase del ave. Las acciones conservan botones y teclas individuales y se resuelven como una misma interacción. La cobertura de SC 17 y SC 22 se limita a este cambio de panel.

## Dos formas de abandonar la prueba

1. **Caminar al túnel.** OC 488 solo tiene entrada para el verbo 10. Cubre x 440–479 e y 0–143. Su punto de aproximación en la ficha es (495,89), fuera de la imagen de 480 píxeles. En 001D el guion ordena caminar a (450,113) y en 0024 inicia LS 207 sin esperar a que el protagonista llegue.
2. **Retroceder hacia la salida.** Antes de abrir, LS 201 guarda el centro de cámara en 0607. Después de abrir, SC 49 lo registra en 013D. Ambos inician LS 207 cuando el nuevo valor es estrictamente menor. En el motor, `costa.hpp` comienza a desplazar la cámara cuando Guybrush baja de x 275 durante la prueba y detecta el primer paso a la izquierda. Ese umbral es una aproximación del seguimiento de cámara.

### Retirada y recuerdo de la huida

LS 207 detiene SC 49 y LS 201, restaura los verbos con LS 208 y espera a la cámara. Si el actor 8 queda a la izquierda de centro menos 150, camina a centro menos 120 sin cambiar de altura. En una vista de 320 píxeles equivale a comparar con el borde izquierdo más 10 y avanzar hasta ese borde más 40.

La opción de saltar de 003E a 018A precede a la primera intervención. El bit 322 se activa en 0074, después de la pregunta inicial. Saltar antes de la acusación evita que se registre la primera huida. Si el bit ya estaba activo, se usa la réplica de 009D y SC 60 reconoce el regreso en 020E.

En el recorrido normal, Guybrush termina su primer trayecto, protesta y camina hacia la puerta 477 en (94,107). Recibe las órdenes 246 y 247 antes y después del intercambio final. En 018C, tanto al saltar como al agotar la conversación, SC 25 recibe la pareja 477 y 596. Tras dos pasos se vuelve a la sala 48 por el objeto 596 en (240,52).

La llamada a SC 25 desde LS 207 no acredita que estén resueltas las acciones propias de OC 477. Ese bloque sigue pendiente. Quedan por cotejar el seguimiento de cámara, los tiempos de los movimientos concurrentes y la selección visual de cada botón en DOS.

### Despedida y regreso a la costa

SC 60, 1798–17BB, hace caminar a Guybrush hasta el objeto 477 y llama a SC 25 antes del cambio de sala. El destino de la puerta (94,107) se proyecta en el borde transitable (94,109). En 17C5–1809 Meathook lo persigue. El motor inicia ambos desplazamientos juntos en esta variante. Falta comparar la separación de los personajes con la edición DOS.

LS 205, 040A–0452, separa el agradecimiento de la promesa. El actor 8 sale por la izquierda al cruzar el umbral del centro de la cámara menos 175. En 0458–04CC Guybrush regresa a la puerta mientras el actor 8 vuelve a (137,0). El motor convierte delay(60) en 30 pasos y espera a que terminen los dos desplazamientos y el movimiento de cámara antes del diálogo final. En el guion la primera frase solo espera al actor 8 y la cámara. La orden de carga 0508 no llama a SC 25.

EN de la sala 48, 008E–00A3, ejecuta LS 201 al volver de la casa, espera dos ciclos y llama a SC 26 sobre 596 y 477. El motor conserva visible el exterior abierto durante esos dos ciclos, impide guardar a mitad del cierre y solicita el efecto 3 al cerrar. Esta transición no se aplica a una partida cargada en la costa.

## Primer plano y vuelta a la escena

En LF 37, SC 49 carga la sala 50 en 0090 y espera la variable 105. LS 200 de la sala 50 cede cinco veces, presenta 607–611 durante dos cesiones cada una, espera 60 unidades, muestra 612 y espera otras 120 unidades. Con el intervalo normal, cada ciclo ocupa tres pasos de 30 Hz. Las esperas de 60 y 120 unidades se reanudan al bajar de cero, en 11 y 21 ciclos. Las seis imágenes empiezan en los pasos 15, 21, 27, 33, 39 y 78.

[primer_plano_meathook.py](primer_plano_meathook.py) ejecuta el planificador de DOS con los dos bloques en memoria. Comienza en 0092 de SC 49 y 0000 de LS 200. Al procesar primero SC 49, este ve la nueva variable 105 en el ciclo 48 y se vuelve al ave en el paso 144. Al invertir las ranuras, SC 49 lee el cambio en el mismo ciclo 47 y se vuelve en el paso 141. El motor usa el primer orden. Queda verificar la asignación de ranuras en una partida completa.

Ejecutar `python research/primer_plano_meathook.py build/isla-windows-x64/Release/prueba_debug.exe` para contrastar las imágenes seleccionadas y las peticiones del efecto 7 en cada paso. Se intercepta la orden de sonido antes de mezclar el audio. La prueba también ejecuta la condición del bit 323 y el salto de Escape desde 0033 hasta 009A. Al repetir la apertura, el guion pasa a 00AB sin instalar ese salto.

EX de la sala 50 restituye el área de 144 filas y llama a SC 17 con argumento 2. Las salidas del mapa (63) y de la receta (84) hacen lo mismo y además restablecen los 256 colores y el juego de caracteres. En el motor, `Screen::FullScreen` conserva la cámara, la paleta y las máscaras de oclusión mientras genera una imagen de 320 × 200. Al terminar el dibujo solo permanecen los píxeles. La fuente del panel no cambia durante la lectura.

SC 120 y OC 91 instalan SC 63 y esperan la variable 193. SC 63 delega el teclado a SC 4 y los demás eventos incrementan 193. La reconstrucción consume el clic al cerrar, admite Escape para saltar y no pasa las órdenes de inventario al panel oculto. No reproduce las combinaciones de diagnóstico de SC 4. La prueba de navegador en `tests/camisetas.py` compara las filas antes y después de leer.
