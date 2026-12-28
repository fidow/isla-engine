# Comprobación del paquete VGA de 1.2.0

[Comprobaciones posteriores con las trazas de las dos plataformas](cierre-general.md#r202).

## Salida de vídeo

[Las 111 vistas de entrada](mirador.md#33--fondos-color-e-iluminación) se midieron en la versión anterior y en la compilación VGA. Coinciden los 21.749.760 bytes ARGB. Esta comprobación de regresión compara dos versiones de Isla. La misma nota identifica por separado el contraste con los índices, la luz y las paletas de la copia de referencia.

## Partidas y recorridos

Se generó el archivo de fuentes con `python -B tools/fuentes.py`. Se extrajeron sus 2.340 archivos en un árbol sin los discos de referencia. Se compilaron Windows x64 y WebAssembly a partir de ese árbol con la misma dependencia SDL 3.2.20. Pasaron 22 de 22 pruebas CTest en Windows. El test de [descompresión](../../tests/compresion.py) verificó 91 casos, entre ellos la descompresión íntegra de 1.412 imágenes en 970 bloques distintos. Hay 15.639.690 bytes después de descomprimir.

Se repitieron los recorridos completos sobre el ejecutable de prueba y su equivalente en WebAssembly cargado en Chromium. Para repetirlos, compilar el destino adicional `prueba_recorrido` en la carpeta de compilación de Emscripten. Los comandos siguientes usan las rutas habituales del proyecto.

```powershell
$exe = 'build/isla-windows-x64/Release/prueba_recorrido.exe'
cmake --build build/isla-web --target prueba_recorrido
python -B tests/cobertura_recorrido.py $exe --web build/isla-web --json build/rutas.json
python -B tests/tripulaciones.py $exe --web build/isla-web --json build/tripulaciones.json
python -B tests/compresion.py --header build/isla-web/recursos.hpp
```

* Los dos recorridos de referencia visitaron las 87 ubicaciones y usaron las 47 conexiones del bosque. Hubo 275 cambios de sala con Herman y 224 con la tripulación. Se comprobaron por separado las 58 entradas de las cuevas. Las trazas coinciden en ambas plataformas.
* Los seis órdenes de reclutamiento por dos finales sumaron 3.018 cambios de sala, 179 conexiones distintas y 36 recargas por plataforma. Los ciclos y las secuencias de salas coinciden.
* Se cargaron en Chromium dos partidas del mirador guardadas con el selector de vídeo anterior en 1.0.3 y 1.1.5. Se volvieron a guardar los mismos 211 campos. También se recuperaron ocho estados de la cárcel de la [prueba de Otis](../../tests/grog.py) en 1.1.5. La posición, las jarras y los indicadores de liberación se conservaron. Durante la comprobación siguieron avanzando el desgaste y las antorchas. Estos ensayos usan el formato de Isla, versión 23.

Los recorridos instrumentados ejecutan el motor de juego y la [prueba de navegador de los postes](../../tests/postes.py) ejercita la interfaz y el inventario sobre el paquete web. Son pruebas funcionales distintas de la comparación de vídeo con la referencia.
