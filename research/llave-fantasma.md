# Del camarote a la bodega inferior

[Vuelo de la llave, registro de objetos y acceso a la raíz](fidelidad/finales.md#barco-fantasma-bob-y-herman). La revisión distingue las comparaciones directas de las pruebas de juego y actualiza las estimaciones históricas de esta nota.

Evidencias del hito 43. El juego distingue la visita jugable (72) de la cinemática (identificador interno 272). La revisión del camarote reemplaza la alternancia de las alarmas por los dos sorteos de LS 201. [La ronda y la alarma](#ronda-y-alarma) indican qué tiempos, posiciones y estados se contrastaron.

[Las pruebas de los pasadizos y la escalera](fidelidad/finales.md#mensajes-del-laberinto-y-del-barco) comprueban los verbos de 760, 761 y 782, las posiciones y las tres descripciones de los pollos en la bodega.

## Sala 72

- LF_0077/RO/OC_0801 abre la puerta izquierda y, al caminar hacia ella abierta, entra en 72 por el objeto 754 con destino (249,117). LF_0072/RO/OC_0754, 0025 vuelve a 77 por 801.
- LF_0072/RO/EN, 0027 distingue la visita jugable de la escena narrativa comprobando la sala del protagonista. Se conserva el control habitual de órdenes en la variable 163 y se instala LS_0202 mientras dure la visita. Si la llave sigue allí, se coloca al actor 5 con traje 56 en (149,60). EX, 0000–000F restaura las órdenes.
- LS_0200 coloca al capitán en (121,116), traje 32. LS_0201, 0006 detecta que Guybrush cruza a x menor de 180, cancela la acción, le hace retroceder a (250,116) y elige una de cuatro frases. El capitán avanza hasta (175,116), vuelve a (121,116) y dice una de otras cuatro frases. El bucle permite intentarlo otra vez.
- LS_0202, 0000–0035 reconoce el verbo 8 sobre 800 y 759 en ambos órdenes. El primero es la brújula de LF_0059/RO/OC_0800. La ruta especial termina en (181,116), justo antes del límite de 180. La llave tiembla tres veces entre x=148 y x=150. A partir de 007A se desplaza por incrementos de (4,4) desde (148,60) hasta que x supera 182. En 0095–0098 se entrega 759 y se retira al actor 5.

### Pared del camarote al recoger la llave

En VGA, [el ensayo del original](fidelidad/sueltos.md#recogidas) ejecuta la recogida de 0095. El registro de 759 cambia de `0F` a `11` (propietario 1 y estado 1). Al copiar los estados y repintar la habitación, la copia dibuja OI 759 en (144,56). Los 256 índices del recorte coinciden con [la imagen](../assets/objects/0072-0759.png). De ellos, 225 cambian frente al fondo. Los 252 píxeles de índice 0 son opacos. La máscara conserva sus valores.

El motor retiraba al actor y dejaba el fondo inicial. Ahora [el dibujo](../game/puzzles/iman.hpp) usa el estado de posesión que ya conservaba el guardado. [La prueba nativa](../tests/isla.cpp) compara la zona antes de `pickupObject` (paso 62), al recoger (63), después de restaurar, al volver desde cubierta y tras cargar el estado anterior. [La prueba web](../tests/iman.py) contrasta el recorte RGB al adquirir la llave, cargar la partida y regresar. Ambas comprueban el motor, sin reproducir las entradas del usuario en el original.

## Salas 75 y 74

- LF_0072/RO/OC_0759, 0027–003B cambia la clase de 784 y solicita su apertura. LF_0075/RO/OC_0784, 00B6–00C4 lleva a 74 por la escalera 771 si la escotilla está abierta.
- LF_0074/RO/OC_0767, 0070 acepta 762, la jarra obtenida en la sala 73. Si el bit 316 ya está activo se rechaza repetir la acción. En otro caso LS_0201 mueve al actor 3 a (145,126), usa los gestos 8, 9 y 10 e interrumpe LS_0203. Al concluir se activa el bit 316.
- Casos cubiertos por tests/debug.cpp y tests/iman.py: entrar dos veces, intentar acercarse sin usar la brújula, comprobar ambos órdenes de combinación, guardar con la llave, volver al camarote sin que reaparezca y abrir la escotilla con la llave adquirida.

## Puerta derecha y raíz

- LF_0074/RO/OC_0766, 0074–00B0 entrega 775 al recoger manteca. OC_0775, 005D–00BE, modifica la clase de 803. LF_0077/RO/OC_0803 distingue el intento ruidoso del engrasado y enlaza 803 con 750 en 71.
- LF_0071/RO/OC_0749, 0033–0052 entrega las herramientas. La imagen de 749 representa el soporte vacío. Las herramientas visibles están integradas en el fondo. tests/iman.py contrasta la densidad de píxeles azules antes y después de la recogida.
- En LF_0075/RO/OC_0781, 015A se requieren las herramientas. La escena suspende LS_0202, ejecuta LS_0200 y abre el cajón. Mirar dentro transfiere el objeto 783. La [prueba de bodega](fidelidad/sonidos.md#r105--barco-fantasma) verifica el ritmo de los efectos 54–56, la apertura con el 2 y el tema 53. El rango del sorteo excluye 57.
- En el guardado, MAGNET conserva llave, desbloqueo, apertura, estado de la rata y manteca. BRIG conserva el primer chirrido, engrase, puerta derecha, herramientas, cajón y raíz. Un archivo anterior que no incluya estas colas permanece legible en las salas que existían entonces.

## Voces del camarote y de la cubierta

El [contraste de los mensajes](fidelidad/finales.md#mensajes-del-laberinto-y-del-barco) verifica las ocho frases de LS 201 en la sala 72 y los siete chirridos y la réplica de OC 803 en la cubierta. Se miden por separado el reloj y la tinta de la copia VGA.

## Ronda y alarma

[La sonda](ronda_fantasma.py) ejecuta el planificador de la copia VGA, incluidos los retardos, los sorteos y las condiciones de espera. Aísla las órdenes de marcha y texto, ejecuta las rutinas B81C y A422 y comunica al planificador el fin de cada orden. Las [muestras del motor](muestras_cuevas.cpp) avanzan desde el mismo estado cada tres pasos. Para reproducirlas, [compilar la sonda](fidelidad/finales.md#cómo-repetir-las-mediciones) y ejecutar `python -B research/ronda_fantasma.py build/cuevas.exe`.

| Tramo | Resultado comparado |
|---|---|
| Sala 72, LS 201, entrada en 001E | Guybrush parte de (179,116) de cara a la izquierda. Regresa a (250,116). La primera frase comienza en el paso 9. La orden del capitán se lanza en el paso 15 y recorre (121,116) a (175,116) en siete ciclos. Tras el final de las marchas y el texto hay 33 pasos de pausa. El segundo sorteo coincide con la orden de volver, que consume siete ciclos. Dos ciclos después termina la escena. El mensaje sigue visible hasta terminar su lectura. |
| Sala 72, 0033 y 0136 | Se preparan 16 pares de registros iniciales distintos. Al ejecutar los sorteos se obtienen las 16 parejas de frases. Coinciden los dos registros actualizados, el mensaje activo, las dos posiciones, las orientaciones y el estado de la escena en 1.084 muestras. En Isla los sorteos usan el mismo estado que el laberinto. |
| Sala 77, OC 803 desde 0066 | Los textos de la puerta ocupan los 81 primeros pasos. La respuesta se fija en (131,56) con la cámara a 160. El actor 6 va de (291,136) a (410,136) y de ahí a (421,113). La clase 150 permite conservar este destino al resolver AC42, aunque el suelo daría (419,115). Llega al paso 168, espera 18 y vuelve por el mismo punto intermedio. Al paso 267 termina la ronda y se activa el bit 317. Coinciden 90 muestras de texto activo, posición, orientación, estado de 802 y fin de la ronda. |
| Sala 77, LS 206 | La acción 6 dura 93 pasos y la 7 dura 27. Coinciden el número de acción y su antigüedad en 81 muestras desde 0 hasta 240. La ronda suspende este ciclo y al volver el marinero se reinicia la acción 6. |

En el motor propio, [la prueba de partida](../tests/debug.cpp) intenta guardar durante la retirada, la vuelta del capitán y la ronda. Las tres situaciones lo impiden. Al término de cada escena se carga la partida y se verifican los registros aleatorios, la ausencia de la llave en el inventario tras la alarma y el aviso de puerta chirriante sin abrirla. El píxel (444,90) corresponde a la imagen 802 en el paso 168 y vuelve al fondo en el 186. El recorrido comprueba también que se puede engrasar la puerta y pasar al calabozo después de la carga.

En [la prueba web](../tests/iman.py), el mismo punto corresponde a (284,90) de pantalla. Se coteja con el objeto 802 y después con el fondo de la sala. El valor RGB cambia de (0,0,0) a (0,4,24) mientras los verbos siguen ocultos. La prueba espera a que se vean de nuevo para aplicar la manteca y continuar hasta recuperar la raíz. Es una comprobación funcional del cambio de estado en Chromium. Los tiempos se miden en el ensayo de la copia y el motor nativo.

El cotejo de la copia comienza al ordenarse la retirada y al imprimirse el primer chirrido. No mide la fracción de ciclo entre un clic y el comienzo de esos guiones. Los trajes y el sombreado de la escena completa no se comparan aquí. Los 16 estados controlados describen las alternativas posibles sin predecir la pareja que aparecería en una partida histórica.
