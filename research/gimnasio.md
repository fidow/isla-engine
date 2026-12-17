# La clase de esgrima

En la sala 43, OC 594 marca el cartel como leído. SC 57, 09A6–0A09, pregunta por el cartel una sola vez si queda por leer. El motor conserva esta decisión en el bit 16 de los temas del instructor. Los guardados anteriores no registraban la lectura.

## Secuencia de la sala 60

| Guion | Comportamiento |
| --- | --- |
| SC 57, 101B–1047 | Guybrush avanza de x=67 a 134 y el instructor de x=140 a 200, ambos en y=123. |
| SC 57, 1097–11EA | Se equipa el traje 44. El alumno desenvaina, ejecuta dos movimientos al azar y el tercero fijo. Tras las críticas, lo repite dos veces. |
| SC 57, 1228–1392 | El instructor avanza a x=210. El sonido 50 acompaña el anuncio de la máquina. Sale a x=400 y vuelve con el traje 107 y el sonido 23 hasta x=194. |
| SC 57, 13C2–1403 | Se inicia SC 139 mientras veinte llamadas sucesivas a SC 98 ejecutan intercambios de seis ciclos. |
| SC 57, 1405–14BC | Tras el primer cartel se encadenan movimientos completos hasta acabar la frase. Tras el segundo se ejecuta el movimiento 3. |

En la sala 88, SC 98 selecciona dos acciones para cada traje. La segunda variante tiene cinco resultados equiprobables con paradas 15, 14, 16, 15 y 16. Al final de cada una de las seis variantes usadas en la clase se solicitan seis sonidos independientes entre 38 y 41. El mezclador puede rechazar un sonido si hay uno de mayor prioridad en el mismo grupo. SC 139 espera el fin de cada orden antes de escoger otra y puede repetirla.

## Salida de la clase

SC 57, 1DAD–1E58, concede las dos parejas iniciales y devuelve al alumno al exterior en el punto de la puerta 592. Se muestra un ciclo con la puerta abierta y sin el instructor. Al cerrarla se reproduce el efecto 3, se activa el entrenamiento y se esperan 15 pasos del motor para representar delay(30). El mensaje final tiene dos páginas. Los controles se recuperan después de la segunda. La prueba nativa verifica el cambio visual, la reproducción única, la pausa y las dos páginas. La prueba web conserva la posición y la orientación al guardar y volver a cargar.

## Límites de la reconstrucción

Los desplazamientos son lineales y el motor usa un paso a 30 Hz por cada espera de un ciclo. El anuncio de la máquina termina al finalizar el efecto o tras 150 pasos para que la clase también avance sin un dispositivo de audio. La duración de cada orden depende de la longitud del texto. No se ha reproducido la semilla aleatoria de DOS.

OC 713 permite abrir y cerrar la puerta junto con 592 mediante SC 25 y 26. Ir a la puerta abierta lleva a la sala 43 y la entrada 90 solo propone Abrir cuando está cerrada. Las tres cargas de la sala 60 en los guiones corresponden a SC 57 (100F, 142C y 14A3). El guion sustituye el controlador de verbos en 0005, vuelve al exterior en 1DC9 y restaura el controlador en 1E4B. Durante la lección se eligen respuestas, sin exploración libre. Por eso el motor no ofrece una salida interactiva por OC 713.
