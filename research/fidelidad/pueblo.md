# Mêlée, la consulta, la cárcel y el muelle

[Otis y las rejas](cierre-pueblo.md#r153) · [transición y reposo de los caniches](cierre-pueblo.md#r155).

Las referencias R corresponden a las líneas de [ROADMAP.md](../../ROADMAP.md) en la revisión `729719a`. La prueba separa las instrucciones originales, el resultado que produce el motor y las observaciones en navegador. El alcance es el de los casos de esta tabla.

| Referencia | Comprobación | Resultado |
| --- | --- | --- |
| R51 | Vertido en la cárcel y efecto 47 | [Corregido y probado](#callejón-y-cárcel). Se miden las capas del traje y las órdenes del efecto. [El informe sonoro](sonidos.md) distingue la duración audible. |
| R53 | Gesto y efecto de las dos puertas interiores | [Comparados y coincidentes](#puertas-y-consulta-vudú). Los efectos se miden en [sonido](sonidos.md). |
| R67 | Escalera, salida, paleta y variante sin disco fijo | [Corregido y probado](#cuerda-aire-y-salida-del-agua). Ambas ramas se midieron en la copia. Isla usa la de disco fijo. |
| R107 | Entrada en el retrato, frases y reanudación | [Corregido y probado](#retrato-de-la-gobernadora). Se midieron dos órdenes de ejecución del parpadeo. |
| R137 | Despedidas de Otis | [Corregidas y probadas](#callejón-y-cárcel). Se verificaron los puntos de aproximación, las distancias y las pausas de los giros. |
| R147 | Pausas, reaparición e interrupciones | [Corregidas y probadas](#puertas-y-consulta-vudú). Se ejecutaron 23 pausas y tres destinos de Escape. |
| R153 | Acercamiento del sheriff y regreso de Otis a la mirilla | [Corregidos y probados](#callejón-y-cárcel). Se compararon los 46 ciclos del sheriff con escala y profundidad de sala. |
| R155 | Capas de los caniches y ritmo de los ladridos | [Corregidos y probados](#mansión-y-caniches). Se midieron 96 ciclos de reposo y las cuatro acciones de comida. |
| R157 | Intervenciones, animaciones y llamadas de la sala 53 | [Corregidas y probadas](#interrogatorios-del-vestíbulo) las salidas de LS 212 y 217. Las dos búsquedas y los demás guiones se detallan en [el despacho](despacho.md). |
| R161 | Coordenadas de la cuerda y cadencia del aire | [Corregidas y probadas](#cuerda-aire-y-salida-del-agua). Se midieron las 14 cabeceras y los cambios de paleta y elevación. |
| R163 | Giros, superposición y voces de los paseantes | [Corregidos y probados](#fauna-y-paseantes). Se cotejaron 72 combinaciones de profundidad y 15 páginas. |
| R187 | Luces de la iglesia y música | [Corregidas y probadas](#iglesia). La comparación de la música está en [sonido](sonidos.md). |
| R189 | Encuentro inicial, gestos y estado compartido del sheriff | [Corregido y probado](#callejón-y-cárcel). Las pruebas de ambas salas incluyen reentrada y restauración. |

## Reproducción

En PowerShell para desarrolladores de Visual Studio, desde la raíz y con Python 3, Unicorn y Pillow. Solo las sondas de investigación leen los discos situados en `MONKEY/` y los listados de `src/salas/`.

```powershell
New-Item -ItemType Directory -Force build/pueblo_recursos | Out-Null
python -B tools/recursos.py build/pueblo_recursos/recursos.hpp
cl /nologo /EHsc /std:c++20 /utf-8 /bigobj /Od /I. /Ibuild/pueblo_recursos tests/pueblo.cpp /Fo:build/pueblo_qa.obj /Fe:build/pueblo_qa.exe /link /STACK:8388608
cl /nologo /EHsc /std:c++20 /utf-8 /bigobj /Od /I. /Ibuild/pueblo_recursos tests/isla.cpp /Fo:build/pueblo_isla.obj /Fe:build/pueblo_isla.exe /link /STACK:8388608
python -B research/reloj_pueblo.py --comparar build/pueblo_qa.exe
build/pueblo_qa.exe
build/pueblo_isla.exe
```

[La sonda](../reloj_pueblo.py) y [la salida de prueba de Isla](../../tests/reloj_pueblo.hpp) coinciden en **557 registros**. Al omitir `--comparar` se imprimen las filas de referencia. Para ver por separado el resultado de Isla se usa `build/pueblo_qa.exe --reloj-pueblo`.

| Registros | Qué se compara |
| ---: | --- |
| 43 | Páginas de texto. Duración, posición, tinta, número de píxeles y firma FNV de las parejas índice de color y coordenada lineal. |
| 44 | Todas las páginas de la [reserva en el arco](../arco.md#el-encargado-de-las-reservas). Incluyen 13 elecciones repetidas en voz alta. |
| 1 | Pausa antes de la respuesta al nombre en la misma conversación. |
| 21 | Llamadas de LS 203 de la calle alta. Siete frases con tres posiciones de cámara, comparando instante, centro, cantidad y firma de los píxeles VGA. |
| 6 | Instante de la última espera y duración mínima hasta que se repita la llamada en cada rama y posición. |
| 1 | Máscaras de las velas durante 24 ciclos. |
| 2 | Cambio de puerta y devolución de control al abrir y cerrar. |
| 2 | Cronología del aire y 86 alturas. |
| 92 | Capas visibles en 58 ciclos de los caniches comiendo y 34 del vertido. |
| 15 | Instante, posición y color de cada respuesta de los perros. |
| 4 | Paleta del traje del buceador. La última fila cubre cada ciclo de los destellos y el comienzo de la flotación. |
| 72 | Orden de dibujo de la sala 42 según altura, banco de peces, paseantes y cuerda. |
| 11 | Posiciones y orientación en cada ciclo de 11 tramos de marcha. |
| 4 | Tramos de marcha del sheriff en la cárcel. Posición, orientación, zona, escala y plano en los 46 ciclos. |
| 2 | Despedidas de Otis en el pasillo. Posición, orientación, zona, escala y plano en 34 ciclos. |
| 10 | Rata de la cárcel. Dos variantes de cinco tramos cada una, con 72 ciclos de posición y orientación. Al pasar al corredor también se verifican zona, escala y plano. |
| 10 | Paseo, cruce y despedidas de Otis. Posición, orientación y marca de giro en 51 ciclos. |
| 8 | Giros de Guybrush en SC 67 y LS 208. Orientación y marca de giro en 19 ciclos. |
| 17 | Marchas de la sala 53, incluidos el acceso a la salida y el regreso desde la sala 23. |
| 192 | 96 ciclos de las tres antorchas y 96 de los cinco guiones de reposo de los caniches. |

**Comparación directa.** El reloj recibe 24 pulsos por ciclo, equivalentes a 6 unidades de guion o 3 pasos de Isla a 30 Hz. Un retardo vence cuando el contador se hace negativo. Se ejecutan el reloj original en 03E8 y el despachador en 649C. La sonda coloca en memoria los guiones del disco, registra las órdenes en 6526 y evita las instrucciones ajenas a cada tramo, por ejemplo el acceso al hardware y las esperas que dependen de la entrada del jugador. Las pruebas de capas, VGA, marcha y orden de actores llaman por separado a las rutinas originales correspondientes. Un reloj regular permite medir ciclos lógicos. No determina los milisegundos de una máquina física ni el tiempo de acceso al disco.

**Plantillas para el navegador.** `speech_anchors()` mide con la marcha original el destino de OC 475 del jardín (191,132), OC 380 del jarrón (50,137), OC 415 y 417 de la cárcel (180,121) y OC 416 (90,128). Además contrasta [la tipografía de las pruebas web](../../tests/tipografia.py) con las rutinas VGA y 20 páginas de la copia en posiciones determinadas. Coinciden los 26.635 píxeles de voz y contorno, incluidos Otis, Fester, la cárcel, el callejón, la consulta vudú, la espada y el reencuentro en el muelle. Esta verificación es independiente de los 557 registros. Las pruebas web buscan la tinta en el lienzo en esos puntos durante el juego. La imagen completa y la duración de cada escena no se deducen de ese cotejo.

**Pruebas del motor.** [Pueblo](../../tests/pueblo.cpp) e [Isla](../../tests/isla.cpp) se ejecutaron también sin argumentos. Comprueban las rutas jugables, las ramas, los límites del contador y los guardados. Las pruebas web citadas usan Chromium con Playwright y el servidor de desarrollo en `http://127.0.0.1:8138/`. Sus capturas locales quedan en `build/`.

## Puertas y consulta vudú

- En OC 381 de la sala 29 y OC 401 de la 30 la apertura cambia a la pose 10 en el paso 3, modifica la puerta en el 9 y devuelve el control en el 12. El cierre tarda 6. La [puerta interior](../../game/objects/puerta.hpp) comparte la secuencia. [Puerta vudú](../puerta_vudu.md) explica los dos lados.
- LS 200 cede dos veces alrededor del centrado. Son 6 pasos de cámara y 33 de espera tras el paseo opcional. EN 35, 0157, también espera 33 al salir. [La prueba web de la puerta](../../tests/puerta_vudu.py) localiza la hoja en la posición efectiva de cámara y observó la secuencia 452 abierta, 381 abierta, 381 cerrada en (122,106), reapertura y cierre exterior.
- En [la consulta](../../game/rooms/vudu.hpp) se ajustaron las 23 pausas de LS 210. Los retardos 20, 30, 60, 120 y 180 dan 12, 18, 33, 63 y 93 pasos. Los de 036E y 0577 separan el apellido y la respuesta sobre el precio. Se usa el estado de las tres pruebas, incluso si todavía no se ha recibido la carta.
- Se ejecutaron los cuatro tramos 090C, 0BCA, 0DB0 y 12E4 colocando al padre en las ranuras 1, 2 y 3. Con el padre primero duran 25, 31, 26 y 37 ciclos. En el ascenso y el descenso los azules comienzan en 6 y 15 y duran 4 ciclos. En la desaparición el verde comienza en 26 y la vidente se oculta en 28. En la reaparición comienza en 21 y la vidente aparece en 23.
- La rutina original de Escape en 11B0 conduce de 08D2 a 0BCA, de 0DB0 a 12E4 y de 0DDF a 07BF. Se corrigió el estado final de cada salto. El primero conserva la primera visión, el segundo completa la segunda y el tercero devuelve a la vidente para la despedida breve. [Visiones](../../tests/visiones.py) y [regreso](../../tests/meathook.py) comprueban la escena, el fin del movimiento y el guardado.

**Límite.** Con el padre detrás de los hijos los mismos tramos duran 24, 29, 25 y 35 ciclos. El segundo azul puede adelantarse un ciclo. Isla utiliza el orden del padre primero. Sin una instantánea completa de las ranuras de una partida concreta no se puede atribuir a todas las rutas uno de esos órdenes. Las interrupciones se comparan por destino y resultado, sin cotejar cada imagen de una esfera interrumpida a media altura.

## Interrogatorios del vestíbulo

LS 212 sigue al segundo robo. LS 217 comienza al abrir 633 con el ídolo. Se ejecutaron las comparaciones de variables, los retardos y las rutinas de Escape y de marcha. Las órdenes que llaman a otros guiones se cotejaron por los bytes del disco y sus argumentos. Las pruebas nativas cubren las esperas que dependen de acabar una frase o de caminar.

Se ejecutó la instrucción `putActor` de LS 215, 0067, con el actor principal y el suelo del vestíbulo modificado. El destino (460,120) se proyecta en **(459,121), zona 6**. [La caída](../../game/cinematics/idolo.hpp) usaba (460,121) mientras duraban las tres primeras páginas. Se corrigió el desplazamiento de un píxel y [la prueba nativa](../../tests/pueblo.cpp) verifica la posición al ver la ventana completa y al saltarla.

**Volver al agujero.** En el verbo 10 de OC 886 faltaba el mensaje de 006F. Se ejecutaron las comparaciones de propietario y de clase con cuatro estados. La lima conduce a 003C y arranca el segundo robo. Con el pastel cerrado o sin él pero con 890, se llega a 0054. Al terminar el robo, LS 211 retira 890 y 893 tanto por la ruta normal como al abreviarlo. En ese estado OC 886 llega a 006F. Se recuperó [la respuesta](../../game/dialogues/mansion.json) y se comprobó su texto desde el disco, además de volver a pulsar el agujero en una partida guardada tras la conversación. El ídolo sigue en poder del jugador.

| Guion | Llamadas verificadas | Efecto |
| --- | --- | --- |
| 212 | 001A y 0031 a SC 25 y 26 con 888 | Apertura y cierre. Fester aparece en el ciclo 2. La primera frase comienza en el 4. |
| 212 | 02C9 y 04E1 a SC 17 con 5 y 2, 02CF a SC 32 | Suspensión y recuperación de controles y preparación del menú. |
| 212 | 08B3 a SC 116 | Tras dos cesiones se pasa al retrato. |
| 217 | 0005 y 035F a SC 17 con 5 y 2, 0068 a SC 32 | Menú de cuatro excusas antes del muelle. |
| 217 | 0014 a SC 25 con 633, 003B a SC 141 | Se abre la puerta. Tras dos cesiones y el paseo, el sheriff deforma el apellido. |

Se midieron **20 intervalos** entre LS 212, LS 217 y SC 116. Entre ellos están los dos retardos de 24 unidades antes de que Guybrush se vuelva hacia Elaine, de 15 pasos cada uno. Tras la llegada de Elaine los efectos 2 y 3 se separan por 18 pasos. Transcurren otros 18 antes de que ella lo disculpe. En el retorno desde el retrato los tres avances terminan en X igual a 335, 350 y 365. Se corrigió la posición al devolver el control en la salida normal, que se quedaba en 335.

Los **17 tramos** se repiten con la zona 15 bloqueada y cada posición de entrada proyectada por la copia. Las posiciones y orientaciones coinciden en los 166 ciclos. Las siete marchas del sheriff en LS 212 ocupan 15, 15, 14, 4, 3, 4 y 18 ciclos. Las de Guybrush, 8, 4, 4 y 4. Elaine recorre sus dos tramos en 49 y 12 ciclos. Se probaron tres marchas de dos ciclos al volver de la sala 23. La última marcha comprobada es la de LS 217 de (91,97) a (100,105), seis ciclos tras dos cesiones. [El encuentro](../../game/cinematics/gobernadora.hpp) usa las zonas, escalas y planos de la sala. El ensayo nativo mide también los bordes de cámara 200 y 248 y los pasos de los efectos.

- LS 212, 03C0, muestra cuatro opciones de cinco posibles. Se probaron los cuatro valores de la variable 199 y las cinco asignaciones de la variable 272. Cuando la prueba del ídolo es desconocida, la cuarta excusa es sacarlo de paseo. Si los jefes explicaron la prueba, la cuarta excusa los culpa del robo. Se verificaron las cinco parejas de réplicas y el eco de cada excusa en el retrato.
- LS 217, 01E4, y LS 212, 047D, consumen un sorteo antes de la primera cesión y otro por ciclo sin respuesta. El ensayo retiene cuatro ciclos y entrega cada código de respuesta. En LS 217, 120 y 121 tienen réplicas propias y 122 y 123 comparten la de 02CE. La entrega de la espada es condicional. Guybrush se vuelve hacia el jugador y espera seis pasos antes de hablar.
- En LS 217 se comprobaron ocho páginas VGA a partir de 01F5, 025E, 02CE, 0302 y 0321. Sus duraciones en pasos son 51, 102, 69, 36, 147, 75, 54 y 39. Se descuentan los espacios sustituidos por cambios de línea. Con la fuente 2 se comparan 9.117 píxeles en estas ocho páginas. La prueba nativa de [la salida](../../game/cinematics/muelle.hpp) recorre las cuatro respuestas, con espada y sin ella, y comprueba el traslado a la escena de la amenaza.

**Límite.** La copia salta a 026F y 0886 en LS 212 y a 032C en LS 217. El atajo de Isla conserva la posibilidad de abrir directamente el menú o el primer plano. Al abreviar la persecución omite la invitación final a explicarse. La prueba verifica el estado de llegada y las salidas naturales, sin atribuir tiempos originales a esos atajos. Las marchas se comparan por tramos, con las posiciones y órdenes del guion. El momento exacto al avanzar manualmente cada mensaje puede alterar el solapamiento de dos trayectos.

## Retrato de la gobernadora

La entrada de SC 116 en 0038–003A ocupa 6 pasos. En 0061, 01B5, 0313, 051F, 057F, 05D0 y 0743 el hijo LS 200 dibuja cuatro estados en los ciclos 1–4 y termina en el 10. El padre anterior a su hijo retoma la conversación en el 11. Se ajustaron los 33 pasos del parpadeo, los 36 de la sonrisa y los 6 de relajación. Cuando el hijo ya se ha ejecutado antes que el padre en ese ciclo, la reanudación es a los 30 pasos. Esta variante depende del orden de ranuras descrito arriba.

Se ejecutó el trazador VGA con la fuente 2 y las 20 páginas de Elaine en el retrato, incluidas las cinco explicaciones. [El diálogo de Isla](../../game/cinematics/gobernadora.hpp) calcula las líneas desde (80,8) y descuenta los espacios convertidos en saltos. La primera página se divide en filas de 18 y 7 caracteres y dura 69 pasos. La siguiente, con filas de 24 y 11 caracteres, dura 84. Las 20 firmas coinciden en 30.572 píxeles de texto y contorno. [La prueba web](../../tests/gobernadora.py) ejercita las cinco excusas y el regreso al vestíbulo. Las respuestas elegidas por el jugador y la transición completa desde la sala anterior se comprobaron en el motor. La comparación VGA empieza en la sala 23 y no incluye la latencia de carga de la imagen.

## Mansión y caniches

Los cambios de [LS 201](../mansion.md) se producen en los pasos 18, 54, 87, 120, 183, 228, 261 y 264. Sin condimento los cinco canales se reanudan en el 183. Con el pétalo comienza la acción 13, se desbloquea el paso en 228 y aparece el cartel. La rutina de trajes confirmó las celdas de cada capa visible durante 11 ciclos de la acción 9, 11 de la 10, 21 de la 11 y 15 de la 13. El comando de contador 7B oculta la capa mientras está activo.

**Aviso comparado.** En `dog_notice()` se ejecutan las órdenes originales de LS 201 en 00C2 y 01A8. El estado de 476 pasa a 0x1F, la rutina de dibujo 48FC genera el plano del aviso y el guion de entrada cambia a 203. Al ejecutar LS 203 en 0000, 0005 y 0009, vuelve el controlador 4, el estado baja a 0x0F y la página coincide con el fondo y sus máscaras. Antes de llamar a SC 4, en 778B, la pila conserva las tres ternas de prueba (1,110,1), (2,473,2) y (4,111,0) sin reordenar ni perder argumentos. En [pueblo](../../tests/pueblo.cpp), el clic secundario en (110,90) retira el aviso y abre la puerta en una sola acción. La captura del [navegador](../../tests/mansion.py) separa estos dos pasos con Escape.

**Sonido.** En sala 36, LS 201 y LS 203 no ordenan un efecto para la comida ni para el aviso. Los ladridos en LS 204 son impresiones de texto. El [inventario de llamadas y asignaciones](eventos.csv) se regenera o verifica con `python -B research/entradas_ad.py --check`. El contraste se limita a estas órdenes. La prueba no registra la mezcla que pueda seguir sonando al entrar en la sala.

La prueba ejecuta cinco instancias de LS 202 en paralelo con sus duraciones originales y compara las capas durante 96 ciclos. Los 21 valores posibles del retardo variable de reposo dan 4, 5, 6 o 7 ciclos. Se corrigió el reloj y se guarda el estado de los dos registros de azar, los cinco canales y sus esperas. Al leer el formato anterior con una semilla se preserva el estado visible y se convierte el contador. Ese formato no contenía el segundo registro para reconstruir los sorteos posteriores.

LS 204 espera la lectura de cinco caracteres de `Woof.` y emite 15 respuestas separadas por 6 pasos. Con los registros iniciales y el guion aislado, la primera cae en (64,108) y la última en (102,97), ambas con tinta 15. La secuencia de sorteos de una visita concreta depende también de los otros guiones activos. [Mansión web](../../tests/mansion.py) comprueba el movimiento, las respuestas, el aviso y el regreso con los perros dormidos. La animación se contrasta por índices de celda de todas las capas, sin comparar los colores de un fotograma compuesto de toda la sala.

## Callejón y cárcel

**Comparación directa.** Al ejecutar `walkActorToActor` se capturaron las metas antes y después de la proyección en la sala. Se repitieron además tramos completos con el reloj de marcha, orientaciones conocidas y escala 255.

| Guion, desplazamiento | Estado de partida | Resultado |
| --- | --- | --- |
| 32 LS 200, 02B9 | Sheriff en (150,134) y Guybrush en (200,134) | El sheriff se acerca hasta (175,134). |
| 31 LS 202, 0F47 | Sheriff en (262,120) y Guybrush en (90,128) | El sheriff se queda a 50 en (140,128). |
| 31 LS 208, 0062 | Guybrush en (98,127) y Otis en (150,136) | Guybrush va a (125,136). Se corrigió la Y anterior de 127. |
| 31 LS 208, 0182 | Otis en (150,136) y Guybrush en (125,136) | Otis se aparta hasta (170,136), a 45. |

- En [el callejón](../../game/cinematics/callejon.hpp) se ajustó la pausa de 18 pasos antes de caminar en paralelo. Se sustituye el primer destino del sheriff al acabar el avance de Guybrush. La aproximación 150→175 a velocidad (8,2) dura cuatro ciclos, el retroceso 175→125 dura siete y salir desde 125 dura dieciséis. La advertencia se produce dos ciclos después de girar y la frase final un ciclo después de volverse Guybrush.
- Antes de entrar, LS 203 de la sala 34 calcula la distancia en 0002. La sonda ejecuta esa orden con seis posiciones. En (462,112) y (762,113) la distancia a 441 es 150 y la llamada queda fuera de alcance. Con un píxel hacia el centro vale 149. El valor cero se da en (612,103). En 0434 el ejecutable copia a VAR_CAMERA_POS_X el centro de la cámara. Se corrigió el uso del borde izquierdo. Con vistas desde 368, 448 y 480, la expresión de 001D da centros de texto 233, 153 y 121 en Y=78.
- La sonda `street_calls()` ejecuta las expresiones de posición, el reloj y las esperas, inyectando la duración que devuelve A422 al dibujar las frases con la fuente 2. La llamada corta cambia en los pasos 0, 3, 6, 9 y 12 y llega al reposo en 57. La otra cambia en 0 y 45 y termina en 93. Se contrastaron 5.124 píxeles y los seis valores de `delayVariable` de 0104, desde 93 hasta 243 pasos. Se prueban las dos ramas elegidas en la sonda. Los sorteos durante una visita completa dependen del resto de los guiones.
- En [la cárcel](../../game/rooms/carcel.hpp) se ajustaron las tres cesiones al entrar, las dos de la advertencia y las cuatro que preceden a la recuperación de la mirilla. El regreso de Otis de (15,118) a (54,125) ocupa cinco ciclos con escala fija. Al girar, la mirilla aparece un ciclo después y la acción 10 dura tres ciclos antes de las acciones 12 y 13.
- El sheriff se dibujaba a escala 255 delante de la puerta. Se ejecutó `putActor` de LS 202, 0EDA, y se comprobó que la posición inicial (289,116) se proyecta en (288,117) con escala 194 y plano 1. Los cuatro trayectos de LS 202 y 209 duran 5, 18, 18 y 5 ciclos con las zonas BX y la tabla SA de la sala. En (262,120) la escala es 207. Junto al protagonista en (140,128) es 242. En ambas posiciones se aplica el plano 0. La salida por (294,116) recupera el plano 1 con escala 190. El motor reproduce los cuatro tramos completos y usa el plano al dibujar.
- En SC 67 se contrastaron capa por capa las acciones 3, 6 y 7 del traje 47. Los ciclos 0–19 del vertido llegan hasta la parada del efecto. En el 20 aún se ve la última celda de líquido y en el 21 desaparece. Se corrigió la supresión anticipada. Las dos celdas ordenan el efecto 47 en el paso 15 y lo detienen en el 60. El intervalo programado es 45 pasos. Véase [medición de efectos](medidas.md).
- Con promesa, SC 67 hace caminar a Otis por (150,136) y (200,136), deja a Guybrush en (128,127) y programa 33 pasos antes de la última vuelta. Sin promesa se ejecuta LS 208. Hay cinco ciclos antes del acercamiento, 33 pasos de reflexión, seis tras la vuelta de Otis y 33 más tres antes de la reacción final. Las dos salidas se probaron con Dar y Usar. Dar añade la exclamación y cambia la espera posterior a la corrosión de 63 a 18 pasos.

- En 01BA y 01EF, SC 67 retira las clases 22 y 21 de Otis. Se corrigió el paso por el pasillo al salir en ambas despedidas. Desde (200,136) con promesa y desde (170,136) sin ella se pasa por (212,126) y (265,119) hacia la puerta 413. La primera orientación es distinta y ambas salidas tardan 17 ciclos.
- La inicialización de LS 201 y el paseo de LS 200 dan siete ciclos desde (21,122) hasta (73,118) y otros siete al volver. Se corrigieron la dirección inicial y el avance de dos píxeles por paso. En SC 67 el cruce hasta (72,136) ocupa seis ciclos y llegar a (150,136) ocupa diez. Las órdenes 244 en 0217 y 0243 y la de LS 208 en 019F pasan por frente, izquierda e izquierda. En el tercer ciclo termina el giro. La 246 en 0254 mira al frente a partir del primero y queda inactiva en el segundo. El motor solía saltar directamente a la dirección final. Se comprobaron también ocho giros de Guybrush con la rutina de marcha. Las frases pueden comenzar mientras los actores giran.
- OC 415 y 417 apuntan a (180,119). Desde (90,128), la proyección entera original de CE06 sobre el borde entre (15,132) y (212,118) termina en (180,121). El redondeo del motor dejaba al protagonista en (180,120), y desplazaba una fila los 290 píxeles de voz de la respuesta al volver a usar el repelente. Se corrigió la proyección al caminar hacia objetos de la cárcel. Se comprueba el destino tanto ante la celda como ante la cerradura y [la prueba web](../../tests/repelente.py) exige la respuesta en (180,41) antes y después de restaurar la partida.
- En la otra celda, SC 67 ordena mover a la rata y a Otis en el mismo ciclo (0337 y 033F). Solo espera a Otis. Desde 0348 se tarda un ciclo en abrir la mirilla y otros tres en verter el grog. En LS 204 se verificaron los 126 valores de espera, de 25 a 150 unidades. Con el repelente, LS 206 cambia la velocidad horizontal de 8 a 10. Volver de (166,112) a (126,112) lleva cinco ciclos o cuatro con repelente. La apertura de 415 permite llegar a (173,125) en siete ciclos en ambos casos. Se corrigieron la velocidad, la escala fija del corredor y la ordenación por Y frente al protagonista.
- Las esperas de 03CF y 03D6 duran once ciclos cada una. La orden 244 de 03D3 tarda tres ciclos dentro de la segunda espera. Tras quitar la clase 21, `putActor` de 03C3 activa la escala de la sala. El recorrido a 413 pasa por las zonas 0, 2 y 3. La escala baja de 229 a 190 y el último plano es 1. Dura 17 ciclos sin repelente y 14 con él. Cuando Otis sigue preso, la primera réplica tras la huida se anuncia tres ciclos después de 03EF. En la prueba nativa se verifican los 21 pasos de salida de la celda, las dos esperas de 33, los 51 pasos del corredor y los nueve previos a la réplica. [Repelente](../../tests/repelente.py) y [grog](../../tests/grog.py) verifican ambas interacciones en el navegador.

**Pruebas funcionales.** `checkJailVisit` cubre las cuatro respuestas, la salida anticipada y una visita después de encontrarse en el callejón. El encuentro queda compartido mediante `encounter.met` y la marca `ALLEY`. Se verificó que el encuentro en la cárcel evita la presentación posterior y que despedirse antes conserva el encuentro pendiente. [Callejón](../../tests/callejon.py), [intercambio de Otis](../../tests/carcel.py) y [grog](../../tests/grog.py) prueban el regreso, la carga, las dos puertas y las dos despedidas en navegador.

**Límite.** El ensayo del pasillo reproduce la primera presentación del sheriff con Guybrush en (90,128). Utiliza el actor de la primera ranura para ejecutar las órdenes de movimiento del actor 9 y conserva las zonas al cambiar de tramo. La sincronía de estas acciones con la desaparición de cada frase depende del instante en que se avanza el texto. Las llamadas de la sala 34 se comparan con cámara quieta. La entrada y la espera hasta el fin del movimiento de cámara se prueban en el motor. Para la segunda celda se miden por separado el reloj, las marchas y los giros en una ranura que representa a cada actor. Las órdenes de los dos presos se emiten en el mismo ciclo. La sonda no captura una partida completa con ambos personajes ni presupone una posición fija de Otis al comenzar cada vertido.

## Cuerda, aire y salida del agua

En la sala 42 se ejecutó LS 204 en 0013 con la zona 0 cerrada, igual que hace EN en 00C6. Los **14 resultados de getActorX** se agrupan en la tabla. Y vale 128 en todos los casos. Un clic sobre suelo sin objeto sigue guardando la X del ratón.

| Objetos | X del destino de la cuerda |
| --- | ---: |
| 587–591, 944, 945 | 74 |
| 586 | 137 |
| 585, 946–950 | 184 |

- La escalera 585 tenía una aproximación de 292. Se corrigió su proyección cuando el héroe sigue atado. La prueba de marcha verifica todas las coordenadas del trayecto de (150,130) a (74,128) a velocidad (4,2) en 19 ciclos.
- El contraste estático de 0O, SC 2 en 029F–02EF y 0395, OC 586 en 002C y LS 203 en 0002–0026 demuestra que la orden de recoger el ídolo espera a que el actor llegue. Se corrigió el inicio prematuro de la liberación de la cuerda, la interrupción de los paseantes y la parada del reloj del aire. La prueba nativa cubre la cancelación, el aviso durante el trayecto y el ahogamiento a un paso de agotar el aire.
- [El reloj del aire](../../game/cinematics/aire.hpp) cambia en los pasos 14 403, 16 206, 17 109, 17 562 y 18 015. Después hay doce cambios de color separados por nueve pasos, tres pasos de pose 5 y apertura del panel en el 111. Coinciden los índices 4 y 12 de la paleta con las instrucciones originales. La primera subida y un ciclo completo de flotación coinciden en 86 muestras. Cada pulsación sobre el panel persiste 33 pasos.
- LS 203 tarda 27 pasos en levantar el ídolo y dos periodos de 18 al reponer la espada. [La escalada y la salida](../salida_agua.md) se probaron en la copia poniendo `VAR_FIXEDDISK` a 1 y a 0. En 42 LS 200, 0065–0082, la escalada dura 8 o 0 ciclos. En 83 LS 201, 0037–0073, y LS 203, 0059–0095, emerger dura 4 o 0 ciclos. Ambas rutas acaban en (245,121). [Salida web](../../tests/salida_agua.py) confirma el inventario y el regreso al muelle.

**Límite.** Isla incorpora los recursos al compilar y reproduce la variante con disco fijo. No hay un modo de intercambio de disquetes que permita ejecutar la otra rama en el motor. En la copia se varió el indicador al llegar a la bifurcación, sin simular lecturas físicas. Las muestras de color son asignaciones de paleta, sin captura de la señal analógica VGA.

## Fauna y paseantes

La [superficie y los peces](../../game/cinematics/fauna.hpp) avanzan en ciclos de tres pasos. Las acciones 3 y 4 del giro de LS 206 duran tres ciclos cada una. Los cuatro retardos variables de LS 207 duran 11, 21, 31 y 41 ciclos. Se corrigió la velocidad inicial y regular de los peces y se sustituyó el redondeo por el avance con resto de 16 bits fraccionarios.

La rutina original B83E–B8B4 y `Fall::waterOrder` coinciden en **72 composiciones**. Se combinaron tres alturas para cada pez, con y sin banco, con y sin paseantes y con y sin cuerda. En los empates interviene el número de actor. La cuerda se ordena con Y igual a 144 antes de aplicar la elevación de 15. Las imágenes de los objetos retirados se aplican antes de los personajes. [Fauna web](../../tests/fauna.py) encontró las cinco olas y cuadros de los trajes 61, 62 y 64.

[Los dos paseantes](../../game/cinematics/paseantes.hpp) entran en el paso 2703. Con las trayectorias de LS 208 llegan a 170 y 190 en 25 y 21 ciclos. La pausa de 180 unidades dura 93 pasos. Los tiempos a la velocidad inicial de las 15 páginas son `90 108 36 57 54 60 57 93 90 66 72 48 81 48 48`. Se corrigieron el centrado del texto en (160,8) y la anchura de la fuente 2. La comparación cubre 14.909 píxeles de texto y contorno. La prueba de interrupción cubre los dos lados de X igual a 30 en los pasos 20 y 21 del acercamiento.

**Límite.** LS 203 consulta LS 208 al ejecutar la recogida del ídolo. El momento exacto al compartir la pantalla con una frase del protagonista depende de la entrada, de la caminata y del mensaje activo. Se midieron las páginas separadas y las dos salidas. No se reprodujo ese solapamiento en una sesión original interactiva ni se determinó qué guion tiene prioridad si el último paso y el agotamiento del aire coinciden en el mismo ciclo. Isla da prioridad a la llegada. La velocidad de los giros y el orden de dibujo se verificaron con estados controlados. La secuencia de posiciones aleatorias durante una visita completa sigue dependiendo de la historia del generador.

## Iglesia

En [la visita temprana](../iglesia-temprana.md), LS 200 de la sala 78 ejecuta ocho sorteos por ciclo. La primera tanda es `823 834 837 821 830 832 836 837`. El valor 837 carece de imagen y conserva el estado anterior. Tras 192 órdenes coinciden las 24 máscaras de luces con el mismo estado inicial del generador. Se corrigió el ritmo a tres pasos por iteración.

Se guardan la máscara, la fase y el estado compartido de azar. Al volver a la calle, la visita persiste aunque se cierre la puerta. Se corrigió el rechazo de esas partidas antes del entrenamiento. La prueba nativa compara 36 pasos tras cargar y admite partidas sin el sufijo nuevo. [Iglesia web](../../tests/iglesia.py) comprobó carga, música y ambas salidas. La medida del tema AD 103 figura en [sonido](sonidos.md).

## Comprobaciones de los recursos

Estas órdenes cotejan la estructura de los guiones, datos y textos con la copia local. `reloj_adivina.py` ejecuta además la postura y los sorteos de los cuatro menús. Los ensayos se ejecutaron con resultado correcto.

```powershell
python -B research/carcel.py --check --comparar
python -B research/grog.py --check --comparar
python -B research/muelle.py --check --comparar
python -B research/gobernadora.py
python -B research/idolo.py --check --comparar
python -B research/iglesia.py
python -B research/luces_carcel.py
python -B research/mansion.py --check
python -B research/puerta_vudu.py
python -B research/reloj_adivina.py
python -B research/salida_agua.py
python -B research/vudu.py
```
