# Taberna y cocina en una partida VGA

[La sonda](partida_web_taberna.py) restaura instantáneas de la ruta inicial,
envía pulsaciones y lee la copia local en marcha mediante
[Partida](partida_vga.py). [El comparador](partida_web_taberna.cpp) dibuja
los mismos estados en Isla y ejecuta también el acceso a la cocina desde
un clic. Los datos corresponden al modo clásico.

## R145 · Lámpara, fuego, mesas y cruces

**Coincide el giro completo.** Con cámara 0 se cotejaron 30 ciclos de
320 × 144, cinco vueltas. Cada vuelta usa seis dibujos de la lámpara con
el pirata y tres dibujos de la cadena. El par 335/370 reaparece cada
seis ciclos. Estos son los cambios de píxel respecto al fotograma anterior,
incluido el paso de 340 a 335.

| Nuevo objeto | Cadena | X 176–183, Y 0–23 | X 152–215, Y 24–55 | X 152–215, Y 56–71 |
|---|---|---:|---:|---:|
| 335 | 370 | 92 | 832 | 404 |
| 336 | 371 | 71 | 816 | 377 |
| 337 | 372 | 73 | 738 | 366 |
| 338 | 370 | 92 | 983 | 406 |
| 339 | 371 | 71 | 575 | 247 |
| 340 | 372 | 73 | 628 | 354 |

La última columna aísla la parte de abajo. La prueba de
[LS 206](reloj_comensales.py) contrasta también el orden de las
26 instrucciones de dibujo en 13 ciclos y los 120.768 píxeles de
37 pasos del motor con la vuelta y las recargas.

**Corregido el grupo de los jefes.** El tablón diagonal debe ocultar
parte de las piernas. El traje del actor 3 utilizaba el plano 0 y
avanzaba cada cinco pasos. [Ahora](../game/rooms/pueblo.hpp) aplica
el plano 1 y avanza una imagen por ciclo de tres pasos. Al salir del
diálogo el traje reinicia su fase, mientras la lámpara sigue girando.
[El guardado](../game/partida.hpp) conserva el desfase opcional
`@POSE28`. [La prueba](../tests/taberna.cpp) coteja 18 huellas
consecutivas del rectángulo (55,74) de 105 × 60, durante sus tres
pasos por imagen, y comprueba la recarga tras cambiar de pose.

**Coinciden las vistas en movimiento.** Cada ensayo empieza con una
instantánea nueva. En la columna central se indica el clic local, si lo
hay. Los ciclos cuentan la zona de juego completa, incluido el fuego,
los comensales y las oclusiones presentes en cada encuadre.

| Inicio y ensayo | Clic | Ciclos |
|---|---|---:|
| `bar`, entrada con lámpara | — | 30 |
| `mesa`, jefes y chimenea | — | 30 |
| `cocinero`, mesa tras la conversación | — | 30 |
| `bar`, paseo a la derecha | 313,65 | 84 |
| `mesa`, cruce por detrás de los jefes | 204,109 | 42 |
| `mesa`, cruce por delante | 120,140 | 38 |
| `mesa`, acercamiento | 120,110 | 40 |
| `mesa`, panorámica de vuelta | 4,64 | 55 |
| `cocinero`, cruce de la puerta | 284,92 | 19 |
| `regreso`, vuelta del cocinero por la sala | — | 85 |
| `regreso`, cruce y panorámica | 4,64 | 70 |

## R59 · Puerta y cocina

**Corregido el acceso.** El ensayo anterior de
[las instrucciones de marcha](taberna_dos.py) comprueba una sola
proyección de (595,125) en (593,127). En la partida real, al ordenar
el acceso desde (475,138), se vuelve a proyectar el punto al preparar la
marcha. El resultado es (592,126). LS 218 permite entrar en la zona 10,
alcanza (638,116) y espera otro ciclo antes de cambiar de sala.
[El motor](../game/rooms/costa.hpp) y la copia dan las mismas 22
muestras consecutivas de sala, posición y orientación desde el primer
desplazamiento hasta (51,129) en la cocina. Este contraste sí parte de
una orden de ratón en los dos juegos. Se comprueba también el cruce al
volver por las jarras en [la ruta de Otis](../tests/ruta_otis.hpp).

**Coinciden las vistas de cocina.** Son 30 ciclos al entrar, 30 tras
recoger la carne y 30 tras recoger la cacerola, otros 36 al abrir al
exterior, 18, 28 y 42 durante los tres saltos de la gaviota y 36 al
recoger el pescado. El fondo incluye la cacerola hasta que el objeto
333 cubre su hueco.

**Corregida la gaviota.** En el segundo paso de vuelo de salida
(267,117) se veía un píxel gris del ala por encima del muelle en
(280,120). [La corrección](../game/rooms/cocina.hpp) usa el plano 1
al marcharse y conserva el 0 al saltar por encima del poste. La
[prueba](../tests/taberna.cpp) comprueba la zona del ala (266,104),
24 × 21, huella `4b28b4a1`, y el salto en (286,133) con altura 103
en la zona (270,16), 37 × 29, huella `16fbcfb7`.

**Corregida la cabeza de espaldas.** El torso del protagonista usa la
orden 15 al detenerse. La segunda capa conserva la orden 23 tras hablar
y la 7 al estrenar el traje al salir del mapa. En la cocina la primera
faltaba y variaban 26 píxeles. Las huellas de 13 × 13 en (69,78) y
(98,78), tras coger carne y cacerola, son `fd3a08ff` y `83e12cc7`.
[La prueba](../tests/taberna.cpp) cubre los dos estados y la recarga
de `@HEAD1`. La secuencia de entradas y lecturas para las otras salas
está en `HEAD_ROUTES` de la sonda. En el mirador y el claro del circo
se observan ambas variantes según la llegada. En muelle, calle, calle
alta y tienda se verificó la orden 23. Estas extensiones comprueban
el estado de las capas en memoria, quedan fuera del recuento de
pantallas comparadas.

## R43 · Retratos

**Coinciden los primeros parpadeos y menús.** Se usa el botón derecho
desde `bar`. Los 11 cambios de cara y los tres primeros menús dan
14 comparaciones de 320 × 144 sin diferencias. El retrato del menú
lo produce el motor avanzando por el saludo. La sonda no le pasa el
objeto de la cara para esa última muestra.

| Sala | Clic | Dibujos leídos |
|---|---|---|
| 79 | 105,90 | 838, 839, 841 |
| 81 | 186,110 | 850, 851, 850, 852 |
| 82 | 263,101 | 855, 856, 855, 858 |

**Límite.** En los 74 ciclos observados por retrato no se encendió 897
ni se ejecutó LS 201. Para las alternativas véase el
[seguimiento de los guiones](activaciones_retratos.py). No se deduce
de tres presentaciones que otras partidas nunca puedan activarlos.

## Cómo se comparó

La sonda toma la última página local antes del cambio de la variable
11. El puntero está en `6F6E:6F70`, el desplazamiento horizontal en
`394A`. También toma la salida de vídeo. En la taberna el barrido
de una panorámica puede concluir hasta dos refrescos más tarde.
Se usa un retardo fijo de dos refrescos en 28 y ninguno en las demás
salas. El informe conserva por separado los tres pares de diferencias
entre página, salida y motor, con su caja mínima. Una muestra pasa
cuando al menos una lectura íntegra de 46.080 píxeles coincide con el
motor. No se combinan trozos de imágenes ni se eliminan píxeles.

Las posiciones y direcciones, imágenes activas y fases provienen de
la memoria de la copia. Para las tres capas de los jefes, los cursores
de longitudes 12, 23 y 31 determinan la edad común del traje. La altura
de la gaviota se lee en `208C`. El color se normaliza al DAC de seis
bits mediante `(v & 252) | (v >> 6)`. Las huellas de las pruebas se
calculan sobre RGB sin los dos bits bajos de cada canal.

**Límite del contraste visual.** Se compara el dibujo de un estado
conocido. No certifica que los dos juegos hagan las mismas elecciones
aleatorias ni que sus relojes físicos estén sincronizados. La escena
ocupa 320 × 144. Las 56 líneas de interfaz quedan fuera, al igual que
el audio, el modo HD y el tiempo de recarga del sistema.

## Resultado y reproducción

**773 muestras de juego y 14 de retrato.** En una ejecución completa
el motor coincidió con 757 páginas y 772 salidas de 773, y con ambas
lecturas de los 14 retratos. En el ciclo final antes de la cocina el
vídeo ya mostraba el barrido siguiente y la página aún contenía el
estado comparado. Los contadores individuales varían según el instante
en que el núcleo detiene la CPU. En las 773 muestras una lectura
completa como mínimo coincidió con el motor, sin diferencias en los
46.080 píxeles de esa lectura.

Se requieren la copia local, el núcleo indicado en
[Partida](partida_vga.py), Pillow y NumPy. Desde una consola de
desarrollo de Visual Studio, en la raíz y con los recursos de Isla,
se ejecutan estos comandos. La captura recorre el inicio sin saltos.

```powershell
python -B -X utf8 tools/recursos.py build/recursos.hpp
cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /I. /Ibuild research/partida_web_taberna.cpp /Fobuild/partida_web_T28.obj /Febuild/partida_web_T28.exe /link /STACK:33554432
python -B -X utf8 research/captura_vga.py --estados --hasta doblones
python -B -X utf8 research/partida_web_taberna.py --motor build/partida_web_T28.exe --estados build/partidas/inicio
```

El [recorrido original](ruta_vga_inicio.py) prepara los puntos de
control. `build/partida_web_tab/contraste.json` registra los identificadores
de las instantáneas, relojes, cámara, fases, datos de entrada de la
sonda C++, diferencias por imagen y huellas. El proceso falla si ambas
lecturas difieren de Isla, si cambia el camino de LS 218 o si se
pierden las secuencias de capas especificadas. Las instantáneas
locales del emulador son independientes del guardado de Isla.
