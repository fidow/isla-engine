# La clase de esgrima

En la sala 43, OC 594 marca el cartel como leído. SC 57, 09A6–0A09, pregunta por el cartel una sola vez si queda por leer. El motor conserva esta decisión en el bit 16 de los temas del instructor. Los guardados anteriores no registraban la lectura.

## La puerta del gimnasio

OC 592 enlaza Abrir con SC 57 en 0024 y Usar con SC 31 en 0028. SC 31 ejecuta Abrir cuando el estado es cero. El controlador 90 propone esa misma acción al hacer clic derecho. Ir a termina en el punto de aproximación (136,89). No hay una entrada de caminar que inicie SC 57.

SC 57, 004D–0075, espera a que LS 200 termine de golpear. Si el alumno ya ha completado la lección, recibe la respuesta de que nadie contesta. En otro caso, 007A–00AA mueve al protagonista hacia (113,87). Este punto está fuera del camino. La proyección sobre el borde entre (121,87) y (89,119) da (117,91). El motor mueve el actor hasta esa posición y la conserva al guardar. Queda comparar con la proyección que usa la versión DOS.

Una vez allí, el jugador mira a la derecha y el guion cede dos veces. El entrenador aparece de frente en (136,89). Al abrir la puerta se dispara el efecto 2. Pasados 15 pasos de simulación, correspondientes a las 30 unidades de espera del listado, el entrenador se gira hacia el alumno. Tras otros dos pasos llega el saludo. Al terminar una conversación sin entrar, 0FFE–100C gira al instructor de espaldas durante dos pasos, cierra la puerta y reproduce el efecto 3. La salida después de la lección sigue su propia secuencia.

Esc durante la llamada permite ir directamente al menú y conserva la posición del alumno. Es un atajo del motor. El listado de la llamada no acredita una anulación en todos esos puntos.

La prueba nativa de `tests/pueblo.cpp` comprueba la aproximación, los efectos, los tiempos y la recarga tras rechazar la clase. `tests/puerta_gimnasio.py` prueba en Chromium una primera conversación sobre el frío y una segunda llamada sin esa opción.

## Primer plano del capitán Smirk, sala 76

SC 57 de la sala 43, 0506–0578, carga la sala 76 al pedir entrenamiento. Si el jugador aún no conoce a la Sword Master, antes oye la aclaración del instructor y responde que quiere ser el mejor. Ambas ramas llegan al mismo primer plano. La escena usa la pantalla de la sala 76 mientras el juego conserva la 43 como ubicación de regreso.

EN, 001A–004F, sitúa al actor 12 en (172,78) y activa la acción 6 hacia el frente. Se reproduce la variante de disco duro con traje 76. El humo conserva sus tres pistas de 9, 15 y 10 cuadros y los cambios de paleta de los índices 2 y 9 al 3 y del 3 al 7. El guion alternativo de disquete indica traje 0.

| Pasaje de SC 57 | Imagen y movimiento |
| --- | --- |
| 0578–05C1 | Tras un paso aparece la pregunta sobre la Sword Master. LS 200 dibuja 794, 795, 794 y 793 en (176,48), un paso por cuadro. Sigue «¿Tú?». |
| 05C3–0649 | Tras una pausa se dibuja 796 en (168,32) y se mueve el humo a (175,74). Un paso después empiezan las tres frases de la risa. |
| 064B–0706 | La imagen 797 sustituye a 796 y el humo pasa a (174,86). Tras un paso comienza la historia de Port Royal. |
| 0708–076A | Se retiran 797 y 792. El objeto 792 ya estaba inactivo en el directorio de objetos y el pasaje nunca lo activa. El humo regresa a (172,78) y LS 200 repite el parpadeo. Tras la última réplica vuelve el exterior. |

El salto de 057B conduce a 0744. Escape durante el primer plano conserva la expresión y muestra la última frase antes de volver al menú de insistencia. Para mantener los atajos de diálogo del motor, Escape antes de entrar al primer plano sigue omitiendo todo el intercambio. La prueba `checkTrainerPortrait` de `tests/pueblo.cpp` comprueba las capas, los dos parpadeos, la omisión durante la risa y el regreso al exterior.

## Secuencia de la sala 60

| Guion | Comportamiento |
| --- | --- |
| SC 57, 101B–1047 | Guybrush avanza de x=67 a 134 y el instructor de x=140 a 200, ambos en y=123. |
| SC 57, 1097–11EA | Se equipa el traje 44. El alumno desenvaina, ejecuta dos movimientos al azar y el tercero fijo. Tras las críticas, lo repite dos veces. |
| SC 57, 1228–1392 | El instructor avanza a x=210. El sonido 50 acompaña el anuncio de la máquina. Sale a x=400 y vuelve con el traje 107 y el sonido 23 hasta x=194. |
| SC 57, 13C2–1403 | Se inicia SC 139 mientras veinte llamadas sucesivas a SC 98 ejecutan intercambios de seis ciclos. |
| SC 57, 1405–14BC | Tras el primer cartel se encadenan movimientos completos hasta acabar la frase. Tras el segundo se ejecuta el movimiento 3. |

En la sala 88, SC 98 selecciona dos acciones para cada traje. La segunda variante tiene cinco resultados equiprobables con paradas 15, 14, 16, 15 y 16. Al final de cada una de las seis variantes usadas en la clase se solicitan seis sonidos independientes entre 38 y 41. El mezclador puede rechazar un sonido si hay uno de mayor prioridad en el mismo grupo. SC 139 espera el fin de cada orden antes de escoger otra y puede repetirla.

## Marcha de la máquina

En 1362, SC 57 asigna el sonido 23 al traje 107. La acción 8 de [la máquina](../assets/animations/0107.json) intercala tres controles 120 entre las celdas de la capa 7. Estos controles indican cuándo solicitar el sonido y no añaden duración. El motor inicia el reloj de las ruedas al empezar el recorrido, en el paso 30 de la entrada. La pista izquierda conserva la orientación del dibujo. Con cinco pasos por celda, la secuencia 6, 6, 14, 14, 15, 15, 16, 16 produce golpes al entrar en las posiciones 2, 4 y 6. El primer golpe se repite en la segunda vuelta.

La prueba comprueba los 82 pasos de la entrada y aísla cada disparo del efecto 23 en 40, 50, 60 y 80. La duración de cada celda sigue la convención del motor y queda pendiente de medición en DOS.

## Salida de la clase

SC 57, 1DAD–1E58, concede las dos parejas iniciales y devuelve al alumno al exterior en el punto de la puerta 592. Se muestra un ciclo con la puerta abierta y sin el instructor. Al cerrarla se reproduce el efecto 3, se activa el entrenamiento y se esperan 15 pasos del motor para representar delay(30). El mensaje final tiene dos páginas. Los controles se recuperan después de la segunda. La prueba nativa verifica el cambio visual, la reproducción única, la pausa y las dos páginas. La prueba web conserva la posición y la orientación al guardar y volver a cargar.

## Límites de la reconstrucción

Los desplazamientos son lineales y el motor usa un paso a 30 Hz por cada espera de un ciclo. El anuncio de la máquina termina al finalizar el efecto o tras 150 pasos para que la clase también avance sin un dispositivo de audio. La duración de cada orden depende de la longitud del texto. La clase utiliza el algoritmo y la semilla inicial del generador de DOS. Sus sorteos aún son independientes de los duelos y del resto de escenas.

OC 713 permite abrir y cerrar la puerta junto con 592 mediante SC 25 y 26. Ir a la puerta abierta lleva a la sala 43 y la entrada 90 solo propone Abrir cuando está cerrada. Las tres cargas de la sala 60 en los guiones corresponden a SC 57 (100F, 142C y 14A3). El guion sustituye el controlador de verbos en 0005, vuelve al exterior en 1DC9 y restaura el controlador en 1E4B. Durante la lección se eligen respuestas, sin exploración libre. Por eso el motor no ofrece una salida interactiva por OC 713. La prueba pulsa en (40, 88) durante las preguntas del granjero y el pincho y comprueba que se conservan las opciones y la posición.
