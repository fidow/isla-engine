# Pantalla de la sala 90

[Inventario de los siete listados de esta pantalla retirada](fidelidad/cierre-general.md#r197).

Las referencias corresponden a la copia aportada, que contiene saludos personalizados y una salida modificada. No se pueden generalizar a otras ediciones. Las posiciones son hexadecimales y empiezan tras la cabecera de seis bytes de cada SC.

## Inicio y alcance de SC156

En `DISK_0001/LE/LF_0010/SC_0001.sc`, 06F5–06FA inicia SC156 si el modo de depuración está desactivado. La prueba de `Local[0]` llega después, en 0765. Con cero, SC1 configura 320 × 200, inicia SC152, espera su terminación y ejecuta SC149, el prólogo. Con otro valor salta a 078F y activa el bit 395. Ambas ramas restauran el controlador 4, cargan la sala 0 y vuelven a la franja de 144 píxeles (0799–07A5).

En `LF_0090/SC_0156.sc`, 0000 escribe un entero de 0 a 232 en la variable compartida 100, 0004 cede el turno y 0005 vuelve a 0000. El fin de 0008 queda fuera del bucle. No hay una llamada directa a `stopScript(156)` en los listados. El cambio de sala por sí solo no demuestra su finalización. Puede consumir sorteos incluso si se omite SC152. La búsqueda de llamadas literales no excluye una parada indirecta.

SC1 fija `VAR_TIMER_NEXT = 6` en 0760. Con la referencia de 60 unidades por segundo, cada cesión equivale aproximadamente a tres pasos de 30 Hz mientras se conserva ese ritmo. `game/cinematics/sala90.hpp` limita el sorteo periódico a la pantalla activa y utiliza su propio generador. No mantiene la variable compartida ni reproduce el estado aleatorio global de toda la partida.

## Presentación y entrada

* SC152 0000–0043 elige tintas 5, 5 y 3 en modo de vídeo 4, o 3, 11 y 1 en los demás. Selecciona la fuente 4, carga la sala 90, aplica `RoomColor(0,1)`, cede tres veces e inicia SC151. EN añade `RoomColor(5,8)` y `RoomColor(3,1)` solo en modo 4. EX termina inmediatamente.
* SC151 001E–009D oculta el cursor, inhibe la entrada e instala SC153. El salto de presentación desemboca en 009D. Los tres saludos de 002C, 0043 y 0063 están centrados en (160,92), cada uno con espera de mensaje. El aviso de 009F permanece y le sigue `delay(21)`. SC151 00CF–00DF busca primero un intervalo sin eventos y luego un valor distinto de cero. SC153 devuelve el segundo argumento para el tipo 1 y −1 en otro caso. El aviso pide Intro, pero SC153 no verifica el código de Intro.
* SC151 00E8–0189 sortea una de tres variantes para la cadena 38 y construye la 40. Las cadenas 31 a 37 contienen únicamente espacios. La 39 lleva cuatro equis en los índices 21 a 24. Los signos `^` y espacios finales pertenecen a los datos.
* SC152 0068–008C toma el temporizador 1. Si supera 100, lo divide por dos hasta bajar de 100. El valor inicial exactamente igual a 100 permanece intacto. Ejecuta un sorteo binario más que el valor resultante.
* SC150 elige dos índices de 0 a 8 y un tercero de 0 a 6. Los dos primeros seleccionan los objetos superiores 985–993 e inferiores 976–984. Las coordenadas y tamaños varían según la pieza. SC152 00A0–00BF dibuja ambas y copia una de las cadenas 31–37 en la 25. La diferencia de los valores de la tabla de SC150, ajustada por el tercer índice y reducida módulo 15, interviene en la consulta de la cadena 29 en 00CD–00EE.

## Qué texto se muestra

En esta versión 4, `FF 07` referencia una cadena directamente. Los nombres de variables que imprime el desensamblador pueden inducir a error. Sirve de contraste `convertStringMessage` de `motor/engines/scumm/string.cpp`.

| Referencia | Bytes | Función |
|---|---|---|
| SC151 0189 | FF 07 19 00 | Inserta la cadena 25 en la 40. El JSON usa `{spaces}`. |
| SC152 00BF | FF 07 28 00 | Muestra la 40 antes de pedir cifras, centrada sin posición explícita. |
| SC152 0127 | FF 07 27 00 | Muestra la 39 centrada en (160,140) sobre la franja 140–160. |
| SC152 01D2 | FF 07 26 00 | Muestra la 38 en la rama de fallo. |

Para 00BF la posición (0,5) es una aproximación. El motor de referencia inicializa (2,5) en `scumm.cpp`, recupera la posición predeterminada en `decodeParseString` y recorta el centrado negativo al borde izquierdo en `string.cpp`.

## Cierre y límites de la pantalla independiente

SC152 0111 instala SC155. Este acepta eventos de tipo 4, convierte los códigos 48–57 en cifras y traduce Retroceso a 11. SC152 0145–014C vuelve a 00F3 y borra toda la entrada. Tras cuatro cifras mantiene el resultado durante `delay(30)`. La comparación en 01C6 salta a 01EE si coincide y libera las cadenas 31–40. En caso contrario aparece la variante y se alcanzan seis bytes cero en 01DE–01E3. El primero termina el guion. El incremento de intentos en 01E8 y la vuelta a 0093 quedan inalcanzables por ese camino.

La pantalla independiente usa la paleta ordinaria, nueve pasos iniciales, una espera estimada para cada saludo, once pasos de aviso e Intro como confirmación. Permite saltar los saludos con Escape. Aproxima el temporizador con el tiempo local. Acepta las cuatro cifras y sale tras quince pasos. Conserva los textos de fallo en el JSON y consume su sorteo. Quedan fuera la comparación, la visualización del fallo, el tratamiento especial de depuración y la sincronización exacta de eventos.

## Comprobación local

SC154 pertenece a `DISK_0008/LE/LF_0016`. EN de las salas 11 y 16 asigna 154 a la variable 242, que OC843 de la sala 80 invoca indirectamente en 007C y 00C4 para el lanzamiento de la roca. Es independiente del arranque.

Desde la raíz, `python -B research/sala90.py` requiere los listados de `src/salas` y la copia local en `MONKEY`. Contrasta los puntos de control, las referencias binarias de cadenas, los 16 textos de SC151, el bucle y las llamadas directas de SC156, los seis bytes de fin y los 18 objetos. Es una comprobación estática de los datos de referencia. No ejecuta el juego.
