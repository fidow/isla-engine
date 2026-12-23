# Comensales y elección de mesa en la sala 28

`python research/comensales.py` comprueba las clases iniciales en el directorio 0O de `MONKEY/000.LFL`, las instrucciones de `src/salas/DISK_0002/LE/LF_0028/RO` y los puntos de aproximación extraídos en `game/rooms/0028.json`.

## Cómo se elige la animación

EN fija la variable 163 en (365 − 341) / 3 = 8. Antes de las tres pruebas, LS 204 activa las nueve imágenes base de 341 a 365 a intervalos de tres, además de 368. Con la velocidad de máquina 1 reduce después el máximo a 3. Con velocidad 0 omite LS 210. Con velocidad 2 también ejecuta LS 207. Cuando la variable 195 alcanza tres, LS 204 desactiva los objetos 335–369, les asigna la clase 24 y retira al actor 3.

LS 210 espera a la cámara y sortea un número entre 0 y el máximo, ambos incluidos. El objeto base es 341 más tres veces ese número. En 0016 comprueba 134, que equivale a la clase 6 presente. La máscara correspondiente es 0x20 sobre los tres primeros bytes del registro 0O. Después de iniciar la animación espera entre 24 y 42 unidades antes del siguiente sorteo.

| Bases | Máscara inicial | Guion | Imágenes relativas a la base |
|---|---|---|---|
| 341, 347, 353 | 0x001000 | LS 208 | 0, 1, 2, 2, 1, 0 |
| 359, 362 | 0x800000 | LS 208 | 0, 1, 2, 2, 1, 0 |
| 344, 356, 365 | 0x001020 | LS 209 | 0, 1, 2 o 2, 1, 0 |
| 350, el perro | 0x001030 | LS 209 | 0, 1, 2 o 2, 1, 0 |

Cada grupo ocupa un mismo rectángulo en sus tres imágenes. LS 208 dibuja dos veces seguidas el último cuadro al invertir el sentido. LS 209 consulta en 000B el estado del objeto base. Si está activo recorre las tres imágenes hacia delante y deja la tercera visible. Al elegir de nuevo ese grupo, la base está inactiva y se recorre la secuencia inversa. La postura de cada grupo se conserva entre sorteos.

En `game/rooms/pueblo.hpp`, `Town::Diners` mantiene las nueve posturas. El motor usa el modo rápido y reinicia las posturas al entrar. La espera equivale a 12–21 pasos a 30 Hz, con redondeo hacia arriba. El sorteo y la espera de cámara no se han cotejado en ejecución con la copia DOS.

## Animaciones independientes

- LS 200 sortea una imagen de fuego entre 325 y 327 en cada paso.
- LS 206 combina 335–340 con 370–372. Las dos series se dibujan en el mismo paso y la segunda se repite dos veces por vuelta de la primera.
- LS 207 alterna 369 durante 60 unidades y 368 durante 120. El listado espera a la cámara y termina tras cien vueltas. El motor presenta la secuencia de forma cíclica.

## Cuándo cambia de mesa el cocinero

Antes de las tres pruebas el actor 6 utiliza el traje 26. LS 205 inicia el recorrido directamente si se viene de la cocina 41. En la entrada normal llama a LS 211, que espera de 30 a 50 segundos y comprueba si están activos LS 220 o LS 203. LS 212 utiliza dos demoras de 300 unidades en la ruta del aviso.

En 004B de LS 216 el destino se obtiene sumando a 341 un valor aleatorio de 0 a 28. Se sortean los 29 objetos, incluidos los cuadros alternativos, con seis puntos de aproximación distintos. Por ello las seis posiciones tienen probabilidades diferentes.

| Objeto elegido | Punto de aproximación | Posibilidades de 29 |
|---|---|---|
| 341–343, 356–358, 362–364 | (114,127) | 9 |
| 344–346 | (235,126) | 3 |
| 347–349, 365–367 | (201,129) | 6 |
| 350–352 | (285,128) | 3 |
| 353–355, 368–369 | (55,131) | 5 |
| 359–361 | (203,126) | 3 |

LS 216 ordena caminar al objeto en 0058 e inicia LS 217 en 005C. En cada paso de la ida, LS 217 mide la distancia de Guybrush al objeto elegido. Si es estrictamente inferior a cinco, vuelve a iniciar LS 216. Como el cocinero ya está en la sala, la nueva ejecución pasa a 0041 y sortea de nuevo. Puede repetir objeto o punto. Al llegar, LS 216 detiene LS 217, espera a que acabe LS 220 y regresa a la puerta 323. LS 203 y LS 215 también pueden detener la vigilancia cuando el jugador intenta entrar en la cocina.

En [Service](../game/rooms/cocina.hpp), `watchTable` usa el mayor desplazamiento entre ambos ejes respecto al punto proyectado. La [sonda de la sala 28](fidelidad/taberna.md) comprueba 725 llamadas de distancia y compara 3.436 posiciones y orientaciones en los 29 recorridos. `@DETOUR` conserva el origen y la orientación del último desvío. `@TABLE28` permite distinguir la nueva trayectoria del formato de marcha anterior.
