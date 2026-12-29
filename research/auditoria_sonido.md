# Sonido clásico de la copia VGA

Ampliación de [la revisión anterior](fidelidad/cierre-sonidos.md) para R45, R51, R53, R59, R187, R197, R198, R200 y R201. Se miden tres cosas distintas.

- **Partida original**. [La sonda de juego](auditoria_sonido_vga.py) abre las instantáneas de la copia local en el [núcleo de referencia](partida_vga.py), usa clics y teclado, lee la memoria publicada y recibe PCM estéreo de 48.000 Hz. Muestrea las marcas una vez por fotograma VGA, unos 14,27 ms. Se usaron `svga` y 2.750 ciclos. Las medidas corresponden a esa emulación digital.
- **Rutinas originales aisladas**. [La sonda de control](auditoria_sonido.py) ejecuta en memoria las instrucciones de entrada, la cola y el controlador. Fija las entradas de detección, el estado de las ranuras y la fase del temporizador. Solo los registros de efectos entran en [el adaptador OPL de laboratorio](auditoria_opl.c). Este camino prescinde del mezclador del núcleo y de sus tiempos de carga.
- **Motor propio**. [La sonda C++](auditoria_sonido.cpp) usa el juego y su reproductor clásico antes de SDL, a 44.100 Hz. En la cocina avanza la escena y genera 1.470 muestras por paso. En las comparaciones de nivel dispara el mismo efecto aislado. Solo devuelve medidas, sin volcar audio ni partituras.

## Mezcla en partida

**R53, R59, R198 y R200 · Corregido.** Los efectos de la cocina estaban demasiado altos. También se midió el exceso lejos de la cocina. Por ejemplo, el primer segundo de AD 47 en la cárcel daba −22,53 dBFS en Isla y −25,13 en la copia. La [ganancia de los efectos](../engine/audio/effects.hpp) pasa de 0,25 a 0,25/√2, una reducción de 3,01 dB. La ganancia del reproductor de música se conserva. Los valores anteriores de [medidas.md](fidelidad/medidas.md#efectos) son históricos.

Cada columna de pico usa el máximo del RMS de ventanas consecutivas de 1/300 s, 160 muestras estéreo o 147 mono. Se cuenta desde la primera marca de ocupación del recurso. En las tomas repetidas se usa la mediana. Se conservan el mínimo, la mediana y el máximo de [la captura de referencia](auditoria_sonido_partida.json). En el tablón se descartan ventanas con otra orden cercana. Para AD 67 se excluye también el primer segundo tras un golpe o aleteo, pues el sonido puede continuar aunque deje de cambiar la marca. La tabla incorpora la [calibración de las voces](auditoria_sonido_rutas.md#r198). Las pruebas de [nivel](../tests/efectos.cpp) emplean tolerancias de 0,5 a 2 dB.

| Recurso y acción | Intervalo en ms | Pico de la copia en dBFS | Pico de Isla en dBFS | RMS de la copia e Isla en dBFS |
|---|---:|---:|---:|---:|
| 2, abrir el bar cinco veces | 0–1.000 | −17,47 | −18,44 | −31,25 / −32,14 |
| 3, cerrarlo cinco veces | 0–1.000 | −17,04 | −17,13 | −27,13 / −26,78 |
| 7, cuatro grupos de giros de la caja | 0–150 | −26,63 | −27,04 | −39,89 / −39,70 |
| 28, vapor al añadir la canela | 0–1.000 | −10,81 | −11,50 | −16,61 / −16,66 |
| 47, grog en la reja de la cárcel | 0–1.000 | −20,78 | −21,14 | −25,13 / −25,58 |
| 48, llenar la jarra | 0–1.000 | −21,77 | −22,02 | −22,97 / −23,46 |
| 67, hervor | 10–60 | −35,80 | −35,63 | — |
| 69, golpe de tablón | 10–60 | −16,39 | −17,06 | — |
| 70, aleteo | 200–250 | −27,21 | −27,86 | — |

**R51 · Medición directa con diferencia.** En la [ruta de Otis](ruta_vga_otis.py) AD 47 estuvo marcado 1.298,40 ms. La ventana con RMS superior a 0,0003 abarcó de 46,67 a 1.316,67 ms frente a 6,67–1.260 en Isla. La cola observada en esa partida llega unos 18 ms después de caer la marca. Es compatible con la liberación antes del corte programado tras 45 pasos. Desde la misma instantánea se eligió Usar la jarra 375 con la segunda celda, objeto 415. Se verificaron los bits 134 activo y 76 inactivo. AD 47 estuvo marcado 1.284,13 ms. Hubo señal entre 23,33 y 1.383,33 ms y el mismo RMS de −25,13 dBFS en el primer segundo. La siguieron AD 2 y 3 con picos RMS de −17,42 y −17,04 dBFS. La señal medida corresponde al conjunto de la escena. El tiempo posterior a la marca de 47 incluye la respuesta digital del mezclador.

**R45 · Medición directa con diferencia.** Tras [el último ingrediente](ruta_vga_mar.py), AD 28 estuvo marcado 3.153,23 ms. La señal superó el mismo umbral de 120,00 a 3.153,33 ms en la partida y de 6,67 a 3.026,67 en el disparo aislado. Su ancho difiere en 13,33 ms. La primera marca de AD 115 llegó 699,13 ms después de caer la de AD 28. La carga de los efectos y la espera anterior a la música forman parte del recorrido original.

**R53 y R59 · Medición directa.** El sonido de [la caja fuerte](ruta_vga_pagare.py) se relanza durante cada giro. Un corte de hasta dos fotogramas de la marca se considera parte del mismo grupo. Por eso se conserva tanto el número de marcas como el de grupos. Se comparan los primeros 150 ms de cada grupo y no el patrón íntegro de órdenes. AD 48 duró 1.112,92 ms y el hervor volvió en el mismo fotograma en que cayó la marca del vertido.

## Cocina y ranuras

**R59, R197 y R200 · Corregido.** En la [entrada a la cocina](ruta_vga_inicio.py), SC 156 ocupa la ranura 2, con contador de programa 5. Sortea un entero de 0 a 232 y cede una vez por ciclo. En la copia en reposo LS 201 ocupa la ranura 5. Primero se consume el sorteo global y después, si toca, LS 201 ordena AD 67 y sortea la demora entre 3, 6, 9, 12 y 15 pasos. El [reloj de la escena](../game/rooms/costa.hpp) y [el hervor](../game/rooms/cocina.hpp) usan ahora los mismos dos registros.

La sonda lee una vez ambos registros y la espera inicial de LS 201. En adelante compara en cada ciclo el valor de los dos registros, la demora y el estado de AD 67. **Los 600 ciclos coincidieron, con 200 inicios**. Duraron 61.267,02 ms en la captura y 60.000 ms nominales en Isla. Sobre 0,0001 por muestra, la mediana de la anchura del hervor fue 84,06 ms frente a 84,51. El RMS mediano por ciclo fue −37,84 frente a −37,37 dBFS. En tres ejecuciones consecutivas coincidieron los 200 inicios y la mediana de 84,06 ms. La duración de cada toma estuvo entre 61.267,02 y 61.281,29 ms.

| Ranura observada en el tablón | Guion | Efecto en el orden de ejecución |
|---:|---|---|
| 1 | LS 202 | El golpe pide 69 y mantiene congelada la ranura 2 durante las dos primeras cesiones. |
| 2 | SC 156 | Con estado 130 omite el sorteo. Con estado 2 lo ejecuta antes del hervor. |
| 3 | LS 206 | Puede solicitar el aleteo 70 antes de LS 201. |
| 5 | LS 201 | Sortea incluso cuando coinciden el hervor y el aleteo. |

Al vaciarse la cola en orden inverso, la llamada del aleteo llega al controlador después de la del hervor. En Isla se aplica primero el hervor y después el aleteo. El [planificador aislado](auditoria_sonido.py) y la ejecución de `Coast::step` coinciden antes y después de **701 pasos** en cinco vuelos iniciados con las mismas semillas. Son tramos de 31, 64, 136, 202 y 268 pasos. La sonda observa las ranuras y el audio en la partida, pero para comparar los 701 pasos fija el punto de salida en LS 202 y reproduce las dos cesiones.

El vertido interrumpe LS 201. Si el hervor acaba de arrancar, el controlador acepta a la vez 67 y 48 en grupos distintos. El primero se extingue por sí solo. Con el orden inverso, LS 215 llega a detener LS 201 antes del hervor. Tras 33 pasos se corta 48 y vuelve 67. Se verifican ambos órdenes en el controlador y el caso de solape en [la prueba de la cocina](../tests/pueblo.cpp).

[El guardado](../game/partida.hpp) preserva la fase de tres pasos de SC 156 y la demora del hervor. El lector conserva la compatibilidad con partidas que carecen de esos dos campos. [Pueblo](../tests/pueblo.cpp) compara 90 pasos con y sin recarga y rechaza una demora de 16. [Costa](../tests/costa.cpp) prueba la fase y los sorteos que la siguen. La medición de 600 ciclos acredita el reposo de la cocina. Las condiciones de congelación en otras escenas se prueban por rama y no se ha cotejado cada combinación posible de interrupciones.

## Música y transiciones

**R198 y R200 · Medición directa con diferencia.** Al regresar de la cocina al bar, la petición AD 101 se vio 970,23 ms después del cambio de sala. Transcurrieron 485,10 ms más hasta que avanzó el puntero del controlador. Se observa ese puntero en la memoria del programa y el nivel de salida, sin extraer la música. Las vueltas se miden entre reinicios del puntero. En Isla se toma el reloj del reproductor de la sala desde su activación.

| Medida desde la activación del controlador | Copia en ejecución | Isla |
|---|---:|---:|
| Primera muestra sobre 0,0003 | 107,77 ms | 114,17 ms |
| Primera vuelta con arranque | 22.743,31 ms | 22.347,51 ms |
| Vuelta siguiente | 22.657,67 ms | 22.235,49 ms |
| RMS de las dos vueltas | −19,57 dBFS | −20,95 dBFS |
| Pico de muestra | −4,06 dBFS | −7,86 dBFS |

La segunda vuelta dura un 1,9 % más en esta emulación. La diferencia es del mismo orden que el 2,1 % medido en el reloj de cocina. El [reloj de instrucciones AD](fidelidad/medidas.md#música) compara la secuencia de registros. El tiempo de salida incluye planificación y remuestreo. Se conserva el tempo nominal. La envolvente y la mezcla siguen siendo aproximadas.

En el sentido contrario, tras desactivarse AD 101 cambió la sala a los 42,79 ms. La mezcla superó 0,0003 hasta 376,90 ms. En las tres ejecuciones, ese último instante osciló entre 166,92 y 376,90 ms. El primer 67 se vio en espera a los 214,02 ms, activo a los 656,33 y audible a los 659,35. Por tanto, en esta entrada hay una pausa. Los tiempos de carga medidos corresponden al equipo emulado y no se añaden como esperas fijas a Isla.

**R187 · Corregido.** SC 128 activa el bit 453 al volver a Mêlée. EN 34 ya pide AD 103 en la calle alta. EN 78 lo conserva si sigue activo al entrar en la iglesia. El [selector del motor](../game/rooms/costa.hpp) iniciaba la música tarde. Se verifican seis combinaciones de las ramas de entrada y [la prueba del regreso](../tests/debug.cpp) cubre el cambio de sala. [Pueblo](../tests/pueblo.cpp) conserva el comportamiento de la visita anterior.

**R187 y R200 · Coincide la continuidad en el regreso.** En tres ejecuciones de la [vuelta a la iglesia](ruta_vga_final.py) el tema 103 entró en cola 870,35 ms después del cambio a LF 34. El controlador se activó a los 1.369,73 ms y apareció señal a los 1.475,38 ms. Abrir la puerta 447 encoló el efecto 2 durante 99,88 ms. La música conservó el puntero al cruzar a LF 78. Los 1.280 fotogramas observados desde la activación del tema mantuvieron la partitura sin reiniciar y las nueve voces de efectos libres. La sonda comprueba esos estados una vez por fotograma. La prueba aislada de AD 103 y 2 comprueba además la prioridad del controlador en los dos órdenes.

## Controlador y señal aislada

**R198 · Coincide en las órdenes.** La [sonda de control](auditoria_sonido.py) exige los resultados siguientes antes de emitir las mediciones.

- Al variar las respuestas de las tres detecciones, el despachador elige 0, 1, 2, 2, 3, 3, 3 y 3. Al fijar las tarjetas 0 a 4 se alcanzan respectivamente las entradas 1191B, 11922, 1213C, 12AFD y 139C9 en la imagen de prueba. En la partida se observaron la tarjeta 3 y la variable 48 igual a 3 antes de la [recarga de F5](auditoria_sonido_rutas.md#r201).
- SC 1 asigna las 19 variables de [temas](temas.json) en las cinco configuraciones. Normaliza 2 a 3 y en la rama 4 añade 50. Las 73 órdenes identificadas generan 310 ensayos directos y 220 con consulta de recurso, al variar la tarjeta y las marcas 0, 1, 128 y 129. EN 85 consulta el 114 antes de pedir el 112 en AD.
- Otros 160 casos de EN 28 varían el regreso, el número de pruebas, la tarjeta y la marca del tema. Otros 60 de EN 58 varían la tarjeta, la marca y la presencia de SC 64 suspendido. Se ejecuta el fragmento responsable de la decisión y se omiten las operaciones gráficas ajenas a ella.
- La cola admite diez peticiones, las vacía de atrás hacia delante y elimina las pendientes del mismo recurso al pararlo. Hay cinco pruebas de orden, cancelación y capacidad. En 26 cruces de música y efectos se confirma que el efecto se descarta durante la partitura y que solo vuelve ante una nueva petición. Se cruzan AD 101 con 67, 69 y 70, AD 103 con 2, AD 117 y 118 con 17 a 20, y AD 115 con 28 en ambos órdenes.
- La [tabla de las 77 ejecuciones](auditoria_sonido.csv) cubre los 70 efectos, dos vertidos y cinco vuelos. Hay 23.456 pasos, 195 órdenes y 33.276 escrituras de registro. Las voces activas antes y después de cada paso coinciden. En los nueve efectos cíclicos se ordena parar tras 60 pasos y se observan 15 más. Para el 47 se incluye la parada de la cárcel en 45. La prueba falla si cambia una de las voces.

**R198 · Corregido.** La forma 3 del [oscilador](../engine/audio/music.hpp) usaba un solo pulso por vuelta. En el modelo OPL, un tono aislado de 48,55 Hz dio un máximo espectral a 97 Hz y un 50,6 % de muestras bajo el 2 % del máximo. La forma correcta repite el primer cuadrante en cada semiciclo. [La prueba](../tests/efectos.cpp) cubre la fase negativa de la modulación y ambos semiciclos.

**R198 y R201 · Diferencias pendientes de síntesis.** La [tabla](auditoria_sonido.csv) conserva dos ensayos del mismo flujo de escrituras. En `opl` se aplican todas las de una interrupción a la misma muestra. En `buffered` se usa la cola de escritura del modelo OPL, que puede distinguir la desactivación y el nuevo ataque de una voz. El código de la copia en 131A0–131B7 intercala dos bucles de espera entre escrituras. La sonda no reproduce la duración de cada instrucción de la CPU física.

Las columnas `first` y `last` del CSV son índices de ventana desde cero, ambos inclusive. Se exige RMS superior al mayor entre 0,0003 y el 1 % del máximo de cada serie. `correlation` compara las envolventes RMS. En la vía inmediata, en 65 de 70 efectos la primera ventana difiere a lo sumo en una unidad. La última queda dentro de ese margen en 22 de 70 y ambos extremos en 22 de 70. La correlación mediana es 0,923. El modelo OPL aislado tiene otra escala de salida. El RMS de Isla queda 3,48 dB por encima en la mediana, de modo que la calibración de volumen se ha hecho contra la mezcla de partida.

Con el búfer la correlación mediana es 0,949. AD 15 pasa de 0,612 a 0,997. Su última ventana pasa de 73 a 598, igual que en Isla. En 51 y 56 el último índice cambia de 518 a 191 frente a 192 en Isla. En 66 la correlación sube de 0,090 a 0,930. En el tablón 69 queda en 0,795 y 0,867 frente a 0,942 y 0,966 de la medición anterior. La comprobación de su pico en partida mantiene la tolerancia de 1 dB. El contraste con ambos relojes impide atribuir todo el desvío de las colas al motor. Quedan por separar los tiempos de escritura de la respuesta de cada envolvente. La [segunda medición](auditoria_sonido_rutas.md) contrasta el arranque, la cartela, el barco, las recargas, el muelle y el final en ejecución completa. La prueba aislada de un efecto y los cruces de AD 117 y 118 no acreditan el sonido de toda una escena. Siguen fuera de esta medición la latencia de altavoces, las tarjetas físicas, el resultado acústico de las ramas RO y WA y las salidas de cada plataforma.

## Reproducción

Hace falta la copia VGA local en `MONKEY`, las dependencias de las sondas de [reloj](reloj_mirador.py) y [partida](partida_vga.py), NumPy y la cabecera generada `recursos.hpp`. Los comandos suponen herramientas de MSVC x64 y una compilación nativa en `build/win`. El controlador se comprueba por sí solo con `python -B -X utf8 research/auditoria_sonido.py`.

Para generar el CSV se usaron `opl3.c` y `opl3.h` de [Nuked OPL3 1.8](https://github.com/nukeykt/Nuked-OPL3/tree/267ec689abd2792469698a85bec1ebb4d57254ce) bajo [licencia LGPL](https://github.com/nukeykt/Nuked-OPL3/blob/267ec689abd2792469698a85bec1ebb4d57254ce/LICENSE) en `build/opl`. Esta dependencia se limita a la biblioteca de investigación.

```powershell
cl /nologo /std:c++20 /EHsc /Od /bigobj /utf-8 /I. /Ibuild/win /Fobuild\sonido.obj /Febuild\sonido.exe research\auditoria_sonido.cpp /link /STACK:33554432
cl /nologo /LD /O2 /Ibuild\opl /Fobuild\ research\auditoria_opl.c build\opl\opl3.c /Febuild\refopl.dll /link /IMPLIB:build\refopl.lib
python -B -X utf8 research/auditoria_sonido.py --probe build/sonido.exe --opl build/refopl.dll --csv > build/medidas_sonido.csv
```

Para la mezcla se usa el núcleo cuya huella fija [Partida](partida_vga.py). Se pueden aprovechar directamente las diez instantáneas de la ruta. Las mediciones de referencia se hicieron con capturas intermedias de las rutas de [inicio](ruta_vga_inicio.py), [Otis](ruta_vga_otis.py), [pagaré](ruta_vga_pagare.py), [mar](ruta_vga_mar.py) y [regreso](ruta_vga_final.py). Se restaura cada instantánea en un proceso independiente. Con varias restauraciones seguidas en el mismo núcleo se llegó a detectar señal residual antes de comenzar AD 103. La sonda verifica el silencio en los 100 ms anteriores a esa activación. El [recorrido integrado](partida_completa_vga.py) permite obtener las marcas en un mismo directorio.

```powershell
python -B -X utf8 research/partida_completa_vga.py --ruta herman --orden CMO --estados --hasta invitacion --salida build/partidas
python -B -X utf8 research/auditoria_sonido_vga.py build/sonido.exe --states build/partidas --cycles 600 --bar --route --church
```

Sin opciones extra basta con `cocina.estado`. Con `--bar` se añaden `muelle`, `cocinero`, `exterior` y `pescado`. Con `--route` se añaden `jarras`, `otis_grog`, `credito_tienda` y `antes_canela`. La segunda celda reutiliza `otis_grog` en un proceso nuevo y se puede probar con `--single segunda_celda`. Con `--church` se añade `invitacion`. Se puede elegir una sola toma con `--single`, por ejemplo `--single invitacion`. Los registros iniciales, la fase de audio, las marcas de carga y el número de ventanas aptas pueden variar entre ejecuciones. La comparación de cocina toma la semilla observada al comienzo de cada prueba. Las instantáneas son del emulador y se usan solo para situar las mediciones.
