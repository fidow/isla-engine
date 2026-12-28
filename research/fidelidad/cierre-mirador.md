# Comprobaciones del mirador, las calles y el muelle

Referencia del plan [3fa9686](https://github.com/fidow/isla-engine/blob/3fa9686/ROADMAP.md). Se usó la copia VGA española local y la compilación clásica de Windows y WebAssembly. Un ciclo son seis unidades de guion o tres pasos a 30 Hz. **Coincide** identifica una comparación con la copia, indicando si se ejecutó código x86 o se leyeron datos. **Corregido** incluye correcciones anteriores cubiertas por pruebas. **Limitación** delimita lo que la medida deja abierto. Las pruebas nativas y de Chromium se identifican por separado.

## R29

| Estado | Comprobación y evidencia |
|---|---|
| Coincide | [Cámara y texto](../camara_texto.py) frente a [C++](../../tests/seguimiento.cpp). 1.700 ciclos en el mirador y las calles, 10.852 en los otros tres anchos. Coinciden origen, aplazamiento del mensaje nuevo y retirada del visible. Extremos de cámara de la calle baja 0–160 y de la alta 0 o 368–480. [Barridos dirigidos](../camara_actor.py) de LS 200 en la sala 64, cuatro recorridos de 22 franjas, 268 pasos y 25.568 estados de seguimiento. |
| Coincide | [Texto con tinta y fondo no uniforme](../contraste_mirador.py) en la copia. A422 dibuja las letras y AFBC restaura la imagen. Se mantienen 112 páginas quietas. En 111 cambios de franja se recuperan fondo y máscara en las 39 franjas comunes de 312 × 144 píxeles. En cinco casos quedan restos en la franja saliente, fuera de las 39 comunes. [Prueba del motor](../contraste_mirador.cpp) en ambos sentidos en el muelle y la calle baja. Tras el avance se conservan la página siguiente y su contador en 90, y los 320 × 144 píxeles coinciden con la misma partida sin mensaje. [Guardar durante el barrido](../../tests/pueblo.cpp) conserva el estado. |
| Limitación | La sonda aísla la restauración de la pose del hablante y del dibujo de la franja entrante. El fotograma completo se contrasta entre dos ejecuciones propias. El [orden de dibujo](../orden_actores.py) coincide en 6.491 escenas y 40.509 posiciones. El [dibujo del actor](../pixeles_muelle.py) coincide por separado en 23.311 ciclos a velocidad fija, con 5.559.257 píxeles visibles y 1.307.327 ocultos. Estas medidas no reproducen un cruce simultáneo de dos personajes, texto y entrada de fondo nuevo en la copia. |
| Coincide | [Cambios de destino](../marcha_sala.py) ante [C++](../../tests/marcha_sala.cpp) con la velocidad fija del ensayo histórico. 263 rutas y 22.788 ciclos de control, más 6.840 desvíos y 627.891 ciclos con `--desvio`, sin diferencias. La medición por zonas se recoge aparte. |
| Corregido | [Arco, portales y pendientes](mirador.md#29-y-199--seguimiento-texto-y-desplazamiento). [Panorámicas](../panoramas.py) frente a [C++](../../tests/panoramas.cpp). OC 444/445 recuperan el control en 38 o 41 ciclos, 16 inicios y 1.120 muestras. LS 207 barre al superar 99 píxeles, 84 cruces y 1.190 muestras. LS 202–205 coinciden en posición y escala durante 26, 31, 24 y 27 ciclos. En la calle baja se cotejaron otras 42 rutas a pie y 2.187 ciclos. |
| Corregido | [Marcha por zonas](../marcha_pueblo.py) frente a [C++](../../tests/marcha_pueblo.cpp). Muelle, 266 rutas y 19.796 ciclos. El límite de (12,4) baja a (8,2) en el ciclo siguiente a entrar en zona 6. Ida en 86 ciclos y vuelta en 88. Calle alta, (16,8), 184 rutas y 13.455 ciclos. [Ocho entradas 440–447](../panoramas.py), incluida la proyección del callejón a (611,102). |

## R31

| Estado | Comprobación y evidencia |
|---|---|
| Coincide | [Selecciones en los discos](../barridos.py) y [despacho de efectos](../efecto_muelle.md). Se revisaron las 41 órdenes, 30 directas con 8181, nueve con 8180 y dos con 0101. |
| Corregido | [Máscaras](../../tests/barridos.cpp) de 320 × 200 con 144 y 200 filas activas. Coinciden 124 máscaras. La disolución al regresar de los primeros planos cubre las 50 pasadas con la misma semilla. El cierre al abandonar muelle o cocina cubre 13 anillos, 52 lecturas de 2ED0 y 39 pulsos de demora. [Taberna](../../tests/taberna.cpp) prueba los retratos y la continuidad de los sorteos tras cargar. |
| Limitación | [Duración](mirador.md#31--transiciones). EAFE–EC71 completa las 50 pasadas sin leer 2ED0. Faltan la velocidad de CPU y la del bus VGA de una máquina de referencia para asignar milisegundos. Los diez pasos de la aplicación son una decisión del motor. |

## R81

| Estado | Comprobación y evidencia |
|---|---|
| Corregido | [Cartelas](../cartelas_pueblo.py) frente a [C++](../../tests/cartelas_pueblo.cpp). Coinciden 181.402 píxeles en conjunto. SC 117/118 empieza sobre negro en los pasos 33/63 y sobre el río en 99/162, con cuatro y cinco filas y 243 pasos de pausa. Se revisaron 35 y 31 páginas y 18 y 10 intervalos entre páginas, incluida la fuente restaurada y la posición especial de SC 117. |
| Coincide | [Excavación](../reloj_tesoro.py) y [cartelas de las salas 43 y 64](../cartelas.md#excavación-del-tesoro). Leyendas de 16 y 20 letras, 57 y 63 pasos, 2.770 píxeles por sala. La [prueba de pueblo](../../tests/pueblo.cpp) coincide en 25 eventos de la excavación y alcanza la camiseta en el paso 1.329. |
| Corregido | [Regresos, mapa y vista aérea](mirador.md#81--cartelas-camarote-y-créditos). SC 167/168 espera 18 pasos antes de las leyendas, de dos filas y 126 pasos por tierra o una fila y 75 por mar. SC 129 inicia cinco destellos tras 33 pasos y termina en 108. [Reloj del mapa](../reloj_prologo.py) y [prueba de isla](../../tests/isla.cpp) para SC 134. Rótulo de 858 píxeles en (160,160), inicio en 3, cuatro intervalos de 18 visibles y 3 ocultos, explosión en 87. También se cotejaron nueve fotogramas de fondo con 576.000 píxeles RGB. |
| Corregido | [Retrato y créditos](../retrato.py), SC 127. [Cartelas](../cartelas_pueblo.py) coteja 65 filas y 70.794 píxeles. Se leen 16 tarjetas y el cambio musical al llegar a la 13. La [prueba de isla](../../tests/isla.cpp) cubre el bucle de 33 pasos visibles y 69 ocultos y las portadas 95/96 con sus cambios de altura. |
| Limitación | [Camarote y portadas](mirador.md#81--cartelas-camarote-y-créditos). Los pasos 441/471 de inicio del diálogo y 3.042/3.243 de fin corresponden a C++. La sonda inyecta la posición de cada hablante y omite la ejecución conjunta de marcha, música y vestuario. Las máscaras de las portadas cubren ambas alturas sin reproducir el cambio físico de modo de vídeo y audio. |

## R87

| Estado | Comprobación y evidencia |
|---|---|
| Corregido | [Fuentes y margen](../fuentes_muelle.py). Con y sin SC 149, el fondo del mirador coincide en 46.080 índices y se verifican 271 páginas y 330.502 píxeles por arranque. [Texto de actores](../texto_actores.py) frente a [C++](../../tests/marcha_sala.cpp) reproduce 112 mensajes, 148 filas y 138.545 píxeles con máscara. |
| Coincide | [Conversaciones](../conversaciones.py) ejecuta la rutina de letras y contrasta 2.765 páginas sencillas de 59 salas, 3.352 filas y 3.868.598 píxeles. [Reloj del saludo](../reloj_mirador.py) frente a [C++](../../tests/mirador.cpp), 25 páginas, siete saltos de línea en cinco páginas y 509 ciclos. |
| Corregido | [Marcas y espacios](mirador.md#87--conversaciones-y-espera-del-jugador). Se cotejaron los nueve signos de marca y se conservaron los seis espacios de sala 25. El [inventario](textos.tsv) recalculado coincide byte por byte. Sus tres excepciones requieren el [atajo de depuración de SC 14](../puertas_cerradas.py), el [pollo retirado por la receta](isla.md#poblado) o la [respuesta saltada de LS 210](finales.md#mensajes-del-laberinto-y-del-barco). |
| Limitación | El [inventario](../conversaciones.py) separa 3.056 páginas en 2.765 únicas, 266 repeticiones y 25 con controles. La sonda de letras fija la posición del hablante y omite sustituciones dinámicas. Por sí sola no determina la accesibilidad de cada página en una partida. |
| Coincide | [Espera de elección](../vigia.py) frente a [C++](../../tests/vigia.cpp). Hay 120 copias de la secuencia de espera de la variable 193. En cuatro bucles de 38, 53 y 83 se cotejaron 61 sorteos por bucle y la salida con respuesta 120 sin otro sorteo. [Reloj de guiones](../reloj_guiones.py) contrasta también las teclas y alturas de 17 menús de SC 32 y 57. |
| Limitación | [Espera física](mirador.md#87--conversaciones-y-espera-del-jugador). Se inyecta la opción en memoria, de modo que no se mide el tiempo entre la pulsación física y la lectura durante una partida DOS. Las [esperas de viajeros](duelos.md#viajeros-y-duelos) usan una secuencia distinta. |
| Corregido | [Puertas](../puertas_cerradas.py) frente a [Pueblo](../../tests/pueblo.cpp), 30 acciones en 25, 27 y 53, control de escotilla 784 y cuatro combinaciones de depuración. [Otis](../otis_respuestas.py) frente a [prueba nativa](../../tests/otis.cpp), 2.048 combinaciones, once páginas, gesto 11, regreso al menú y uso de la lima. [Chromium](../../tests/otis.py) conserva la despedida de cinco páginas y la abreviada tras recargar. |
| Corregido | [OC 332 y OC 350](../vigia.py). Entre 939 ofrecimientos solo 721, 729 y 586 activan el reconocimiento. [Taberna](../../tests/taberna.cpp) cubre el rechazo, el perro, la segunda presentación, la entrega del ídolo y las prendas que permanecen. [Límites de la prueba](mirador.md#objetos-ofrecidos-al-perro-y-a-los-tres-piratas), incluidos objetos imposibles de llevar. |

## R165

| Estado | Comprobación y evidencia |
|---|---|
| Corregido | [Promesa y reencuentro](../muelle.md#música-del-reencuentro-y-del-juramento). En LS 203 de 83 la orden de marcha 05AD precede a SC 140 en 05B4 y a la espera de llegada 05B7. En LS 201, entrada en 0428 durante «Oh, Gobernadora». [Controlador](sonidos.md#otras-escenas) y [prueba funcional en Chromium](../../tests/audio_muelle.py). Picos medidos de 0 antes de hablar, 0,262 durante el saludo, 0,349 en el muelle y 0 al salir. Los picos dependen del intervalo de captura, solo demuestran actividad o silencio. |
| Corregido | [LS 201–203 de 83](../fuentes_muelle.py) frente a [Pueblo](../../tests/pueblo.cpp). Coinciden 44 páginas para cada uno de cinco valores de la variable 272, ocho acercamientos y 91 ciclos de marcha y reducción del barco. Se comprueba el regreso al menú de tres opciones al preguntar y la entrega posterior de la carta. [Embarque](../reloj_embarque.py) coincide en 490 contadores y saltos de línea. La posición del interlocutor silencioso queda fuera al medir solo al hablante. |
| Coincide | [Regreso al muelle](../camara_actor.py) frente a [Costa](../../tests/costa.cpp). Desde X=308 y 566 se cotejaron 213.696 estados de posición, encuadre y liberación de la restricción de LS 201 de 33. [SC 62](../reloj_guiones.md#sc-62-en-el-muelle) documenta ocho páginas y 22 ciclos de salida del sheriff. |
| Coincide | [Objeto 439](../panoramas.py). EN 001A devuelve el estado a 0 y conserva dueño 15 en los 16 estados iniciales. La [prueba O](../../tests/panoramas.cpp) verifica 3.072 píxeles del fondo en 29 encuadres con puerta abierta y cerrada, 58 casos. |
| Limitación | [LS 200](../muelle.md#qué-puede-activar-ese-recorrido). El grupo D de [panorámicas](../panoramas.py) confirma ambos trayectos aislados en 49 y 51 ciclos. En los 1.649 listados se hallan dos asignaciones de Var[192] y cinco arranques de SC 47 en 34 y 35. En 33 hay precarga y la llamada indirecta de SC 47. Falta un disparador comprobable en 33 para fechar el tránsito durante una partida. Las dos rutas de F8 son funcionales. Los [paseantes sobre el agua](pueblo.md#fauna-y-paseantes) pertenecen a 42. |

## R199

| Estado | Comprobación y evidencia |
|---|---|
| Coincide | [Clases y primera marcha](../vigia.py) frente a [C++](../../tests/vigia.cpp). LS 200/201 asigna las clases 150 y 149 al vigía y a la hoguera, máscara 30h. Posiciones (107,106) y (134,97), escalas 239 y 128. Desde la pausa 000A de LS 203 hasta la orden (257,92) transcurren once ciclos o 33 pasos. Los [relojes de guion](../esperas.py) distinguen las cesiones de 38 de la consulta de sonido de 96. |
| Limitación | [Alcance de las clases](mirador.md#199--vigía-clases-apellido-y-moneda). Ambos actores son fijos en esta sala. No hay marcha libre que permita medir las clases en movimiento. Se omite la llamada musical de 000E al cronometrar el arranque, quedando fuera una posible latencia de carga. |
| Coincide | [Selección](../vigia.py), 5.760 muestras en ocho estados. El vigía queda oculto con tres pruebas y el bit 449 apagado. El [seguimiento](../camara_texto.py) permanece fijo en las 320 abscisas. Las [entradas desde muelle y mapa](../entradas_mirador.py) en las cuatro orientaciones duran 30 y 32 ciclos. [Chromium](../../tests/vigia.py) verifica carta, regresos y conversación. |
| Coincide | [Apellido](../apellidos.py) frente a [Pueblo](../../tests/pueblo.cpp), 768 combinaciones y 272 resultados de SC 141 desde 38 y 53. |
| Corregido | [OC 497 y SC 56](../vigia.py), siete marcas y 512 cambios de saldo y ofertas, con [continuidad al cargar](../../tests/stan_dialogo.cpp). El [reloj de órdenes](../reloj_ordenes.py) compara 698 estados, 374 ciclos y 32 reinicios. |
| Limitación | Los siete reenvíos de Usar se miden hasta encolar los objetos invertidos. La [sonda de moneda](mirador.md#199--vigía-clases-apellido-y-moneda) no ejecuta todas las reacciones posteriores y el motor deduce la disponibilidad a partir del saldo sin representar por separado la posesión temporal 14. |

## R200

| Estado | Comprobación y evidencia |
|---|---|
| Coincide | [Cartel 438](../cartel.md#qué-dice-el-cartel). [Sonda](../contraste_mirador.py) desde 0027 con los bits 304, 85, 407 y 412 frente al [clic secundario del motor](../contraste_mirador.cpp). Coinciden 128 estados de carta, noticia, prueba del ídolo, rechazo, nombre y lección, las cinco ramas y las seis páginas. [Chromium](../../tests/cartel.py) comprueba también el cartel 995 y la vuelta con carta y promesa. |
| Corregido | [Transeúntes](../transeuntes.md#trayectos-de-la-calle-baja) y [sonda de rutas](../panoramas.py). En la calle alta coinciden 30 recorridos y 2.044 ciclos a (12,4), en la baja 36 y 1.904 a (8,2). El grupo T reproduce 600 apariciones, intervalos, ropa, rutas y ambos registros con E64 y el orden de llamadas deducido de los guiones. [C++](../../tests/panoramas.cpp) prueba también guardado y restauración en tránsito. |
| Coincide | [Pausa por conversación](../contraste_mirador.py). En 84 casos con pruebas pendientes, los opcodes de LS 216 y 218 detienen SC 47 y dejan activo LS 208. Al volver, el primer actor es 4 y los siete plazos van de 303 a 483 pasos, de 30 en 30. En otros 14 casos, con las pruebas terminadas, SC 47 acaba sin sorteo. [C++](../contraste_mirador.cpp) simula 500 pasos por caso, verifica que el peatón en marcha avance, que no haya nuevas altas y que el plazo y los dos registros al volver coincidan. |
| Limitación | [Alcance del tránsito](../transeuntes.md#alcance-en-el-motor). Se ejecutan las instrucciones de entrada y salida del diálogo y la espera hasta el siguiente actor. Se aísla el cuerpo de la conversación, la concurrencia de SC 25/26 y la velocidad de máquina lenta. Con registros propios del tráfico y exclusión del callejón por estado del encuentro no se puede predecir la ropa concreta si otros guiones consumen azar intercalado. |
| Corregido | [Aviso del vendedor](../fuentes_muelle.py), 376 píxeles y 42 pasos a nivel 6, incluidos cuatro ciclos tras el nuevo sorteo. [Chromium](../../tests/transeuntes.py) comprueba al paseante, la restitución del fondo y el aviso. [Caniches y mansión](../caniches_calle.py), 231 selecciones antes y después del jardín. Los [gestos de la rata y las réplicas](../piratas.md#contraste-con-la-copia-vga) tienen su propia [sonda de guiones](../reloj_piratas.py). |

## Reproducción

Los comandos de [mirador, calles y muelle](mirador.md#reproducción) compilan las sondas anteriores. Para los casos adicionales, usar una consola de desarrollo de Visual Studio desde la raíz con los recursos generados en `build` y las dependencias de esa ficha.

```powershell
cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /I. /Ibuild research/contraste_mirador.cpp /Fobuild/contraste_mirador.obj /Febuild/contraste_mirador.exe /link /STACK:33554432
python -B -X utf8 research/contraste_mirador.py build/contraste_mirador.exe
rg -n 'Var\[192\] =|startScript\(47,|startScript\(Var\[192\]' src/salas -g '*.sc'
rg -n 'startScript\(200,' src/salas/DISK_0001/LE/LF_0033 -g '*.sc'
```

La última búsqueda dio cero coincidencias. Las [pruebas web](mirador.md#165--promesa-y-regreso-del-muelle) se ejecutaron en Chromium con la aplicación clásica servida localmente. Para esta tanda se usó un puerto local temporal y se redirigieron las capturas a una carpeta de pruebas.
