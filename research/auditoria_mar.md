# Auditoría VGA de la travesía

Esta revisión amplía [el inventario anterior de la travesía](fidelidad/cierre-mar.md). Sus R remiten a ROADMAP en `3fa9686`. La base de trabajo fue `34b2abd`. Las cifras usan pasos del motor a 30 Hz. Un ciclo normal del guion abarca tres pasos.

## R200 · Tripulación en cubierta

**Corregido.** [La sonda de cubierta](auditoria_mar.py) ejecuta las ramas de LS 204, OC 267, SC 14, SC 17 y SC 32 en la copia VGA. [El programa de contraste](auditoria_mar.cpp) entra desde el estado de la receta, en cubierta y con los pies en (114,125). Usa clic secundario, teclas y clics sobre rótulos o sobre la escena. [El motor](../game/puzzles/tripulacion.hpp) ya mantiene oculta la botonera hasta terminar la respuesta, hace las pausas, distingue el papel disponible del recogido y conserva los gestos de los actores 8, 4 y 5.

| Acción | Medida del original y del motor |
| --- | --- |
| Preguntar por los muchachos o por el tiempo | Respuesta de 4 en 66 o 117. Control en 132 o 204. |
| Pedir ayuda | Los tres miran al protagonista. El actor 8 habla en 123 y el control vuelve en 258. |
| Enseñar el mapa | La pregunta acaba en 99. SC 14 cede dos veces. El tema queda usado en 105. Los 11 cambios siguientes empiezan en 108, 141, 144, 168, 192, 216, 219, 243, 246, 270 y 273. Las respuestas llegan en 297, 429 y 468. Control en 534. |
| Acusar de motín | Las dos opciones del submenú llevan a la misma respuesta. Control en 477. Un clic en la escena activa el verbo por defecto, lo lee y vuelve a pronunciarlo en 483. Control en 546. |
| Volver a cuidar el barco | La fila de salida y el clic en la escena principal devuelven el control en 102. |
| Agotar temas | Primera vez en 171. Al repetir, en 78. El bit 502 solo cambia al responder el tripulante. |
| Mirar, empujar o tirar | La última frase permite cambiar de verbo desde 120 o 210, aun visible. El actor 4 conserva el gesto 11. |
| Usar a solas, con tinta, cuerda o vino | Hay tres respuestas distintas. Las cuatro aceptan otro verbo sin esperar al final del texto. |

Coinciden 24 rutas, 1.875 muestras de estados y capas, 66 menús con 104.559 píxeles de tinta y 69 páginas con 88.892 píxeles de texto y contorno. Los menús empiezan en (0,145), sin números impresos, con filas de ocho píxeles. La acusación ocupa dos líneas y la definición, tres. Se comparan la máscara de texto, las celdas y las posiciones del guion por separado. La sonda fija la semilla al salir del primer sondeo del menú. Supone que SC 14 entrega el resultado antes de que LS 204 lo lea en el mismo ciclo. Si la ranura de entrada va después, aún puede haber una cesión más. Falta medir esas ranuras a lo largo de una partida natural.

**Corregido.** LS 205 escoge un tripulante cada 93 pasos. En 373 muestras de reposo se obtuvieron 12 sorteos, en el orden 8, 5, 5, 8, 4, 4, 5, 5, 5, 4, 8, 5. Se aisló este guion del resto de consumidores del generador. [El guardado](../game/partida.hpp) conserva reloj, actor y postura en un sufijo opcional. Se comprueban 24 restauraciones y la carga sin sufijo en el motor.

## R45 y R71 · Guiones simultáneos

**Coincide.** En la misma [sonda de cubierta](auditoria_mar.py), las órdenes de OC 260 y 264 reservan LS 251 con marca F. EN 19 reserva LS 205 sin ella. En las ocho combinaciones de esas dos órdenes y los cuatro modos de SC 18, los estados de las ranuras pasan a 1 y 129. La mecha sigue avanzando. Su demora final de 120 deja la ranura lista al ciclo 21. El contador de reposo conserva las 180 unidades hasta SC 19 y después necesita 31 ciclos. [La prueba nativa](../tests/sopa.cpp) abre el menú con la mecha encendida y comprueba el disparo en vacío y la pausa de LS 205. [El avistamiento](../game/puzzles/sopa.hpp) deja la tripulación en reposo durante la escena de modo 1.

**Pendiente.** Se han comprobado las ranuras de cada modo, sin reproducir en partida todos los anidamientos de 0 y 3. La sonda omite la limpieza de la orden y el movimiento de cámara. La orden del efecto 29 no mide el retraso hasta el altavoz.

## R45 y R83 · Efecto 28 y transición de la sopa

**Comparación directa con límite.** [La sonda de SC 105](auditoria_mar_vapor.py) ejecuta las rutinas x86 de la interrupción del reloj, el controlador AD 28, la espera y la consulta de actividad en la misma memoria. La consulta 00CF lee el indicador original de DS:5B34. Se registra la petición de 115 sin reproducir esa pieza. Se omiten marcha y dibujo, ya medidos por [la sonda de travesía](reloj_barco.py). Se varían cuatro fases del controlador y las 48 posiciones posibles del contador al pedir el efecto.

| Casos preparados | Primera consulta libre | Solicitud de música | Mareo | Comienzo del cierre |
| --- | --- | --- | --- | --- |
| 42 | 90 | 108 | 171 | 234 |
| 150 | 93 | 111 | 174 | 237 |
| Motor | 93 | 111 | 174 | 237 |

El indicador baja entre las interrupciones 1.429 y 1.432. En la fase 4, un desfase de 8 permite verlo en el ciclo 30 y uno de 9 lo traslada al 31. Los recuentos describen entradas de prueba. Se desconoce la frecuencia real de cada fase. Se mantiene la variante del ciclo 31, que a 30 Hz supera las 133.429 muestras de control. Quedan sin medir la fase de arranque en una partida completa y la combinación del cierre de imagen, el cursor y la salida de audio en una única captura.

## R65 y R69 · Inventario y cacerola

**Corregido.** [La sonda de la cacerola](auditoria_mar_olla.py) despacha eventos de SC 4, comprueba los reenvíos y la distancia en SC 2, ejecuta las ramas de OC 176 y contrasta [las acciones del motor](../game/rooms/costa.hpp). El original da un destino en (197,126). Se coloca al actor en ese punto al comprobar la distancia. Antes de aplicar el objeto, SC 2 ejecuta el gesto 10 de espaldas durante 12 pasos con la celda 39. En ese intervalo el motor bloquea nuevas órdenes.

Se contrastaron 44 casos, 19 con reenvío del objeto de inventario, 31 con texto y 16 con salida a SC 105. Cada uno de los ocho ingredientes se probó primero y último en los dos órdenes. Se incluyeron la tinta repetida, la sopa acabada y el intento sin receta. En las 28 vías sin cambio de escena, SC 4 acepta Mirar con la frase aún visible. Se comprueba la orden de sonido mediante su identificador.

OC 176 en 0442 retira libro 80, pluma 81, papel 91, marcapáginas 92, llave 175 y carta 940. Se verificaron los seis con la cacerola primero y los reenvíos de 80, 81 y 175. Ninguno suma un ingrediente. El papel perdido elimina el tema del mapa sin borrar el bit de conocimiento de la receta. [Las pruebas de sopa](../tests/sopa.cpp) descartan los seis mediante clics, guardan y recargan tras cada uno, añaden tinta después y comprueban que libro y carta no reaparezcan en la isla. El registro de [la sopa](../game/puzzles/sopa.hpp) conserva el formato anterior si no hay descartes nuevos.

**Pendiente.** Se contrasta el estado con 91 perdido y la rama de OC 179 con 91 como argumento. Esto no demuestra una orden física de quemar el papel en la interfaz original. Tampoco se ha observado una selección física que haga llegar el pétalo al fuego en 00D9. La sonda empieza en los eventos de panel y de escena.

## Otros límites del inventario anterior

| Grupo | Qué falta |
| --- | --- |
| [R63](fidelidad/cierre-mar.md#r63) | Frecuencia del orden inverso entre LS 200 y SC 49 en la casa de Meathook. El caso del papel se contrasta arriba. |
| [R65](fidelidad/cierre-mar.md#r65) | Marcha completa en tierra y variantes previas de catalejo, collar y navegante. |
| [R125](fidelidad/cierre-mar.md#r125) | Se conserva el contraste previo de vuelo. Esta pasada añade la prueba nativa de libro y carta descartados. |
| [R149](fidelidad/cierre-mar.md#r149) y [R167](fidelidad/cierre-mar.md#r167) | Latencia acústica de los postes y ejecución original de la orden completa tras el descenso. |
| [R169](fidelidad/cierre-mar.md#r169) | Activador jugable del bit 321 y recarga original con directorio, texto y cursor simultáneos. |
| [R200](fidelidad/cierre-mar.md#r200) | Dos partidas completas con el mismo historial de entrada y semilla, incluidos los consumidores globales del generador. |

## Reproducción

Los tres contrastes requieren la copia local en `MONKEY`, las dependencias de las sondas Python y los encabezados generados de la edición VGA. En Windows, desde una consola de desarrollo x64, ajustar la ruta de compilación a la carpeta que contiene los encabezados generados. Los binarios y las trazas se guardan en `build`.

```powershell
$generados = "build/isla-windows-x64"
cl.exe /nologo /std:c++20 /utf-8 /bigobj /EHsc /permissive- /MD /DNDEBUG /Od /I. /I"$generados" research/auditoria_mar.cpp /Fo:build/auditoria_mar.obj /Fe:build/auditoria_mar.exe /link /STACK:33554432
python -B -X utf8 research/auditoria_mar.py build/auditoria_mar.exe
python -B -X utf8 research/auditoria_mar_olla.py build/auditoria_mar.exe
python -B -X utf8 research/auditoria_mar_vapor.py build/auditoria_mar.exe
```

Ejecutar también `prueba_sopa` y `prueba_pueblo`. [Gestos](gestos_barco.py) y [voces](voz_barco.py) admiten la ruta de `prueba_sopa` como argumento para repetir el contraste anterior.
