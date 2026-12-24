# Reloj de los guiones de Mêlée

Ejecutar `python -B research/reloj_guiones.py` desde la raíz con los discos y el ejecutable en MONKEY. Esta prueba opcional requiere Unicorn y las dependencias de análisis. El juego usa únicamente [ScriptClock](../engine/core/script_clock.hpp) en C++.

## Del reloj al guion

Los desplazamientos son hexadecimales en la imagen descomprimida. Los controladores en 11467, 11BC4 y 1380C programan el divisor 5041. Las interrupciones incrementan DS:2ED0 en 114B1, 11C39 y 1389C. AdLib usa 2521 en 129B6 y divide por dos en 12D47 antes de incrementar el mismo contador en 12D56. Con una base de 1 193 182 Hz y cuatro incrementos por unidad se obtienen unas 59,17 unidades por segundo. El motor las aproxima a 60 para convertirlas en pasos de 30 Hz.

En 003E8 se divide el contador entre cuatro y en 003FA se compara con DS:7756, la variable 19. SC 1 asigna 6 en 0760. SC 97 conserva ese valor en una variable local, pone 10 en 0005 y lo restaura en 014E. En 00400 se reinicia el contador. El motor limita a 15 el decremento que pasa a 0713C y después llama al planificador en 0046C.

El manejador 080BC de la orden 2E lee tres bytes y pone la tarea en espera. Entre 07155 y 07163 se resta el tiempo transcurrido de un contador de 32 bits. Solo un resultado negativo cambia el estado de 1 a 2. Con intervalos uniformes, una pausa de N unidades necesita la parte entera de N dividida por el intervalo, más un ciclo.

| Guion | Pausa | Intervalo | Ciclos | Pasos a 30 Hz |
| --- | ---: | ---: | ---: | ---: |
| SC 62 en 0046 | 120 | 6 | 21 | 63 |
| SC 97 en 014A | 30 | 10 | 4 | 20 |

## Dos tareas de esgrima

La [prueba](reloj_guiones.py) prepara los fragmentos de SC 97 en 0140 y SC 98 en 020D. Sustituye la búsqueda del recurso en 065B8 por la dirección del guion ya cargado y registra el sonido en 0813F sin acceder a una tarjeta. Se ejecutan las instrucciones originales del planificador, los dos guiones, el bucle de consulta de SC 97, el final de SC 98 y la espera de SC 97. El reloj recibe intervalos exactos sin avance rápido. Las poses y el inicio de la llamada están fuera del ensayo.

El planificador de 0649C avanza por las ranuras en orden ascendente. Los sonidos aparecen en los ciclos 0 a 5. En el ciclo 6, SC 98 termina en 0273. Con SC 97 en la ranura 1 y SC 98 en la 2, el padre ya ha consultado al hijo cuando este termina. Entra en la pausa en el ciclo 7. Al invertir las ranuras entra en la pausa en el ciclo 6. El motor usa el primer caso, coherente con la asignación del primer hueco libre desde 06CA4 si no se ha liberado antes una ranura inferior. Los casos con otra distribución quedan pendientes de comprobar durante una partida completa.

## SC 62 en el muelle

Tras la pausa inicial, el sheriff habla, gira a la derecha y espera dos ciclos antes de explicar sus planes. Gira a la izquierda y espera otro ciclo antes de continuar. Tras la despedida espera cinco ciclos. El lanzamiento del sheriff comienza cuatro ciclos antes que el del protagonista. Pasan otros 25 ciclos hasta la última frase. El sheriff camina hasta (345,121) antes de entrar en la sala 42. Escape durante la amenaza pasa al lanzamiento y durante este o la despedida pasa al agua.

**Comparación directa y corrección.** Ejecutar `python -B research/fuentes_muelle.py --comparar build/pueblo.exe` según [las instrucciones de compilación](fidelidad/mirador.md#87--conversaciones-y-espera-del-jugador). En SC 62 se despachan los seis mensajes del actor 9, incluidas las continuaciones de 00BD y 01DF. Los contadores originales de las ocho páginas en (176,41), tinta 12, son 198, 210, 228, 150, 237, 228, 75 y 198 unidades. [El motor](../game/cinematics/muelle.hpp) coincide con los textos y la duración a seis unidades por ciclo. La marcha de salida en 021B se reproduce por separado con [el controlador de los discos](marcha.py) y las zonas de 83. En los 22 ciclos desde (176,121) a (345,121) coinciden X, Y y orientación con [la traza nativa](../tests/pueblo.cpp). La llegada pasa de 43 a 66 pasos. No se comparan las imágenes intermedias de lanzamiento de los dos trajes dentro de esta sonda.

## Presentación y diálogos del embarque

Ejecutar `python -B research/reloj_embarque.py build/isla-windows-x64/Release/prueba_pueblo.exe`. [La sonda](reloj_embarque.py) reutiliza la preparación de la fuente y el reloj del mirador. Localiza las cadenas españolas en el bloque LS 200 de la sala 83, incluidas las ocho opciones de conversación, y conserva los separadores FF 03. Para cada nivel de lectura ejecuta el ajuste de línea A422–A4F2 y la resta del contador 0423–042F hasta cero. El trazado de los glifos se intercepta en ACAA. Las coordenadas de partida se fijan en la sonda. Se comprueban las duraciones y longitudes de las líneas, sin simular la partida completa.

Con la fuente 2, doce de las 49 páginas cambian de línea. La del manual ocupa tres filas de 22, 24 y 9 caracteres. También hay saltos en la oferta inicial, la segunda página de la negativa, el regalo, la garantía, la oportunidad de Otis, el pago, la tienda, la chatarra, el atraque de Carla, el equipaje de Meathook y la pregunta por la tripulación. En la oferta inicial hay 77 bytes, 76 glifos visibles y dos líneas de 43 y 33 caracteres. En el nivel 6 el contador dura 288 unidades, equivalentes a 144 pasos de simulación. Coinciden las 490 mediciones de lectura y ajuste de línea.

En 00DF, 02BE, 02D1, 0307 y 04CF aparecen las esperas de 120, 180, 120, 60 y 30 unidades. Con el planificador normal de seis unidades por ciclo equivalen a 63, 93, 63, 33 y 18 pasos. La espera de guion termina al pasar de cero, mientras que el mensaje se agota al llegar a cero. La prueba C++ comprueba el cruce del umbral del saludo, los límites exactos de la salpicadura y la pausa del manual. El contador de una página puede quedar interrumpido antes por un clic o por otra orden de texto.

## Clase de esgrima

El ensayo de SC 57 arranca en 10DB, 10FB, 11CA, 11E0, 13EF, 1469 y 14B1 con SC 98 en 020D. Sustituye la instrucción posterior a cada espera por una cesión para registrar el ciclo de llegada. Mantiene la cesión adicional de 14BB. Las 14 combinaciones de punto de inicio y orden de ranuras conservan seis solicitudes de sonido en los ciclos 0 a 5.

Si SC 57 se procesa primero, detecta la terminación en el ciclo 7. En el orden inverso la detecta en el 6. La última frase llega en el 8 o el 7 respectivamente. La prueba aísla las esperas y no determina qué ranuras asigna la partida completa.

## Veinte intercambios con la máquina

[Pruebas de las capas de ambos trajes, la puerta y los tiempos de la clase](fidelidad/duelos.md#puerta-y-clase-de-esgrima).

Para comparar el ejecutable de pruebas con los recursos de la edición española, ejecutar desde la raíz del proyecto con Unicorn instalado.

```powershell
python research/reloj_guiones.py build/isla-windows-x64/Release/prueba_pueblo.exe
```

OC 592 llama a SC 57 en 0024 y termina en 0027. Con las ranuras anteriores ocupadas, el asignador de DOS instala SC 57 en la siguiente y libera la de la puerta. Se comprueba con la puerta en las posiciones 1, 2 y 3 y una cesión en lugar del comienzo de la conversación. Esta prueba no conserva los guiones activos al cambiar de sala.

Un segundo ensayo inicia SC 57 en 13C2 y deja ejecutar las llamadas anidadas hasta detener SC 139 en 1403. Se mantiene la selección de ranuras de 6CA4, los argumentos locales, el generador original, las esperas y los saltos. Los actores 268 y 269 se dejan a cero para registrar las acciones sin dibujar. La prueba intercepta las cinco órdenes de texto, calcula la duración según sus bytes visibles y la velocidad, y registra cada solicitud de sonido antes de mezclarla.

| Ranuras libres anteriores a SC 57 | SC 57 | SC 139 | SC 98 | Ciclos en la serie |
| --- | --- | --- | --- | --- |
| 0 | 1 | 2 | 3 | 140 |
| 1 | 2 | 1 | 3 | 140 |
| 2 | 3 | 1 | 2 | 120 |
| 3 | 4 | 1 | 2 | 120 |

Con una ranura anterior libre, SC 139 se ejecuta antes que el siguiente ataque cuando ambos coinciden. La versión 0.62.140 contrastó ese orden. Se contrasta cada ciclo con la misma semilla inicial en las diez velocidades de texto. En el nivel 6 las órdenes aparecen en los ciclos 0, 29, 58, 79, 100 y 121. La prueba no acredita que el hueco dejado por la puerta permanezca libre ni que los ejercicios sin SC 139 duren lo mismo.

## Desde la orden de abrir hasta los ejercicios

La prueba de la puerta por separado omitía dos guiones. SC 2 en 039A invoca el objeto 592 antes de terminar en 03AE. El objeto inicia SC 57. Este llama a SC 17 con el modo 5, que en 0172 activa el modo 1 y detiene SC 23 en 0099. Al retornar, también terminan la puerta y la orden inicial. Con SC 23 en la ranura 1 y SC 2 en la 2, DOS deja las tres primeras libres y SC 57 en la 4. La prueba proporciona la dirección de la puerta, conserva la búsqueda del verbo y omite la actualización visual de los verbos y el contenido de SC 12. Cede tras la llamada de 000A.

El diálogo y las cargas de sala se han revisado por separado. LS 200 de la sala 43 termina tras llamar a la puerta. En la sala 76 el guion local de parpadeo termina tras cuatro cesiones. SC 32 prepara las opciones y termina. La salida de 43 y la entrada a 60 gestionan recursos y colores. Los guiones globales 5, 6 y 7 tampoco mantienen una tarea periódica en este tramo. SC 110 prepara el traje y termina. La prueba siguiente enlaza estas etapas para la ruta de pago directo.

Con esa distribución se reanuda SC 57 por tramos. Desde 10AC hasta 1105 se miden 23 ciclos, cinco para desenvainar y seis para cada uno de los tres ataques. Entre 11BE y 11EA se miden doce. Entre 1444 y 1478, con el mensaje agotado, se mide un ataque de seis ciclos. Entre 14A5 y 14BC transcurren siete por la cesión adicional. Se omite la escritura de poses en los actores.

En la serie de veinte ataques SC 139 ocupa la primera ranura y SC 98 la segunda. Al llegar a la cuarta, SC 57 puede iniciar otro ataque en el mismo ciclo en que acaba el anterior. La comparación con `--clase` utiliza esta distribución desde 0.62.141.

## Elecciones del gimnasio y estado del azar

Los bucles de SC 57 en 0345, 08BF, 0BB6, 0E3F, 18CA y 1B9E llaman a getRandomNr(1) antes de ceder. Al volver, comprueban la variable 193. Si hay respuesta, salen sin otro sorteo. Si sigue vacía, repiten. Cada ensayo parte de los mismos dos registros y llega a 2609424047 y 1305466667 tras diez ciclos. La prueba C++ comprueba el estado en cada paso, incluido el intervalo entre sorteos y la salida al seleccionar.

La segunda ejecución mantiene la tabla de ranuras desde SC 2 en 0395 hasta SC 57 en 14BC. Se entregan nueve respuestas, tres de ellas de insistencia. La ruta incluye ofrecer el pollo como pago, mostrarlo como arma y negarse una vez a enseñar la espada. La rutina de pago del objeto 497 deja 70 de los 100 doblones iniciales. Se comprueba la ejecución de los dos guiones locales 200, los nueve menús previos a la entrada y las dos preparaciones de traje. SC 98 usa la ranura 1 en los cinco ejercicios individuales y la 2 en los veinte intercambios con SC 139. Vuelve a la 1 tras detener las órdenes. Las 180 solicitudes de sonido de los 30 movimientos se comparan ciclo a ciclo.

Para aislar el planificador se sustituyen las siete cargas por llamadas a los guiones globales y locales de salida y entrada. Los identificadores auxiliares solo existen en este ensayo. Se omiten el acceso al disco, el dibujo, las esperas por actores y mensajes de SC 57, los cambios de interfaz y los efectos ajenos a los ataques. La espada y el pollo se dan por adquiridos. El mensaje de mejora se calcula a velocidad 6 y abarca cuatro movimientos. Se comprueba el orden de las ranuras en esta ruta, sin medir la duración total en DOS.

## Entrega de la respuesta y segunda visita

Se instala SC 14 en la primera ranura desde 00FE con una voz de tres ciclos y el número de verbo elegido en el segundo argumento. El guion cede en 0100 y 0101, borra el mensaje y escribe la respuesta en 0105. SC 57, en la cuarta ranura, la lee en ese mismo ciclo. La prueba comprueba el número y el momento de entrega en cada elección. El motor mantiene el sorteo durante la frase y la pausa, y ejecuta la respuesta al terminar los seis pasos de pausa. Escape conserva el atajo de la conversación.

Las opciones 123 de pago y 122 de espada requieren el objeto 391. La primera vuelve al menú sin consumir el pollo. La segunda marca el local 2 en 0FAD. El verbo 124 marca el local 4 en 0FDB y, al repetirlo, inicia el cierre en 0FFE. El ensayo adicional reanuda desde 0108 con los bits de pago de la ruta anterior y los locales reiniciados. Comprueba el regreso al menú de espada con el pollo disponible y 70 doblones, tanto antes como después de las dos negativas.

## Teclas y filas del gimnasio

SC 32 inicia la altura en 145 y la tecla en 49. SC 57 utiliza las variables 100, 228 y 229 para el número del verbo, la altura y la tecla. El ensayo comprueba los operandos de posición y tecla y lee esos valores justo antes de ejecutar cada orden de interfaz. A cada frase visible le corresponden ocho píxeles y la siguiente tecla desde 1, con independencia del número del verbo. El ancho de selección del motor se toma de la fuente, como en la carpa. El [ensayo del puntero](puntero.py) contrasta los bordes con el detector de DOS.

Las nueve elecciones de la clase y las tres de las visitas posteriores se complementan con cinco menús de prueba. Al principio, si la prueba de espada es desconocida, aparecen 120, 121 y 123. Al conocerla se añade 122. La opción de la voz marca el bit 505 en 0853 antes de la selección. Aunque se elija la primera respuesta, la tercera desaparece en las siguientes rondas. Con 30 doblones y el pollo aparecen 121, 122 y 123 en el menú de pago. Al enseñar el arma sin espada, con el pollo disponible, aparecen 121, 124 y 122 en ese orden.

## Límites de los verbos de texto

Ejecutar `python research/puntero.py` con Unicorn y los datos de la edición española. B5EC prepara el verbo, A062 expande el texto y ACAA procesa los glifos de la fuente 1. El ensayo omite la búsqueda de ventana y la escritura de píxeles. Conserva los desplazamientos, el avance y el ajuste de los extremos en AF87. B677 copia los extremos derecho e inferior a las tablas 537C y 5472.

B70A recorre las ranuras en orden descendente. Para un verbo de texto activo sin guardar, la prueba llama a la rutina con cuatro valores de cada eje. Se prueban los dos extremos y los puntos anteriores a ellos. Los bordes izquierdo y superior se incluyen, el derecho y el inferior se excluyen. Se miden 25 opciones del gimnasio, 25 del puente y 14 del circo. Se añaden tres variantes del saldo, para un total de 67 rectángulos y 1.072 consultas.

En el gimnasio el rótulo con Mêlée ocupa 300 píxeles, incluidos los diez del carácter 15. La pregunta sobre la Sword Master mide 318. En el puente el insulto mide 316. En el circo, FE 08 introduce un salto en la respuesta sobre el casco y el detector cubre ambas líneas con un único rectángulo de 251 × 16. La [prueba del casco](circo.md#respuesta-del-casco) comprueba ambas filas y la duración de la voz.
