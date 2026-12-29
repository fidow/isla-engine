# Del prólogo a la taberna en la copia VGA completa

La [sonda de navegador](partida_web.py) ejecuta la copia aportada por el usuario dentro de js-dos 6 y Chromium. El [observador](partida_web.js) lee el segmento de datos y los repintados de 320 × 200. Las órdenes entran por teclado y ratón. El disco virtual se crea en memoria, sin partidas previas, y se descarta al cerrar el navegador. El servidor temporal escucha en `127.0.0.1` y el navegador bloquea las demás direcciones.

## Reproducción

Se necesita la edición VGA estudiada, Playwright con Chromium y la distribución local de js-dos 6 en `web/vendor`. También se puede indicar `--vendor RUTA`. Cada arranque pide el saludo aceptado por la copia. Las pulsaciones de esa pantalla se excluyen del registro de entradas.

Desde una consola de desarrollo de Visual Studio, con los recursos de Isla Engine disponibles, se puede preparar el [recorrido C++](partida_web.cpp) y ejecutar las capturas así.

```
python -B -X utf8 tools/recursos.py build/recursos.hpp
cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /I. /Ibuild research/partida_web.cpp /Fobuild/partida_web.obj /Febuild/partida_web.exe /link /STACK:33554432
python -B -X utf8 research/partida_web.py --datos RUTA --ciclos 2000
python -B -X utf8 research/partida_web.py --datos RUTA --ciclos 3000
python -B -X utf8 research/partida_web.py --datos RUTA --ciclos 2000 --ruta retrato
python -B -X utf8 research/partida_web.py --datos RUTA --ciclos 3000 --ruta retrato
python -B -X utf8 research/partida_web.py --datos RUTA --ciclos 2000 --ruta guardar --rapido --fotogramas
python -B -X utf8 research/partida_web.py --datos RUTA --ciclos 3000 --ruta guardar --rapido
python -B -X utf8 research/partida_web_comparar.py --motor build/partida_web.exe build/partida_web_barrido-2000 build/partida_web_barrido-3000
python -B -X utf8 research/partida_web_comparar.py build/partida_web_retrato-2000 build/partida_web_retrato-3000 build/partida_web_guardar-2000 build/partida_web_guardar-3000
```

El [comparador](partida_web_comparar.py) acepta una carpeta o su `traza.jsonl`. La sonda guarda las marcas y capturas en `build/partida_web_RUTA-CICLOS`. `--salida` cambia el sufijo para conservar ensayos distintos. `--fotogramas` añade un PNG por repintado fuera de la pantalla de saludo. Todos los resultados locales se quedan fuera del repositorio.

## Qué se compara

- `cycle` marca el comienzo de un ciclo o un cambio de sala. Al leer en mitad de una instrucción puede quedar una coordenada antigua junto a otra nueva. `late` guarda la última muestra disponible antes del cambio de contador. Si coinciden dos salas en un mismo valor de reloj se conserva la entrante.
- `frame` registra cada envío al lienzo VGA y su huella de imagen. El reloj virtual del emulador avanza incluso dentro de un turno de CPU. Los milisegundos se refieren al reloj virtual de la copia.
- `actors` incluye identificador, sala, X, Y, orientación, acción, zona, marcha, escala bruta, traje y límites de velocidad por eje. `slots` incluye ranura, guion, estado, puntero y tipo. Se registran también el contador general, variables seleccionadas, cámara, mensaje, entrada de usuario, paleta y azar.
- Los estados de movimiento reúnen X, Y, orientación y cámara en orden, agrupando solo las repeticiones consecutivas. En el paseo automático del muelle también se cotejan **todos los ciclos**, incluidas las repeticiones. La secuencia de voces indica qué personaje habla y cuándo se apaga el texto.

## Resultados de la comparación directa

Los arranques completos a 2.000 y 3.000 ciclos configurados dieron 2.413 y 2.487 repintados. Ambos llegaron al bar con las mismas órdenes. Al comparar con el motor, la prueba se detiene ante cualquier diferencia de posición, orientación, cámara, control, puerta o contador nominal de lectura.

| Tramo | Resultado | Evidencia |
| --- | --- | --- |
| Prólogo, sala 10 | Coincide la secuencia | SC 149 pasa de cámara 320 a 0 y presenta 17 carteles en las filas previstas. Se observaron los punteros del guion tras imprimir cada cartel y el rectángulo de tinta. |
| Mirador, sala 38 | Corregido | Las 74 configuraciones coinciden. El primer dibujo aparece en (312,73) y la bajada a (257,92) ocupa 11 desplazamientos de frente. El giro del vigía y el del protagonista hacia la izquierda pasan un ciclo de frente. Las poses 7 y 8 duran seis ciclos cada una. [Prueba del mirador](../tests/mirador.cpp) y [motor](../game/rooms/mirador.hpp). |
| Diálogo del mirador | Corregido | Coinciden los 12 turnos con sus silencios, las 25 páginas y sus contadores normalizados a seis unidades por ciclo. La espera entre intervenciones se separa de la lectura de las páginas seguidas. [Medición independiente de los contadores](reloj_mirador.py). |
| Cartela, sala 96 | Coincide | 92 ciclos efectivos en ambos arranques y 276 pasos en el motor. La entrada de usuario permanece desactivada durante el mirador y la cartela y vuelve en el primer ciclo del muelle. |
| Muelle, sala 33 | Corregido | Las 189 configuraciones coinciden. El tramo inicial conserva 8/2 hasta X=21 aunque LS 202 ya pidió 12/4. El ciclo 1 muestra (10,76), el 90 llega a (346,133) con cámara 136 y seis ciclos después queda en 184. Cuatro clics en (250,128) llevan a (715,132) con cámara 552. La puerta pasa de 15 a 31 al abrir. [Prueba de la costa](../tests/costa.cpp). |
| Taberna, sala 28 | Corregido | La entrada queda en (66,126). Clic en (313,65) y 72 configuraciones coincidentes. LS 201 consulta X antes del movimiento y recorre 40 franjas de ocho píxeles desde el ciclo siguiente al cruce de X=320. La marcha termina en (330,137). [Cámara y proyección](../game/rooms/costa.hpp), [guardado del barrido](../game/partida.hpp) y [regresión](../tests/pueblo.cpp). |

### Límites de la sincronía

| Medida desde la entrada en sala o el clic | 2.000 | 3.000 | Motor a 30 pasos/s |
| --- | ---: | ---: | ---: |
| Sala 38 | 65.613 ms | 65.080 ms | 1.905 pasos |
| Sala 96 | 10.113 ms | 9.834 ms | 276 pasos |
| Primera franja del bar | 3.509 ms | 3.408 ms | paso 96 |
| Cámara a los seis segundos | 192 | 208 | 232 |
| Última franja del bar | 7.661 ms | 7.418 ms | paso 213 |

**Limitación.** En el prólogo se comparó la variable 14 al mostrar cada cartel con el [reloj nominal](reloj_prologo.py). Las marcas difirieron entre 0 y 3 unidades a 2.000 y entre 0 y 1 a 3.000. En el mirador se observaron 629 y 632 ciclos efectivos frente a 635 nominales. Carga de sala, interrupciones y repintado varían al cambiar de CPU. Las medidas separan la duración observada del orden de movimientos y de las esperas calculadas. No acreditan igualdad de mezcla de audio ni equivalencia píxel a píxel.

### Retrato y guardado en la copia

**Medición directa.** El clic secundario en (105,90) abre la sala 79 con efecto 128. Desde la primera mutación de las filas de 3456 hasta el borrado de la bandera 4FAF se midieron 121 ms y ocho repintados a 2.000 y 72 ms y cinco repintados a 3.000, ambos sin saltar el prólogo. Tras la opción 4 se volvió a la sala 28 con efecto 129, sin otra disolución. El tiempo de carga previo queda excluido. El número de imágenes enviadas al lienzo puede ser inferior al de actualizaciones internas.

**Comprobación funcional independiente.** En ambos perfiles, F5 guardó en el disco virtual, se cruzó la sala hasta (330,137) y cámara 320, y F5 restauró (66,126), orientación 1, cámara 0, puerta abierta y control. En Isla Engine se comprobó aparte que guardar en los pasos 180, 181 y 182 y cargar reproduce todas las franjas restantes. La [regresión de la taberna](../tests/taberna.cpp) incluye una partida antigua en reposo. El [recorrido completo](../tests/recorrido.cpp) verificó 709 guardados. Las sondas de [giro](giro_mirador.py) y [entradas](entradas_mirador.py) también pasaron las 460 órdenes y los dos accesos con las cuatro orientaciones previas. Las pruebas no intercambian archivos entre ambos formatos.
