# Mêlée, la esgrima y el circo

[Banderines](cierre-duelos.md#r57) · [viajeros y duelos](cierre-duelos.md#r87) · [carpa, pétalo e inventario](cierre-duelos.md#r103).

Las líneas corresponden a [ROADMAP en 729719a](https://github.com/fidow/isla-engine/blob/729719a/ROADMAP.md). Las direcciones de guion se expresan en hexadecimal.

- **Comparación directa** significa que se ejecutaron rutinas de la copia local en memoria con Unicorn. Las sondas cargan las instrucciones o recursos de los discos, fijan las condiciones de entrada y comparan los resultados. Se identifica cada sustitución que afecta al alcance del resultado.
- **Contraste estático** identifica secuencias y datos en los archivos. **Prueba funcional** identifica comportamientos comprobados en Isla Engine.
- Un ciclo ordinario son seis unidades de reloj y tres pasos a 30 Hz. Un mensaje termina al llegar a cero. Un retardo espera hasta bajar de cero. La medición es de ciclos del intérprete. La duración real entre imágenes depende también de la máquina y del dispositivo de salida.

## Voces de Mêlée

**Comparación directa.** [Voces](../voces_melee.py) ejecuta las órdenes de los discos, incluido el formato persistente de EN 57 y el primer plano de SC 57. A309 calcula la posición y A422 dibuja con la fuente 2, elegida por [SC 1 y SC 22](../fuentes_muelle.py). La sonda comprueba la máscara de cada página, el contador y las coordenadas. El [programa C++](../marcha_melee.cpp) lee el identificador de la frase en los recursos de Isla y dibuja con su propio trazador. Coinciden 383 páginas y dos opciones en dos colores, con 479.556 píxeles VGA en total, incluido el contorno negro.

| Caso | Páginas a velocidad 6 | Resultado |
|---|---:|---|
| Puente, SC 55 y LS 203 | 31 | EN 57 impone (160,40) tanto al aviso como a la conversación. |
| Gimnasio, SC 57 | 117 | Tras apartarse, Guybrush habla en (117,11). El instructor aparece en (136,9) y en (180,10) durante el primer plano. En clase el centro de su voz pasa por 200, 210 y 194. Las dos cartelas conservan la fuente 4. |
| Circo, LS 200 y 202, 205–207 | 105 | El saludo se sitúa en (148,58) y (219,58). Cerca del cañón las voces alternan (240,64) y (240,40). Tras el golpe pasan a (80,35) y (110,35). El [casco](../circo.md#respuesta-del-casco) incluye el salto exclusivo del menú. |
| Carla, SC 58, 61, 113, 121 y 136 | 100 | Se corrigió el uso accidental de dos páginas de la despedida al tendero en lugar de las tres de SC 58, 0742, cuando Guybrush lleva espada sin haber entrenado. La prueba [debug](../../tests/debug.cpp) recorre la rama completa. |
| Viajeros, LS 200 de la sala 49 | 19 | La [medición de SC 110](../reloj_guiones.md#comparación-de-los-duelos-con-viajeros-y-carla) confirma que la zona de la sala 49 ajusta los pies de 123 a 121. Las réplicas empiezan en y=41. |
| Rendición, SC 71 | 11 | Se probaron tres posiciones finales de Carla. SC 112 libera los guiones sin mover a los duelistas. SC 113 conserva el desplazamiento al entregar la camiseta. La prueba recorre x=184, 216 y 248, con el último centro limitado a 240. |

**Límites de esta comparación.** Se fijan los pies, la cámara, la tinta de actor y las variables de entrada. La tabla cuenta páginas por estado, incluidas las repeticiones en otras posiciones. La sonda aísla el texto, omite la búsqueda de pantalla, el aviso de región sucia y el movimiento de la boca. Mide la lectura de la página antes de añadir las esperas de la animación. Las llamadas a la máquina con texto retenido y las combinaciones de insultos se comprueban por separado. El contraste de las opciones invertidas ejecuta la selección de la fuente 3 y su vuelta a la 2, y pasa las cadenas de los verbos al trazador. Se ensayan los colores 2 y 14. La [prueba del navegador](../../tests/circo.py) verifica el panel en la escena.

**Prueba funcional del mapa.** El rótulo de SC 24 empieza a la altura de los pies o del cursor. Los viajeros lo tapaban al pasar por encima. [Isla](../../tests/isla.cpp) superpone dos actores a la etiqueta, comprueba los píxeles de Guybrush y repite la prueba con el nombre del primer pirata. Se dibuja el texto al final para conservar el efecto de la [máscara de texto](../escalado.py).

## Retrato y carta de Carla

| Línea | Resultado y evidencia |
|---|---|
| 35 · saludo, luz y regreso | **Corregido con prueba.** En SC 58 y 61 los retardos de 30 y 10 unidades ocupan 18 y 6 pasos. Tras la victoria se añade la cesión entre los dos giros antes del menú. [Ritmo](../ritmo_melee.py) mide los retardos. [Debug](../../tests/debug.cpp) recorre la primera presentación, la repetición y la visita con la camiseta, comprueba los ojos, la cámara, la respuesta a clics y la entrega del control. |
| 35 · retrato y texto | **Corregido con prueba.** [Retrato](../retrato_melee.py) ejecuta EN 62, la copia iluminada de las cuarenta franjas y la impresión VGA. Los bloques BM y OI 723 se descomprimen independientemente y se superponen en (184,40) según el estado. Luz 11, paleta ordinaria y cambios 8→4, 6→5, 2→3, 10→15 del modo 4. Coinciden **124 imágenes de 320 × 144**, 5.713.920 píxeles RGB. Hay cuatro casos sin texto y seis páginas a diez velocidades en ambas paletas. Se corrigió el centrado en (240,8), la altura de fila y el espacio sustituido por retorno. A velocidad 6 los pares duran 105/69, 90/63 y 63/63 pasos. |
| 41 · lectura y movimiento | **Corregido con prueba.** SC 136 muestra la carta veinte ciclos. [Capas](../capas_melee.py) coteja las acciones 6 y 7 del traje 68, 24 ciclos y 34 celdas. La [marcha](../marcha_melee.py) da cuatro ciclos de (184,123) a (153,118). Al salir se interrumpe el camino hacia (170,90) tras seis ciclos. [Carta](../carta_carla.py) coteja el texto, el objeto y los bits. [Pueblo](../../tests/pueblo.cpp) prueba ambas vías de reclutamiento, la lectura, el salto y la entrega del control. |
| 41 · regreso al patio | **Corregido con prueba.** Al contarle el secuestro, SC 61 activa 89 y EN 61 retira al actor 5 antes de la orden de marcha. La espera en 056F–0576 vence en el mismo ciclo. La entrega de la carta mantiene a Carla visible. Desde (376,73) tarda once ciclos en alcanzar 722 en (368,67). Desde (384,75) tarda dieciséis. La puerta permanece abierta 18 pasos y la salida se completa 33 después del cierre. Se contrastan posiciones y ramas por separado. La prueba funcional comprueba la presencia o ausencia de Carla sobre el decorado y ambos efectos. |
| 41 · sin disco duro | **Limitación documentada.** Al cambiar la variable 51, SC 136 en 0041 toma 004B o 00A3. La [nota del traje](../lector44.md) distingue la pose 10, la vuelta a 3 y la precarga de 68. Isla integra los recursos y representa la rama de instalación fija. La variante de disquete no tiene un estado jugable equivalente para comparar su lectura o las operaciones de memoria. |

## Puerta y clase de esgrima

| Línea | Resultado y evidencia |
|---|---|
| 49 · llamada | **Comparado y coincidente.** LS 200 de la sala 43 solicita cinco golpes en los ciclos 0, 2, 4, 5 y 7 y termina en el 9. [Ritmo](../ritmo_melee.py) registra el despacho sin reproducir audio. La prueba de [pueblo](../../tests/pueblo.cpp) comprueba las peticiones en los pasos 1, 7, 13, 16 y 22. |
| 49 · Cerrar desde F8 | **Corregido con prueba.** La rutina 697E devuelve 0024, 0, 0028 y 002C para los verbos 1, 2, 8 y 90 de OC 592. Con el protagonista en la puerta, SC 2 en 01F2 encadena SC 3 y llega a 010E. [Debug](../../tests/debug.cpp) prueba Cerrar y el botón secundario. Aparece «Eso no parece funcionar.» y la puerta sigue abierta. El acceso libre del depurador es propio, se ha reproducido la consulta original a partir de ese estado. |
| 91 · posición y puerta | **Corregido con prueba.** La proyección de (113,87) produce desde (136,89) las cinco posiciones (132,89), (128,89), (124,90), (120,90), (117,91). SC 57 espera 18 pasos tras abrir y dos cesiones para el giro. Al acabar la clase transcurren tres pasos con la puerta abierta y 18 entre el efecto de cierre y el mensaje final. La prueba comprueba sus dos páginas. |
| 91 · Escape | **Corregido con prueba.** Se ejecutan los destinos reales 057B→0744 y 1016→1D90 de SC 57. El primero conserva la expresión y la última frase. El segundo incluye las preguntas del granjero y del pincho, desemboca en las dos parejas iniciales y detiene los efectos de la clase. [Pueblo](../../tests/pueblo.cpp) recorre la vía completa y la omisión. **Límite.** El atajo de Isla durante la llamada exterior y el salto de páginas fuera de estos bloques son controles adicionales. No se midió una pulsación física de teclado en DOS. |
| 87 y 91 · clase y superposición de trajes | **Comparado y coincidente en las series medidas.** [Reloj de guiones](../reloj_guiones.md) contrasta veinte intercambios, nueve elecciones, diecisiete menús y el orden de las ranuras. [Ruedas](../ruedas.py) confirma 26 posiciones, nueve marcas y 210 celdas. En las combinaciones de cuerpo y espada de SC 98, 102 ciclos por traje, coinciden 408 celdas de 44 y 850 de 107. Las cartelas de SC 57 duran 54 y 60 pasos a velocidad 6. El fondo negro ocupa tres pasos por cartela. [Gimnasio](../gimnasio.md) recoge los tramos. |
| 87 y 91 · clase continua | **Limitación documentada.** El ensayo desde SC 2 sustituye las cargas por los guiones de entrada y salida. Las órdenes y los tiempos de actor, mensaje y sonido se miden por separado. El anuncio de Isla también puede terminar por el límite de 150 pasos sin dispositivo. Las trazas no establecen la duración total de una sesión interactiva ni la latencia física de audio. |

## Viajeros y duelos

| Línea | Resultado y evidencia |
|---|---|
| 87 · elección de frase | **Corregido con prueba.** SC 14 conserva las listas mientras habla Guybrush y cede dos veces antes de escribir la variable 193. [Ritmo](../ritmo_melee.py) ejecuta SC 76, SC 77 y LS 200 de la sala 49 simultáneamente con SC 14 en doce ensayos. Se impone un mensaje activo durante 0, 1, 3 o 7 ciclos y se mide el orden de los sorteos. [Pueblo](../../tests/pueblo.cpp) comprueba la selección y la animación. **Límite.** La duración de la tecla y el texto de una partida real no se capturaron en esta sonda. |
| 87 · ramas, victorias y rendición | **Comparado y coincidente en los datos contrastados.** [Duelo](../contrastar_duelos.py) comprueba 37 ataques y 21 réplicas. [Sorteo](../sorteo_duelos.py) contrasta 512 extracciones. [Viajeros](../viajeros.py) verifica nombres, diálogo y condiciones del préstamo. [Ruta](../../tests/ruta_esgrima.hpp) prueba el aprendizaje, las victorias, la entrega de la camiseta y el regreso al mapa. Se sigue practicando si quedan pocas respuestas conocidas. La condición de entrada se mantiene en tres victorias. |
| 87 · espera de viajeros | **Corregido con prueba.** LS 202 de la sala 85 en 01D3–01D7 produce 2, 7, 12, 17 o 22 ciclos con la cesión incluida. El mapa avanza las esperas en 6, 21, 36, 51 o 66 pasos. El caminante avanza una vez por ciclo. **Límite.** La marcha comparada en 85 es la del protagonista con velocidad (2,2). La ruta de cada viajero sigue calculándose entre destinos en Isla y no se ha sincronizado una partida con todos los actores y azar previos. |
| 87 y 141 · rótulo, mapa y guardado | **Corregido con prueba.** EN 85 arranca SC 24 tras una cesión y muestra el nombre tras otra. Se midieron 24 sorteos consecutivos, uno por ciclo, y 21 ciclos de visibilidad. [Isla](../../tests/isla.cpp) compara 73 estados antes y después de guardar y dar un paso. Los registros antiguos sin /C reanudan la fase de lectura sin repetir tiradas pasadas. Se comprueba también la salida al puente en (167,131). [Camino web](../../tests/camino.py) comprueba el préstamo, el duelo, el rótulo y la reanudación. La retirada de actores y el cambio musical son pruebas funcionales de EX 85. |
| 141 · salida del tendero | **Corregido con prueba.** El [informe de comercio](comercio.md) recoge la comprobación de SC 64 y 121. En las salas 218, 215 y 217 hay cuatro cesiones de retirada por escena. [Seguimiento](../seguimiento.md) documenta los recorridos y giros. |

## Claro y bosque

| Línea | Resultado y evidencia |
|---|---|
| 57 · duración de banderines | **Comparado y coincidente.** Las dos instancias de LS 200 se ejecutan juntas 180 ciclos desde los registros A943DE35 y 37A9ED27. El [ensayo](../ritmo_melee.py) compara el objeto visible y ambos registros en cada ciclo. Son 120 sorteos, primero 624 y luego 627 cuando coinciden. El orden de fotogramas es 0,1,2,1. Los intervalos son 6, 9 o 12 pasos. |
| 57 · otros guiones | **Limitación documentada.** La sonda fija ambos registros y aísla las dos ranuras. Las demás tareas locales de la sala 52 usan posición, cámara y estados. No se conoce la fase de todos los guiones globales al cargar una partida de referencia. Los banderines conservan un generador local y se guardan en @FLAGS. [Circo web](../../tests/circo.py) comprueba su reanudación. |
| 119 · marca 16 y parada | **Corregido con prueba.** [Marcha](../marcha_melee.py) compara cada posición, área y orientación con la rutina original. En 60 muestras la marca 16 de la zona 7 modifica la orientación sin cambiar las coordenadas. El límite de velocidad cambia de (8,2) a (16,8) después de la zona 7. LS 202 exige entrar en la zona 6 con X mayor que 200. Desde (430,130) hacia la carpa la acción se corta en (210,117). Hacia (184,118) conserva la zona 4 y termina en (184,116). [Isla](../../tests/isla.cpp) comprueba que la orden cancelada no se ejecuta y que la siguiente funciona. |
| 117 · luciérnagas | **Corregido con prueba.** En la sala 58 se compararon 16 órdenes a velocidades 6 a 9, 125 ciclos. El desplazamiento conserva fracciones y el destello usa el máximo de ambas distancias. Se ejecutaron seis consultas originales, incluidos los límites 40 y 41, y los 61 retardos iniciales. La prueba funcional cubre la pausa de brillo, el corte al décimo ciclo y el destello. **Límite.** El motor elige recorridos con semilla local. Se comparan trayectos con comienzos, velocidades y destinos fijados. No se deduce el recorrido espontáneo de una partida cuya semilla se desconoce. |
| 115 · excavación | **Comparado y coincidente.** Se repitieron los [ensayos de cartelas](../cartelas.md#excavación-del-tesoro). Coinciden los 25 eventos hasta la camiseta en el paso 1329, los 269 ciclos del traje 43, 360 ciclos con la zona visible y 443 instantes de Escape con 23 posiciones de cámara y 10.201 ciclos de regreso. |

En total, la sonda de marcha coteja **93 órdenes y 4.031 ciclos**. Son 2.640 en 85, 1.224 en 52, 5 en 43, 10 en 44, 27 en 61 y 125 en 58. Las salas 52 y 85 comparan también orientación y zona. Las otras cuatro miden las coordenadas. El ensayo coteja las cajas y escalas con los bloques BX y SA, inyecta la velocidad de cada tramo y mide aparte las decisiones de los guiones.

## Carpa y cacerola

| Línea | Resultado y evidencia |
|---|---|
| 103 · hermanos y selección | **Comparado y coincidente.** [Hermanos](../hermanos.py) comprueba 46.080 puntos de actorFromPos y [pueblo](../../tests/pueblo.cpp) comprueba los mismos límites. Son 1.104 puntos por destinatario y 43.872 fuera. La prueba aísla a ambos actores en la posición de entrega. |
| 103 · inventario | **Comparado en LS 200 y probado en Isla.** Se ejecutan 144 combinaciones de seis ranuras, cuatro identificadores, tres verbos y dos estados de la variable 110, más veinte combinaciones de entrega con actor inyectado. Usar 333 sin segunda selección va a 0021. Dar al actor 3 o 4 conduce al mismo sitio y se comprueba después el objeto. Se contrasta el rechazo en 0090 y la aceptación en 0039. Los ensayos propios cubren ambas columnas, el cambio de página, objetos incorrectos, uso directo, aprobación, consumo y el cobro único de 478. **Límite.** Las combinaciones reenviadas en 0128 a SC 4 se comprueban hasta ese reenvío. El controlador de la carpa conserva descripciones para los tres objetos de cocina. No se compara una respuesta genérica de cada objeto en SC 4. |
| 103 · discusión y carrera | **Corregido con prueba.** [Capas](../capas_melee.py) contrasta dos series de 21 ciclos del traje 27. Las bocas reinician su secuencia con cada frase y cambian cada tres pasos. LS 205 y 207 fijan el texto en (80,30). LS 208 coloca a los dos hermanos catorce veces en catorce unidades de reloj y restaura el intervalo 6. Isla presenta dos movimientos por paso durante siete pasos. La última posición es (212,138) y (283,138). **Límite.** Los puntos intermedios que caen dentro de un mismo paso no se muestran como imágenes independientes a 30 Hz. |
| 103 · disparo y caída | **Corregido con prueba.** Se ejecuta LS 203 de 0031 a 00CB con las órdenes de vídeo aisladas. Son 56 ciclos, 168 pasos. El disparo empieza en el ciclo 29, la salida en el 34 y las trece alturas de caída, de 51 a 105, en el 42. Las pruebas nativas comprueban la trayectoria, las peticiones de los efectos 61 y 62, la retirada de 333 y las cinco cesiones antes de la siguiente frase. |
| 121 · eco y cacerola | **Corregido con prueba.** En LS 202, con cámara 112, la primera voz queda en (215,41) y la segunda en (160,8). Entre ambas hay cuatro cesiones. Se comprueba el dibujo del texto en Isla. El traje 40 muestra las celdas 0–4 en cinco ciclos, mantiene la última durante seis más antes de la aprobación y recorre 4–0 al quitarse el casco. La [prueba web](../../tests/circo.py) contrasta la postura aprobada y el aterrizaje con el atlas. |
| 121 · LS 210 | **Limitación documentada.** No aparece ninguna llamada literal en la sala 51. SC 99 en 0073 sí contiene una llamada a 210 después de cargar la sala 25, ajena a la carpa. Los guiones que asignan los verbos de esta carpa usan 209 y 200. La [nota del circo](../circo.md) distingue la secuencia corta y la larga. Una llamada calculada no se puede descartar con la búsqueda literal. Se prueba el gesto corto por separado, sin añadir una ruta de juego sin evidencia. |

## Reproducción

La comparación de capas comprueba previamente que los trajes proceden de DISK04 y DISK05. En los trajes 27, 40, 44, 68 y 107 se cotejaron 40 series, 286 ciclos y 1.392 celdas. La sonda captura las capas antes de escribir en vídeo y compara los tres pasos de Isla correspondientes a cada ciclo.

Desde la raíz, las sondas de Python necesitan la copia de referencia en `MONKEY`, los listados y trajes extraídos en `src/salas` y las dependencias de investigación, incluidas Unicorn, Pillow y Capstone. La sonda C++ usa los mismos recursos generados que el juego. En una consola para desarrolladores de Visual Studio, con los ejecutables nativos del proyecto ya compilados, se puede ejecutar lo siguiente.

```powershell
python -B tools/recursos.py build/recursos.hpp
cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /Ibuild /I. /Fo:build/marcha_melee.obj /Fe:build/marcha_melee.exe research/marcha_melee.cpp /link /STACK:8388608
python -B research/marcha_melee.py build/marcha_melee.exe
python -B research/ritmo_melee.py build/marcha_melee.exe
python -B research/capas_melee.py build/marcha_melee.exe
python -B research/retrato_melee.py build/marcha_melee.exe
python -B research/voces_melee.py build/marcha_melee.exe
python -B research/puntero.py
$pueblo = "build/isla-windows-x64/Release/prueba_pueblo.exe"
python -B research/reloj_guiones.py $pueblo
python -B research/ruedas.py $pueblo
python -B research/reloj_tesoro.py $pueblo
python -B research/pala.py $pueblo
python -B research/agujero.py $pueblo
python -B research/saltos_tesoro.py $pueblo
python -B research/retrato_carla.py
python -B research/carta_carla.py
python -B research/gimnasio.py
python -B research/contrastar_duelos.py
python -B research/duelos.py --check
python -B research/sorteo_duelos.py
python -B research/viajeros.py
python -B research/bosque.py --check
python -B research/claro.py
python -B research/circo.py --check
python -B research/hermanos.py
python -B research/seguimiento.py
rg 'startScript\(210|VERB_SCRIPT\s*=\s*210' src/salas -g '*.sc'
```

Las [pruebas de isla](../../tests/isla.cpp), [pueblo](../../tests/pueblo.cpp) y [debug](../../tests/debug.cpp) funcionan sin los discos. Con la web en `http://127.0.0.1:8138/` y Chromium de Playwright instalado, estas pruebas dejan las capturas locales en `build/`.

```powershell
python -B tests/mapa.py
python -B tests/atajo.py
python -B tests/camino.py
python -B tests/carta_carla.py
python -B tests/fester.py
python -B tests/puerta_gimnasio.py
python -B tests/primer_plano.py
python -B tests/puente.py
python -B tests/circo.py
```
