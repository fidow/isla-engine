# Seguir al tendero hasta casa de Carla

[Mediciones de doce salas y reanudación del tendero](fidelidad/cierre-comercio.md#r143) · [salida del bosque](fidelidad/cierre-comercio.md#r141).

En la tienda, LS 211 (1124–1129) inicia SC 64 con la sala 34 al salir el tendero si el bit 89 está a cero. La sala de archivo de SC 64 es la 30. Volver a la tienda corta la música en EN (0075). El seguimiento se cancela en LS 204 (0090) o LS 207 (0002).

## Recorrido del actor 11

Dentro de la tienda, LS 207, LS 211 y LS 212 muestran las frases del actor 11 con la fuente 2. La [sonda de la tienda](fidelidad/comercio.md#fuentes-de-voz-y-de-menú) compara el menú y el tiempo del saludo al volver.

Cada llamada a SC 64 retira al actor de la sala anterior, pone a cero el segundo temporizador (027D) y coloca al tendero. Espera a que la sala activa coincida con la del tramo. Si el temporizador supera estrictamente el plazo, 035D–0360 retira al actor y detiene el tema. El plazo se expresa en unidades de 1/60 s. Durante la marcha se espera al actor sin comprobar el reloj. Al llegar, 034F encadena otra llamada con la sala siguiente, excepto en 61, donde termina.

| Sala | Partida | Destino del actor | Siguiente | Plazo en segundos | Orden inicial |
|---|---|---|---|---|---|
| 34 | 744,125 | 442 | 35 | 30 | 249 |
| 35 | 242,136 | 458 | 33 | 30 | 249 |
| 33 | 774,134 | 435 | 85 | 60 | 248 |
| 85 | 66,106 | 866 | 218 | 60 | sin asignar |
| 218 | 154,93 | 154,74 | 215 | 30 | 251 |
| 215 | 255,85 | 666 | 203 | 30 | 251 |
| 203 | 284,110 | 668 | 202 | 30 | 249 |
| 202 | 265,110 | 668 | 205 | 30 | 249 |
| 205 | 46,120 | 669 | 217 | 30 | 248 |
| 217 | 154,84 | 154,74 | 209 | 30 | 251 |
| 209 | 111,125 | 662 y después 668 | 61 | 30 | 249 |
| 61 | 160,135 | 720 | fin | 30 | 249 |

SC 64 usa traje 28 y velocidad (8,2), excepto en el mapa 85 con traje 3, velocidad (2,2) y sustitución del color 4 por el 8. Entre 218 y 217 inclusive el operando de clase es 150. En los demás tramos es 22. En 029B añade 149 si comprueba 150. Con el bit 539 activo y fuera de 209, una orientación final 3 produce las órdenes 2 y 6 y cuatro esperas de un ciclo (032E–0342).

En la variante 215 de la sala 58, OC 666 (005A–00D8) permite ir a 203 aunque falte el mapa 449 si SC 64 está activo. El paso fija el bit 401, que también permite volver a cruzar. La salida 669 a 220 carece de la excepción del guía. En 209, si el puente aún está recogido (bit 546 a cero), el tendero usa el verbo 6 del cartel 662 y espera a que el estado de 502 sea cero antes de ir a 668. Con el puente extendido pasa directamente a 668 tras alcanzar el cartel. En el mapa, OC 994 (0049–0059) puede reenviar SC 64 a 61 si ya se estaba siguiendo al tendero.

## Música

SC 1 de la sala 10 asigna a Var[93] la partitura 114 en 04CB y 164 en la rama alternativa de 0469. El motor usa la 114 en bucle.

- Al entrar en 34, EN instala LS 201 como controlador de verbos si SC 64 está en marcha. Solo interviene para el tipo de evento 2. Ir a (10) sobre 442 llama a LS 202, que arranca el tema si SC 64 sigue activo y la música aún no suena. Otro verbo sobre 442 conserva el tema. Cualquier otro objetivo lo corta. El evento siempre sigue a SC 4.
- EX de 34 corta el tema si corre SC 120. En caso contrario restaura SC 4. En 85, EN evita iniciar Var[89] si suena Var[93]. En 58, EN evita Var[86] si corre SC 64, incluso en silencio.
- En el puente, LS 205 guarda en Var[163] el tema 93 si suena o el 86 en otro caso y lo detiene. LS 203 y 204 lanzan el efecto 37, esperan 30 unidades y reinician el tema guardado. Son llamadas indirectas y quedan fuera del recuento de temas directos.
- Al entrar en 61 con el seguimiento activo, EN llama a SC 121. Este corta el tema en 0005 y consulta después si SC 64 ha terminado.

### Cartel del barranco

[La sonda de sonido](reloj_sonidos.py) ejecuta LS 203 y 204 desde 0017 junto a LS 205 en la variante 209 de la sala 58. Se ensayan los dos resultados de la consulta de Var[93]. Se conservan el salto de selección, la escritura de Var[163], el planificador y las órdenes de inicio. Se sustituyen la consulta al dispositivo, las paradas y el dibujo por marcas de tiempo verificadas contra sus operandos en disco. La ranura del guion principal precede a la de LS 205.

| Paso desde la orden | Resultado |
| --- | --- |
| 0 | Cortar el tema y los efectos 35 a 37. Mostrar 661 y pedir 35. |
| 18 | Restaurar 662 y repetir 35. |
| 21 | Iniciar 36. |
| 63 | Detener 36 en 003D de LS 205. |
| 66 | Al detectar el fin de LS 205, cambiar 502 y pedir 37. |
| 84 | Reiniciar 114 si se estaba siguiendo al tendero con música o 109 en otro caso. |

La versión anterior repetía 35 en 15, iniciaba 36 en 16 y lo sustituía por 37 en 56. Recuperaba la música en 71 y cambiaba el puente en 110. [La prueba nativa](../tests/pueblo.cpp) comprueba los 85 estados de apertura y cierre manuales y de las dos aperturas del tendero, con y sin música previa. Comprueba el bloqueo del guardado hasta concluir el movimiento y la restauración del tema, el puente y el recorrido. La prueba apaga 35 y 37 tras contar cada orden para reconocer la siguiente solicitud. Las [duraciones del controlador](fidelidad/medidas.md#efectos) se midieron aparte. El 35 dura 10 actualizaciones y el 37 dura 26. El 36 sigue activo tras 1.200 actualizaciones aisladas y en esta escena se corta por guion.

SC 64 comprueba el estado de 502 en 031D antes de la marcha a 668. El motor reanuda la orden un ciclo después del cambio de 502. La sonda no incorpora SC 64 en la misma ejecución que los dos guiones de la sala, por lo que la fase relativa de ese primer paso de marcha se comprueba solo en el motor.

## Alcance y controles

SC 64 y LS 201–202 de 34 se comprueban en el [ensayo de tienda y seguimiento](fidelidad/comercio.md). `Trail` en `game/rooms/seguimiento.hpp` expira en los pasos 903 o 1.803, al superar el plazo. La selección musical depende del destino y de la fase del cartel. La marca `@PACE` permite reconstruir la marcha al cargar. Una partida antigua termina el tramo en curso a su ritmo anterior. Las 443 posiciones y orientaciones cotejadas con el intérprete dan 10, 32, 185, 28, 10, 4, 7, 10, 9, 5, 40 y 103 ciclos, en el orden de la tabla. En 209 se abre el paso entre las dos órdenes, sin contabilizar la animación del cartel. Al abrir el mapa de baile en 34 se detiene el tema del tendero al cargar 63, como indica EX. La [prueba del motor](../tests/ruta_comercio.hpp) distingue la primera lectura y las posteriores en 34 y 35.

EN 58 activa el bit 539 y EX lo borra. SC 64 comprueba el bit en 0301. La sala 209 tiene su propia rama para el cartel. En las demás salidas del bosque, si el tendero termina de espaldas, SC 64 combina las acciones 2 y 6 durante cuatro cesiones. La acción 6 de espaldas del traje 28 usa la capa 6, con imágenes 101 a 104. El motor las distribuye en doce pasos, como se midió en 033F–0343. La marca opcional `@BACK` guarda el paso del gesto. Al cargar se comprueba que la ruta ha terminado exactamente en la salida de espaldas.

Ejecutar `python research/seguimiento.py` para cotejar las doce ramas con los listados y las salas, orígenes y salidas con la tabla de C++. `python research/temas.py --check` comprueba la partitura, el bucle, el inicio directo y los cinco cortes directos.

## Visita a Carla

En la sala 61, EN comprueba dos veces si corre SC 64. La primera sirve para cargar SC 121 y la segunda lo inicia en 007C. No exige conversación previa con la maestra ni comprueba en qué etapa está el tendero. LS 201 coloca a Carla en (384,75), con traje 25 y tinta 10. Si no está en marcha SC 58 ni SC 61, arranca LS 200. Este bucle ordena 249, 250, 248 y 251 al actor 5, con una espera de un ciclo tras cada orden. En el exterior, carla.hpp recorre derecha, frente, izquierda y espalda.

SC 121 comienza cortando la partitura de seguimiento. El protagonista camina a (202,137) mientras la cámara se centra en 304. Tras esperar a ambos, ejecuta la orden 246, habla y se gira con 247. Hasta que acaba SC 64, el guion vuelve a 004C. Solo después empieza la zona que se puede saltar, desde 0056 hasta 0350. Hay cinco esperas de un ciclo antes de detener LS 200 y otras dos después de la orden 244 a Carla.

### Interior y memoria

En la sala 44, Carla queda en (184,123) y el tendero en (134,123). Conservan los trajes 25 y 28 y las tintas 10 y 13. EN de 44 carga el traje 68 solo cuando está activo SC 136 y hay instalación en disco fijo. EX lo libera. La visita usa el fondo y la paleta de 44 y no requiere dicho traje. SC 17 en modo 1 guarda los verbos y detiene SC 23. Dos ciclos después empieza el saludo.

| Momento | Claves de carla.json | Páginas |
|---|---|---|
| Escondite exterior | hide | 1 |
| Saludos comunes | hello, goAway | 2 |
| Primera visita | business, excuse, true, tired, loss | 9 |
| Visitas posteriores | boy, look, love | 5 |
| Despedida común | really | 2 |

SC 121 consulta el bit 325 en 00C7 tras esperar el segundo saludo. Si estaba a cero lo activa en 00CC. Un salto antes de esa escritura deja disponible la rama inicial. La segunda visita salta a 0265 y ambas ramas confluyen en 032C. El motor guarda este recuerdo como `@VISIT`. Es independiente del bit 21 de presentación del protagonista en SC 58.

### Regreso y alcance

En 0350 ambas rutas de salida recolocan a Carla en (384,75) y al tendero en (370,75), el punto de aproximación del objeto 720. Tras volver a 61, SC 17 en modo 2 restaura los verbos. La cámara se centra en 288, vuelve LS 200 y acaba la escena. El guion espera 60 unidades, aplica las clases [150,148] al tendero, le ordena caminar a (475,83) y espera otras 60 antes de devolver la cámara al protagonista. El destino queda fuera del fondo de 464 píxeles.

En [visita.hpp](../game/rooms/visita.hpp) se emplean desplazamientos de cámara 144 y 128 para una vista de 320 píxeles. La [sonda de SC 121](comercio.py) coteja desde (78,129) los 34 ciclos de marcha al escondite (202,130). Una vez terminado el seguimiento se ve el interior en el paso 21 y comienza el saludo en el 27. Se devuelve el control antes de ambas esperas de salida. El tendero inicia la vuelta en el paso 33, la cámara queda libre en el 66 y el tendero llega en el 75. Se han contrastado los 14 ciclos de la orden sin ajuste a las áreas. El guardado espera a que acabe la salida. El motor dibuja el interior como una fase de la visita, sin cambiar la sala lógica ni gestionar la caché de trajes de 44.

`python research/carla.py --check` comprueba la secuencia del guion, las condiciones de carga de 44, los giros de LS 200, los interlocutores y las 19 páginas. Compara los textos CP850 del listado con textos.json y game/dialogues/carla.json conservando pausas, puntuación, espacios y la marca del carácter 0F.

## Atajo a casa de Carla

La primera entrada en 61 basta para descubrir el destino 994. EN detiene el tema del bosque en 0000 y quita la clase 24 de 994 en 0003, antes de consultar el seguimiento del tendero. Desde 85 o 209, fija temporalmente la cámara en 160, espera un ciclo y amplía el recorrido a 160–304. La activación del destino es independiente del duelo, del reclutamiento y de la conversación del tendero.

El motor conserva el descubrimiento en `housePath.discovered`. Al guardar usa `@HOUSE` si falta la presentación personal de Carla. Al cargar también lo deduce de estar en 61, haber hablado con Carla o recordar los saludos del tendero. `@VISIT` sigue representando exclusivamente la memoria de SC 121. El descubrimiento se aplica tanto a la selección del destino como al nombre que aparece bajo el cursor.

### Entrada desde el mapa

En game/rooms/0085.json, 994 se llama Sword Master, ocupa 16 × 16 píxeles desde (88,40) y acepta el verbo 10. Comparte con el cruce 866 la aproximación (72,87). La ruta usa el fondo y la máscara del mapa y el traje 3 de viaje. Las tres áreas son segmentos de profundidad 1 y escala 255. EN de 85 las bloquea en 0061–0069 con el valor 128.

| Área | Inicio | Fin |
|---|---|---|
| 43 | 71,86 | 75,71 |
| 44 | 75,71 | 93,66 |
| 45 | 93,66 | 92,51 |

OC 994 activa las tres áreas, fija la velocidad (2,2) y espera a que el protagonista llegue a (92,51). En 0049–0052 comprueba si SC 64 sigue activo. Solo en ese caso lo reinicia directamente en su última etapa, la sala 61. La entrada por 719 continúa hasta (13,125). En game/rooms/isla.hpp, HousePath utiliza una copia del mapa con las tres áreas habilitadas durante el recorrido automático. La navegación ordinaria mantiene el bloqueo.

### Salida y regreso al cruce

El camino 719 ocupa los 24 píxeles de la izquierda de la sala 61 en toda su altura. Su aproximación está en (−10,109). La entrada del verbo 90 termina en 0021. La entrada por defecto 255 ejecuta la salida en 0022. Si ya hay algún tripulante y todavía no se ha visto el escondrijo, se activa el bit 447 y se llama a SC 118 con destino 866 de la sala 85. Los bits 88, 89 y 76 corresponden a Meathook, Carla y Otis. SC 118 conserva el destino también al saltar la escena. La salida ordinaria carga directamente 866. Desde el tesoro, OC 727 de 64 carga el mismo cruce.

EN de 85, en la rama con el bit 453 a cero, comprueba la sala anterior en 0113 y 012D. Si venimos de 61 o 64, espera a que termine LS 203 antes de iniciar SC 24. LS 203 habilita las tres áreas y sitúa al protagonista en (92,51) desde 61 o en (82,66) desde 64. Tras un ciclo camina a (72,87) a velocidad (2,2) y vuelve a bloquear las áreas al terminar. El regreso desde el escondrijo se trata aparte porque SC 118 carga otras salas durante el interludio.

La cobertura de OC 994 y LS 203 es parcial. `python research/seguimiento.py` verifica la tabla de verbos, el acceso, las áreas, las dos ramas de regreso y la llamada al escondrijo. El control estático no mide la cadencia de la marcha ni la posición de cada fotograma.
