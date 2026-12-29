# R31 · Disolución con el ejecutable en marcha

**Corregida la duración de referencia.** El efecto de 50 pasadas carece
de una espera fija. Los diez pasos del motor tardaban 333 ms. En cuatro
entradas a 2.750 ciclos y 70,087 Hz se midió una media de 103,44 ms.
[RoomReveal](../engine/graphics/room_reveal.hpp) ahora pinta 17, 17 y
16 pasadas en tres pasos de 30 Hz, unos 100 ms. La orden de cambio
de sala y los 90 sorteos únicos al iniciar se conservan.

| Partida y clic | Sala | Refrescos | ms | Bloques tras 17, 34 y 50 pasadas |
|---|---:|---:|---:|---|
| bar, derecho (105,90) | 79 | 6 | 85,61 | 491 · 975 · 1.440 |
| bar, derecho (186,110) | 81 | 9 | 128,41 | 491 · 985 · 1.440 |
| bar, derecho (263,101) | 82 | 8 | 114,14 | 514 · 993 · 1.440 |
| carta, izquierdo (315,120) | 33 | 6 | 85,61 | 471 · 956 · 1.440 |

**Medición directa.** [La sonda](partida_web_barrido.py) recarga cada
estado y mide desde el primer cambio de las 40 columnas en DS:3456
con efecto 80h activo hasta que DS:4FAF vuelve a cero. DS:2F12 contiene
la permutación de 50 filas. En cada refresco se comprueba que las
columnas avanzan en orden y que se muestran solo los píxeles ya
visitados. La salida física se lee mientras la rutina dibuja. Entre
dos muestras consecutivas se admite el bloque cuya copia está en curso.
Se compara el color con la primera imagen completa tras salir del efecto,
en los 320 × 144 píxeles de la ventana.

**Comparación con el motor.** [La sonda C++](partida_web_barrido.cpp)
recibe exclusivamente el estado del generador justo antes de iniciar.
Coinciden los dos registros al terminar, los 40 desplazamientos, las 50
filas y las doce máscaras de 1.440 bloques de 8 × 4. Se comprueba que
todos los píxeles de cada bloque cambian a la vez y que las 56 filas
del panel quedan intactas. Complementa las [124 máscaras de la rutina
aislada](barridos.py) y la [prueba de tres pasos](../tests/pueblo.cpp).

**Límite.** El tiempo depende de los ciclos del equipo y de la fase de
vídeo. Las tres vistas del motor se comparan por número de pasadas.
No son tres capturas del monitor en instantes idénticos. El
[ensayo independiente en navegador](partida_web.md) aporta otras
dos velocidades. La comparación de color durante el barrido usa la
imagen final del ejecutable. El contenido de las salas y sus personajes
se verifica [por separado](partida_web_taberna.md).

## Reproducción

Con la copia local, su núcleo validado y los recursos del motor preparados,
ejecutar desde una consola de desarrollo de Visual Studio. Si ya hay
estados `bar` y `carta` de la misma ruta se puede omitir el primer comando
y pasar su directorio a `--estados`.

```powershell
python -B -X utf8 research/partida_completa_vga.py --ruta herman --orden MCO --recargas --estados --hasta carta --salida build/partidas/barridos
cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /I. /Ibuild research/partida_web_barrido.cpp /Fobuild/partida_web_barrido.obj /Febuild/partida_web_barrido.exe /link /STACK:33554432
python -B -X utf8 research/partida_web_barrido.py --motor build/partida_web_barrido.exe --estados build/partidas/barridos
```

El informe local `build/partida_web_barrido_vga/barridos.json` contiene
las semillas, columnas, filas, máscaras y, por refresco, el número de
bloques visitados y de píxeles con color.
