# Sonidos de la cocina y vuelos de la gaviota

Los guiones de la sala 41 están en `src/salas/DISK_0002/LE/LF_0041/RO`. Los desplazamientos están en hexadecimal. Los números de guion, sonido, objeto y variable son decimales. [sonidos.json](sonidos.json) registra las instrucciones que reproducen cada efecto.

## Ambiente y barril

EN inicia LS 201 en 002A. En 0000–0007 este guion termina si `VAR_SOUNDCARD` es distinto de 3. Con el valor 3 reproduce el [efecto 67](../assets/sounds/0067.json) en 0009, calcula `getRandomNr(4) * 6`, espera y vuelve a 0009. El primer sonido precede al primer sorteo.

Durante el [vertido del barril](jarron.md), LS 215 detiene LS 201 en 0009, reproduce el efecto 48 entre 000B y 0011 y vuelve a iniciar LS 201 en 0013. La pausa afecta al guion que genera las repeticiones. No hay una orden explícita de detener el sonido 67 en LS 215.

## Del tablón al vuelo

En LS 202, si el bit 100 está apagado, se dibuja el tablón 902 y se dispara el efecto 69 en 001A. La clase 134 del pescado 378 permite iniciar LS 206. Con el bit 100 activo se muestra el aviso de que el tablón está enganchado.

LS 206 cambia el pescado a la clase 6 y eleva al actor 7 en cinco pasos hasta 90. Después elige una trayectoria según la variable 271 (0036–0064). LS 212 traduce cada llamada de vuelo al [efecto 70](../assets/sounds/0070.json) en 0007 para la tarjeta 3 o al efecto 71 en 0010 para la tarjeta 0. La tabla cuenta las llamadas a LS 212, excluyendo el sonido del tablón.

| Variable 271 | Trayectoria | Llamadas | Siguiente valor si queda el pescado |
| --- | --- | --- | --- |
| 0 | LS 207 desciende en cinco pasos | 0 | 1 |
| 1 | LS 208 avanza a la derecha y aterriza | 2 | 2 |
| 2 | LS 209 realiza el vuelo largo | 5 | 3 |
| 3 | LS 209 intercala LS 210 después de la tercera llamada | 8 | 4 |
| 4 | LS 209 intercala LS 210 después de la tercera y de la quinta llamada propias | 11 | 2 |

LS 208 llama a LS 212 en 001C y 005B. LS 209 lo hace en 001B, 004C, 007A, 00B2 y 00D6. En 0098 y 00F4 comprueba si la variable supera 2 y 3 respectivamente. Tras la segunda excursión, 0108 asigna 1 a la variable. LS 206 suma uno en 0080 si el propietario del pescado sigue siendo 15. De ahí el ciclo 0, 1, 2, 3, 4, 2, 3, 4…

LS 209 introduce una pausa en 004B antes del segundo sonido. Al aterrizar, LS 208 y LS 209 ponen al ave en (252,133), activan la animación 6 y restauran la clase 134 del pescado antes de esperar seis fotogramas. El pescado deja de estar disponible desde el aterrizaje.

LS 210 toma la elevación actual en 0000. La primera excursión comienza a 76 y la segunda a 15. Sus tres tramos apuntan a las coordenadas horizontales 400, 200 y 200 y llaman a LS 212 en 0015, 003F y 0069. La altura aumenta 18, baja 30 y sube 12, por lo que el ave termina a la altura de partida.

## Si se recoge el pescado

OC 378 permite recoger el pescado mientras tiene la clase 6. En 004C–0051 activa el bit 100 y entrega el objeto. LS 206 espera al final del vuelo para comprobar el propietario en 0071. Si ha cambiado inicia LS 211 en 0088.

LS 211 usa la animación 10, espera 30 unidades y reafirma el bit 100. Alterna las órdenes 248, 250, 248, 250, 249, 251 y 249 con esperas de 20 unidades. Tras la animación 7 y siete pausas de un fotograma coloca al actor en (260,120), lo dirige a (340,95) y lo retira de la sala. Esta salida carece de llamadas a LS 212.

## Correspondencia en el motor

[Kitchen](../game/rooms/cocina.hpp) usa un generador independiente para el ambiente. Multiplica el valor de 0 a 4 por tres pasos de motor y aplica un mínimo de un paso para evitar repeticiones dentro del mismo fotograma. [Coast](../game/rooms/costa.hpp) da prioridad al tablón y a las fases de vuelo sobre el ambiente, corta el efecto 67 al verter, lo reinicia al terminar y detiene los efectos 67 y 70 al abandonar la cocina.

`flight` reproduce la elevación y el ciclo de trayectorias. La marca `flap` dispara el sonido al comienzo de cada tramo de LS 208–210. Al aterrizar, `air` vuelve a cero antes de la espera de seis pasos de `landed`. `depart` conserva la espera inicial de 15 pasos, los siete cambios de dirección separados por diez pasos y los siete pasos en la pose 7. La cobertura es parcial. Se ha seguido la rama de la tarjeta 3 y queda contrastar la cadencia con la reproducción original.
