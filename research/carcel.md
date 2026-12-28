# La visita del sheriff y las fugas de la cárcel

[Orden de dibujo de Otis al cruzar la mirilla](fidelidad/cierre-pueblo.md#r153) · [recuerdo de la visita del sheriff](fidelidad/cierre-pueblo.md#r189).

[Las despedidas de Otis y la lima al recargar](fidelidad/mirador.md#otis-y-la-lima).

Los listados proceden de `src/salas/DISK_0003/LE/LF_0031/RO`. Los números 120 a 123 identifican opciones del guion. Su posición en pantalla puede variar al ocultarse otros temas. `python research/carcel.py --check --comparar` verifica el recorrido y contrasta las páginas de `game/dialogues/carcel.json` con `research/textos.json`.

## Luces, celdas y salida

[El destino ante la celda y la cerradura](fidelidad/pueblo.md#callejón-y-cárcel) se cotejó con la marcha original. La prueba web del repelente comprueba la respuesta en (180,41) antes y después de restaurar la partida.

`python research/luces_carcel.py` consulta 000.LFL, DISK03.LEC y el reloj de SC 1. Comprueba los 22 objetos de LF 31, el orden de los padres y los recursos visuales de las celdas y las antorchas. Contrasta los bloques OI con los extraídos y los PNG de referencia con los del motor. También comprueba directamente en SC 67 los intervalos de las dos llamadas al sonido 47.

EN 0000, 0006 y 000C inician tres instancias de LS 207 antes de consultar los bits 76 y 134 que controlan la presencia de Otis y de la rata.

| Objetos | Posición | Tamaño |
|---|---|---|
| 424–426 | (96, 72) | 16 × 16 |
| 427–429 | (192, 72) | 8 × 16 |
| 430–432 | (288, 72) | 8 × 16 |

Cada instancia suma a su base un sorteo de 0 a 2. En 000D repite el sorteo sin ceder si el estado ya está activo. En 0013 dibuja y en 001A cede una vez. Los tres objetos de cada grupo comparten rectángulo. En la referencia local de ScummVM, `o5_drawObject` desactiva los objetos con idéntica posición y tamaño antes de activar el elegido. Los nueve empiezan a cero en 000.LFL. Así, con los estados iniciales hay tres opciones para la primera imagen y dos para la siguiente.

El motor propio reinicia los tres sorteos al entrar. El sufijo `@TORCHES` conserva la fase del reloj, tres índices y las dos palabras del generador local al guardar dentro de la cárcel. La fase avanza cada tres pasos a 30 Hz por el intervalo de seis unidades de SC 1 en 0760. Se conserva la continuidad al cargar. La sonda comprueba 96 ciclos de las tres antorchas desde un estado inicial vacío. La permanencia al volver a entrar depende de las imágenes y registros heredados de la sala anterior.

Con el bit 304, EN 0027–0041 prepara SC 67, el sonido 47, el traje 47 y, si hay disco fijo, el traje 68. EX 0000–000F solo libera los recursos de SC 67, sonido 47 y trajes 47, 23 y 68. La instrucción `unlockSound` permite liberar el recurso. Las órdenes de parada se encuentran en SC 67. EX queda sin asociación de código porque los recursos propios son estáticos.

## Cuándo aparece Fester

Entrar en la sala solo precarga el traje 23 si el bit 93 está libre (EN 0044–004E). Hace falta conversar con Otis después de darle la menta. En LS 202, las instrucciones 030D–0393 ofrecen el tema 122 si Guybrush carece del quitagrapas 892 y aún no ha gastado la pregunta. La primera incursión en la mansión entrega ese objeto incluso al saltar la escena de LS 210 de la sala 53.

Elegir el tema activa el bit 93 en 0BA8. Si el protagonista ya conoce al sheriff (bit 481), critica a Shinetop, Otis replica y el guion salta a 0D98. Si no lo conoce, pregunta por él y escucha la advertencia de Otis. El menú siguiente tiene cuatro salidas.

| Opción | Clave | Resultado en LS 202 |
|---|---|---|
| 120 | festerWhat | Pasa a 0D98. |
| 121 | festerWhy | Salta a 0D98 desde 0F6B. |
| 122 | festerJail | Otis lo niega en 0F78 y continúa en 0D98. |
| 123 | festerBye | Activa el bit 379, pide un abogado y sale por 19E9. Fester no aparece. |

En 0D98 y 0D9D se activan los bits 481 y 478. El primero impide la llamada desde la calle alta (34 EN) y el encuentro inicial del callejón (32 EN). El segundo evita que Otis se presente al escapar (31 LS 208). Preguntar por su nombre también marca 478 y además renombra el objeto 418 en 05D5. La despedida anticipada deja ambos bits como estaban y consume la pregunta. No se ha localizado otra lectura literal del bit 379.

Desde ISLA 23 el campo del pacto admite el sufijo `:1` si intervino el sheriff y `:2` si Otis pidió un abogado. Ambos restauran `askedSheriff`. Solo el primero restaura `introducedBySheriff`. Así, si el jugador se despidió sin preguntar el nombre de Otis, el preso todavía puede presentarse al escapar. Sin sufijo la pregunta sigue disponible mientras el jugador no tenga el quitagrapas.

## Entrada y conversación

[La comparación de marcha](fidelidad/pueblo.md#callejón-y-cárcel) ejecuta la colocación inicial y los cuatro tramos con las zonas BX y la tabla SA de la sala 31. El corredor proyecta al sheriff en (288,117) y utiliza el plano 1. El motor pasó de escala fija a las escalas verificadas en los 46 ciclos.

Mientras Otis termina su acusación, LS 202 coloca al actor 9 con traje 23 y color de voz 12 en (289,116). Tras tres pausas camina a (262,120), gira con la orden 244 e interrumpe a Otis. Guybrush recibe la orden 245. En 0F37–0F4C se oculta la capa 419, Otis recupera las animaciones 4 y 5 y camina a (15,118). Fester se acerca a 50 unidades del protagonista. En 0F5E se encadena LS 209.

El salto inicial de LS 209 va a 009F y conserva el menú. Las cuatro respuestas desembocan en el aviso de 04A0.

| Opción | Clave | Respuesta | Disculpa en 0493 |
|---|---|---|---|
| 120 | innocentOtis | El sheriff reivindica su autoridad. | Sí |
| 121 | smellsOtis | Otis camina a (45,125) y contesta antes que el sheriff. | Sí |
| 122 | privateOtis | El sheriff amenaza con encerrar a Guybrush. | Sí |
| 123 | lateOtis | El sheriff reprocha que evite a la ley y salta a 04A0. | No |

En 050E Fester vuelve a (262,120), gira y espera dos ciclos (seis pasos) para la última advertencia. Camina hasta la puerta 413, cuyo punto de acceso es (294,116), antes de salir de la sala. Otis vuelve a (54,125), gira, recupera la capa 419 y la pose 10, espera tres ciclos (nueve pasos) y habla con las animaciones 12 y 13. Tras las dos intervenciones finales, LS 209 restaura los controles y reinicia el paseo de LS 200 en 0647.

## Alcance del contraste

Las 15 entradas de LS 202 corresponden a los índices 7, 8, 32, 33 y 35–45. Las 15 de LS 209 corresponden a 0 y 2–15. Los índices empiezan en cero. Las dos páginas en blanco se conservan en la extracción. La comparación permite omitir el signo ™ de la primera página de `wicked` y `watching`, que corresponde al byte 0x0F.

En el motor, `Prison::advanceVisit` coordina mensajes y trayectos. El acercamiento a Guybrush usa su abscisa más 50 y su misma altura. La orientación, los gestos y la sincronización entre voces y movimiento requieren cotejo en ejecución. Ambos guiones tienen cobertura parcial.

## El paseo de la rata y el repelente

Mientras el bit 134 siga libre, EN inicia LS 205. El actor 2 usa el traje 42 a escala 255. Se activan las clases 22 y 21 mediante 150 y 149, se coloca la rata en (126,112), se ordena la animación 248 y se inicia LS 204.

En cada vuelta LS 204 elige entre (126,112), (150,112) y (166,112). Espera la llegada, hace una pausa, elige 248 o 249 y vuelve a esperar. Cada pausa se calcula por separado con 25 más un valor aleatorio de 0 a 125. Las cantidades son unidades de demora del guion.

OC 889 de la mansión invierte los operandos de usar en 0039. Usar el repelente con la celda 415 llega a 0069 de OC 415 y consulta si LS 204 está activo. La primera vez llama a LS 206. Este guion detiene el paseo, pone la animación de marcha 6 con velocidad (10,2) y envía la rata a (126,112) sin esperar su llegada. Conserva el repelente y deja libre el bit 134. Al repetir aparece la respuesta de 007F. Al volver a entrar en la cárcel se reinicia el paseo si la rata sigue presa.

Abrir o mirar la cerradura 417 equivale a abrir la celda 415. En cambio, usar un objeto sobre 417 llama a OC 414, verbo 8. Por ese camino el repelente no inicia LS 206. El grog sí admite ambos blancos porque SC 66 convierte 415 y 417 en el mismo destino antes de encadenar SC 67.

## La puerta y sus capas

Los 22 bloques OC de la sala empiezan en 0x1ED08 de DISK03.LEC una vez aplicado XOR 0x69. Los padres 11 y 12 son posiciones contadas desde uno en esa secuencia. Corresponden a 414 (0x1EEFC) y 415 (0x1EFD4). La ficha JSON está ordenada por identificador y no sirve para resolver esos índices. El bit alto del byte 10 distingue la fase de puerta abierta. El byte 12 contiene el padre.

| Puerta | Cerradura | Capa corroída con puerta cerrada | Capa corroída con puerta abierta |
|---|---|---|---|
| 414, Otis | 416 | 420 en (72,88) | 421 en (56,96) |
| 415, rata | 417 | 422 en (168,88) | 423 en (160,96) |

El directorio 0O de `000.LFL` contiene las máscaras iniciales de clases. Los objetos 414–417 empiezan con 0x004800 (clases 12 y 15), el preso 418 con 0x001830 (5, 6, 12 y 13) y el pastel 893 con 0x800020 (6 y 24). En estos guiones, el bit alto del operando de clase señala presencia al consultar o activación al escribir. Por ejemplo, 140 equivale a 128 + 12. Las entradas 1 y 9 de OC 415 comprueban 140 y dicen que la puerta está cerrada con llave si la clase 12 está presente. Al verter el grog, `setClass(415,[12])` retira esa clase. Al cerrar, el estado vuelve a cero, pero la puerta ahora aparece soldada. La propia menta de LS 203 retira la clase 6 de 418 en 00C6.

### SC 67 al elegir la segunda celda

| Tramo hexadecimal | Secuencia original |
|---|---|
| 0000–0068 | Rechaza la jarra inservible (sin clase 12) o vacía (sin clase 18) antes de elegir celda. |
| 0308–0356 | Detiene LS 204, marca el bit 134 y sitúa al protagonista en (194,120). Tras una demora de 18 usa traje 47 y poses 6 y 7. La rata va a (126,112). Otis vuelve a la mirilla 419. |
| 035A–038D | Para SC 65, retira la jarra y quita la clase 12 de 415 y 417. Tras cinco cesiones suena el efecto 47 durante quince cesiones. Activa 422. |
| 0391–03AC | Tras una demora de 60 restaura el traje 1, abre 415, lanza el efecto 2 y activa 423. La rata pierde la clase 22 y camina a (173,125). |
| 03B2–03E9 | Ordena 249 a la rata y le quita la clase 21. SC 26 cierra 415 y reproduce el efecto 3. Dos demoras de 60 rodean la orden 244. Con marcha 6 sale por 413 y pasa a la sala 0. |
| 03EA–04C5 | Si Otis sigue preso, hace dos comentarios y reanuda el paseo de LS 200. Con el bit 76 activo termina directamente. |

`python research/grog.py --check --comparar` verifica los operandos, el orden de objetos y los diálogos de las jarras y las fugas. El mismo libro de diálogos contiene otras entradas del cocinero y la calle baja que quedan fuera de esta comparación.

### Alcance del motor

En `game/rooms/carcel.hpp`, `patrol` y `repel` gestionan el paseo y la retirada. La marca opcional `SPRAY` conserva la retirada al cargar una partida de la cárcel mientras la rata sigue presa. Volver a entrar desde otra sala reinicia el paseo. La selección de destinos usa un generador local. Los retardos de LS 204, de 25 a 150 unidades, vencen después de dividir por seis, truncar y añadir un ciclo. Cada ciclo ocupa tres pasos del motor.

`advanceRat` muestra 422 tras la corrosión, cambia a 415 y 423 mientras la rata cruza la puerta y recupera 422 al cerrar. Reproduce los efectos 47, 2 y 3. El motor decide el resultado al aceptar el grog y retira la jarra al verterlo. La [comparación de la cárcel](fidelidad/pueblo.md#callejón-y-cárcel) confirma el arranque simultáneo en 0337 y 033F, las dos esperas de once ciclos, los tres ciclos del giro y las dos velocidades de salida. Incluye la marcha de Otis, sus giros en ambas despedidas y el alcance de la medición por actor.

### Intervalo de corrosión de SC 67

Los índices de padre 11 y 12 de la tabla OC corresponden a las celdas 414 y 415. Cada celda tiene una cerradura, 416 o 417, y dos imágenes de corrosión según esté cerrada o abierta. La mirilla 419 carece de padre.

| Celda | Vertido | Cinco cesiones | Inicio de 47 | Quince cesiones | Parada de 47 | Capa cerrada y abierta |
|---|---|---|---|---|---|---|
| Otis | 00F4 | 0130–0134 | 0135 | 0137–0145 | 0146 | 420 y 421 |
| Rata | 0356 | 0375–0379 | 037A | 037C–038A | 038B | 422 y 423 |

Tomando la pose 7 del vertido como paso cero y tres pasos por cesión, el sonido comienza en el paso 15 y se detiene en el 60. El intervalo programado dura 45 pasos, 1,5 segundos a 30 Hz. Inmediatamente se activa 420 o 422. Esta cuenta mide las órdenes, sin garantizar la duración audible. Tras la parada en la celda de la rata hay una demora de 60 unidades antes de abrir, equivalente a otros 33 pasos en el motor propio.

## Dar o usar la jarra

SC 22 de la sala 10 asigna el verbo 3 a Dar (008D) y el 8 a Usar (009E). Los dos caminos llegan a SC 67 con destino 414. Solo uno escribe el bit 532.

| Acción | Recorrido | Efecto sobre 532 |
|---|---|---|
| Dar una jarra a Otis | SC 2 en 003F–009A comprueba que 418 admite entrega (133, clase 5) y que la distancia es como máximo 32. Invoca el verbo interno 80 del receptor. OC 418 en 009D inicia LS 203 con la jarra. | LS 203 reconoce los cinco objetos 373–377 y marca 532 en 0078 antes de encadenar SC 67 en 007D. |
| Usar una jarra con Otis, la celda o la cerradura | El verbo 8 de la jarra inicia SC 66. En 0000–002D los destinos 414, 416 y 418 se convierten en 414. | Conserva el valor anterior. |

El orden importa. Los rechazos por jarra inservible o vacía están en SC 67, después de que LS 203 haya escrito el bit. No se ha encontrado un borrado literal de 532. Por ello, dar una jarra vacía y luego usar una válida sobre la puerta permite llegar a la réplica de 015D. En `game/rooms/carcel.hpp`, `offeredMug` recuerda la entrega. La marca opcional `OFFERED` conserva el intento al guardar mientras Otis siga preso.

## La fuga de Otis

LS 201 prepara al actor 4 con traje 13, voz 14 y escala 255. El objeto 418 recibe la interacción del jugador. Las animaciones y movimientos siguientes pertenecen al actor.

| Tramo de SC 67 | Recorrido de la primera celda |
|---|---|
| 0068–00B3 | Activa el bit 76 y detiene LS 200. Guybrush va a (98,127), recibe la orden 251, se pone el traje 47 y recibe 248. Otis va a (54,125), gira con 245, aparece la capa 419 y adopta la pose 10. Dos demoras de 18 rodean el cambio a las animaciones de habla 12 y 13. |
| 00B4–0112 | Tras la pose 6 y tres ciclos, Otis pide un trago. Al terminar el mensaje hay una demora de 12. La pose 7 acompaña al vertido. Se detiene SC 65, se libera el recurso de SC 66, la jarra cambia de propietario a 0 y después a 15 y se retira la clase 12 de 414 y 416. |
| 0113–0148 | Otis exclama, desaparece 419, vuelve a las animaciones 4 y 5 y camina hacia (15,118). Al cabo de cinco cesiones empieza el efecto 47. Quince cesiones después se detiene y aparece la capa 420. |
| 014C–01A9 | Con 532 activo, demora de 30, traje 1 y «¡Uy!». Sin él, demora de 120 con el traje 47. Otis regresa a (54,125), gira con 245 y comenta lo que bebía. |
| 01AB–0202 | SC 25 exige estado 0 y ausencia de clase 6 para abrir 414 y lanzar el efecto 2. Un ciclo después, a los tres pasos de Isla, se activa 421. Otis mira al protagonista y pierde la clase 22. El objeto 418 recibe la clase 24 y pierde la 12. Al llegar a (72,136), Guybrush recibe 250 y recupera el traje 1. Otis anuncia su libertad y pierde la clase 21. SC 26 devuelve 414 de estado 1 a 0 y lanza el efecto 3 mientras sigue el mensaje. Vuelve a verse 420. |
| 0204–022F | Otis marcha a (150,136). Seis ciclos después Guybrush recibe 245. Al llegar, Otis gira con 244 y da las gracias. |

### Las dos despedidas

**Con promesa.** LS 202 activa 477 en 0FEE al aceptar el pacto. SC 67 continúa en 0238. Otis llega a (200,136), gira con 244, se burla y ríe con la orden 246. Sale por 413 mientras Guybrush avanza 30 píxeles hasta y 127. En 0290 se retira al actor 4. Tras preguntar por el trato, el protagonista espera 60 unidades, gira con 246 y concluye la escena. Esta rama no inicia una anulación.

**Sin promesa.** SC 67 encadena LS 208 en 0235. Otis se presenta únicamente si 478 está libre. La anulación de 002D permite saltar desde después de esa presentación hasta 02AA. En el recorrido normal, cinco ciclos (quince pasos) después de ofrecer ayuda, Guybrush se acerca a 25 unidades y pide tripulación. Tras una demora de 60 y la respuesta inicial, Otis se aparta hasta 45 unidades. Gira con 244, espera dos ciclos y distrae al protagonista. Guybrush mira a la izquierda (244) y Otis sale por 413. Guybrush gira a la derecha (245), espera 60, mira al frente (246) y vuelve a la derecha (245) entre sus comentarios. Ambas rutas de LS 208 limpian el mensaje y retiran a Otis en 02B0.

### Controles durante la fuga

En la ruta sin promesa, Esc permite terminar LS 208 desde la oferta de ayuda hasta el comentario del truco. Si Otis se está presentando o se ejecuta la rama con promesa, Esc avanza el diálogo en curso y conserva el resto de la secuencia.

[Prison](../game/rooms/carcel.hpp) emplea tres pasos de 30 Hz por cesión. Se comprobó que las demoras de 30, 60 y 120 unidades ocupan 18, 33 y 63 pasos. La ejecución de las dos órdenes de acercamiento de LS 208 dio (125,136) y (170,136). Se cotejaron las posiciones y orientaciones de Otis al marcharse por 413 desde ambos puntos de partida. La sincronía con los mensajes depende de cuándo se avance cada frase. [La prueba del grog](grog.py) comprueba la secuencia de instrucciones, los intervalos del efecto 47 y las llamadas a SC 25 y SC 26. Los efectos 2 y 3 de la puerta de Otis se registran en esos dos guiones generales.

[Mediciones y pruebas de regresión de esta escena](fidelidad/pueblo.md#callejón-y-cárcel).
