# La clase de esgrima

[Resultados reproducibles y límites de la comparación](fidelidad/duelos.md#puerta-y-clase-de-esgrima).

En la sala 43, OC 594 marca el cartel como leído. SC 57, 09A6–0A09, pregunta por el cartel una sola vez si queda por leer. El motor conserva esta decisión en el bit 16 de los temas del instructor. Los guardados anteriores no registraban la lectura.

## La puerta del gimnasio

OC 592 enlaza Abrir con SC 57 en 0024 y Usar con SC 31 en 0028. SC 31 ejecuta Abrir cuando el estado es cero. El controlador 90 propone Abrir si está cerrada y Cerrar si está abierta, aunque OC 592 carece de entrada local para Cerrar. Ir a termina en el punto de aproximación (136,89). No hay una entrada de caminar que inicie SC 57.

LS 200 empieza con el contador en 1. Cada golpe usa la pose 10, solicita el sonido 49, cede una vez y recupera la pose 3. Solo el tercer golpe omite la cesión posterior. Los cinco golpes empiezan en los ciclos 0, 2, 4, 5 y 7. El guion termina tras nueve cesiones. Con el intervalo de seis unidades de SC 1 en 0760, el motor usa tres pasos a 30 Hz por cesión. Contando desde 1, se solicitan los golpes en los pasos 1, 7, 13, 16 y 22.

SC 57, 004D–0075, espera a que LS 200 termine de golpear. Si el alumno ya ha completado la lección, recibe la respuesta de que nadie contesta. En otro caso, 007A–00AA mueve al protagonista hacia (113,87). Este punto está fuera del camino. La proyección sobre el borde entre (121,87) y (89,119) da (117,91). El motor mueve el actor hasta esa posición y la conserva al guardar. La marcha de la copia local confirma cinco ciclos hasta esa proyección.

Una vez allí, el jugador mira a la derecha y el guion cede dos veces. El entrenador aparece de frente en (136,89). Al abrir la puerta se dispara el efecto 2. Pasados 18 pasos de simulación, correspondientes a seis ciclos de espera del planificador, el entrenador se gira hacia el alumno. Tras otras dos cesiones, seis pasos del motor, llega el saludo. Al terminar una conversación sin entrar, 0FFE–100C gira al instructor de espaldas durante dos cesiones, cierra la puerta y reproduce el efecto 3. La salida después de la lección sigue su propia secuencia.

Esc durante la llamada permite ir directamente al menú y conserva la posición del alumno. Es un atajo del motor. El listado de la llamada no acredita una anulación en todos esos puntos.

La prueba nativa de `tests/pueblo.cpp` comprueba la aproximación, los efectos, los tiempos y la recarga tras rechazar la clase. `tests/puerta_gimnasio.py` prueba en Chromium una primera conversación sobre el frío y una segunda llamada sin esa opción.

## Primer plano del capitán Smirk, sala 76

SC 57 de la sala 43, 0506–0578, carga la sala 76 al pedir entrenamiento. Si el jugador aún no conoce a la Sword Master, antes oye la aclaración del instructor y responde que quiere ser el mejor. Ambas ramas llegan al mismo primer plano. La escena usa la pantalla de la sala 76 mientras el juego conserva la 43 como ubicación de regreso.

EN, 001A–004F, sitúa al actor 12 en (172,78) y activa la acción 6 hacia el frente. Se reproduce la variante de disco duro con traje 76. El humo conserva sus tres pistas de 9, 15 y 10 cuadros y los cambios de paleta de los índices 2 y 9 al 3 y del 3 al 7. El guion alternativo de disquete indica traje 0.

| Pasaje de SC 57 | Imagen y movimiento |
| --- | --- |
| 0578–05C1 | Tras un ciclo aparece la pregunta sobre la Sword Master. LS 200 dibuja 794, 795, 794 y 793 en (176,48), tres pasos por cuadro. Sigue «¿Tú?». |
| 05C3–0649 | Tras una pausa se dibuja 796 en (168,32) y se mueve el humo a (175,74). Un ciclo después empiezan las tres frases de la risa. |
| 064B–0706 | La imagen 797 sustituye a 796 y el humo pasa a (174,86). Tras un ciclo comienza la historia de Port Royal. |
| 0708–076A | Se retiran 797 y 792. El objeto 792 ya estaba inactivo en el directorio de objetos y el pasaje nunca lo activa. El humo regresa a (172,78) y LS 200 repite el parpadeo. Tras la última réplica vuelve el exterior. |

El salto de 057B conduce a 0744. Escape durante el primer plano conserva la expresión y muestra la última frase antes de volver al menú de insistencia. Para mantener los atajos de diálogo del motor, Escape antes de entrar al primer plano sigue omitiendo todo el intercambio. La prueba `checkTrainerPortrait` de `tests/pueblo.cpp` comprueba las capas, los dos parpadeos, la omisión durante la risa y el regreso al exterior.

## Secuencia de la sala 60

| Guion | Comportamiento |
| --- | --- |
| SC 57, 101B–1047 | Guybrush avanza de x=67 a 134 y el instructor de x=140 a 200, ambos en y=123. |
| SC 57, 1097–11EA | Se equipa el traje 44. El alumno desenvaina, ejecuta dos movimientos al azar y el tercero fijo. Tras las críticas, lo repite dos veces. |
| SC 57, 1228–1392 | El instructor avanza a x=210. El sonido 50 acompaña el anuncio de la máquina. Sale a x=400 y vuelve con el traje 107 y el sonido 23 hasta x=194. |
| SC 57, 13C2–1403 | Se inicia SC 139 mientras veinte llamadas sucesivas a SC 98 solicitan seis sonidos por intercambio. |
| SC 57, 1405–14BC | Tras el primer cartel se encadenan movimientos completos hasta acabar la frase. Tras el segundo se ejecuta el movimiento 3. |

[El planificador de DOS](reloj_guiones.md) da siete ciclos por intercambio si SC 57 se ejecuta antes que SC 98. Desde 0.62.141 el motor usa el orden inverso observado al reproducir la orden de apertura. SC 98 acaba antes de la consulta de SC 57. Los sonidos se solicitan en los pasos 0, 3, 6, 9, 12 y 15. El siguiente movimiento empieza en el paso 18. Tras la última demostración, la pausa de 14BB retrasa la frase hasta el paso 21. Las dos cartelas esperan un ciclo con fondo negro y 142E cede un ciclo al volver de la primera.

En la sala 88, SC 98 selecciona dos acciones para cada traje. La segunda variante tiene cinco resultados equiprobables con paradas 15, 14, 16, 15 y 16. Al final de cada una de las seis variantes usadas en la clase se solicitan seis sonidos independientes entre 38 y 41. El mezclador puede rechazar un sonido si hay uno de mayor prioridad en el mismo grupo. SC 139 espera el fin de cada orden antes de escoger otra y puede repetirla.

## Marcha de la máquina

La orden de 1228 desplaza al maestro de 200 a 210 en dos ciclos. Se vuelve hacia Guybrush y cede dos veces antes de hablar. Después del anuncio y la espera de 18 pasos, el maestro sale de 210 a 400 mientras Guybrush pregunta por la máquina. En 1359 y 135C se espera al actor y al mensaje. El tiempo de lectura puede variar sin adelantar la aparición de la máquina. La pausa de 135E ocupa 33 pasos a 30 Hz al ritmo normal.

En 1362, SC 57 asigna el sonido 23 al traje 107. La máquina vuelve desde 400 hasta 194 en 26 ciclos. El primer ciclo conserva las capas de la pose inicial al girar por el frente. Después usa la acción izquierda del [traje 107](../assets/animations/0107.json). Los controles 120 de la capa 7 no consumen celdas. La rutina de DOS incrementa el contador de sonido en DC95 en los ciclos 3, 5, 7, 11, 13, 15, 19, 21 y 23. La celda siguiente se ve un ciclo después de cada marca. Contando desde el comienzo de la pausa, se solicita el efecto en los pasos 42, 48, 54, 66, 72, 78, 90, 96 y 102. La llegada se produce en el paso 111.

[El contraste de las ruedas](ruedas.py) ejecuta las rutinas de marcha y animación de DOS con el mapa BX de la sala 60. Registra las capas antes de escribir en vídeo y el contador de órdenes de sonido. Se compara el actor en marcha y las capas al detenerse. La orientación final se omite porque el motor ya muestra al rival de la lección. El contador mide órdenes de sonido. El instante en que se oyen depende también del mezclador y del dispositivo.

```powershell
python -B research/gimnasio.py
python -B research/ruedas.py build/isla-windows-x64/Release/prueba_pueblo.exe
```

## Salida de la clase

SC 57, 1DAD–1E58, concede las dos parejas iniciales y devuelve al alumno al exterior en el punto de la puerta 592. Se muestra un ciclo de tres pasos con la puerta abierta y sin el instructor. Al cerrarla se reproduce el efecto 3, se activa el entrenamiento y se esperan 18 pasos del motor para representar delay(30). El mensaje final tiene dos páginas. Los controles se recuperan después de la segunda. La prueba nativa verifica el cambio visual, la reproducción única, la pausa y las dos páginas. La prueba web conserva la posición y la orientación al guardar y volver a cargar.

## Entrada en la sala 60

SC 57 en 100F carga la sala 60. En 101B–1047 coloca al maestro en (140,123) y a Guybrush en (67,123). Los destinos son (200,123) y (134,123). Con velocidad inicial de ocho píxeles por ciclo y escala 255, el maestro completa el trayecto en ocho ciclos y Guybrush en nueve. El guion espera al maestro, lo gira y cede dos veces antes de la primera frase. Los dos últimos ciclos se solapan con el final del recorrido del alumno. La prueba `gimnasio.py` ejecuta la rutina de desplazamiento original con esos extremos. La duración conjunta hasta la primera frase se infiere del guion, sin capturar el planificador de la escena completa.

`Coast::syncLessonRoom` aplica el cambio de sala al avanzar por reloj, clic o salto. El alumno conserva su posición interior mientras el controlador de respuestas ocupa la entrada. Al volver a la sala 43, el registro de sala anterior contiene 60. La vista previa libre sigue siendo independiente. Las dos cartelas de tiempo, que en DOS usan temporalmente la sala 0, se dibujan como parte de la clase sin una ubicación nueva.

## Límites de la reconstrucción

La entrada de la clase usa la marcha con restos en 16.16. Los tramos posteriores del maestro y de la máquina usan el mismo avance fraccionario. Se ha medido el reloj de la llamada y de la puerta con los guiones y el intérprete de la copia local. El anuncio de la máquina termina al finalizar el efecto o tras 150 pasos para que la clase también avance sin un dispositivo de audio. La duración de cada orden depende de la longitud del texto. Desde 0.62.98 las órdenes, el ataque, la parada y el sonido avanzan los mismos registros que los viajeros y los duelos. Un movimiento fijo como el último golpe solo elige el sonido. Saltar páginas puede cambiar el número de llamadas. Se han medido por separado las órdenes de ataque y el reloj de las frases. La ejecución aislada omite las cargas físicas de sala y la latencia del dispositivo de sonido.

## Las dos caras de la puerta y la prueba F8

`python research/gimnasio.py` verifica las clases iniciales en 000.LFL, los guiones en DISK04.LEC, las operaciones de SC 25 y 26, el controlador de respuestas SC 14 y los accesos a la sala 60 en los listados.

Ambas puertas empiezan cerradas, sin las clases 6 y 11. OC 713 en la sala 60 ocupa (24, 56) con tamaño 32 × 64. Su punto (58, 115) se ajusta a (63, 120) con el mapa del editor. Abrir en 0027 y Cerrar en 0031 llaman a SC 25 y 26 con (713, 592), por lo que ambos estados cambian juntos. Con la puerta abierta, Ir a en 003B lleva a la sala 43 por 592. La sugerencia en 004A solo propone Abrir cuando está cerrada. La tabla de 713 carece de entrada para Usar.

La lección sigue otra secuencia. SC 57 cambia directamente el estado de 592 en 009C sin abrir 713. La rama de rechazo cierra 592 en 1003. La de aceptación salta de 0E8E a 100F y evita ese cierre. Vuelve a cargar el interior en 142C y 14A3. La salida en 1DC9 devuelve al protagonista a 592 y la cierra en 1DDB. Ninguno de estos pasos llama a OC 713.

Las únicas cargas literales de la sala 60 en los listados son las tres de SC 57. De las cargas variables, SC 106 recarga la sala desde el laberinto, SC 118 recibe destinos 34 u 85 y SC 125 elige entre 43, 59, 32 y 83. No se encontró una entrada normal de exploración libre. SC 57 elige el controlador 14 en 0005 y lo restaura fuera del gimnasio en 1E4B. SC 14 traduce los clics del diálogo a opciones. Los menús del granjero y del pincho conservan sus respuestas al pulsar en (40, 88) según el caso de prueba de `tests/pueblo.cpp`.

El motor ofrece una prueba separada en F8. Desde Mêlée 5, en el mapa, abrir F8, pulsar I y 7 para «Interior del gimnasio» y salir de F8. El caso de `tests/debug.cpp` pulsa en (40, 86), prueba la puerta cerrada, la apertura, el guardado y la recarga, el cierre y el regreso al exterior. En la sala 43, Cerrar y el botón secundario conducen a «Eso no parece funcionar.» y conservan la puerta abierta hasta volver al mapa. La asociación de OC 713 es parcial y se limita a este modo de prueba.

EN y EX de 43 se ocupan de colores en modo 4 y de los recursos de SC 57, el traje 22 y el sonido 49. En la sala 60, EN prepara el traje 107, los sonidos 23 y 50 y los guiones 98, 110 y 139. EX 0000 indica literalmente liberar el **sonido** 107, pese a la carga del **traje** 107 en EN 001A. Las dos salidas siguen sin asociación. Las entradas se asocian solo por las [tablas del modo 4](colores_modo4.md), sin cambios visibles en estas imágenes. La disponibilidad de los recursos estáticos por sí sola no acredita una implementación de esos guiones.
