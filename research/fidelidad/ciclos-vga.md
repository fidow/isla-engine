# Contrastes de ciclos y estados en VGA

## Inmersión, aves y puertas

La [comparación de la inmersión](../auditoria_pueblo.md) cubre el empate del aire de R161 y el cruce de voces de R163. En la partida por entradas físicas se midió (150, 128) bajo el muelle. En el planificador se contrastan por separado 6.006 estados, las quince páginas, once interrupciones, seis momentos de recogida y 27 combinaciones de orden y objeto. Se distingue la prueba con las ranuras de la sala activas y tiempo fijo de los sorteos que puedan provocar otros guiones, que siguen en seguimiento en R23.

[Las dos aves de R101](../auditoria_isla.md#r101--dos-aves) se dibujan simultáneamente usando los trajes originales. El recorte de Y=234 ocultaba dos píxeles que se veían en Isla. El cotejo tras el cambio cubre 1.878 ciclos con 3.113 estados de ave activa y 671.160 píxeles. La [sonda de puntero](../puntero_isla.py) recorre 59.904 puntos. Las pruebas de estela y orden se apoyan en [los ensayos anteriores](cierre-isla.md#r101) y en los 1.202 registros de [reloj de la isla](../reloj_isla.py). No se deduce de ello una igualdad de todos los píxeles del mapa.

En R53 se repitió [el reloj de los objetos 381 y 401](../reloj_sonidos.py) de las dos tiendas. Ambos producen intervalos de 3, 6, 3 y 6 pasos. La apertura se emite en el 9 con efecto 2 y el cierre en el 6 con efecto 3. [La prueba de pueblo](../../tests/pueblo.cpp) verifica la pose, los efectos y la recuperación del control en 12 y 6 pasos. Se reutiliza el [dibujo validado en el navegador](cierre-pueblo.md#r53). El volumen analógico queda en la comprobación de sonido.

## Compras y cartas

D043. Se alcanza el mapa con dos tarjetas 683 tras la oferta de 4.000. En el caso medido la cola de inventario corresponde a 683, 800, 411 y 683. Tras pagar se gasta el pagaré 411 y se conservan las tarjetas y una sola brújula. [La partida de referencia](../ruta_vga_stan.py) verifica el contador 277 y las filas visibles. [La traza de tienda](../auditoria_astillero.py) lee la mochila completa. [La ruta del motor](../../tests/ruta_stan.hpp) comprueba además la restauración.

La [sonda de Stan y Meathook](../auditoria_comercio_menus.py) se ejecuta con el [contraste de paneles](../auditoria_comercio_menus.cpp). Se compararon 2.254, 1.807, 1.219, 966, 1.861, 1.806 y 1.658 píxeles de texto en siete menús. Los 11.571 coinciden en posición e intensidad de seis bits fuera de la punta del puntero. Las pulsaciones sobre la primera visita y la noticia reproducen el siguiente panel obtenido por teclado.

## Travesía

La [medición de la cubierta](../auditoria_mar.md) incluye 24 estados de conversación y 373 muestras de reposo de la tripulación. Se comprueban 44 usos de la cacerola y el gesto de doce pasos antes de la acción. En la salida del vapor, 42 de las 192 combinaciones de fase terminan la espera tres pasos antes de la variante del motor. El contraste de las interrupciones queda abierto.

D044. Las cuatro pruebas de [fuego](../auditoria_mar_vivo.py) arrancan de una partida real justo después del despertar en la sala 14. Al usar 91 se abre la sala 84. El 92 recibe una negativa. Con 81 y 80 se ofrece completar la orden y al tocar el fuego se obtiene 951. Se repiten los cuatro casos en [la prueba del barco](../../tests/sopa.cpp).

## Circo

D042. La escala de los hermanos cambia entre 138, 255 y 167 según la profundidad. Al contrastar [los cinco puntos del circo](../recorrido_vga.md#carpa-del-circo) se registran aparte el primer cuadro con panel completo y el cuadro archivado. Las cifras de esa tabla corresponden a su traza concreta. La fase de la antorcha, el momento exacto del diálogo y la posición del puntero pueden variar. El estudio del panel de inventario sigue abierto en D018. Los valores del [nuevo cotejo](circo-1.3.9.json) corresponden a la partida del motor con los otros cambios de este lote.

## Repetición

Usar los [preparativos de la partida local](partidas-vga.md), el compilador de Visual Studio y la carpeta de recursos generados. Para el segundo grupo se toma la marca de fin de la inmersión y la partida previa a Stan. Se guardan los resultados en el directorio de pruebas.

```powershell
$recursos = 'build/isla-windows-x64'
foreach ($s in "auditoria_pueblo","auditoria_imagen_isla","reloj_isla","auditoria_mar","auditoria_comercio_menus") {
    cl /nologo /std:c++20 /utf-8 /EHsc /bigobj /I. "/I$recursos" "research/$s.cpp" "/Fobuild/$s.obj" "/Febuild/$s.exe" /link /STACK:33554432
}
python -B research/auditoria_pueblo.py build/auditoria_pueblo.exe
python -B research/auditoria_imagen_isla.py build/auditoria_imagen_isla.exe
python -B research/reloj_isla.py build/reloj_isla.exe
python -B research/puntero_isla.py build/reloj_isla.exe
python -B research/buitres.py
python -B research/reloj_sonidos.py
python -B research/auditoria_mar.py build/auditoria_mar.exe
python -B research/auditoria_mar_olla.py build/auditoria_mar.exe
python -B research/auditoria_mar_vapor.py build/auditoria_mar.exe
python -B research/auditoria_tripulacion.py --orden OCM
python -B research/auditoria_astillero.py
python -B research/auditoria_comercio_menus.py build/auditoria_comercio_menus.exe
```
