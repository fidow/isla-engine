# Del camarote a la bodega inferior

[Vuelo de la llave, registro de objetos y acceso a la raíz](fidelidad/finales.md#barco-fantasma-bob-y-herman). La revisión distingue las comparaciones directas de las pruebas de juego y actualiza las estimaciones históricas de esta nota.

Evidencias del hito 43. El juego distingue la visita jugable (72) de la cinemática (identificador interno 272). Las frases de alarma se alternan de forma determinista. Los tiempos y gestos son aproximados.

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
