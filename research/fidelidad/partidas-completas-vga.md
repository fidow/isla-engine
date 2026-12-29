# Partidas completas con la copia local

## Método

El [piloto](../partida_completa_vga.py) arranca una copia temporal de los discos. Seguir la [preparación de la referencia](partidas-vga.md). En el directorio raíz ejecutar

```powershell
python -B -X utf8 research/partida_completa_vga.py --ruta herman --orden MCO --recargas --estados --salida build/partidas/H-MCO-recargas
python -B -X utf8 research/partida_completa_vga.py --ruta tripulacion --orden CMO --estados --salida build/partidas/T-CMO-continua
```

Las rutas recorren el [arranque](../ruta_vga_inicio.py), [pueblo y duelos](../ruta_vga_pueblo.py), [tesoro](../ruta_vga_tesoro.py), [mansión](../ruta_vga_otis.py), [reclutamiento](../ruta_vga_tripulacion.py), [astillero](../ruta_vga_stan.py), [travesía](../ruta_vga_mar.py), [isla](../ruta_vga_isla.py) y [desenlace](../ruta_vga_final.py). Herman hace primero esgrima y la tripulación busca primero el tesoro. C, M y O corresponden a Carla, Meathook y Otis. El orden ha de incluir las tres letras exactamente una vez.

`original.json` registra las huellas de los discos y el núcleo, los mandos, la frecuencia, las visitas a salas, los puntos de control y las recargas. `eventos.jsonl` recoge los cambios de sala, cámara, control, posición, generador aleatorio, inventario visible, órdenes y mensajes en el reloj de vídeo y el de muestras de audio. Los puntos guardan capturas. Con `--estados` se conservan también el segmento de datos y el estado de ejecución local. El piloto juega desde el arranque en todas las variantes. Si falla o se detiene por `--hasta`, el campo `completa` queda a falso. Los estados de ejecución sirven para investigar un incidente fuera de la partida medida.

## Primera serie

| Final | Orden | Cargas | Cuadro de créditos | Puntos | Entradas | Cambios de sala e inicio |
|---|---|---:|---:|---:|---:|---:|
| Herman | COM | 0 | 692526 | 264 | 1532 | 341 |
| Herman | MCO | 3 | 673470 | 270 | 1527 | 333 |
| Tripulación | CMO | 0 | 655967 | 262 | 1449 | 325 |
| Tripulación | MOC | 0 | 670673 | 261 | 1460 | 325 |
| Tripulación | OMC | 3 | 669477 | 265 | 1517 | 327 |

El recuento empieza al arrancar. Incluye tiempos de lectura y espera del piloto. Las duraciones y los encuentros fortuitos varían. La verificación del final comprueba la escena de salida y la llegada al último cartel de SC 127. Estas cifras miden la copia original. El cierre de cada pareja exige comprobar por separado el recorrido y el estado de Isla.

## Prueba de carga

El [menú de guardado](../guardado_vga.py) recibe F5 y las órdenes del jugador en el mapa de Mêlée una vez reunida la tripulación, en la aldea al obtener la cabeza y en el acantilado. Antes de cargar se camina para verificar que la restauración tiene efecto. X antes, después de caminar y tras cargar en la primera serie con recargas.

| Lugar | Herman MCO | Bytes | Tripulación OMC | Bytes |
|---|---|---:|---|---:|
| Mapa | 77 → 57 → 77 | 22486 | 72 → 107 → 72 | 22446 |
| Aldea | 405 → 288 → 405 | 25574 | 405 → 288 → 405 | 25550 |
| Acantilado | 110 → 120 → 110 | 25576 | 110 → 120 → 110 | 25544 |

Las seis restauraciones recuperaron la ubicación, la escena física, la cámara, la ficha del personaje, el inventario visible y el control. La primera serie conserva el inventario completo y el saldo en los segmentos de datos. En las siguientes se leen además al guardar y volver. El comparador conserva los cambios del reloj, las ranuras y el azar. La igualdad de los campos anteriores deja por comprobar la continuidad exacta de todos los guiones en marcha.

## Cruce de las dos trazas

[Primera serie de doce parejas con Isla 1.3.10](parejas-1.3.10.csv). Incluye los dos desenlaces, los seis órdenes de incorporación y 21 usos de F5. Se comprobaron las huellas RGB de 3.179 capturas originales. La segunda ejecución de las entradas de cada partida de Isla produjo el mismo archivo byte a byte.

El [comparador](../parejas_vga.py) identifica una ruta por el desenlace, el orden real de incorporación y las cargas. Lee los bits 89, 88 y 76 y verifica el personaje que aparece en el último regreso a la isla. Contrasta los sucesivos estados previos a las acciones seleccionadas. Al reclutar primero a Otis, Isla va del muelle a la taberna sin volver al mapa. En esas rutas se omite la marca intermedia del mapa y se mantiene el control de las tres incorporaciones. Las conversaciones a pantalla completa se asocian a su retrato. Las salas virtuales de la vuelta y las fases 24, 28 y 31 del desenlace se traducen a la vista correspondiente. Se conservan en columnas distintas la sala de lógica, el retrato, la fase y la correspondencia física.

| Medida | Coincidencias en 1.566 marcas |
|---|---:|
| Vista o sala correspondiente | 1.566 |
| Doblones | 1.566 |
| Miembros reclutados | 1.566 |
| Inventario completo con repeticiones y orden | 1.310 |
| Sala, X, Y, dirección y cámara a la vez | 932 |

Se conserva cada diferencia, incluidos los desvíos de tiempo desde la llegada al muelle. Las órdenes y las esperas entre dos marcas pueden variar. El reloj relativo y la semilla acumulada no permiten por sí solos atribuir una diferencia a un guion concreto. Los estados de azar de los dos pilotos ya difieren en el muelle. Las 256 diferencias de inventario se repiten en varios puntos. Por ejemplo, cambian las jarras que quedan después de abrir la cerradura y la identificación de la cerveza en el astillero. Para separar una elección distinta de un fallo se repite la acción con el mismo inventario previo.

En una de las 21 recargas se leyó un cambio en el primer byte del cursor entre la lectura de la carga y la captura siguiente del mismo refresco. El campo `cursor_inestable` lo registra. Se conservan y comparan ambas lecturas de F5, el desplazamiento de control y la mochila en las capturas adyacentes. La columna `capturas_verificadas` mide la integridad del archivo RGB de la copia. La igualdad visual de una pareja se mide aparte con el [comparador de imágenes](comparacion-vga.md). Ninguna de las doce parejas se da por cerrada con estos recuentos.

Para repetir una pareja con el binario de [recorrido](../recorrido_vga.md) de la versión elegida, generar la referencia como se describe arriba y ejecutar

```powershell
python -B -X utf8 research/recorrido_vga.py build/registro/traza.exe --ruta herman --orden MCO --medir
python -B -X utf8 research/parejas_vga.py build/recorrido-vga build/parejas build/partidas/H-MCO-recargas --reproducir build/registro/traza.exe --exigir sala equipo doblones
```

Al pasar varias carpetas de referencia se genera un resumen conjunto, un JSON de diferencias y un CSV detallado por pareja. La opción `--matriz` exige las 24 combinaciones. Si se usa `--sin-imagenes`, la salida indica que faltó el control de integridad de las capturas.

## Cola de las luciérnagas

La partida de [pueblo](../../tests/pueblo.cpp) alcanzó la sala 212 con el personaje en (154,84) y ambas luces apagadas, sin espera y con el arranque terminado. [El lector](../../game/rooms/luciernagas.hpp) rechazó ese guardado. En la fase apagada, al igual que en la brillante, la rutina de proximidad espera sin encender si el personaje se mantiene a 40 píxeles o menos. La [regresión de carga](../../tests/isla.cpp) usa los dos recorridos observados y exige conservar los campos al restaurar, permanecer apagadas junto al personaje y reanudar la secuencia a 41 píxeles. El [contraste de luces en partida](ampliacion-duelos.md) confirma el contador cero y la marcha posterior.

## Matriz completa de 1.3.12

El [resumen de partidas](parejas-1.3.12.csv) conserva las 24 combinaciones de dos finales, seis órdenes y dos formas de jugar. [El resumen de imágenes](imagenes-1.3.12.csv) separa 44 ubicaciones lógicas. Se utilizaron los discos locales sin cambiar su contenido. Cada partida original se jugó desde el arranque hasta los créditos usando el teclado y el ratón. En las doce partidas con recargas se grabó mediante F5 en el mapa tras el último recluta, en la aldea y en el acantilado. Las demás no restauran estados durante el recorrido. Los puntos internos de comprobación de Isla recrean una segunda instancia sin cambiar la partida en curso.

| Medida | Original | Motor |
|---|---:|---:|
| Partidas completas | 24 | 24 |
| Órdenes registradas | 36.200 | 59.032 |
| Visitas registradas por cada piloto | 7.908 | 6.108 |
| Restauraciones aplicadas a la ruta | 36 | 36 |
| Intervalo en minutos desde el muelle a los créditos | 152,52 a 163,51 | 148,57 a 162,92 |

Se verificaron las huellas RGB de 6.360 capturas originales. La reproducción de las entradas de cada partida del motor dio exactamente la misma traza, incluidos los cambios de sala y las recargas. Entre los 3.124 puntos emparejados se obtuvieron las siguientes medidas.

| Coincidencia | Puntos |
|---|---:|
| Sala o vista equivalente | 3.124 |
| Reclutas y saldo de doblones | 3.124 |
| Inventario completo ordenado | 2.784 |
| Pie, orientación, sala y cámara juntos | 1.924 |
| Los dos registros globales de azar | 0 |
| Los 64.000 píxeles VGA, incluido el puntero | 48 |

Los puntos miden la situación antes de la orden siguiente, o inmediatamente después de la carga. La vista equivalente tiene en cuenta primeros planos y salas físicas reutilizadas. El azar incluye todos los consumidores desde el arranque y el tiempo empleado en elegir opciones. Las entradas de los pilotos y las velocidades de avance de los diálogos difieren. La diferencia acumulada de reloj entre motor y copia va de −612,08 a +453,21 s. No permite estimar un factor de velocidad común. Se usan también pruebas con semilla y fase iguales para estudiar los sorteos.

La imagen se compara en la [herramienta de partidas](../imagenes_parejas_vga.py) tras la reproducción independiente de las órdenes, sin fijar manualmente las posiciones. Se cuentan los cambios RGB y los cambios de los seis bits de cada canal. La mediana es de 320 píxeles de escena y 1.223 en el panel. Si se restringe a las 1.924 vistas con posición, orientación y cámara iguales, las medianas quedan en 100 y 492. En 602 vistas con la cámara igual, los cambios del escenario se limitan a un cuadrado de 19 por 19 píxeles alrededor del ratón, incluidos los casos sin cambios. No se descuentan esos píxeles de los resultados. Es una señal para localizar diferencias, sin atribuirles automáticamente una causa.

El recuadro de 320 × 144 se compara además por coordenadas de mundo, sin completar las partes que no se solapan. Las filas restantes se comparan como panel. Cuando hay un primer plano o una escena a pantalla completa, la división sigue siendo geométrica. Un solo cuadro igual tampoco verifica la trayectoria. El [registro](../../FIDELITY.md) mantiene cada fila abierta hasta completar sus controles específicos.

### Repetición

Los datos 1.3.12 corresponden al motor y a la selección de marcas de `15186af`. Para reproducir esa serie usar los pilotos de dicha revisión con [el generador de informe](../imagenes_parejas_vga.py) en la misma carpeta `research`. En las actualizaciones que siguen, la ruta de reclutamiento y varias marcas cambian. Generar primero las 24 trazas y originales siguiendo las instrucciones anteriores. Usar una única carpeta por partida completada, sin mezclar intentos. El siguiente ejemplo usa nombres cortos para el directorio de cada juego.

```powershell
$partidas = Get-ChildItem build/partidas -Directory | Where-Object {
    $informe = Join-Path $_.FullName 'original.json'
    $_.Name -match '^[HT]-[CMO]{3}-(continua|recargas)(-[a-z])?$' -and
    (Test-Path -LiteralPath $informe) -and
    (Get-Content -LiteralPath $informe -Raw -Encoding utf8 | ConvertFrom-Json).completa
} | Select-Object -ExpandProperty FullName
python -B -X utf8 research/parejas_vga.py build/trazas build/pares @partidas --reproducir build/registro/traza.exe --matriz --exigir sala equipo doblones
python -B -X utf8 research/imagenes_parejas_vga.py build/registro/traza.exe build/trazas build/imagenes @partidas
```

El informe HTML abre doce comparaciones cada vez. Se filtra por ruta, sala, nombre de la marca y coincidencia de posición. Las capturas, estados y registros completos permanecen en la carpeta local. El CSV de cada partida incluye las huellas SHA-256 de ambas imágenes, números de paso y cuadro, zonas y rectángulo de cambios. La opción `--solo-csv` evita generar las láminas y el HTML.

## Cruce de 1.3.13

La [segunda matriz completa](parejas-1.3.13.csv) reutiliza las mismas 6.360 capturas originales. Las 24 trazas del motor, con 57.144 entradas y 36 cargas aplicadas, se reprodujeron byte a byte. Se conservan las comprobaciones del original por separado de esa prueba de repetibilidad.

- El original mantiene el paquete de mentas 409 tras ofrecerlo a Otis. En la primera serie desaparecía de la mochila del motor. El [control de posesión](../../game/rooms/carcel.hpp) y la [prueba de segunda entrega](../../tests/pueblo.cpp) cubren ahora la etiqueta, el uso, la entrega y la posición respecto al pastel.
- El piloto de Isla [recoge el pollo después de la inmersión](../../tests/recorrido.cpp) en los seis órdenes. Los ocho perfiles con Otis primero pasan por la misma marca que la copia antes de entrar al bar. Esto añade ocho puntos de medida. La [fuga de Otis](../../tests/ruta_otis.hpp) hace dos trasvases. La variante de tres sigue cubierta por separado.
- La [marca de la bodega](../parejas_vga.py) sigue a la recogida de cuerda, pólvora y vino. En el barco fantasma la comparación usa coordenadas de mundo, ya que las correcciones de cámara cambian la posición de pantalla. Se identifica el segundo clic sobre la escotilla al volver a Ir a tras usar la llave.
- En los **3.132 puntos** coinciden la vista correspondiente, los doblones, los reclutas, la cantidad y el orden de los objetos. También coinciden el pie, la orientación y la cámara en 2.292. Hay 612 diferencias de X, 542 de Y, 373 de orientación y 281 de cámara. Pueden coincidir en la misma marca.
- Persisten diferencias de los dos registros de azar en todos los puntos. El desfase final entre recorridos va de −590,88 a +513,72 s. Estos datos incluyen los tiempos de elección de los pilotos. Los [ocho encuentros](../recorrido_vga_viajeros.py) y los [35 accesos del bosque](../recorrido_vga_azar.py) se comparan también con la misma semilla de entrada y por ciclo. Reproducen 604 y 6.329 ciclos, respectivamente.

Para esta serie, añadir `inventario` a la lista de `--exigir` del comando anterior. Las trazas 1.3.12 y 1.3.13 tienen distinto itinerario. El verificador de cada revisión compara la secuencia completa de salas de su piloto.

El [detalle por sala de esta revisión](imagenes-1.3.13.csv) registra 45 imágenes de pantalla completa idénticas, 116 escenas y 828 paneles iguales en seis bits. En 660 tomas con la cámara igual, los cambios de escena se limitan al entorno del ratón, incluidos los cuadros sin diferencias. La mediana es de 285 píxeles de escena y 968 de panel. El subconjunto con pie, orientación, sala y cámara coincidentes tiene medianas de 108 y 619. En el muelle y la carpa la comparación conjunta delata la disposición de la mochila incluso con un estado de pertenencia idéntico. Se mantiene la comprobación específica de los controles y las filas.

## Cruce de 1.3.15

El [resultado por partida](parejas-1.3.15.csv) procede de las 24 rutas de la copia local. Se conservaron las 6.360 capturas originales. Las 59.976 entradas del motor incluyen ahora el desplazamiento del inventario con Q y A. Se verificó la reproducción de las 24 trazas completas, incluidas 36 recargas en las doce que las llevan. Coinciden la ubicación lógica, los reclutas, el saldo y el orden de los objetos en las 3.132 marcas. Coinciden pie, orientación y cámara en 2.388. Los dos registros globales de azar difieren en las 3.132. El tiempo total del motor respecto a la copia va de −541,75 a +336,36 segundos. El número de combates, la ruta del mapa, el tiempo de respuesta del piloto y la cadencia de la copia intervienen en esa diferencia.

El [desglose visual](imagenes-1.3.15.csv) reúne 44 ubicaciones. A seis bits por canal, sin borrar el cursor, coinciden 122 escenas superiores, 1.624 paneles inferiores y 86 cuadros completos. El panel del muelle al llegar, el de la cocina tras recoger la cacerola y el de la carpa al aceptar el reto son idénticos en las 24 rutas. En el muelle quedan 23 o 24 diferencias en la escena superior, todas en los trazos de la cruz del ratón.

### Ajustes de los puntos de comparación

La [selección de acciones](../parejas_vga.py) usa el orden de las entradas. El final de la esgrima se toma tras el encuentro automático del mapa. La excavación empieza ante la orden de Usar, después de caminar. La primera cosquilla y la recogida de la raíz se miden antes de la orden siguiente a cada interacción. Esas cuatro correcciones explican las 96 coincidencias de posición adicionales respecto a la primera medición de esta misma versión. En el pasillo se toma la segunda orden de marcha. Las dos ofertas de Stan se miden en el menú de opciones y en la repetición de la oferta final. Persisten diferencias de posición y cámara en el astillero.

### R39 y D018. Selección de la cacerola

La [sonda de la carpa](../filas_vga.py) vuelve al mismo estado después de pulsar Dar. Se da un clic real, se aparta el puntero y se leen las variables 108 y 110. El objeto señalado puede figurar en 108 aunque el clic se haya rechazado. Solo el valor 132 de la segunda variable identifica la espera de un destinatario.

| Objeto | Identificador | X inclusiva | Y inclusiva |
|---|---:|---|---|
| Cacho de carne | 331 | 176–252 | 152–159 |
| Cacerola | 333 | 176–218 | 160–167 |
| Pescado | 378 | 176–216 | 168–175 |

Las [294 medidas de la copia](filas-1.3.15.json) coinciden con las cajas exportadas por cada una de las 24 trazas. La malla contiene 94 abscisas por fila y cuatro puntos adicionales por fila para ambos bordes verticales. Incluye la columna contigua al último píxel con tinta. Los 28 puntos auxiliares de la cocina, circo, bodega y playa comprueban únicamente la copia. Los clics en (85,193), (28,191) y (130,193) mantienen el inventario. La orden anterior en (170,175) queda fuera de las tres cajas.

[El recorrido](../../tests/ruta_circo.hpp) verifica los extremos y da el objeto al actor. La partida nueva conserva la lista de seis filas al embarcar y al llegar a la isla. Los guardados antiguos por páginas mantienen su lectura y permiten entrar a la lista. [El ensayo web](../../tests/circo.py) verifica las negativas de los dos hermanos, la entrega, el pago y la recarga. Compara los dos banderines y el reloj de SC 156 tras reproducir dos veces los mismos 66 pasos. Los ensayos de [Mêlée](../../tests/lista_melee.py), [barco](../../tests/lista_barco.py) e [isla](../../tests/lista_isla.py) comprueban el desplazamiento y la selección persistente en Chromium.

Para repetir la medición se necesitan los estados de inicio y una partida que haya pasado por la bodega y la playa. El segundo comando reutiliza los valores publicados. El [comparador de imágenes](../imagenes_parejas_vga.py) y el resumen se generan con los comandos de la sección de repetición, añadiendo `inventario` a `--exigir`.

```powershell
python -B -X utf8 research/filas_vga.py build/trazas/H-CMO-continua.jsonl --inicio build/partidas/inicio --partida build/partidas/H-CMO-continua
python -B -X utf8 research/filas_vga.py build/trazas/H-CMO-continua.jsonl --releer --muestras research/fidelidad/filas-1.3.15.json
```

[El contraste interno de Windows y WebAssembly](tripulaciones-1.3.15.json) compara 3.036 cambios de sala en los seis órdenes de reclutamiento con dos finales, 179 conexiones distintas y 36 recargas. Es una medición de reproducibilidad entre plataformas. Los 24 recorridos frente al original siguen abiertos hasta resolver las diferencias visuales, temporales y de estado.

## Cruce de 1.3.16

Las [24 parejas](parejas-1.3.16.csv) incluyen 6.360 capturas originales y 58.548 entradas del motor. El piloto guarda la cabeza del navegante antes de desandar la cueva y reconoce el brazo de la entrada fija incluso cuando la cabeza señala en esa dirección. Se reprodujeron las 24 trazas completas. En las 3.132 marcas se conservan la sala lógica, los reclutas, el saldo y el orden del inventario. La posición, orientación y cámara coinciden en 2.802, 414 más que en la medición anterior. El rango de tiempos acumulados va de −406,78 a +461,99 segundos en el motor respecto a la copia. Los dos registros globales de azar siguen siendo distintos en las 3.132 comparaciones.

Las 330 diferencias de posición se reparten entre el fuerte, la presa, la fuga y la terraza (96), las cinco entregas de fruta (120), la explanada, la nariz y el balanceo (72), la entrega de la llave (24) y la entrada del laberinto (18). Hay que distinguir el desplazamiento del jugador de los casos en que el piloto elige otro destino. En el laberinto puede tocar una entrada distinta según el estado del generador. El retrato de LF 86 incluye la coordenada del actor y el punto que se ve tras la proyección en la sala. Se conserva la primera en `x_mundo_isla` e `y_mundo_isla`.

El [cotejo visual](imagenes-1.3.16.csv) vuelve a cubrir 44 ubicaciones. En 128 parejas coincide toda la zona superior y en 1.618 coincide el panel. Las coincidencias de pantalla completa pasan de 86 a 84. Se ha ganado una en la tienda. Quedan 158 píxeles distintos en las marcas `jarra` y `cosquillas_2` de T-MCO continua y 152 en `boda_2` de H-CMO con recargas. Ninguno está en la zona del puntero. Los comandos de la sección anterior generan los ficheros de nuevo. El informe local se abre en `build/imagenes46/index.html` al dar a la herramienta ese directorio de salida.

La [comprobación en Windows y WebAssembly](tripulaciones-1.3.16.json) incluye seis órdenes de reclutamiento, los dos finales y 36 recargas internas. El [censo](rutas-1.3.16.json) comprueba además las 47 conexiones del bosque y el regreso por las 58 entradas de las 24 composiciones del laberinto. Estas dos últimas pruebas son internas.
