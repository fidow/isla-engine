# Isla Mono en VGA

Cada R conserva el alcance de [la ficha anterior](fidelidad/cierre-isla.md). Una comparación de guiones ejecuta las rutinas de la copia local en el [entorno de escenas](auditoria_escena_isla.py). Una comparación de imagen usa la memoria de vídeo de esas rutinas. Una prueba de guardado o del navegador acredita el comportamiento de Isla Engine. Son evidencias distintas.

## R23 y R200 · marcha y seguimiento

**Corregido y comparado.** [Sonda](auditoria_mapa.py) y [motor de contraste](auditoria_mapa.cpp). A pie el protagonista daba un paso de mapa en cada actualización de 30 Hz. Un ciclo del original dura tres de estas actualizaciones. También se aplicaba la misma marcha al clic libre y al punto de aproximación de un objeto. En 80 recorridos se compararon 9.904 ciclos en los cinco mapas, siete sectores y los 14 bordes a pie de SC 34. La proyección respeta las cajas cerradas al entrar. Se cubren el río, las prioridades de selección y el caso de la zona 14, donde el actor puede detenerse tras dos ciclos.

**Corregido y comparado.** En el claro se combinan SC 2 y SC 43. Tras las salidas 279 y 280 se ejecutan juntos SC 43, LS 202 y LS 200. Las 64 combinaciones de puerta, uno a cuatro plátanos, dos fases y cuatro órdenes posteriores cubren 1.184 ciclos en el claro y 8.320 en la selva. Se cotejan posición, orientación, continuidad de SC 43 y ambos registros de azar. En 32 casos el mono abandona el seguimiento. LS 200 puede sortear y esperar incluso cuando SC 43 sigue activo. El sorteo y el paso del actor no tienen por qué ocurrir a la vez. Al partir de (151,126), la fase inicial permite un paso extra del mono al salir por la izquierda. Hay 21 ciclos hasta esa salida frente a 16 hacia la derecha.

**Corregido y comparado.** En la grieta se cruzaron dos actores en reposo a ocho distancias, cuatro orientaciones del mono y dos estados de LS 200. Los 18.432 resultados de LS 203 usan las bandas de ocho píxeles de los dos trajes construidas por DOS. El actor 1 tiene prioridad y la distancia al mono ha de ser menor que cuatro. El control de LS 200 evita señalar al mono cuando no está de paseo.

**Regresión del motor.** [Marcha](../tests/mapa_mono.hpp), [depuración](../tests/debug.cpp) y [navegador](../tests/seguimiento.py). El guardado opcional `LS202` conserva la fase de seguimiento y la espera del paseo al cargar. La comparación entre una partida continua y una recarga comprueba el reloj propio y su continuación. No valida lectura de partidas de otro motor.

**Límite.** La sonda sustituye la carga de sala por sus cajas, proyección y fragmento de entrada, a partir de las coordenadas de la salida. En la serie anterior SC 43 ocupa la ranura 5 y LS 202 y 200 se lanzan en las ranuras bajas. La carga no incluye la cámara ni el resto de guiones del mapa. Las limitaciones del [pollo 391, la cumbre y la lectura de memos](fidelidad/cierre-isla.md#r200) son independientes de la marcha.

## R77 · nariz del santuario

**Corregido y comparado.** [Sonda](auditoria_plaza.py) y [motor de contraste](auditoria_plaza.cpp). SC 43 sigue avanzando mientras LS 204 abre y LS 203 cierra. El protagonista conserva la pose 12, celda 44, mientras sostiene la nariz. El mono llega a (676,111) con LS 205 y continúa oscilando tras recuperar el control. La acción 9 del traje 74 recorre las celdas 14 a 20. Antes quedaba quieto en la 14 y desplazado a (677,109). Se cotejan 128 salidas desde ocho posiciones con cuatro orientaciones y cuatro órdenes de marcha, 10.044 ciclos y 5.952 celdas. La devolución del control llega de 46 a 99 ciclos después de soltar la nariz.

**Regresión del motor.** [Prueba de explanada](../tests/plaza_mono.hpp). Se verifica la pose sostenida, la salida de la espera y la reanudación tras guardar y cargar el balanceo en curso con `SWING`. La sonda parte con la cámara ya centrada en 624, omite la escritura de los objetos en vídeo y controla las celdas elegidas antes de dibujar.

## R99 · catalejo

**Coincide en la imagen del actor.** [SC 154 y dibujo VGA](auditoria_imagen_isla.py) frente al [dibujo del motor](auditoria_imagen_isla.cpp). Siete ángulos en la cima y otros siete en la terraza. Los 636 cuadros y 218.391 píxeles de actor coinciden por posición e índice de color en las fases de alzar, inclinar, enderezar y bajar. La cima emplea escala 140, la terraza 255. Ante las acciones inexistentes 10 y 11 del traje 100, se conserva la celda 9 de la acción 6. Se excluyen la aproximación y el intervalo de lectura en ambos lados. La ola y el brillo físico del monitor conservan el [límite de paleta](fidelidad/cierre-isla.md#r61).

## R101 · dos aves

**Corregido y comparado.** [SC 41, 38, 39 y 37](auditoria_imagen_isla.py) dibujan ambos trajes en una superficie de 320 × 200. La rutina B83E ordena por la altura de suelo común a 200. B8D1 dibuja los actores 3 y 4 con su elevación y escala. Se cotejaron las pasadas, la espiral y la órbita en cinco posiciones fijas, más tres ensayos del límite inferior. Los 1.878 ciclos, 3.113 estados de ave activa y 671.160 píxeles coinciden. En la sonda se omiten los nombres y la caché, y las consultas de cadenas leen los bytes de SC 96. Se usa el índice 254 como fondo vacío tras comprobar que no está en la paleta de los trajes. El ensayo no mide el borrado sobre el mapa ni el texto del puntero.

**Regresión del motor.** [Recorte](../engine/graphics/screen.hpp) y [checkVultures](../tests/isla.cpp). E1C1 descarta la celda entera si la suma de su primera fila y su altura de origen llega a 256. Con el ave de 62 filas en Y=229 quedan 31 píxeles y en 230 ninguno. En la primera entrada de cada ave, Y=234, se veían dos píxeles extra. Se comprueba también que la celda siguiente dibuja 30.

## Otras comprobaciones

Siguen pendientes los límites de [R55, R61, R75, R79, R97, R127, R183, R185 y R195](fidelidad/cierre-isla.md).

## Reproducción

Con la copia local, los recursos de la compilación VGA y las dependencias de las sondas disponibles, compilar cada pareja con los mismos directorios de inclusión de la prueba de isla. Ejemplo en la consola de desarrollo x64 de Windows, con la cabecera generada en `build/win`.

```powershell
foreach ($caso in 'mapa', 'plaza', 'imagen_isla') {
    $base = "auditoria_$caso"
    cl /nologo /std:c++20 /utf-8 /EHsc /bigobj /Od /I. /Ibuild/win "research/$base.cpp" "/Fobuild/$base.obj" "/Febuild/$base.exe" /link /STACK:33554432
    python -B -X utf8 "research/$base.py" "build/$base.exe"
}
```
