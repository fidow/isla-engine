# Cartelas narrativas

La [fuente 4](../assets/fonts/4.json) conserva el avance y los desplazamientos de cada glifo. El índice 1 del PNG toma el color de la orden de impresión. El 2 conserva el contorno negro. El carácter 15 de SC 134 se puede escribir como ™ en el diálogo editable. La narración de la travesía mantiene su tinta amarilla predeterminada.

## Evidencias y límites

Las direcciones corresponden a los guiones indicados en [cobertura.csv](cobertura.csv). Las esperas fijas se convierten de 60 a 30 pasos por segundo. Un breakHere cede un paso del motor.

| Sala y bloque | Instrucciones | Aplicación |
|---|---|---|
| 38, SC 117 | 0007–00AF | Tinta 11 en (5,5) y (20,60), con límite derecho 300 sobre el río. Un paso sin texto al cambiar de fondo. |
| 38, SC 118 | 0007–00E9 | Música desde el fondo negro. La segunda leyenda va en (20,40) tras 31 pasos del río. El salto de 00DB permite pasar al camarote. |
| 43, SC 57 | 1405–142C y 1478–14A3 | Un paso negro y texto en (10,10) con tinta 15 en las dos pausas de la clase. |
| 64, LS 200 | 0051–0085 y 018F–01B4 | Tinta 10. Ambas órdenes omiten la posición. Se estima el centrado sobre el eje 160 con borde superior en 55. |
| 70, SC 167 y 25, SC 168 | 0017–0070 y 0012–0046 | Quince pasos en negro y mensaje a la izquierda en (5,5), tintas 10 y 12. La espera depende de la duración del diálogo del motor. |
| 78, SC 129 | 010C–014F | Después de 30 pasos, cinco ciclos de diez visibles y uno sin texto en (160,120). |
| SC 134 | 004B–0083 | Cuatro ciclos de quince visibles y uno sin texto en (160,160). Se conservan dos pasos iniciales para cargar y presentar el mapa y el sonido en el paso 66. Falta medir el primer fotograma en DOS. |
| 95 y 96, EN y EX | 0006 y 0000 | La portada ocupa 320 × 200. Al salir se recupera la vista normal de 144 filas y la zona inferior del juego. La comprobación de salida cubre el cambio de escena, falta contrastar las transiciones visuales. |

## Pruebas

- [Pueblo](../tests/pueblo.cpp) comprueba las esperas del río, la música, Esc y la parte inferior de la portada del primer capítulo.
- [Isla](../tests/isla.cpp) comprueba los retornos, la portada del capítulo cuarto, las pausas de cada destello y el sonido de la explosión.
- [Puente](../tests/puente.py) compara las dos cartelas del gimnasio en Chromium con imágenes calculadas directamente a partir del PNG, las métricas y la paleta. Requiere la versión web servida en el puerto 8138.

Estas comprobaciones usan los recursos y los guiones recuperados. Queda comparar capturas de la ejecución original para medir las esperas, la alineación y el ajuste de líneas.
