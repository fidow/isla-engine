# El pago del puente y la reacción del duende

En la sala 57, LS 204 (0002–009A) reconoce el objeto 378, lo retira del inventario y muestra la primera frase. El duende inicia la acción 6 del traje 20. Tras dos cesiones, Guybrush extiende el brazo con la acción 10 y lo retira dos cesiones después. Seis cesiones más tarde el duende adopta la acción 7. El paso se abre tras la segunda frase y el protagonista anda hasta el camino 636.

## Reacción después del cruce

LS 205 encadena las acciones en este orden. El motor traduce cada cesión del guion a dos pasos a 30 Hz.

| Dirección | Acción | Cesiones | Pasos |
|---|---:|---:|---:|
| 0000 | 8 | 11 | 22 |
| 000E | 9 | 12 | 24 |
| 001D | 10 | 17 | 34 |
| 0031 | 11 | 10 | 20 |
| 003E | 12 | 6 | 12 |
| 0047 | 13 | 9 | 18 |
| 0053 | 14 | 10 | 20 |

El motor aplica el último fotograma de las acciones previas antes de actualizar las capas de la acción actual. Así conserva los elementos que la nueva acción no redefine. Se usa una muestra de animación por cesión. Falta comparar la frecuencia de actualización de cada capa con una captura del original.

LS 204 espera 30 unidades, gira a Guybrush, espera 60 más y lo vuelve a orientar hacia la salida. Tres cesiones después, OC 636 devuelve al jugador al mapa en (171,135). EX retira al actor 5 y restablece los controles. El motor limita el controlador del peaje a la sala 57 y descarta su estado transitorio al salir.

## Avisos y ofertas

LS 203 sortea un valor de 0 a 3, le suma 4 y multiplica por 60. Al terminar la espera comprueba si el camino ya está abierto y si SC 55 sigue activo. El motor usa el generador del pueblo, que se guarda junto con los demás datos de Mêlée. En una conversación se omite el aviso que haya vencido. El texto se muestra durante 45 pasos del motor, una aproximación pendiente de contraste. La marca opcional `@TROLL espera aviso` solo se admite en la sala 57 antes del pago. Las partidas anteriores guardadas en el puente comienzan con cuatro segundos de espera.

LS 202 conserva el verbo Usar para el objeto 889. En 002E, OC 637 distingue el repelente y muestra la frase del duende. La interfaz permite elegir Usar, el repelente y el duende, en ese orden. Elegir Dar sigue la ruta de LS 204 y suma un intento fallido. La selección en orden inverso del guion aún queda pendiente.

## Comprobaciones

- `python -B research/puente.py --check` comprueba la entrega, las pausas y la salida con los bloques originales. Contrasta también las acciones disponibles del traje 20 y los textos extraídos del puente y del gimnasio.
- `tests/pueblo.cpp` cuenta los pasos por acción y comprueba la orientación, el bloqueo del guardado y la salida al mapa.
- `tests/puente.py` sigue en Chromium la ruta del puente al gimnasio y contrasta el inventario antes y después de pagar.
