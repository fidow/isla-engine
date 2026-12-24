# La prueba de la jaula de Meathook

Los listados del interior están en `src/salas/DISK_0005/LE/LF_0037`. Los controles generales SC 17, SC 22 y SC 25 se encuentran en la sala 10 del primer disco. `python research/meathook.py` comprueba las condiciones, los siete grupos de diálogo de la retirada y las doce etiquetas y teclas del ave. También contrasta los libros de Meathook y la tienda vudú con la extracción.

## Compuertas y sonidos

[reloj_sonidos.py](reloj_sonidos.py) conserva los bucles y las órdenes originales de sonido y registra las llamadas en 8148. Se omiten las escrituras sobre la pantalla y los actores. El instante cero se cuenta por separado desde la espera anterior a cada mando. [Las pruebas de pueblo](../tests/pueblo.cpp) recorren ambas variantes y retiran los efectos breves tras cada observación para que las repeticiones se distingan. La prueba de [mezcla AdLib](fidelidad/sonidos.md) trata la aceptación de estas órdenes por separado.

| Tramo LS 201 | Efectos y pasos a 30 Hz | Movimiento |
|---|---|---|
| 01C8–023F | 7 en 3 y 9. El 4 empieza en 9 y termina en 66. | Dos hojas durante 19 ciclos. |
| 0282–02D9 | 7 en 0 y 6. El 5 se pide cada tres pasos de 15 a 75. | 21 ciclos hasta 78. |
| 0390–0418 | 7 en 0. El 6 se pide cada tres pasos de 3 a 39. | 13 ciclos hasta 42. |

Se corrigieron la cadencia y los mecanismos 482–485, incluidos los cambios de las hojas. Al terminar el segundo tramo, el bit 322 elige la página de 02E5 la primera vez y la de 0342 tras la huida. El motor antes mostraba las dos seguidas la primera vez.

SC 49 espera un ciclo tras el giro inicial. En la primera apertura, el efecto 7 se solicita cada tres pasos de 3 a 36. La coordenada Y baja de 100 a 95 y después de 95 a 90. El grito coincide con la segunda posición 95, en 21. Al repetir, se pide el efecto de 3 a 78, con los tramos 100–88 y 88–76 y el grito en 42. Las esperas del actor se alcanzan a 39 y 81, respectivamente. [El motor](../game/rooms/meathook.hpp) mantiene esa cadencia antes del primer plano o del regreso al ave.

## Acciones sobre la jaula

Al comenzar la prueba, LS 201 activa las clases 24 y 6 del objeto 486. Al acabar la preparación retira la 24 en 05CF. Si el jugador salta esa parte, LS 204 la retira en 0048. Con la clase 6 presente, el verbo predeterminado de OC 486 es abrir (1). Abrir inicia SC 49. Caminar (10) termina en 005D. En la rama genérica Meathook pide que se abra la puerta.

SC 49 interrumpe LS 201. La primera vez marca el bit 323 y muestra la sala 50. Las dos variantes convergen en 0105, sitúan al actor 5 en (376,76), retiran la clase 6 de 486 y cambian el nombre a «demonio asesino con alas». En 0133 se llama a SC 17 con argumento 7. El verbo predeterminado pasa a 18. Las doce acciones especiales comparten la rama de 005E de OC 486 y llevan al reclutamiento por LS 205. [El panel y la sugerencia](fidelidad/comercio.md#órdenes-del-inventario-y-sugerencias-del-cursor) se contrastan leyendo la tabla de verbos original y comparando los píxeles de las doce selecciones del motor.

## Panel especial

El panel y las opciones de SC 60 usan la fuente 1. Las réplicas, el graznido del loro y la voz de la calavera se dibujan con la 2. [Verificación de posiciones, tiempos y colores](fidelidad/comercio.md#fuentes-de-voz-y-de-menú).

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

En el recorrido normal, Guybrush termina su primer trayecto, protesta y camina hacia la puerta 477 en (94,107). Recibe las órdenes 246 y 247 antes y después del intercambio final. En 018C, tanto al saltar como al agotar la conversación, SC 25 recibe la pareja 477 y 596. Tras dos ciclos, seis pasos de simulación, se vuelve a la sala 48 por el objeto 596 en (240,52).

Las [mediciones de cámara y puerta](fidelidad/comercio.md) cubren LS 201 y SC 49. Con borde izquierdo 160, la primera coordenada que produce retroceso al ir hacia la izquierda es X 239. La vista pasa entonces a 152. La puerta 477 ocupa X 48–111 e Y 64–111, fuera del encuadre en ambos momentos. La selección original reconoce sus 48 casillas tanto abierta como cerrada. La prueba nativa de sus verbos parte de una posición preparada. No se halló acceso manual antes de LS 207 en las dos ramas estudiadas. Para comparar la imagen final de los botones y el solapamiento de impresión y movimiento en el original se necesitaría una captura continua.

### Despedida y regreso a la costa

SC 60, 1798–17BB, hace caminar a Guybrush hasta el objeto 477 y llama a SC 25 antes del cambio de sala. (94,107) se proyecta en el borde transitable (94,109). En 17C5–1809 Meathook lo persigue. El amago hasta (145,129) empieza durante su última frase. En los pasos 9 y 15 se dan las órdenes de salida a Guybrush y a Meathook respectivamente. En el paso 42 se abre la puerta con los personajes en (94,109) y (99,112). [check_house](comercio.py) coteja sus movimientos y giros por ciclo.

LS 205, 040A–0452, separa el agradecimiento de la promesa. El actor 8 sale por la izquierda al cruzar el umbral del centro de la cámara menos 175. En 0458–04CC Guybrush regresa a la puerta mientras el actor 8 vuelve a (137,0). El motor convierte delay(60) en 33 pasos. La primera frase espera solo al actor 8 y la cámara. Guybrush puede seguir andando mientras oye esa frase y no contesta hasta llegar al umbral. La orden de carga 0508 no llama a SC 25.

EN de la sala 48, 008E–00A3, ejecuta LS 201 al volver de la casa, espera dos ciclos y llama a SC 26 sobre 596 y 477. El motor conserva visible el exterior abierto durante esos dos ciclos, impide guardar a mitad del cierre y solicita el efecto 3 al cerrar. Esta transición no se aplica a una partida cargada en la costa.

## Primer plano y vuelta a la escena

En LF 37, SC 49 carga la sala 50 en 0090 y espera la variable 105. LS 200 de la sala 50 cede cinco veces, presenta 607–611 durante dos cesiones cada una, espera 60 unidades, muestra 612 y espera otras 120 unidades. Con el intervalo normal, cada ciclo ocupa tres pasos de 30 Hz. Las esperas de 60 y 120 unidades se reanudan al bajar de cero, en 11 y 21 ciclos. Las seis imágenes empiezan en los pasos 15, 21, 27, 33, 39 y 78.

[ranuras_casa.py](ranuras_casa.py) ejecuta el asignador original 6CA4, la limpieza 679C y la reserva de la entrada de sala. Al comenzar con SC 23, LS 206 y LS 201, la orden de Abrir en SC 2 ocupa la ranura 4, OC 486 la 5 y SC 49 la 6. Al salir de 37 se liberan las ranuras locales. EN 50 ocupa la 2 y SC 17 termina SC 23, de modo que LS 200 reutiliza la 1. Al procesarse antes que SC 49, ambos ven el cambio de la variable 105 en el ciclo 47. El motor vuelve al ave en el paso 141.

[primer_plano_meathook.py](primer_plano_meathook.py) repite con las ranuras medidas el despacho desde 0092 de SC 49 y 0000 de LS 200. Las [240 ocupaciones de prueba](fidelidad/comercio.md#ranuras-de-la-casa-y-espacio-final-de-la-máquina) incluyen casos con tres huecos iniciales. En estos últimos se invierte el orden y la vuelta pasa al paso 144. Las ocupaciones se preparan en la sonda. No se conoce su frecuencia en partidas completas.

Ejecutar `python research/primer_plano_meathook.py build/isla-windows-x64/Release/prueba_debug.exe` para contrastar las imágenes seleccionadas y las peticiones del efecto 7 en cada paso. Se intercepta la orden de sonido antes de mezclar el audio. La prueba también ejecuta la condición del bit 323 y el salto de Escape desde 0033 hasta 009A. Al repetir la apertura, el guion pasa a 00AB sin instalar ese salto.

EX de la sala 50 restituye el área de 144 filas y llama a SC 17 con argumento 2. Las salidas del mapa (63) y de la receta (84) hacen lo mismo y además restablecen los 256 colores y el juego de caracteres. En el motor, `Screen::FullScreen` conserva la cámara, la paleta y las máscaras de oclusión mientras genera una imagen de 320 × 200. Al terminar el dibujo solo permanecen los píxeles. La fuente del panel no cambia durante la lectura.

SC 120 y OC 91 instalan SC 63 y esperan la variable 193. SC 63 delega el teclado a SC 4 y los demás eventos incrementan 193. La reconstrucción consume el clic al cerrar, admite Escape para saltar y no pasa las órdenes de inventario al panel oculto. No reproduce las combinaciones de diagnóstico de SC 4. La prueba de navegador en `tests/camisetas.py` compara las filas antes y después de leer.

[Cadencia del primer plano, límite de las ranuras y transiciones de ambos documentos](fidelidad/mar.md#r63-primer-plano-mapa-y-receta).
