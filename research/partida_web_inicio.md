# Arranque, diálogo del mirador y primera cartela

[La sonda](partida_web_inicio.py) arranca la copia VGA completa con
[el controlador local](partida_vga.py) y espera a la sala 38 sin saltar
la presentación. [El recorrido del motor](partida_web_inicio.cpp)
ejecuta su propia secuencia hasta que la cámara del muelle llega a 184.
Se comprueban las posiciones, rumbos, páginas y hablantes antes de
comparar las imágenes.

## L38 · Mirador

**Corregido y contrastado.** En el primer recorrido de referencia,
a 2.750 ciclos, pasan los 632 estados del mirador con sus 25 páginas
y 12 intervenciones. La salida completa de 320 × 200 coincide en
los 632. Se corrigieron cuatro diferencias.

- El actor 3 usa cuatro vistas de la hoguera, una por ciclo de tres
  pasos. La máscara del plano 1 tapa 90 píxeles de la base al
  superponerse las piedras. Las huellas de (122,64), 25 × 33, son
  `8599651f`, `802b8d07`, `ace07b27` y `a2080b83`.
- Las poses 7 y 8 pasan a su segunda celda tras un ciclo. La primera
  zancada tras la pose 8 ya sitúa los pies en (256,92). El paso
  quieto corresponde a la llegada a (154,106), antes del saludo.
- Las bocas del protagonista y del vigía reinician el gesto al comenzar
  cada página. La orientación nueva también reinicia la boca.
- Al preparar los dos trayectos posteriores se veía la zancada antes
  del primer desplazamiento. Se conserva el cuerpo y la cabeza en
  reposo durante el ciclo de preparación.

[El cambio](../game/rooms/mirador.hpp) se comprueba en
[la prueba nativa](../tests/mirador.cpp) mediante huellas de
los dos giros de la hoguera, ambas poses y los gestos de los dos
personajes. La hoguera de [la visita libre](../game/rooms/costa.hpp)
usa el mismo dibujo. El recuento de 632 corresponde a la entrada
automática.

**Alineación.** En el ejecutable el contador incorpora el coste de
cargar la sala. El primer desplazamiento se observó en la muestra 9
y en el motor en la 12. Se alinean las dos series por este movimiento.
Solo se iguala la fase de la hoguera, que continúa avanzando durante la
espera inicial. Se conserva la secuencia de órdenes, movimientos,
cambios de voz y texto del motor. El [ensayo a dos velocidades](partida_web.md)
distingue las esperas nominales de los tiempos efectivos.

## L96 · Cartela

**Coincide la imagen y la duración en ciclos.** Los 92 ciclos de la
primera cartela coinciden en 320 × 200, con huella `153a11cd`.
[La prueba](../tests/costa.cpp) verifica la imagen, la duración de
276 pasos a 30 Hz, la posibilidad de saltarla y la entrada al muelle.
Entre 38, 96 y 33 se midió el efecto directo 0x81. Durante la cartela
no se activa el control del personaje. La variable de control vuelve
a 1 al llegar al muelle. La reproducción de audio se comprueba aparte.

## R29 y R33 · Muelle y color

**Coinciden 96 vistas completas del escenario.** Desde (10,76) hasta
(346,133) con cámara 184, la cámara, la posición, el rumbo y la página
de 320 × 144 coinciden en todos los ciclos. La conversión de paleta
que usa la sonda es `(v & 252) | (v >> 6)` por canal RGB. El recorrido
de [la primera marcha](partida_web.md) incluye también los cambios
de velocidad por zona.

**Límite.** El cursor pertenece a la presentación y queda fuera de
la página del muelle. La franja inferior de 56 filas se mide aparte.
En la versión ensayada hay 83 píxeles extra en la opción «Lista».
Estas 96 vistas no sustituyen el ensayo de una panorámica simultánea
con texto y transeúntes en otras salas.

## Reproducción

Se requieren la copia local, su núcleo validado, NumPy y Pillow.
Una consola de desarrollo de Visual Studio permite ejecutar desde
la raíz estos comandos, una vez preparados los recursos.

```powershell
cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /I. /Ibuild research/partida_web_inicio.cpp /Fobuild/partida_web_inicio.obj /Febuild/partida_web_inicio.exe /link /STACK:33554432
python -B -X utf8 research/partida_web_inicio.py --motor build/partida_web_inicio.exe
```

El informe local `build/partida_web_inicio/vista_inicio.json` contiene
los estados de entrada y salida de cada transición, el reloj y los
recuentos por imagen. Se toma la última página antes de cambiar la
variable 11 y la salida VGA dos refrescos más tarde para dejar terminar
el barrido. Se anotan ambas diferencias y la del panel. Una imagen
pasa si coincide íntegramente en al menos una de las dos lecturas
del área de juego. En las salas 38 y 96 se exige también la coincidencia
de la franja inferior. La sonda no mezcla fragmentos ni descarta
regiones del escenario.
