# Mapas y playas de la isla en VGA

Se arrancó la [ruta local](ruta_vga_isla.py) desde la playa con el barco intacto.
La [sonda](auditoria_litoral.py) vuelve a seis marcas de esa ruta y añade sus
propios puntos de prueba en el directorio privado de la partida. Los pasos de
30 Hz de Isla Engine se agrupan de tres en tres. La copia se muestrea al
cambiar Var[11], tomando la última presentación de cada ciclo.

## Reproducción

Compilar [auditoria_litoral.cpp](auditoria_litoral.cpp) con las mismas
inclusiones y recursos generados que [prueba_isla](../tests/isla.cpp).
Se necesitan las marcas `isla_playa`, `isla_tres_platanos`, `isla_este`,
`isla_presa`, `isla_fuga` e `isla_mono_mapa`. Las capturas, los estados y
las trazas de la copia local quedan en la carpeta de la partida.

```sh
python -B -X utf8 research/auditoria_litoral.py build/litoral
python -B -X utf8 research/auditoria_litoral.py build/litoral --ruta build/normal --capturar
python -B -X utf8 research/auditoria_litoral.py build/litoral --ruta build/normal
```

* La primera orden contrasta 65 trayectos de barca en siete sectores, los 20
  puntos de interés y 2.306 ciclos. Usa los recursos y las rutinas originales
  de selección, proyección y marcha mediante [este oráculo](auditoria_mapa.py).
  Los sectores de mar nordeste y sudeste de LF 4 se prueban de forma aislada.
* Las dos órdenes siguientes capturan y repiten el cotejo. Los 53 recorridos
  de la partida suman 1.959 ciclos. Se comparan posición y rumbo desde el
  primer paso o giro hasta el reposo. Cuando cambia la sala se coteja la
  coordenada estabilizada, después del guion de entrada. Tres de los casos
  llegan a [la grieta](grieta.md) en 10, 10 y 38 ciclos.
* El cotejo de composición usa 22 estados con 11 cuadros útiles cada uno.
  Se reconstruye el reparto medido en el original, incluidos rumbo, altura y
  escala. Se excluyen los 24 píxeles de la cruz en los mapas y las filas
  144–199 del panel de las playas. El cuadro de refresco tras la restauración
  se descarta. El cuerpo pequeño del mono se coteja contra las poses posibles
  de su acción. Esta comparación comprueba la composición, sin determinar por
  sí sola el reloj ni el orden de los sorteos. Se contaron 14.301.056 píxeles
  en 242 cuadros, sin diferencias.
* En las cinco travesías animadas el motor calcula el movimiento, los giros y
  las estelas. Se alinea la fase de la primera marca de cada partida. Se
  comparan los cuatro actores 8–11 ciclo a ciclo, incluida su retirada. La
  prueba aísla la zona de 4 × 3 del mono en LF 2 y los 24 píxeles del cursor
  de mapa. Quedan 22.006.928 píxeles en 344 cuadros.

## Cobertura por ubicación

| Sala | Composición | Partida y correcciones | Falta comprobar |
| --- | --- | --- | --- |
| 2, selva | 33 cuadros y 68 en movimiento | 16 trayectos, giros, salida a 3, 5, 18 y 20. El mono sigue visible al embarcar. El clic sobre su imagen en la barca se proyecta al agua. | Sincronía de todos los primeros rótulos, tránsito de LS 202 a LS 200 y fase de reposo del mono. El actor 10 se detalla abajo. |
| 3, oeste | 33 y 35 en movimiento | 12 trayectos, salida a 2, 4 y 130. Se recupera el píxel tapado por el primer plano en (274,155). Cero diferencias en la travesía completa. | Acceso al fuerte con SC 40 activo y salida norte por tierra en la misma partida. |
| 4, centro | 22 y 70 en movimiento | Tres trayectos reales de barca y cruce a 3 y 6. Tras la presa se llega a (147,151). Se coteja el río ya abierto y el par de aves. | Dos sectores sin entrada directa identificada, fase de la riada y rótulos durante el vuelo. Actor 10. |
| 5, este | 44 y 141 en movimiento | 11 trayectos, cruce a 2 y 6 y playa 131. En (167,116) vuelven a ocultarse dos píxeles del caminante. | Confluencia de los buitres y el seguimiento del mono camino de la explanada. Actor 10. |
| 6, norte | 44 y 30 en movimiento | 11 trayectos, cruce a 4 y 5 y playa 132. Se cotejan el estado al huir de la aldea y ambas llegadas por mar. | Transición completa desde la aldea hasta el primer rótulo y llegada por tierra desde la zona superior de LF 4. Actor 10. |
| 20, sur | 33 cuadros | Llegada a pie y en barca, palmeras, ramas de plátanos, cámara en 56 y 184 y gaviotas detrás del decorado. | Ciclo completo de las aves y entrada de Herman durante el aterrizaje. |
| 130, oeste | 11 cuadros | Aproximaciones desde LF 3, barca equipada, nota en arena y gaviotas. [Retirada de Herman](auditoria_isla_directa.py). | Primer plano de cada pose de Herman al cruzarse con Guybrush y ciclo completo de las aves. |
| 131, este | 11 cuadros | Aproximaciones desde LF 5, botella, barca, palmera y gaviotas. | Comparación animada al recoger la nota, recargar y volver sin la botella. |
| 132, norte | 11 cuadros | Aproximaciones desde LF 6, barca, mensaje, palmera y gaviotas. | Comparación animada de la lectura del mensaje y transiciones con Herman presente. |

Los [ensayos nativos](../tests/mapa_mono.hpp) cubren la llegada, la zona de
profundidad, las tres fases de la estela y la persistencia del destino del
mono. Al embarcar en LF 2, LS 200 aún puede caminar dentro de la caja 7.
Una orden exterior selecciona la 16, sin camino. La posición se conserva,
pero una recarga que olvide la caja volvería a permitir caminar. Se probaron
cuatro fases de esa espera y 168 pasos después de cada recarga. [El ensayo
de depuración](../tests/debug.cpp) cubre el desvío tras cinco ciclos hacia
una salida y el regreso desde LF 5 a la playa en 74 ciclos.

## R101 y límite del actor 10

**Corregido.** SC 36 arranca una marca cada tres ciclos durante la marcha.
SC 35 toma la posición y el rumbo previos al siguiente paso de los actores y
retira la marca ocho ciclos después. En los 344 ciclos, la sala, la posición
del protagonista, la orientación y las posiciones y orientaciones de todas
las marcas coinciden. El clic y el comienzo de la estela pueden quedar
separados por uno, dos o tres ciclos.

**Limitación comprobada.** B8F1 lee el plano desde 1D76h más el actor. Los
actores 8 y 10 reciben caja 255 y un índice ajeno a la única máscara de estas
salas. La clase que B8FF comprueba en 228Ch fuerza el plano cero del actor 8.
El 10 conserva el índice y E24E lee la palabra de 6F28h más dos veces ese
índice. El resultado depende del contenido de otras tablas y de las
direcciones que les asignó el juego. La sonda localiza las dos páginas
mediante una tira de 64 píxeles de su fondo y coteja únicamente los bits de
la zona de dibujo de la marca. Se compara una segunda salida del motor sin
el actor 10 para aislar exactamente los píxeles afectados. El motor conserva
la estela íntegra.

| LF | Índice leído | Píxeles propios del actor 10 | Ocultos por la lectura ajena a la máscara |
| --- | --- | --- | --- |
| 2 | 44 | 360 | 206 |
| 3 | 41 | 60 | 0 |
| 4 | 170 | 310 | 8 |
| 5 | 120 | 840 | 444 |
| 6 | 174 | 62 | 24 |

En esta ejecución se encontraron 682 diferencias y las 682 corresponden a
esos bits. El contador puede variar al entrar con otra fase de SC 36.
El cotejo exige que no quede ninguna diferencia sin justificar en la zona
analizada. Los planos de otros actores y la señal del monitor quedan fuera
de esta excepción.

## R23. Azar compartido en las salas 2 a 6

La [sonda](auditoria_azar_isla.py) parte de siete estados de la copia local. En LF 2 toma el ciclo anterior al primer movimiento del mono. En las otras salas toma el primer ciclo disponible. Lee la posición de los actores, la ranura de SC 24 y los registros de azar en 544Ch y 5564h. El [motor](auditoria_azar_isla.cpp) recibe esos datos iniciales una sola vez. Después avanza tres pasos por ciclo sin inyectar resultados.

Con el código de cbed3b2 y la misma sonda sin la asignación del nuevo campo lateCaption, fallaron 576 de 576 ciclos. Faltaba el sorteo de SC 24 y el mono usaba un generador independiente. Al repetir un destino, LS 200 debe sortear la espera en esa misma vuelta. Tras la corrección coinciden los dos registros en los 576 ciclos y la posición y dirección del mono en los 82, 78 y 80 ciclos de LF 2. Cada una de las otras cuatro salas aporta 84 ciclos.

Para repetir, compilar la sonda como prueba_isla. El primer comando mide la copia con los estados costa_* de la auditoría del litoral. El segundo usa las [medidas registradas](auditoria_azar_isla.json).

```sh
python -B -X utf8 research/auditoria_azar_isla.py --motor build/az48.exe --ruta build/az48ref --capturar --salida build/az48.json
python -B -X utf8 research/auditoria_azar_isla.py --motor build/az48.exe --repetir research/auditoria_azar_isla.json
```

[Las pruebas de guardado](../tests/mapa_mono.hpp) comprueban cuatro fases y 168 pasos tras cada carga. Son pruebas internas. El orden inicial de los guiones se lee de la copia en cada tramo. R23 sigue abierta para el azar acumulado entre salas y la salida del circo.
