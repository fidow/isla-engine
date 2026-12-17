# Los caniches y el vestíbulo

LS 200 de la sala 36 coloca el traje 19 en (68,142). Con los perros despiertos, LS 202 controla cinco acciones simultáneas. Las acciones 4 a 8 ocupan respectivamente 7, 15, 11, 14 y 12 cesiones. Cada canal espera entre 20 y 40 unidades de 1/60 s antes de iniciar otro movimiento. El motor redondea las esperas impares hacia arriba al paso de 30 Hz más cercano.

El sufijo opcional `/D` del campo de condimento del pescado guarda la semilla y las cinco parejas de espera y posición de animación. Solo se escribe en la sala 36 cuando los perros están despiertos. El lector comprueba los límites de cada acción. Si una partida antigua no contiene el sufijo, los cinco canales se inicializan como al entrar. EX 36 retira al actor y restablece las seis zonas. El motor descarta los canales y selecciona la navegación de la siguiente sala sin modificar el mapa compartido.

## Entrega de la carne

| Paso del motor | Acción de LS 201 |
|---:|---|
| 0 | Guybrush inicia el lanzamiento con la acción 6 del traje 46. |
| 12 | La acción 7 retira la carne y deja otra ración disponible en la cocina. |
| 36 | Termina el lanzamiento. Los perros interrumpen sus movimientos y pasan a la acción 9. |
| 66 y 96 | Las acciones 10 y 11 muestran la comida. |
| 156 | La carne normal reinicia las cinco animaciones. Con el pétalo empieza la acción 13. |
| 186 | Se desbloquean las zonas 0 a 5 y la puerta. |
| 216 y 218 | Aparece el fondo del cartel y una cesión después se dibujan sus ocho rótulos. |

Al hablar con los perros despiertos, LS 204 espera a que acabe la frase de Guybrush. A continuación cada respuesta dura dos cesiones. La posición se sortea entre 54 y 114 en horizontal y entre 97 y 111 en vertical. El color es 7 para el primer resultado y 15 para los otros dos. Los sorteos usan el generador local de la mansión. Falta comparar la secuencia exacta de sorteos y los tiempos de lectura en DOS.

## Cambio de sala

En el vestíbulo, LS 202 de la sala 53 mueve cinco piezas de decorado según la cámara. EX 53 desactiva el guion de desplazamiento. El motor calcula estas piezas al dibujar el vestíbulo y las excluye del retrato y de las otras salas.

`python -B research/mansion.py --check` comprueba la secuencia de comida, el intervalo de los movimientos, los ladridos y ambas salidas contra los discos. También coteja las duraciones con el traje extraído. La prueba nativa de pueblo compara los píxeles de los perros con una partida recargada repetidamente.
