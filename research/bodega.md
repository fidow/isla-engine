# Bodega del barco, sala 8

Referencias de la edición VGA española en los [listados indexados](cobertura.csv). Las posiciones se expresan en coordenadas del juego.

| Bloque | Evidencia | Implementación |
| --- | --- | --- |
| LS 200 | 0000, 0053 y 00A6 dibujan las parejas 99/102, 100/103 y 101/104. Hay una cesión por pareja y un salto al principio en 00F9. | `Supplies::draw` alterna las dos series en (248,88) y (64,112). |
| LS 200 | Para tarjeta 3, los resultados 1, 2 y 3 seleccionan respectivamente los sonidos 65, 63 y 64. | `Supplies::stepHold` usa un generador independiente para el ambiente. |
| OC 95 | Verbo por defecto 9 en 004D, recoger en 0053 y descripción con el nombre actual en 005C. | La cuerda pasa al inventario. La imagen 95 reemplaza el suelo a partir de (200,120). |
| OC 98 | Abrir en 002C, Mirar en 003D y verbo por defecto 9 en 0026. | Barriles vacíos en el extremo derecho. |
| OC 106 | Abrir en 0021 y Mirar en 0045. | Baúles oxidados delante de la escalera. |
| OC 108 | Abrir en 0039, Cerrar en 004F y Mirar en 008E, con una espera entre las dos frases. | Respuestas del vino en la página de inventario del barco. |

La [medición de LS 200](fidelidad/sonidos.md#otras-escenas) reproduce veinte solicitudes AdLib y el silencio de la tarjeta 4. Cada pareja permanece un ciclo de guion. SC 1 de la sala 10 fija `VAR_TIMER_NEXT = 6` en 0760, equivalente a tres pasos a 30 Hz. Las cesiones de 0052, 00A5 y 00F8 suman nueve pasos por vuelta. Cada fase puede lanzar cualquiera de los tres sonidos, con un sorteo nuevo y solo si `VAR_SOUNDCARD == 3`. EX se limita a terminar. La semilla y el contador son ambientales y no se serializan. Las interacciones con el vino no consumen el objeto. En 0032 OC 108 ordena usar el complemento con el vino. La sonda de órdenes comprueba el reenvío en 16 pares.

La incorporación de seis imágenes con dos planos aumenta de 532 a 538 las imágenes de objetos distintas compiladas y de 536 a 548 los planos asociados.

## Cuerda y condición de entrada

En la versión 0.61.16, OC 95 conserva una correspondencia parcial. La zona de 32 × 24 usa el punto de llegada (214,143). La descripción de «Mirar» toma el nombre de `holdRopeName` y lo inserta en `holdRopeLook` del diálogo del camarote. La rama «Usar» de 0070 y los cambios de nombre se describen en [el cañón del barco](canon-barco.md). La imagen añade dos planos de oclusión.

EN ajusta cuatro colores en modo de vídeo 4, arranca LS 200 en 0034 y cede una vez en 0037. El disco 5 contiene `A8 41 81 B3 00` en 0038. El operando 8141 identifica el bit 321 y el salto relativo suma B3 a 003D. En la referencia local de SCUMM, `script_v5.cpp` asigna A8 a `o5_notEqualZero`. La prueba fallida salta a 00F0, donde termina el bloque. Si el bit ya vale uno, 003D vuelve a escribir uno y 0042 imprime cuatro páginas separadas por tres esperas FF 03. Por tanto, con la marca activa se repetirían al volver a entrar.

No se ha identificado una activación en partida normal. En la referencia local, `resource.cpp` reserva `_bitVars` mediante `reallocateArray`, que usa `calloc` en `util.cpp`. La única escritura literal hallada es la de 003D. Las otras coincidencias de los bytes 41 81 corresponden a llamadas al guion 65 en LF 41 LS 215 y SC 66, y al final de una instrucción y comienzo de otra en LF 65 LS 202.

Se revisaron también los índices calculados. En LF 88, SC 87 borra hasta 263 + 40 y SC 80 exige un índice menor que 34 para las bases 140, 181 y 263. SC 77 y SC 79 limitan las bases 181 y 222 a índices menores que 34 y 17 respectivamente. Incluso la rama de SC 1 en 0D4F solo llega a 222 + 40. Las bases menores corresponden a opciones de Stan y a las pruebas, y las series desde 384 usan índices de menús y notas. La sonda de EN 8 encuentra el bit a cero en la imagen original y comprueba también la rama activa forzando el bit en memoria. F8 permite comprobar el comentario de forma explícita.

## Comprobación

`python -B research/bodega.py` lee los discos de `MONKEY`, coteja la entrada con el listado de LF 8 y las cuatro páginas de `holdSmell` en `game/dialogues/camarote.json`, comprueba las coincidencias de 8141 y detecta nuevas combinaciones de base e índice en las asignaciones de los listados. También contrasta las tres fases de LS 200, los rectángulos de los seis objetos y la temporización de SC 1. Los límites de los índices calculados se revisaron manualmente.

[Bit 321 en memoria, trece entradas del índice de respuestas y uso del vino](fidelidad/mar.md#r169-bodega-y-objetos-sin-imagen-visible).
