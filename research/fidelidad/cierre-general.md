# Comprobaciones generales de fidelidad

El [índice](../../ROADMAP.md) conserva los números de línea del [plan de partida](https://github.com/fidow/isla-engine/blob/3fa9686/ROADMAP.md). Las comparaciones utilizan la edición VGA aportada. Los ensayos se distinguen por el tipo de evidencia que proporcionan.

- **Discos.** Se cotejan textos, gráficos, máscaras, órdenes y datos de los guiones. Una orden localizada en el guion no prueba por sí sola que llegue a ejecutarse.
- **Rutinas de la copia.** Se ejecutan las instrucciones originales en memoria con entradas controladas. Cada ficha identifica los datos fijados, por ejemplo el reloj, las coordenadas o el estado del generador. Así se puede comparar la misma decisión o imagen de la escena.
- **Motor.** Las pruebas nativas y las de navegador ejercitan la aplicación propia. La comparación entre ambas plataformas detecta diferencias de ejecución y de guardado. Para contrastar la partida entera con la copia haría falta registrar las mismas entradas y los mismos instantes de todos los guiones activos.

## R23

**Coincide en las rutinas contrastadas.** [El índice](../sorteos.py) cuenta 333 llamadas en 134 bloques. La [sonda de la secuencia](../sorteos.cpp) da los mismos 465 resultados y estados de ambos registros que la rutina de la copia. Con la variable 263 a cero, [la inicialización del grupo](../inicio_grupo.py) reproduce los cinco resultados y ambos registros en cada una de 128 rondas con 878 sorteos. Las pruebas por sala incluyen [el mono y las aves](cierre-isla.md#r23), [los banderines](cierre-duelos.md#r57), [las mesas](cierre-taberna.md#r145) y [el laberinto](cierre-final.md#r179).

**Limitación.** Las series empiezan con registros conocidos. El número de pasos en una sala cambia qué guion pide el siguiente valor. No se dispone de una traza continua de todas las ranuras, los clics y ambos registros en la copia. Sigue sin confirmarse la secuencia global de una partida libre, en particular al solaparse SC 43 con LS 202.

## R25

**Fuera del alcance.** Medir el tiempo de arranque del paquete comprimido en dos sistemas es una prueba de distribución. Se conserva la [verificación de la compresión](../../docs/motor.md#compresión-sin-pérdida). El [ensayo de sonido en Linux](cierre-sonidos.md#r201) usa SDL y un dispositivo virtual. No se midió el tiempo de arranque ante una pantalla física ni se dispuso de un equipo macOS.

## R111

**Fuera del alcance.** Las condiciones y los efectos sobre el inventario de prueba corresponden al [visor F7](../../game/prueba_salas.hpp). Los cambios de inventario durante una partida se comprueban en [R200](#r200) y [R202](#r202).

## R181

**Fuera del alcance.** La creación visual de ramas y eventos de entrada pertenece al [editor](../../editor/README.md). La [reproducción de los créditos](cierre-final.md#r181) y el [bucle de música](cierre-sonidos.md#r133) sí forman parte de la investigación del juego.

## R193

**Coincide en las mediciones de la copia.** [El lanzamiento](../lanzamiento_isla.py) coteja 328 órdenes, los efectos y las siete llegadas en los pasos 183, 189, 192, 195, 198, 201 y 204. [La sacudida](../temblor.py) cubre el registro VGA y 72 imágenes en nueve pasos. La [caída de la fruta](../fruta-playa.md) distingue entre la pieza previa, el racimo caído y la recogida. Véanse también [las pruebas de la cima](cierre-isla.md#r200) y [el giro del navegante](cierre-final.md#r193).

**Corregido y probado.** [El seguimiento del mono](cierre-isla.md#r200) reproduce la marcha al cambiar de mapa y al restaurar la partida. [La ruta del mono](../../tests/ruta_mono.hpp) usa fruta obtenida en la partida. [La lectura de la guía](../../tests/ruta_pistas.hpp) se ejecuta durante los dos recorridos de 1.3.3. El [registro](rutas-1.3.3.json) contiene 27 pistas con Herman y 16 con la tripulación, en ambos casos tres frontales y dos de espaldas. Se consulta el inventario una vez con Herman, en el paso 250046, y 16 con la tripulación. Son resultados de Isla en Windows y Chromium.

## R197

**Coincide el inventario de la investigación.** [El índice de bloques](../cobertura.csv) y [su verificador](../cobertura.py) clasifican los 1.649 listados. Hay 1.134 asociaciones parciales con funciones, 466 bloques de datos, 31 con solo la terminación verificada, 11 de gestión de recursos y 7 sin revisar de la [pantalla retirada de la sala 90](../sala90.md). El [análisis de instrucciones](../bloques.py) sirve para localizar guiones. La evidencia de ejecución se consulta por escena.

**Corregido y probado.** Entre las comprobaciones de persistencia del formato 23 están [la fase de los comensales y la lámpara](cierre-taberna.md#r145), [los viajeros](../duelos.md), [las posiciones del mono](cierre-isla.md#r200) y [las capas de los perros](cierre-pueblo.md#r155). Los [eventos de sonido](cierre-sonidos.md#r197) y el [retorno del control](cierre-final.md#r109) tienen mediciones propias.

**Limitación.** Un listado puede incluir varios caminos y una función puede reunir varios listados. No se ha registrado cada instrucción alcanzable de las 1.134 asociaciones parciales. Los siete listados de la sala retirada carecen de un recorrido en el motor. Los conteos de bloques no miden el porcentaje de fidelidad.

## R198

**Coincide el catálogo cotejado con los datos.** [Objetos](../objetos.py) contabiliza 939 objetos, 1.329 entradas y 117 llamadas de apertura o cierre. [Conexiones](../conexiones.py) identifica 296 llamadas, 157 con el protagonista y 3 con destino dinámico. [Rutas](../rutas.py) identifica 222 recorridos en 108 acciones, 138 directos y 84 delegados, 76 con retorno. [Textos](../textos.py) registra 4.437 entradas en 975 grupos y 5.323 páginas.

**Corregido y probado.** [El índice de respuestas](../respuestas.csv) separa 205 entradas con clave completa y 48 con fragmento o variante tipográfica. [El extractor](../respuestas.py) y [la prueba](../../tests/respuestas.py) distinguen el texto completo de una coincidencia parcial y de una entrada con instrucciones adicionales. [Planos y objetos](cierre-taberna.md#r171), [cambios de paleta](cierre-final.md#r177) y [música, efectos y alternativas de dispositivo](cierre-sonidos.md#r198) detallan las mediciones de cada recurso.

**Limitación.** El catálogo solo demuestra identidad de los datos descritos. Los tres destinos dinámicos dependen del estado de juego. Una página o un fragmento localizado no acredita la condición que lo activa. La mezcla de salida y la sincronización de dispositivos se acotan en [R201](cierre-sonidos.md#r201).

## R200

**Corregido y probado por tramos.** El párrafo histórico reunía interacciones concretas y rutas entre capítulos. Esta tabla identifica las comprobaciones conectadas en el motor y las fichas que describen el contraste con los originales.

| Tramo | Evidencia |
|---|---|
| Muelle, calles y bar | [Cartel y transeúntes](cierre-mirador.md#r200), [arco y reservas](cierre-pueblo.md#r200), [cocinero y mesas](cierre-taberna.md#r145), [grog, gaviota y jarrón](cierre-taberna.md#r200). [La partida](../../tests/ruta_inicio.hpp) arranca en el mirador y continúa por el pueblo. |
| Tres pruebas | [Circo y pétalo](cierre-duelos.md#r103), [compra y tesoro](../../tests/ruta_tesoro.hpp), [peaje](cierre-comercio.md#r139), [seguimiento del tendero](cierre-comercio.md#r143), [esgrima y camiseta](../../tests/ruta_esgrima.hpp), [caniches](cierre-pueblo.md#r155), [robos](cierre-pueblo.md#r157), [ídolo](../../tests/ruta_idolo.hpp) e [inmersión](cierre-pueblo.md#r163). El [ensayo del bar](../../tests/taberna.cpp) incluye los estados de las pruebas. |
| Viajeros | [La persistencia de los viajeros](../../game/viajeros.hpp) guarda el rumbo, los puntos restantes, los tiempos y el aspecto. [La prueba de mapa](../../tests/isla.cpp) recarga en marcha y durante los encuentros. [Las voces, elecciones y pausas del duelo](cierre-duelos.md#r87) se verifican aparte de las [peticiones de sonido](cierre-sonidos.md#r200). |
| Tienda y astillero | [Ausencias, hurtos, devoluciones y visitas sucesivas](cierre-comercio.md#r113), [crédito y caja fuerte](../../tests/ruta_credito.hpp), [tarjeta, brújula, folletos y extras](cierre-comercio.md#r123), [gestos, luces y banderines](cierre-comercio.md#r159). Las luces empiezan con precio cero. Las dos series de 128 combinaciones de [Stan](../../tests/stan.cpp) incluyen los otros seis extras. |
| Secuestro y reclutamiento | [Secuestro y nota](cierre-mirador.md#r165), [Carla con carta](cierre-duelos.md#r41), [Carla por conversación](../../tests/carla.py), [Otis o la rata](../../tests/grog.py), [salida del calabozo](../../tests/ruta_otis.hpp) y [Meathook](../../tests/ruta_meathook.hpp). Se comprueba el mapa al regresar de cada incorporación. |
| Barco e isla | [Embarque, tripulación, camarote, cocina, receta, bodega y desembarco](cierre-mar.md#r200), [tinta](cierre-mar.md#r65), [postes](cierre-mar.md#r167), [inventario, mapas, cima y explanada](cierre-isla.md#r200), [visitas a la aldea](cierre-isla.md#r185) y [dos rutas por la isla](../../tests/recorrido.cpp). |
| Cuevas, barco fantasma y regreso | [Guía](#r193), [ambas vías del collar](cierre-final.md#r109), [pluma, jarra, invisibilidad, raíz y salidas](cierre-final.md#r200), [regreso con Herman](cierre-final.md#r191), [variantes de vuelta y final](cierre-final.md#r27), [reintentos](cierre-final.md#r129) y [epílogo](cierre-final.md#r133). |

**Limitación.** Las partidas con y sin recarga cubren los itinerarios registrados. Los ensayos de estados preparados aíslan ramas mutuamente excluyentes, por ejemplo liberar a la rata o liberar a Otis. No se dispone de una partida de la copia que recorra todas esas ramas con idénticas decisiones. Los límites de sonido, oclusión o temporización por escena se indican en sus fichas.

## R202

**Coincide la ejecución del motor en Windows y WebAssembly.** En la revisión 1.3.3 pasaron 22 pruebas de CTest. [Las dos rutas](rutas-1.3.3.json) coinciden en ubicaciones, instantes, lectura de la guía y pruebas de cuevas. [Las doce partidas de reclutamiento](tripulaciones-1.3.3.json) registran además la composición recuperada en cada paso. El [verificador](../verificar_fidelidad.py) comprueba el inventario cerrado de referencias, los enlaces locales y las dos trazas. Con rutas nuevas comprueba también todos los datos de las dos ejecuciones frente a los archivados.

| Ensayo del motor | Resultado |
|---|---|
| [Del mirador al final](../../tests/cobertura_recorrido.py) | Herman, 275 cambios y 769 comprobaciones de guardado. Tripulación, 226 cambios y 707 comprobaciones. En conjunto se visitan 87 ubicaciones y 178 pares dirigidos. |
| Bosque y cuevas | Se recorren 47 conexiones del bosque. La prueba independiente de cuevas cubre 58 entradas con 24 pares de puerta móvil, 20 cruces y 38 puertas. |
| [Seis órdenes de reclutamiento por dos finales](../../tests/tripulaciones.py) | 3.030 cambios y 179 conexiones dirigidas distintas. Las 36 recargas tras reclutar conservan los miembros acumulados y una única visita intermedia al barco por partida. |

**Limitación.** El registro de rutas compara dos compilaciones de Isla. La cobertura de las 87 ubicaciones incluye ambos finales y depende del conjunto de ubicaciones definido en el motor. No mide la proporción de fotogramas, combinaciones de objetos, ondas sonoras ni tiempos idénticos al original. Las comparaciones directas abarcan las rutinas y los datos descritos en las fichas.

### Escenas y acciones en Chromium

Pasaron 52 pruebas distintas sobre la web clásica de 1.3.3. Entre ellas, [la taberna](../../tests/taberna.py) recarga los relojes de la sala, [el grog](../../tests/grog.py) lleva las jarras a la cocina y ensaya las dos cerraduras y [el pueblo](../../tests/pueblo.py) recoge carne y cacerola, añade la carne al guiso y espera al fin del desplazamiento de la cámara en la calle. Las pruebas de interacción web utilizan el motor propio.

Para repetir la serie, sirve la carpeta que contiene `index.html`, `isla.js` e `isla.wasm` en la dirección local de las pruebas, `http://127.0.0.1:8138/`. Con la web arrancada, ejecuta desde la raíz en PowerShell.

```powershell
$casos = @(
    'aldea', 'arco', 'atajo', 'audio_cocina', 'bob', 'boda'
    'caidas', 'callejon', 'camino', 'campanilla', 'carcel', 'carla'
    'carta_carla', 'cartel', 'charca', 'circo', 'comensales', 'desenlace'
    'distancia', 'estofado', 'explanada', 'favor', 'fester', 'fuego_cocina'
    'gaviota', 'grog', 'herman_fuerte', 'iglesia', 'iman', 'jarron'
    'laberinto', 'luces_stan', 'mansion', 'muelle', 'otis', 'piratas'
    'platanos', 'pluma', 'presentacion', 'publicidad', 'pueblo', 'puente'
    'recogida_melee', 'retrato', 'retratos', 'salida_tienda', 'seguimiento', 'taberna'
    'transeuntes', 'umbral', 'vuelo_isla', 'web'
)
foreach ($caso in $casos) {
    python -B -X utf8 "tests/$caso.py"
    if ($LASTEXITCODE) { throw $caso }
}
```

### Reproducción de trazas y contrastes

Desde la raíz, `python -B research/verificar_fidelidad.py` comprueba las evidencias archivadas sin necesitar los discos. Para contrastarlas con partidas nuevas hacen falta los objetivos de pruebas nativo y web, Chromium de Playwright y Python. La carpeta de WebAssembly es la que contiene `prueba_recorrido.js` y `prueba_recorrido.wasm`. Adapta los directorios si has generado los proyectos en otra ubicación.

```powershell
$bin = 'build/isla-windows-x64/Release'
$web = 'build/isla-web'
ctest --test-dir build/isla-windows-x64 -C Release --output-on-failure
python -B tests/cobertura_recorrido.py "$bin/prueba_recorrido.exe" --web $web --json build/rutas.json
python -B tests/tripulaciones.py "$bin/prueba_recorrido.exe" --web $web --json build/tripulaciones.json
python -B research/verificar_fidelidad.py --rutas build/rutas.json --tripulaciones build/tripulaciones.json
```

Para los contrastes con la copia hacen falta los [datos y dependencias de investigación](../README.md). En una consola de desarrollo de Visual Studio, con los recursos generados por CMake en `build/isla-windows-x64`, se pueden repetir los apartados de azar, lanzamiento y catálogos.

```powershell
cl /nologo /std:c++20 /utf-8 /EHsc /I. research/sorteos.cpp /Fobuild/sorteos.obj /Febuild/sorteos.exe
python -B research/sorteos.py --comparar build/sorteos.exe
python -B research/inicio_grupo.py --comparar "$bin/prueba_debug.exe"
cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /Od /I. /Ibuild/isla-windows-x64 research/reloj_isla.cpp /Fobuild/reloj_isla.obj /Febuild/reloj_isla.exe /link /STACK:8388608
python -B research/lanzamiento_isla.py build/reloj_isla.exe
python -B research/reloj_isla.py build/reloj_isla.exe
python -B research/temblor.py "$bin/prueba_isla.exe"
foreach ($nombre in 'cobertura','objetos','rutas','conexiones','textos','respuestas') {
    python -B "research/$nombre.py" --check
}
python -B tests/respuestas.py
```
