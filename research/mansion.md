# Los caniches y el vestíbulo

[Comida, siete cuadros de transición y capas al volver al reposo](fidelidad/cierre-pueblo.md#r155) · [eventos de los robos](fidelidad/cierre-pueblo.md#r157).

LS 200 de la sala 36 coloca el traje 19 en (68,142). Con los perros despiertos, LS 202 controla cinco acciones simultáneas. Las acciones 4 a 8 ocupan respectivamente 7, 15, 11, 14 y 12 cesiones. Cada canal espera entre 20 y 40 unidades de 1/60 s antes de iniciar otro movimiento. El despachador reanuda el guion en el primer ciclo que deja el contador negativo. Los 21 intervalos posibles dan 12, 15, 18 o 21 pasos de Isla a 30 Hz.

El sufijo opcional `/D:v3` del campo de condimento del pescado guarda los dos registros de azar y las cinco parejas de espera y posición de animación. Solo se escribe en la sala 36 cuando los perros están despiertos. El lector comprueba los límites de cada acción. Se admite el formato anterior `/D` con una sola semilla y se convierte la posición de cada canal al reloj de tres pasos. Las partidas sin sufijo inicializan los cinco canales como al entrar. EX 36 retira al actor y restablece las seis zonas. El motor descarta los canales y selecciona la navegación de la siguiente sala sin modificar el mapa compartido.

## Entrega de la carne

| Paso del motor | Acción de LS 201 |
|---:|---|
| 0 | Guybrush inicia el lanzamiento con la acción 6 del traje 46. |
| 18 | La acción 7 retira la carne y deja otra ración disponible en la cocina. |
| 54 | Termina el lanzamiento. Los perros interrumpen sus movimientos y pasan a la acción 9. |
| 87 y 120 | Las acciones 10 y 11 muestran la comida. |
| 183 | La carne normal reinicia las cinco animaciones. Con el pétalo empieza la acción 13. |
| 228 | Se desbloquean las zonas 0 a 5 y la puerta. |
| 261 y 264 | Aparece el fondo del cartel y una cesión después se dibujan sus ocho rótulos. |

Al hablar con los perros despiertos, LS 204 espera a que acabe la frase de Guybrush. A continuación cada respuesta dura dos cesiones. La posición se sortea entre 54 y 114 en horizontal y entre 97 y 111 en vertical. El color es 7 para el primer resultado y 15 para los otros dos. Los sorteos usan el generador local de la mansión. Con la semilla inicial y LS 204 aislado coinciden 15 posiciones y colores. A la velocidad inicial el saludo dura 39 pasos y seis pasos por respuesta.

## Cambio de sala

En el vestíbulo, LS 202 de la sala 53 mueve cinco piezas de decorado según la cámara. EX 53 desactiva el guion de desplazamiento. El motor calcula estas piezas al dibujar el vestíbulo y las excluye del retrato y de las otras salas.

[El contraste del vestíbulo](fidelidad/pueblo.md#interrogatorios-del-vestíbulo) incluye los cuatro estados al pulsar el agujero 886, las conversaciones de LS 212 y 217, la puerta superior y los 17 tramos medidos al enfrentarse al sheriff y volver del retrato.

`python -B research/mansion.py --check` comprueba la secuencia de comida, el intervalo de los movimientos, los ladridos y ambas salidas contra los discos. También coteja las duraciones con el traje extraído. La prueba nativa de pueblo compara los píxeles de los perros con una partida recargada repetidamente.

[Mediciones y pruebas de regresión de esta escena](fidelidad/pueblo.md#mansión-y-caniches).
