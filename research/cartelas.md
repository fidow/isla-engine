# Cartelas narrativas

La [fuente 4](../assets/fonts/4.json) conserva el avance y los desplazamientos de cada glifo. El índice 1 del PNG toma el color de la orden de impresión. El 2 conserva el contorno negro. El carácter 15 de SC 134 se puede escribir como ™ en el diálogo editable. La narración de la travesía mantiene su tinta amarilla predeterminada.

## Excavación del tesoro

La orden `python -B research/reloj_tesoro.py build/isla-windows-x64/Release/prueba_pueblo.exe` compara [LS 200](reloj_tesoro.py) con la [escena en C++](../game/cinematics/tesoro.hpp). El ensayo prepara las fuentes 1 y 4 y mide las ocho intervenciones en A422. La última frase de Guybrush se divide en dos líneas. El espacio sustituido por el salto deja de sumar tiempo. El intérprete comprueba si el mensaje sigue activo antes de borrarlo, por lo que la continuación se produce un ciclo después de agotar el contador.

La sonda ejecuta el planificador, las esperas, las pausas y los desplazamientos de cámara originales. Sustituye el dibujo de glifos y las operaciones de escena por registros de eventos e inyecta los contadores medidos. Por separado ejecuta las dos impresiones de narrador desde 64FE hasta A309 tras preparar SC 7 para comprobar sus coordenadas y color.

| Acción | Ciclo desde la primera frase |
|---|---:|
| Comienzo de la excavación con la pala | 31 |
| Primer barrido y primera cartela | 62 y 105 |
| Regreso y frase al tocar fondo | 126 y 181 |
| Hallazgo de la camiseta y comentario sobre la talla | 232 y 252 |
| Segundo barrido a la izquierda y segunda cartela | 358 y 381 |
| Último regreso y golpe de la pala | 403 y 426 |
| Recogida de la camiseta | 443 |

Son tiempos nominales sin intervención, con incremento de tres unidades por carácter. El ciclo 426 corresponde al cambio de pose. Queda medir el inicio audible de los efectos 59 y 60 y comparar el movimiento de la pala fotograma a fotograma.

## Evidencias y límites

Las direcciones corresponden a los guiones indicados en [cobertura.csv](cobertura.csv). Las escenas anteriores usan aproximaciones a 30 pasos por segundo. La excavación convierte cada breakHere en un ciclo de tres pasos.

| Sala y bloque | Instrucciones | Aplicación |
|---|---|---|
| 38, SC 117 | 0007–00AF | Tinta 11 en (5,5) y (20,60), con límite derecho 300 sobre el río. Un paso sin texto al cambiar de fondo. |
| 38, SC 118 | 0007–00E9 | Música desde el fondo negro. La segunda leyenda va en (20,40) tras 31 pasos del río. El salto de 00DB permite pasar al camarote. |
| 43, SC 57 | 1405–142C y 1478–14A3 | Un paso negro y texto en (10,10) con tinta 15 en las dos pausas de la clase. |
| 64, LS 200 | 0051–0085 y 018F–01B4 | Tinta 10. Las dos órdenes heredan de SC 7 el centro 160 y el borde superior 8. |
| 70, SC 167 y 25, SC 168 | 0017–0070 y 0012–0046 | Quince pasos en negro y mensaje a la izquierda en (5,5), tintas 10 y 12. La espera depende de la duración del diálogo del motor. |
| 78, SC 129 | 010C–014F | Después de 30 pasos, cinco ciclos de diez visibles y uno sin texto en (160,120). |
| SC 134 | 004B–0083 | Cuatro ciclos de quince visibles y uno sin texto en (160,160). Se conservan dos pasos iniciales para cargar y presentar el mapa y el sonido en el paso 66. Falta medir el primer fotograma en DOS. |
| 95 y 96, EN y EX | 0006 y 0000 | La portada ocupa 320 × 200. Al salir se recupera la vista normal de 144 filas y la zona inferior del juego. La comprobación de salida cubre el cambio de escena, falta contrastar las transiciones visuales. |

## Pruebas

- [Pueblo](../tests/pueblo.cpp) comprueba las esperas del río, la música, Esc y la parte inferior de la portada del primer capítulo.
- [Isla](../tests/isla.cpp) comprueba los retornos, la portada del capítulo cuarto, las pausas de cada destello y el sonido de la explosión.
- [Puente](../tests/puente.py) compara las dos cartelas del gimnasio en Chromium con imágenes calculadas directamente a partir del PNG, las métricas y la paleta. Requiere la versión web servida en el puerto 8138.

Estas comprobaciones usan los recursos y los guiones recuperados. Queda comparar capturas de la ejecución original para medir las esperas, la alineación y el ajuste de líneas.
