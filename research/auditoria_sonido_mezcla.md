# Mezcla, arranque, bucles y fin de las voces VGA

La [medición anterior](auditoria_sonido_rutas.md) separaba las órdenes del programa de la salida de sonido. Esta pasada añade la señal desde la primera entrada hasta el fin o las dos primeras vueltas de cada tema, el relevo de voces, las solicitudes de los fuegos y dos perfiles alternativos de arranque. Los datos publicados contienen magnitudes y marcas de tiempo. No se guardan las grabaciones.

## Cómo leer las medidas

**Copia en ejecución.** La [sonda](auditoria_sonido_mezcla.py) repite las entradas de partidas del usuario con el [núcleo de referencia](partida_vga.py), VGA a 2.750 ciclos y salida PCM de 48.000 Hz. Se observaron 267.844 cuadros en 19 tramos independientes, 17 escenarios y dos repeticiones del final con otras rutas. El contador de posición, el puntero de la partitura y los grupos de efectos se muestrean cada cuadro, aproximadamente 14,27 ms. Las órdenes que hayan entrado y salido entre dos lecturas no quedan registradas.

**Motor.** El [comparador nativo](auditoria_sonido_mezcla.cpp) mide la salida del reproductor a 44.100 Hz. En cada transición se comparan seis ventanas, delimitadas por −500, −100, −20, 0, 20, 100 y 500 ms respecto al cambio del controlador. Para las paradas se aísla la pista saliente en el motor. Si en la partida entra otra después, las ventanas posteriores contienen ambas señales hasta el fin de la primera. El cruce sin hueco se reproduce en el comparador cuando aparece en la traza.

**[Resultados](auditoria_sonido_mezcla.json).** `levels` contiene 32 intervalos y `edges` 35 cambios, con dos vueltas de cada uno de los doce bucles, ocho finales y tres salidas de 118. Los tres valores de nivel son el pico absoluto, la raíz de la potencia media (RMS) y el RMS de la diferencia entre muestras contiguas, en dBFS. Esta última medida también depende de la frecuencia de muestreo. `onsets` guarda la primera señal sobre el umbral en ms, el primer cuadro con teclas activas y el ataque de Isla en ms. Una cola anterior puede dar señal en el instante cero. El inicio de un grupo tampoco garantiza que ya haya aparecido su sonido.

| Promedio del error absoluto en 32 intervalos | Antes del ajuste | Después |
|---|---:|---:|
| Pico, dB | 3,0446 | 0,7477 |
| RMS, dB | 1,5674 | 0,3757 |
| RMS de la diferencia entre muestras, dB | 3,3138 | 1,4097 |

La diferencia RMS queda por debajo de 0,54 dB en cada uno de los 32 intervalos. En 112 aún hay 2,29 dB de diferencia de pico en la segunda vuelta y en 116 hasta 6,37 dB en la diferencia entre muestras. Los promedios no demuestran la identidad del timbre o de la fase.

## R51

**Coincide la duración principal. Queda una diferencia de ataque y cola.** Las [dos rejas](auditoria_sonido_rutas.md#r51) dieron 360 o 361 ventanas de 1/300 s sobre −60 dBFS RMS en la copia y 361 en Isla. Los [180 ensayos](auditoria_sonido_reja.json) acotan la espera anterior a la apertura del canal y el apagado de 47. Los márgenes por cuadro no permiten separar un retardo constante del mezclador. Variar la fase al soltar la voz en el operador aislado también varía la cola débil. Fijar una demora para las dos rejas contradiría las mediciones de una de ellas.

Las [pruebas de la cárcel](auditoria_pueblo.md#r51) registran SC 67, LS 204 y las tres instancias de LS 207. El [vertido](auditoria_sonido.md#mezcla-en-partida) incluye el relevo de 48 por 67 en cocina. Esta toma de audio no certifica el dibujo de las antorchas.

## R53

**Coincide.** [Apertura y cierre de las dos tiendas](auditoria_pueblo.md#r53), [órdenes y gestos por ciclo](fidelidad/ciclos-vga.md#inmersión-aves-y-puertas) y [niveles de los dos efectos de puerta](../tests/efectos.cpp). Se conserva el contraste previo de la partida. No se ha contado otra visita a las tiendas como una prueba independiente de los gestos.

## R71

**Coincide la decisión de mantener la mecha. Queda una diferencia de entrega.** Desde `canon_cargado` se repitieron los [dos disparos](auditoria_sonido_disparo.py) en [tres rutas](auditoria_sonido_disparo.json). Las marcas de recurso de 29 y 30 se solapan incluso en vacío, entre 28,54 y 499,40 ms. Sus grupos de sonido nunca se solapan en ese caso. El de 30 cae entre 57,06 y 71,33 ms antes de que entre el de 29. Las dos órdenes de LS 251 pertenecen al mismo ciclo. En Isla salen en ese paso y se comprueba que la salida posterior es igual a la del cañón solo.

Con el personaje dentro, los grupos de la copia coinciden durante 584,98 a 599,27 ms. Isla conserva 30 durante 18 pasos, 600 ms. El RMS de los 600 ms siguientes al inicio de 29 da entre −15,14 y −15,06 dBFS en la copia y entre −15,52 y −15,50 en la mezcla del motor. El cañón solo daría entre −16,01 y −16,00. En cada registro, `levels` recoge siete ventanas de 600 ms desde −600 a +3.600 ms, con copia, motor y cañón aislado. El valor nulo indica silencio.

Las [interrupciones y la mecha](auditoria_mar.md#r45-y-r71--guiones-simultáneos) y los [niveles de 29 y 30](auditoria_mar.md#r71-y-r149--mecha-disparo-y-cable) conservan sus propios límites. En vacío no se trasladó la espera de entrega del controlador a un retraso del guion.

## R73

**Coincide el consumo del reloj. La duración real difiere.** La [sonda de interrupciones](auditoria_sonido_reloj.py) lee el divisor en 03D1 del controlador. La instrucción 12F77 lo reduce módulo 26 incluso sin partitura. Se evitan extremos con el manejador aún en curso. Se contrasta el recuento con el avance del pulso y su fracción de 1/256 dividido por el tempo. En las [ocho ventanas de 110 y 104](auditoria_sonido_reloj.json) ambos cálculos dan exactamente el mismo número de interrupciones. El pulso final es 32.706 en 110 y 2.462 en 104 en los cuatro perfiles.

| Ciclos configurados | 110 observado, ms | 104 observado, ms | Exceso durante el tramo estable de 104, ms | Resto de los bordes de 104, ms |
|---:|---:|---:|---:|---:|
| 2.500 | 98.735,396 | 9.260,021 | 84,485 | −8,976 |
| 2.750 | 98.749,667 | 9.260,021 | 71,808 | +3,701 |
| 3.000 | 98.721,146 | 9.245,750 | 61,763 | −0,525 |
| 3.500 | 98.592,729 | 9.245,750 | 70,214 | −8,976 |

En Isla 104 usa 4.347 interrupciones nominales, 405.037 muestras y 9.184,512 ms. En la [toma de la cartela](auditoria_sonido_rutas.md#l96) y en esta repetición de la ruta completa se midieron 9.245,75 ms, una diferencia de 61,238 ms. El proceso de la tabla a 2.750 ciclos dura un cuadro más. De sus 648 intervalos estables se obtienen 4.342 interrupciones, equivalentes a 9.173,942 ms a la frecuencia nominal, y 9.245,750 ms medidos por PCM. Al margen de los bordes, la máquina ya ha empleado 71,808 ms adicionales.

En 649 intervalos del muelle sin música, el error absoluto del mismo método no supera 1,545 ms. En 110 el exceso durante la parte estable alcanza entre 6.932 y 7.081 ms frente al reloj nominal. No se ha introducido una pausa fija en el motor. El desfase aparece mientras se ejecuta la pista, cambia con la carga y no se conoce su magnitud en una tarjeta física. Las [92 imágenes y la llegada al muelle](partida_web_inicio.md#l96--cartela) y los [controles y la recarga](partida_web_guardado.md) se verifican por separado.

## R105

**Coinciden las prioridades, las pausas de guion comprobadas y la salida del camarote.** Las [tres rutas de la cubierta](auditoria_sonido_rutas.md#r105) alternan seis tramos de 111 con silencios, la caja 53 y los grupos de ambiente. Las peticiones del efecto de puerta durante 111 no abren un grupo. El [contraste de 540 pasos](fidelidad/cierre-sonidos.md#r105) compara los inicios y las paradas de esos grupos. El [camarote y la llave](auditoria_final.md#r105-y-r200--camarote-y-llave) aportan 1.151 muestras de movimiento y congelación de SC 73 en 50 recorridos.

**Diferencia de reloj.** En esta toma se mantuvo el barco en pantalla hasta medir 26.224,688 y 26.124,833 ms para las primeras dos vueltas de 111. Isla da 25.605,488 y 25.508,299 ms. La caja 53 dura 1.783,500 frente a 1.702,948 ms y su primera señal aparece a los 152,667 y 152,177 ms respectivamente. El desfase de duración está en los [intervalos de 53 y 111](auditoria_sonido_mezcla.json), separado de la decisión de entrar o salir de un ambiente.

## R133

**Corregido el corte brusco.** En la primera ruta, el RMS de los 20 ms siguientes a la orden de fin de 117 es −43,936 dBFS y el de los 80 ms siguientes −47,882. Antes, el motor eliminaba ambas ventanas de liberación. Ahora da −42,732 y −47,268. Al abandonar 118 hacia la presentación, las tres tomas dan entre −23,524 y −21,720 dBFS en los primeros 20 ms, donde antes se producía silencio en el motor. Ahora este da entre −22,142 y −21,826. En dos tomas el controlador pasa brevemente por cero y en la tercera se observa directamente 118 → 100.

El [reproductor](../engine/audio/music.hpp) libera las voces al apagar la tecla y deja sonar las ranuras que la nueva pista todavía no ocupa. La [salida SDL](../engine/platform/audio.hpp) resta las muestras en cola que se descartan al cambiar de tema. Una carga de partida inicia otra sesión. La [prueba nativa](../tests/efectos.cpp) comprueba las dos transiciones, la parada y el avance con datos en cola. `edges` y `before.edges` conservan la comparación con el ajuste anterior. −180 es el valor de la sonda cuando no hay señal.

**Límites de tiempo y mezcla.** La última intervención de 117 dura 56.444,458 ms en la copia y 56.260,658 en Isla. Las primeras vueltas de 118 duran 44.173,917 y 44.016,979 ms en la copia y 43.917,460 y 43.761,088 en Isla. En la primera ruta, entre 20 y 100 ms después del fin de 118, el RMS es −23,360 en la partida y −27,909 dBFS en la cola aislada. No se asigna a una sola pista el sonido de las ventanas posteriores cuando ya ha entrado la siguiente.

## R135

**Coinciden las prioridades y los efectos elegidos en los casos comprobados.** En tres partidas se midieron 52 intervalos de un solo efecto activo durante al menos 500 ms. Estas son las medianas de los primeros 500 ms de cada grupo y la misma ventana del motor. El [registro](auditoria_sonido_mezcla.json) conserva mínimos, medianas y máximos en `fireworks`.

| AD | Tomas | Pico de la copia, dBFS | Pico de Isla, dBFS | RMS de la copia, dBFS | RMS de Isla, dBFS |
|---:|---:|---:|---:|---:|---:|
| 17 | 12 | −9,483 | −10,307 | −19,966 | −20,418 |
| 18 | 10 | −9,826 | −10,465 | −22,178 | −22,739 |
| 19 | 11 | −5,908 | −6,427 | −16,943 | −17,463 |
| 20 | 19 | −5,753 | −6,327 | −15,590 | −16,044 |

La [regresión de audio](../tests/efectos.cpp) comprueba los cuatro picos y RMS con márgenes de 1 y 0,75 dB respectivamente, además de la exclusión de los cuatro efectos durante 117 y 118. Son márgenes de regresión basados en las medidas. No equivalen a igualdad de muestras.

Se vieron dos peticiones bloqueadas por música en cada ruta, de 18, 17 y 19 respectivamente. Durante los créditos no se activó ningún grupo en ninguna de las tres rutas. El [contraste de figuras y guiones](auditoria_final.md#r133-y-r135--retrato-fuegos-y-créditos) distingue los casos con SC 159 congelado de los que continúan sorteando sin dibujar ni producir efecto audible. Los ciclos de las figuras se cotejan con los registros de azar y los intervalos reales de entrada de cada toma.

## R165

**Corregida la continuidad del juramento al muelle.** Los [tres recorridos](auditoria_sonido_rutas.md#r165) confirman 117 antes de entrar en 33, el relevo por 118, la parada y el silencio en 35. El [estado de reproducción](../game/cinematics/muelle.hpp) conserva el avance durante las vueltas. El [ensayo nativo](../tests/pueblo.cpp), las [cargas F5](auditoria_sonido_guardado.py) y la [prueba de navegador](../tests/audio_muelle.py) cubren la marcha, el salto y la recuperación.

**Limitación ajena al audio.** El [objeto 439 y las dos rutas de LS 200](fidelidad/cierre-mirador.md#r165) se midieron en condiciones controladas. No se dispone de una partida en que una orden de 33 active el tránsito de LS 200 mediante Var[192].

## R187

**Coinciden la música seleccionada y las luces de la primera visita.** La [comparación de 240 máscaras](auditoria_pueblo.md#r187) exige el sorteo de SC 156 antes de los ocho de LS 200. La [sonda de tarjetas](auditoria_sonido_tarjetas.py) repite en cada perfil el recorrido desde el arranque hasta la iglesia. Se leen el selector en 2286 y la variable 48, además de las órdenes, las marcas de recursos y la salida. Los 20 temas de la comparación principal se han medido con la selección 3.

| Perfil solicitado | Selector y variable 48 | Cuadros de partida | Cuadros en 78 | Con marca de 103 | Con variación | RMS sin componente continua, dBFS |
|---|---|---:|---:|---:|---:|---:|
| Predeterminado | 3 y 3 | 87.022 | 1.066 | 1.055 | 1.016 | −22,721 |
| Sin AdLib ni MIDI | 0 y 0 | 84.575 | 1.058 | 30 | 0 | −96,988 |
| Igual, con sonido Tandy habilitado | 0 y 0 | 84.589 | 1.058 | 29 | 0 | −96,988 |

Se cuenta una variación si el intervalo entre el máximo y el mínimo de un canal o el salto al bloque siguiente supera nueve unidades de PCM de 16 bits. En los dos últimos perfiles queda un desplazamiento medio cercano a −4.999 unidades. Medir solo el pico daría una falsa impresión de actividad. [Datos por sala](auditoria_sonido_tarjetas.json).

**Límite.** Habilitar Tandy no cambió la selección del programa con esta configuración VGA. Las dos salidas alternativas describen el mismo controlador 0. No acreditan una salida de puerto C0h. Para medir dos vueltas completas de 103 se mantuvo la calle alta del regreso después de su entrada en 34. Ahí las vueltas duran 57.115,062 y 56.986,646 ms frente a 56.771,973 y 56.666,304 en Isla.

## R198

**Cobertura del banco.** Los [datos de veinte temas](auditoria_sonido_mezcla.json) incluyen entrada y salida de 53, 102, 104–107, 110 y 117 y dos vueltas de 100, 101, 103, 108, 109, 111–116 y 118. En estos 267.844 cuadros no se observó ninguno con partitura y grupo de efectos activos a la vez. La [sonda de los 70 efectos](auditoria_sonido.md#controlador-y-señal-aislada) y la [comprobación de los recursos y sus variantes](fidelidad/cierre-sonidos.md#r198) son pruebas de banco. No implican que todos los recursos se disparen al jugar.

**Corregida la mezcla.** La [sonda de operadores](auditoria_sonido_operadores.py) usa entradas sintéticas aisladas y el [adaptador de laboratorio](auditoria_opl.c). Las [384 comparaciones de atenuación por registro de frecuencia y bloque](auditoria_sonido_operadores.json) tuvieron un error máximo de 0,1902 dB. En 14 caídas con dos bloques y siete velocidades, el error de la pendiente quedó por debajo del 2 %. Esa prueba caracteriza un operador emulado, sin partitura. El contraste con la copia en ejecución es la tabla inicial.

Cada voz tiene ahora envolventes distintas para modulador y portadora, atenuación dependiente de la altura, dos muestras previas de realimentación y salida lineal con límite de amplitud al final de la suma. El estado se reconstruye por ranura desde la última activación pertinente al restaurar la posición musical. Se conserva una cola de hasta cuatro segundos. El [ensayo nativo](../tests/efectos.cpp) compara avance continuo, bucles, restauración y liberación al cambiar de escena. Siguen existiendo diferencias de fase, de timbre y del reloj observado.

**Corregida la interrupción de 114 al seguir al tendero.** El recorrido [desde la venta de la espada](auditoria_seguimiento.py) activa el tema en 34 en el cuadro relativo 3.350. Se atraviesan 35, 33, 38 y 85 sin corte. La primera intervención dura 147.346,312 ms y da tres vueltas. Se detiene en 209 durante 216 cuadros y vuelve a entrar allí durante 9.716,562 ms. `follow` conserva la sucesión de salas, las intervenciones y los cambios. El [selector de música](../game/rooms/costa.hpp) incorpora el mirador y la [regresión de la ruta](../tests/pueblo.cpp) exige continuidad al atravesarlo.

**Comprobadas las activaciones especiales de 68 y 71.** En la [cocina](auditoria_sonido_tarjetas.json) se ven cuatro peticiones de 71 en cada arranque que seleccionó la tarjeta 0. En el arranque 3 se ven cinco de 70 y ninguna de 71. Una [ruta adicional por la calle](auditoria_sonido_rata.py) lleva el contador de la rata del 0 al 5 y comprueba su retirada. En [7.417 cuadros por perfil](auditoria_sonido_rata.json), el selector 3 no pide 68 en ninguna de las cinco reacciones y el 0 lo pide una vez en cada una de las cuatro primeras y seis en la quinta. En esta última se observa la primera orden al cambiar el contador y las siguientes a los 313,90, 513,67, 713,42, 913,17 y 1.112,92 ms.

La rama de altavoz da entre −27,591 y −19,373 dBFS RMS en los 500 ms posteriores a cada reacción, frente a −96,988 en los 500 anteriores. Se resta la media de cada canal. En la cuarta reacción se solapa el recurso 2 con 68, así que ese nivel es de la mezcla. La rama 3 no tiene variación en esas ventanas. Los campos `before`, `after` y `result` guardan el pico y el RMS de los 500 ms anteriores, los 500 siguientes y el segundo posterior al cambio, ampliado a tres segundos en la huida.

**Límites de cobertura.** De los [seis casos pendientes de inicio en una partida](fidelidad/cierre-sonidos.md#llamadas-y-variantes-de-tarjeta) quedan 1 sin llamada localizada, 14 y 66 con paradas y 57 precargado fuera del sorteo de LS 205. El contraste con la tarjeta 0 no implica que Isla emule esa tarjeta. No se verificaron las salidas físicas de puerto C0h ni de Roland.

## R201

**Coincide la recuperación digital comprobada en Windows y Linux.** La [sonda de SDL](auditoria_sonido_sdl.cpp) abre un dispositivo virtual estéreo a 44.100 Hz. En ambas compilaciones coinciden la primera muestra, el fin, el período y los niveles redondeados de once pistas. En las [26 ventanas por plataforma](auditoria_sonido_salida.json), la pausa y M dejan silencio. En 110, 117 y 118, las primeras 8.192 muestras enviadas al recuperar desde M coinciden con el avance continuo hasta la misma posición. Las cuatro recargas de 103, 111, 117 y 118 coinciden con el comienzo. El error máximo numérico observado en los siete casos fue cero.

La prueba recoge además los primeros 100 ms de salida al detener 110, 117 y 118 y exige que contengan señal. Al vaciarse el dispositivo se miden 600 ms sin señal. En `release` se registran número de pista, muestras analizadas, espera hasta la ventana de silencio en ms, pico y RMS lineales. El tiempo de espera del dispositivo virtual varía con la programación de los bloques. Ninguna de esas medidas acredita la latencia o la respuesta en frecuencia de una salida física.

## Reproducción

Hace falta la copia de usuario en `MONKEY`, el [núcleo de partida](partida_vga.py), NumPy y las subcarpetas de [las tres rutas](partida_completa_vga.py) en `build/partidas`. El caso del tendero usa `ventas_espada.estado` de la [ruta de compras](auditoria_comercio_ventas.py) en `build/comercio`. Los ejecutables auxiliares de efectos y del operador se preparan según la [primera nota](auditoria_sonido.md#reproducción). La cabecera `recursos.hpp` se busca en el directorio de compilación.

```powershell
cl /nologo /std:c++20 /O2 /MD /EHsc /bigobj /utf-8 /I. /Ibuild/win /Fobuild\mezcla.obj /Febuild\mezcla.exe research\auditoria_sonido_mezcla.cpp
python -B -X utf8 research/auditoria_sonido_mezcla.py --states build/partidas --tendero build/comercio --probe build/mezcla.exe > build/mezcla.json
python -B -X utf8 research/auditoria_sonido_reloj.py > build/reloj.json
python -B -X utf8 research/auditoria_sonido_operadores.py --opl build/refopl.dll > build/operadores.json
python -B -X utf8 research/auditoria_sonido_disparo.py --states build/partidas --probe build/sonido.exe > build/disparo.json
foreach ($perfil in 'ad','speaker','tandy') {
    python -B -X utf8 research/auditoria_sonido_tarjetas.py --profile $perfil > "build/tarjeta_$perfil.json"
}
foreach ($perfil in 'ad','speaker') {
    python -B -X utf8 research/auditoria_sonido_rata.py --profile $perfil > "build/rata_$perfil.json"
}
```

Para aislar un caso de la sonda de mezcla se añade `--case creditos` y se pasa la subcarpeta de una sola partida en `--states`. Se puede reutilizar la salida JSON de los 19 casos con `compare(cases, probe)` para cambiar de ejecutable sin repetir las entradas. Las dos repeticiones del final llevan como claves los nombres de las rutas segunda y tercera. El bloque `before` publicado contiene los niveles de `engine` de esa llamada con el reproductor anterior al ajuste.

Para Windows y Linux se usan la [compilación y los comandos de SDL](auditoria_sonido_rutas.md#reproducción) con `--tracks` y sin argumentos. La función [native](auditoria_sonido_evidencia.py) interpreta las filas de pistas y ventanas. Las tres filas `release` por plataforma se conservan aparte en el mismo documento. Los perfiles de tarjeta y de la rata se agrupan por el nombre pasado en `--profile`.
