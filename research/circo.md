# El casco del circo

[Resultados reproducibles y límites de la comparación](fidelidad/duelos.md#carpa-y-cacerola).

## Qué guion se ejecuta

La entrada de la sala 51 prepara el traje 40 y los sonidos 61 y 62 si Guybrush tiene la cacerola 333. En 0072 inicia LS 207. Tras aceptar el número y afirmar que tiene casco, LS 207 instala LS 200 como controlador de verbos en 0DAC y espera el bit 103 en 0DBB.

LS 200 reúne dos acciones en 0021. Dar un objeto al hermano 3 o 4 conserva el destinatario. Usar la cacerola directamente en el inventario llega al mismo punto desde 0125. Guybrush camina hasta (243,135), mira al frente y espera dos ciclos. Si el objeto es incorrecto, responde el hermano elegido. Si es la cacerola, se usa el traje 40 con la acción 6 durante cinco ciclos, se espera un delay(30) de dieciocho pasos a 30 Hz y el hermano 4 la aprueba. La acción 7 dura cinco ciclos antes de recuperar el traje 1 y activar el bit 103.

LS 210 contiene otra comprobación de 333 y dos acciones de cinco ciclos. Omite el cambio de traje, la espera adicional y la aprobación. No se encontró ninguna llamada a LS 210 desde la sala 51 ni una asignación de ese número como controlador. El motor sigue la ruta de LS 200 en ambas acciones de inventario. La cacerola se consume en LS 203, 00CB, tras el aterrizaje.

## Selección del objeto y destinatario

En SC 4, 032B–036C, Ir a sobre una ranura termina sin seleccionar el objeto. Dar registra el primer objeto y activa la espera de destinatario en 03D5–03E1. LS 200, 0007–0021 y 00B3–00BA, comprueba el verbo, el objeto seleccionado y el actor bajo el cursor. La comparación con la cacerola llega después de la aproximación y del giro, en 0032. La alternativa de Usar se comprueba en 00E6–0125.

LS 204 da a los actores 3 y 4 la clase 133 y el mismo nombre de interfaz. Las presentaciones de LS 207 en 0704 y 0734 identifican al actor 3 como Alfredo, situado a la izquierda y con tinta 13. El actor 4 es Bill, a la derecha y con tinta 10. En la frase de la interfaz ambos conservan «Fettucini Brothers».

La carpa recibe la misma lista de ranuras que dibuja el panel. Las coordenadas de la segunda columna ya no se resuelven como si fueran objetos de cocina. El cambio de página cancela la selección. Al hacer clic en un hermano se vuelve a comprobar que el objeto esté entre los visibles. Un rechazo deja el inventario intacto. Los objetos con identificadores locales negativos, como las actas, se distinguen del valor reservado para la ausencia de selección.

En `tests/pueblo.cpp` se ejercitan las dos columnas, las actas en otra página, el pollo, los doblones, ambos hermanos y la cacerola. `tests/circo.py` compara los píxeles de la negativa sobre cada actor, muestra el casco y comprueba el saldo tras el pago y la compra del mapa. [El ensayo de la carpa](fidelidad/cierre-duelos.md#r103) cubre Mirar con los trece objetos, además del uso del pétalo sobre los dos alimentos en ambos órdenes.

## Del casco al cañón

LS 207 ordena la acción 8 durante la segunda frase de los hermanos en 0E0C y la acción 6 al caminar en 0E1F. Ambas se ejecutan con el traje normal. Tras orientar a los tres actores, 0E40–0E42 espera tres ciclos antes de las instrucciones. El bloque que comienza en 0E43 permite omitir las instrucciones y detener LS 202.

En LS 202 Guybrush se acerca a (327,121), mira a la derecha y dice «ECO». Después de terminar la frase hay cuatro pausas. El segundo «eco» se imprime sin esperar su final, de modo que puede verse durante el regreso al cañón. El guion imprime como actor 255 sin coordenadas explícitas. La rutina de texto del original deja el centro y el borde superior en (160,8). La primera voz en esa misma vista está en (215,41).

En 0ECF LS 207 solicita (318,122). CE06 trunca la proyección sobre la rampa de la caja 1 y el actor se detiene en (317,122) antes del giro al frente. Tras tres ciclos comienza LS 203. Véanse la prueba en [pueblo](../tests/pueblo.cpp) y las [cinco decisiones de la sala 51](recorrido_vga.md#carpa-del-circo).

## Respuesta del casco

LS 207 contiene dos espacios después de «idiota», FE 08 y cinco espacios antes de «creéis». El importador conserva las sangrías y representa FE 08 con un salto de línea. La primera fila ocupa 251 píxeles desde x=0 y la segunda 101, con el primer carácter visible tras 20 píxeles de sangría. B70A usa un único rectángulo de x=0 a 250 e y=153 a 168, ambos inclusive.

[El ensayo de DOS](puntero.py) resuelve el verbo 121 a través de SC 14 en 00F7 y ejecuta el ajuste de texto desde la posición horizontal 179 del protagonista. Con la fuente 2 la voz se parte entre «de» e «idiota». Los cinco espacios de sangría del menú se convierten en relleno. Se conservan los dos espacios entre «idiota» y «creéis». [La comparación de la voz](voces_melee.py) verifica dos líneas y 2.473 píxeles, incluido el contorno. El control 08 y el relleno cuentan en el reloj. El contador mide 60 unidades más 69 veces el incremento de lectura. En el nivel 6 son 267 unidades, 45 ciclos o 135 pasos del motor.

Tras el disparo, LS 207 selecciona la fuente 3 en 0F6E para las dos opciones invertidas y vuelve a la 2 en 102B. La [sonda](voces_melee.py) verifica 283 y 223 píxeles por opción con las tintas 2 y 14. El navegador comprueba también la respuesta hablada en (80,35).

La prueba de Windows compara las diez velocidades y el extremo inferior derecho. En Chromium se comprueban los colores de ambas líneas y los clics a cada lado del borde. Para volver a verificar la importación de los diálogos de las salas 51 y 52 se puede ejecutar `python research/circo.py --check`.

## Selección de los hermanos

LS 208 termina tras 14 desplazamientos. Alfredo queda en (212, 138) y Bill en (283, 138). LS 204 asigna a ambos el traje 27. Bill usa las acciones 6 y 8 en lugar de 1 y 3. LS 200 en 0013 consulta el actor bajo el puntero con coordenadas de la sala.

El [ensayo](hermanos.py) ejecuta cada serie de acciones en una ranura aislada con la máscara del destinatario y la cámara en x=64. La rutina E4C6 marca en 209A las franjas de ocho píxeles desde el extremo izquierdo hasta el derecho de cada capa. E195 a E1C1 amplía los límites verticales comunes. El ensayo omite la escritura en vídeo y reúne ambas máscaras para ejecutar 4924, llamada desde el controlador de D5. La rutina comprueba la franja, la clase y la altura del actor. Las partes transparentes también admiten clics.

Con `python research/hermanos.py` se comprueban 320 × 144 posiciones. El intervalo vertical es 93 a 138 inclusive. Alfredo ocupa las franjas 25 a 27 (x=200 a 223) y Bill las 34 a 36 (x=272 a 295). Son 1.104 puntos por hermano y 43.872 sin destinatario. Terminar de hablar conserva los límites. Esta prueba aísla a los dos destinatarios a escala completa y no cubre solapamientos con otros actores.
