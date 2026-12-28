# Mirador, muelle, calles y presentación

[Cámara de las calles](cierre-mirador.md#r29) · [recuperación del control](cierre-mirador.md#r199).

Las referencias de línea corresponden al ROADMAP anterior a esta revisión. Las comparaciones directas ejecutan rutinas de la copia local en x86 de 16 bits. Las lecturas de guion cotejan instrucciones o datos. Las pruebas del motor recorren únicamente el código C++. Una medida de ciclos se refiere a `VAR_TIMER_NEXT=6`, tres pasos a 30 Hz por ciclo. Reproducir la misma duración en una máquina real depende de su velocidad y de las interrupciones.

## Reproducción

En una consola de desarrollo de Visual Studio, desde la raíz, con Python, Pillow, Unicorn, `MONKEY/` y las tablas de `src/salas/` usadas en los estudios. La compilación normal no depende de la copia de referencia. Los archivos de `tests/` siguientes son sondas de consola, independientes de la aplicación.

```powershell
python -B tools/recursos.py build/recursos.hpp
foreach ($p in 'marcha_pueblo','seguimiento','panoramas','barridos') {
    cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /I. /Ibuild "tests/$p.cpp" "/Fobuild/$p.obj" "/Febuild/$p.exe" /link /STACK:33554432
    if ($LASTEXITCODE) { throw $p }
}
python -B research/marcha_pueblo.py build/marcha_pueblo.exe
python -B research/camara_texto.py build/seguimiento.exe --sectores
python -B research/panoramas.py build/panoramas.exe
python -B research/barridos.py build/barridos.exe
```

## 29 y 199 · Seguimiento, texto y desplazamiento

| Pendiente | Resultado y naturaleza de la evidencia |
|---|---|
| Cámara y texto en las dos calles y el mirador | **Coincidente, comparación directa**. [Cámara y texto](../camara_texto.py) ejecuta 1570, A2CC y 4442. [Seguimiento](../../tests/seguimiento.cpp) da el mismo origen, permiso para iniciar texto y cancelación del ya dibujado en 1.700 ciclos. En la sala 35 los bordes izquierdos válidos son 0–160. En la 34 son 0 o 368–480 según el sector. El mirador mide 320 de ancho y la cámara queda inmóvil en las 320 abscisas comprobadas. La cancelación distingue una página con tinta de otra que aún espera. |
| Muelle y calle alta | **Corregido y comparado**. [Marcha](../marcha_pueblo.py) coteja con [C++](../../tests/marcha_pueblo.cpp) en cada ciclo la X, Y, zona, orientación, indicador de marcha y dos límites de velocidad. En el muelle ejecuta LS 202 antes de mover. El límite es (12,4) en zonas 0–5 y (8,2) desde la 6. El tramo (9,76)→(346,133) dura 86 ciclos. Se entra en la zona 6 en el 44 y el cambio rige desde el 45. La vuelta dura 88. Coinciden **266 rutas y 19.796 ciclos**. La [sonda anterior](../marcha_sala.md) a velocidad fija aislaba la marcha sin LS 202. |
| Entradas y giros de la calle alta | **Corregido y comparado**. EN 0027 usa (16,8), con escala y restricciones de dirección de la zona. Coinciden **184 rutas y 13.455 ciclos**. En las ocho entradas 440–447 se contrasta aparte 7BBA con la proyección del motor. El regreso del callejón corrige (612,103) a (611,102) en zona 8. |
| Arco de la calle alta | **Corregido y comparado**. [Panorámicas, grupo B](../panoramas.py) reproduce las órdenes de OC 444/445 con el actor, el seguimiento en 865E y la cámara en 1570. [C++](../../tests/panoramas.cpp) coincide en 16 inicios y 1.120 ciclos. Se recupera el control al llegar el actor, a los 38 o 41 ciclos. El barrido puede continuar, con centrado inmediato si el actor acabó fuera de las columnas 10–30. |
| Portales de la calle baja | **Corregido y comparado**. Grupo P, 21 orígenes × 4 puertas. Se ejecuta LS 207 desde 0041 hasta 0067 con el objeto y la posición ya seleccionados. Barrido solo si la distancia al centro supera 99, pausa de 30 unidades y espera de cámara. Las tres cesiones del origen y las dos del destino se leen en el guion. Coinciden 1.190 muestras de encuadre y fase. Ya no quedan bordes sin alinear al guardar. |
| Rutas y escala de la calle baja | **Corregido y comparado**. Grupo A, LS 202–205 en el despachador, con el actor y su pose ya elegidos. Se sustituye el final por una última cesión para observarlo. X, Y y escala coinciden durante 26, 31, 24 y 27 ciclos. En W coinciden otras 42 rutas a pie y 2.187 ciclos. |

**Límite de la superposición.** El ensayo de cámara cubre la decisión de conservar o borrar el mensaje y el contador, con rectángulo de restauración vacío. No acredita por sí solo el color del fondo repuesto detrás de un actor que además se cruza con otro. Los ensayos de píxeles de las letras y de máscaras usan fondos controlados por separado.

## 29 y 165 · Transeúntes, salidas y objetos

- **Corregido y comparado.** En H coinciden las 30 rutas entre seis accesos de la calle alta (2.044 ciclos). En L, 36 de la baja (1.904 ciclos). Las velocidades originales son (12,4) y (8,2) respectivamente. El destino se proyecta al suelo transitable. Los grupos D, H, L y W comparan la marcha desde la posición, zona y orientación de inicio indicadas por el motor. No comprueban por separado cada fase de apertura de puerta.
- **Corregido con prueba de secuencia.** Grupo T, 200 apariciones en cada una de tres configuraciones (calle baja y alta con y sin acceso al callejón). Los intervalos son 303–483 y 183–273 pasos por el vencimiento estricto de la pausa. El orden de solicitudes se reconstruye de SC 46, SC 47 y los guiones locales. Cada número sale de E64 en la referencia. Coinciden 600 intervalos, recorridos, combinaciones de ropa y pares de registros del generador. La variante cero omite el sorteo de pelo y en la calle alta las salidas 4 y 5 anticipan el intervalo siguiente.
- **Prueba del motor.** La misma sonda guarda y restaura el tránsito en cada aparición y en puntos intermedios. Verifica los actores, estados de marcha y registros. Simula 500 pasos de diálogo sin nuevas incorporaciones y el reinicio posterior de SC 47, según LS 216/218.
- **Limitación concreta.** El ensayo fija la velocidad de máquina habitual, sin emular la rama de equipo lento. El motor conserva un par de registros propio del tráfico y excluye el callejón por estado del encuentro. El original puede intercalar otros consumidores de azar y consultas de guiones activos. Por ello no queda determinada la ropa exacta de una partida con entradas arbitrarias. SC 25 y 26 intervienen también en las puertas. La prueba aísla los desplazamientos y no ejecuta esos dos guiones en concurrencia con cada acción del jugador.
- **Muelle, LS 200.** En D coinciden las dos marchas entre (1020,113) y (715,132), 49 y 51 ciclos. La [búsqueda de llamadas](../muelle.md) solo demuestra la precarga. No hay un disparador identificado que permita fechar una aparición durante la partida. Se conservan las dos pruebas en F8.
- **Muelle, objeto 439. Coincidente.** OC 439 carece de nombre y verbos. En 000.LFL figura con dueño 15 y estado 0. En EN 001A se localiza `07 B7 01 00`. [Panorámicas](../panoramas.py) ejecuta esta orden desde los 16 estados y comprueba la vuelta a 0 sin cambio de dueño. La prueba O del motor comprueba aparte los 3.072 píxeles del rectángulo (408,56) de 96×32, con puerta abierta y cerrada y 29 encuadres. En los 58 casos se ve el fondo, sin superponer una imagen de 439.

## 31 · Transiciones

[La sonda de barridos](../barridos.py) valida en los discos las 41 selecciones de efecto de los listados. [El ensayo del motor](../../tests/barridos.cpp) coincide en **124 máscaras de 320×200**, con área activa de 144 y 200 filas. Se escribe el índice 1 sobre un fondo 0, se lee A000 y se compara la cobertura. No se presupone que una espera fija de la aplicación mida la velocidad del bus VGA.

| Selector | Evidencia y resultado |
|---|---|
| 8181, 30 órdenes | **Coincidente en la selección**. Entrada y salida directas según [el despacho](../efecto_muelle.md). |
| 8180, 9 órdenes | **Corregido y probado**. Se extendió la disolución al regresar de los primeros planos, además del muelle. Las 50 pasadas de EAFE–EC71 coinciden en ambas alturas con la misma semilla. [Taberna](../../tests/taberna.cpp) prueba los tres retratos, el primer negro, el consumo único de 90 sorteos, la reducción de destellos y la continuación de los registros al cargar. |
| 0101, 2 órdenes | **Corregido y comparado**. Cierre antes de cargar la sala cero al abandonar el muelle o la cocina. E74E realiza 13 anillos de ocho píxeles, a tres pulsos por anillo. La sonda avanza el contador en cada lectura de 2ED0 y obtiene 52 lecturas, con 39 pulsos de demora y cinco pasos nominales. Se comprueban las seis muestras de apertura y cierre para cada altura. |

**Duración de la disolución, limitación concreta.** El bucle EAFE–EC71 ejecuta las cincuenta pasadas sin consultar 2ED0 ni esperar al retrazo del monitor. Su tiempo de pared depende del procesador y de la escritura VGA. La emulación de instrucciones sin temporización de bus permite comparar cada bloque y medir la ausencia de espera, pero no asignar milisegundos históricos. Isla Engine mantiene cinco pasadas por paso normal, diez pasos, sin bloquear la interacción.

## 81 · Cartelas, camarote y créditos

```powershell
cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /I. /Ibuild tests/cartelas_pueblo.cpp /Fobuild/cartelas_pueblo.obj /Febuild/cartelas_pueblo.exe /link /STACK:33554432
python -B research/cartelas_pueblo.py build/cartelas_pueblo.exe
python -B research/retrato.py
```

[La sonda](../cartelas_pueblo.py) coteja con [el motor](../../tests/cartelas_pueblo.cpp) **181.402 píxeles VGA**. Para las leyendas usa [A422 con la fuente original](../cartela_vga.py) y restablece el primer carácter de cada pantalla. Para el camarote ejecuta [la posición y tinta del actor](../texto_actores.py) usando las coordenadas del motor. Para SC 127 ejecuta cada orden `print(254)` desde 64FE y conserva su formato entre filas. Se omiten la búsqueda de la pantalla ya elegida y el marcado de regiones sucias. En cada caso se contrasta el mapa completo de offsets e índices sobre fondo uniforme. Se comparan aparte los datos de las 66 páginas con los bloques originales de SC 117 y 118.

| Guion | Resultado |
|---|---|
| 38, SC 117 y 118 | **Corregido y comparado**. Inicio del texto sobre negro en los pasos 33 y 63. Aparición de la leyenda del río en 99 y 162. En el río la anchura se limita a X=300. Cuatro líneas de 23, 28, 30 y 8 caracteres en SC 117 y cinco de 28, 24, 27, 27 y 24 en SC 118. La pausa siguiente dura 243 pasos. Los dos guiones restauran la fuente 2 tras los rótulos de fuente 4, en 00AC y 00D8. Coinciden 47.909 píxeles de 35 páginas y 47.952 de 31. Los actores aportan 40.350 y 37.200 de esos píxeles. La pausa entre páginas de una misma frase se contrasta con A422 en 18 y 10 casos. En SC 117 la orden 0513 fija el texto en (121,30). |
| Camarote, después del río | **Prueba funcional y límite**. El primer diálogo se alcanza en 441 y 471, el final de la secuencia en 3.042 y 3.243. Se recorren todas las páginas sin saltos, incluido el desafío interrumpido en 02BE de SC 118. Las pausas literales y las cesiones se leen del guion, con los desplazamientos en ciclos de actor. La prueba de tinta inyecta la posición de cada hablante y no reproduce el planificador concurrente con vestuario, música y marcha. Esos cuatro tiempos finales son del motor. |
| 43, SC 57 y 64, LS 200 | **Coincidente**. Las dos leyendas miden 16 y 20 letras. El reloj con `WaitForMessage` da 57 y 63 pasos. Coinciden 2.770 píxeles en (10,10) con tinta 15 y otros 2.770 en el centro a Y=8 con tinta 10. El [reloj de excavación](../reloj_tesoro.py) cubre los desplazamientos de cámara. |
| 70, SC 167 y 25, SC 168 | **Corregido y probado**. Pausa inicial de 18 pasos. El regreso por tierra ocupa dos filas de 30 y 31 caracteres, 126 pasos con espera. El del bote ocupa una de 28 y dura 75 pasos. Coinciden 4.330 y 2.215 píxeles. En ambas fuentes editables, 1 y 4, el carácter de puntos suspensivos equivale al glifo DOS 5E. Se contrastan sus 6 y 48 píxeles. [Isla](../../tests/isla.cpp) comprueba avance automático y por pulsación. |
| 78, SC 129 | **Corregido**. Desde 010C, espera de 33 pasos y cinco intervalos de 12 visibles y 3 ocultos. Final en 108. Coinciden 1.750 píxeles del rótulo y se prueban los cambios de visibilidad en C++. |
| 78, SC 134 | **Corregido**. Centro en (160,160), anchura con el desplazamiento del glifo, 858 píxeles. [El reloj del prólogo y la vista aérea](../reloj_prologo.py) mide la entrada del mapa, el inicio tras tres pasos, los cuatro intervalos de 18 visibles y 3 ocultos y la explosión en 87. Es una medida de ciclos, no de la latencia de presentación física. |
| 89, SC 127 | **Corregido y comparado**. De la primera a la última tarjeta se reproducen las 65 filas visibles con las fuentes 4, 1 y 2, el pie de página izquierdo en (20,180), los tres signos de marca registrada de 09AE y el aviso final en Y=90. Coinciden 70.794 píxeles. La orden 254 admite una fila de 319 píxeles sin partir la última palabra. [Retrato](../retrato.py) contrasta las esperas del listado. [Isla](../../tests/isla.cpp) verifica la tarjeta 1 en 18, cambio de tema en 2.670, tarjeta 16 en 3.033 y dos bucles de 33 pasos visibles y 69 ocultos. Se sigue la llamada normal de SC 135 sin argumento de puntuación. |

En las portadas 95 y 96, el listado de entrada y salida fija 200 y 144 líneas. La comparación de coberturas de [transiciones](#31--transiciones) ensaya esas dos alturas. Las portadas completas y la vuelta a la escena se verifican en [Pueblo](../../tests/pueblo.cpp) e [Isla](../../tests/isla.cpp). El propio ensayo de cobertura usa índices uniformes y no captura el cambio físico de modo de vídeo junto con la tarjeta de sonido.

## 33 · Fondos, color e iluminación

```powershell
cl /nologo /std:c++20 /utf-8 /EHsc /I. tests/luz_entrada.cpp /Fobuild/luz_entrada.obj /Febuild/luz_entrada.exe /link /STACK:33554432
python -B research/luz_entrada.py build/luz_entrada.exe
python -B research/dac_vga.py
python -B research/reloj_postes.py
python -B research/colores_modo4.py
python -B research/iluminacion.py
```

- **VGA, comparación directa de las tramas.** [Luz de entrada](../luz_entrada.py) descomprime el BM de cada disco y toma el contenido final de A000 tras ejecutar el barrido EAFE–EC71. Selecciona cada encuadre de 320 columnas y añade el extremo derecho si queda un resto. [El motor](../../tests/luz_entrada.cpp) recibe el PNG y las tablas editables, dibuja el fondo con la luz apagada y repite tras restaurarla. Coinciden **81 fondos, 111 vistas y 5.437.440 píxeles**, comparando los canales a los seis bits escritos en 03C9. Las dos salas sin altura de imagen no aportan tramas. Se usa una captura de memoria de vídeo con las paletas de los discos, antes de añadir otros personajes y objetos.
- **Salida de ocho bits, prueba del motor.** Las compilaciones anterior y posterior a la simplificación del vídeo producen los mismos 21.749.760 bytes en esas 111 vistas. La sonda concatena los píxeles BGRA por sala y posición de la cámara en orden creciente. El SHA-256 de ambas ejecuciones es `f6e0e0675c281a2a371a43888fa420c18329695a781473e11390cd9b911f0e2f`.
- **Precisión de color, limitación concreta.** [DAC](../dac_vga.py) reproduce las escrituras de 83 paletas, 21.248 entradas y 188 sustituciones de prueba. Si se reescala al entero de ocho bits más próximo, cambian 43.100 componentes del conjunto de paletas. Se conserva el dato de ocho bits del recurso. La igualdad a seis bits no demuestra el mismo RGB de salida en una captura de monitor.
- **Variaciones, comparación directa del manejador.** Se ejecutan las 64 instrucciones `SetPalColor` encontradas, cuatro veces cada una con entradas de prueba. La tabla de 256 elementos cambia en el sentido destino ← origen y queda marcada para actualizarse. Las salas 14, 15, 29, 39, 48, 58, 63, 65, 84 y 89 contienen 3, 2, 3, 1, 8, 4, 3, 22, 3 y 15 instrucciones respectivamente. Se aíslan los operandos locales y variables. Para la cadencia en las escenas véanse [el cable](../postes.md#reloj-de-la-sala-48) y [los fuegos](sonidos.md#r133-y-r135--retrato-bucles-y-fuegos). Ejecutar las órdenes aisladas no reproduce el orden entre guiones simultáneos.
- **Modo 4, limitación de activación.** Se verificaron [189 órdenes de cambio](../colores_modo4.py) en 68 entradas, incluido el claro 215, y los efectos sobre seis fondos. El arranque y la selección de modos no proporcionan una secuencia que active el valor 4 jugando. La prueba fuerza esa condición. Las diferencias de ese modo no justifican un cambio en el arranque habitual.
- **Iluminación, coincidente.** Se ejecutó el despachador en SC 5 y EN de 1, 20 y 62, partiendo de los dieciséis niveles en cada entrada. Los 64 resultados dan luz 11. El motor comprueba `resetLights` tras luz 0 en cada una de las vistas anteriores. [Foco](../iluminacion.py) comprueba la rutina E8B4 con 20 combinaciones de tamaño, posición y cámara.

## 87 · Conversaciones y espera del jugador

```powershell
foreach ($p in 'marcha_sala','mirador','vigia','costa','ordenes','otis','stan_dialogo','pueblo','taberna') {
    cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /I. /Ibuild "tests/$p.cpp" "/Fobuild/$p.obj" "/Febuild/$p.exe" /link /STACK:33554432
    if ($LASTEXITCODE) { throw $p }
}
python -B research/fuentes_muelle.py --comparar build/pueblo.exe
python -B research/reloj_embarque.py build/pueblo.exe
python -B research/texto_actores.py build/marcha_sala.exe
python -B research/conversaciones.py build/marcha_sala.exe
python -B research/conversaciones.py --inventario
python -B research/reloj_mirador.py --motor build/mirador.exe
python -B research/velocidad.py
python -B research/esperas.py
python -B research/vigia.py build/vigia.exe
python -B research/camara_actor.py --muelle build/costa.exe
python -B research/entradas_mirador.py build/costa.exe
python -B research/otis_respuestas.py build/otis.exe
python -B research/puertas_cerradas.py build/pueblo.exe
python -B research/reloj_ordenes.py build/ordenes.exe
python -B research/comercio.py build/pueblo.exe
build/pueblo.exe --apellidos | Set-Content -Encoding ascii build/apellidos.txt
python -B research/apellidos.py build/apellidos.txt
build/otis.exe
build/stan_dialogo.exe
build/taberna.exe
build/pueblo.exe
```

**Fuente y margen, corregidos y comparados.** [Fuentes del muelle](../fuentes_muelle.py) reproduce las selecciones de SC 1 con y sin los cambios de SC 149. SC 22 y SC 17 usan la fuente 1 al configurar los verbos y vuelven a la 2. En la primera frase de LS 203 de 38, la voz del protagonista ocupa 285 píxeles con su contorno en (154,26). La respuesta del vigía ocupa 334 en (107,26). SC 1 en 07A5 deja la escena en la fila cero. La decodificación del fondo de 38 coincide con los 46.080 índices del recurso en ambas páginas. El [saludo en Chromium](../../tests/presentacion.py) comprueba las 25 páginas en la imagen de juego. El [detalle de la medida](../presentacion.md#posición-y-dibujo-del-texto-de-los-actores) separa las pruebas de rutina de la partida real.

**Dibujo, comparación directa.** [Texto de actores](../texto_actores.py) coteja con el motor 112 páginas situadas según el hablante, 148 filas y 138.545 píxeles. [Conversaciones](../conversaciones.py) amplía la comparación de las rutinas A309 y A422 a los literales simples del protagonista y de los personajes con identificador fijo de 1 a 13. Se leen 3.056 páginas. Se separan 25 vacías, demasiado largas o con controles y 266 duplicados. Las **2.765 páginas únicas en 59 salas** producen 3.352 filas y 3.868.598 píxeles coincidentes en posición e índice con la fuente 2. En esta segunda prueba ambos motores reciben las letras del disco, sobre fondo uniforme, con el actor en (160,106), cámara 0 y tinta 15 o 7.

**Contenido, límite del ensayo.** El [inventario de textos](textos.tsv) recoge cada página sencilla sin igualdad literal en los JSON de diálogo. Incluye la sala, el guion, el desplazamiento del listado, el número de página dentro del mensaje y el hablante. Se admiten los alias gráficos de comillas y puntos suspensivos. Los candidatos de la última columna se obtienen ignorando además espacios, mayúsculas, marcas y puntuación exterior. Un guion indica que no se halló un candidato con esa normalización. La existencia de una cadena en el repertorio no demuestra que aparezca en la rama adecuada. Se requiere reconstruir los parámetros del guion, el inventario y los estados de entrada para saber si puede alcanzarse. Las sustituciones dinámicas y la posición real de los actores fuera de los ensayos específicos quedan sin verificar con esta sonda.

**Marcas, corregidas y comparadas.** [Conversaciones](../conversaciones.py) contrasta por sala, guion, posición y página las nueve marcas ™ del byte 0F que faltaban en los diálogos. SC 161 las conserva en 003D, 02D3 página 2 y 048B página 4. La otra carta en 0370 empieza con «Caníbales» en mayúscula y omite la marca en la propia copia. El resto corresponde a SC 165 en 0098, LS 202 en 00E1, LS 205 en 019D, LS 213 en 0552 página 2 y 0573, y LS 200 de la calle en 054E. [El favor](../verificar-favor.py) comprueba las 105 páginas de la petición, incluidas 28 opciones.

**Las tres filas del inventario.** En la sala 25 se restauraron seis espacios que se habían sustituido por saltos de presentación. [El reloj de la aldea](../reloj_isla.py) y [las voces de la isla](../voces_isla.py) verifican el ajuste automático con la fuente 2 de LS 202 y SC 99. Al ejecutar `python -B research/conversaciones.py --inventario` quedan tres páginas sin equivalente en los JSON, incluso tras normalizar. [SC 14 en 0162](#puertas-cerradas-y-condición-de-depuración) exige el modo de depuración. [LS 203 en 01ED, página 2](isla.md#poblado), exige conservar el pollo 391 al llegar al poblado, pero la receta de OC 176 activa el bit 433 y lo retira en 027A. En [LS 210 de la sala 39](finales.md#mensajes-del-laberinto-y-del-barco), el salto de 0234 impide alcanzar la segunda respuesta al contador 18 de 023E.

**Reloj, comparación directa.** En las 25 páginas de LS 203 del mirador, [el contador](../reloj_mirador.py) detecta siete saltos automáticos en cinco páginas y 509 ciclos hasta cero. [Velocidad](../velocidad.py) comprueba 40 pulsaciones en los diez niveles y la permanencia del contador activo. El [inventario de pausas](../esperas.py) localiza 614 instrucciones con duración literal en 156 de 1.649 bloques. Es una lectura de guiones. Los intervalos a partir de la entrada de sonido se miden por separado en [el prólogo](sonidos.md#r73--presentación-musical).

**Elección, comparación directa y límite físico.** [Vigía](../vigia.py) localiza 120 copias de la secuencia exacta de espera de la variable 193. Se ejecutan en el despachador cuatro bucles de 61 sorteos cada uno, dos de LS 202 de 38 en 06A6 y 0C76, otro de LS 217 de 53 en 01E4 y el de LS 203 de 83 en 03C2. Ambos registros aleatorios coinciden con el motor en los pasos 0 a 180. Una respuesta 120 inyectada tras la última cesión termina la espera sin consumir otro sorteo. Se fija un ciclo de seis unidades. La duración real entre el gesto del jugador y su lectura no se obtiene inyectando la variable. Para las esperas distintas de los viajeros se conservan los ensayos de [viajeros y duelos](duelos.md#viajeros-y-duelos).

### Puertas cerradas y condición de depuración

**SC 25, corregido y comparado.** [La sonda de puertas](../puertas_cerradas.py) toma las clases de 000.LFL, ejecuta las instrucciones de cambio de clase y el despacho de la acción hasta el comienzo de la apertura en 0019, el aviso de 003A o la salida de 0065. Para Usar se comprueba la orden que SC 31 encola. Para el botón secundario se comprueba la sugerencia de cada OC. En [Pueblo](../../tests/pueblo.cpp), `--puertas` comprueba las palabras que aparecen y si el paso queda abierto. Coinciden **30 acciones**. Se aíslan los cambios de estado de la marcha y del sonido de cada puerta.

| Objeto | Contraste |
|---|---|
| 303 y 314 | Al intentar abrir la choza antes de entregar el mini-ídolo se muestra la advertencia y no se cambia de sala. Usar hace lo mismo, al igual que Empujar y Tirar en 303. LS 205 en 0252–0261 abre ambas caras y elimina la clase 6. Tras cerrar, Usar permite abrir de nuevo. |
| 632 y 634 | Antes del primer robo solo el despacho permite abrir. LS 210 activa la clase 6 de 632 y LS 214 restaura la de 634 después de la huida. OC 634 inicia la frase sobre el sheriff si todavía se posee 890. Al perder el manual se recupera el aviso general. Las pruebas usan las órdenes Abrir, Usar y el clic secundario en cada una de las tres etapas. |
| 784 | El ensayo del original confirma que esta escotilla sí tiene clase 6 al inicio, pero OC 784 deriva a su propia respuesta de 004E. Al usar 759 se elimina la clase y se alcanza SC 25 sin bloqueo. Se excluye del recuento de 30. |

**SC 14, condición de depuración demostrada.** La página de 0162 figura en el inventario porque la edición original contempla un atajo para obtener el barco. En 010A–013B, con los locales 4 y 64, se probaron en el despachador las cuatro combinaciones de `VAR_DEBUGMODE` y SC 56 activo. Solo cuando ambos son verdaderos se alcanza 0140. Las otras tres combinaciones saltan a 018F. No se añade este atajo al juego normal. La sonda observa la decisión de entrada, sin ejecutar la interrupción de la compra ni la rama de depuración posterior.

### Otis y la lima

**Corregido y comparado.** [Respuestas de Otis](../otis_respuestas.py) ejecuta LS 202 de la sala 31 desde 005C, con Otis conocido, los indicadores de conversación y el inventario controlados. Se omite la llamada para ocultar el panel de 0106. En [el motor](../../tests/otis.cpp) coinciden el punto de continuación, la disponibilidad del menú y la marca 487 para 2.048 combinaciones. Se incluyen estados forzados. Los recuentos son 864 en 014B, 140 en 0110, 10 en 16C8, 10 en 17BF y 1.024 en 17F8. Se contrastan las once páginas de las despedidas y el agradecimiento, el gesto 11 tras la pausa de 60 unidades y el salto de 13BB a 19E9. El menú vuelve a ofrecer el tema del sheriff antes que la ayuda.

La misma sonda distingue las dos clases de OC 893, pastel y lima, y comprueba la cola de la orden de Usar con OC 414 y el aviso de 007E. [Pueblo](../../tests/pueblo.cpp) cubre el clic en los barrotes tras encontrar la lima. La prueba nativa de Otis recorre las tres ramas de acusación, el menú al volver, su cierre al agotar los temas y el comienzo de otra conversación después de la promesa.

**Pruebas funcionales en Chromium.** Con la aplicación servida en el puerto 8138, Python, Pillow y Playwright, se comprobaron las cinco intervenciones largas al agotar los temas, la corta al recargar, la persistencia del sufijo `@OTIS 1 1:1`, la entrevista con el sheriff y el intercambio del repelente. Se parte de una partida ISLA 23 preparada en la cárcel. La detección de cada intervención de la despedida comprueba los primeros doce caracteres sobre el lienzo. La comparación completa del contenido se hace en la sonda de los discos.

```powershell
python -B tests/otis.py
python -B tests/fester.py
python -B tests/repelente.py
```

### Objetos ofrecidos al perro y a los tres piratas

**Corregido con prueba.** El despachador en OC 332, 0048–0078, se ha probado con los 939 identificadores OC, incluidos objetos imposibles de llevar a la taberna. Solo 721, 729 y 586 eligen LS 220 con los argumentos 1, 3 y 2, respectivamente. Los demás llaman a LS 221 con 7. [La sonda](../vigia.py) contrasta también las páginas de reconocimiento, el rechazo, la segunda presentación de una camiseta y la retirada del ídolo en 1566. En OC 350 se comprueban las letras, la posición (280,60), el color 7, la espera y la réplica del protagonista. La conversación normal de LS 222 usa una panorámica hasta 240 y la primera intervención en (210,60).

[Taberna](../../tests/taberna.cpp) prueba la acción Dar desde el inventario con el pescado, las dos camisetas y el ídolo, la conservación de las prendas y la retirada del ídolo aceptado. El objeto 884 obtenido en el vestíbulo se sustituye por 586 al acreditar el robo tras salir del agua. Se migran las listas antiguas de inventario y se rechaza la duplicación. Se prueba la pose 7 de los jefes ante un objeto inadecuado y que al ofrecer algo al perro se conservan el encuadre y el objeto. Es una prueba del motor de los clics y el resultado, con el despacho del original contrastado por separado.

## 165 · Promesa y regreso del muelle

**Reencuentro, corregido y comparado.** [La sonda de los discos](../fuentes_muelle.py) ejecuta la condición de LS 201 en 00A9 para los cinco valores de la variable 272 y las instrucciones de cada página. Con valor 4 se habla de los peces de los pantalones. Con 0–3 se habla de enseñar el ídolo a los jefes. El motor encadenaba las dos. La gobernadora entra por la izquierda, desde −25 a 20, y pasa a 40. Para los ocho acercamientos se ejecuta 8295–82E6 con las distancias de 040C a 04CF y la marcha con las zonas de 83. En orden de intervención se obtienen X de 290, 60, 260, 95, 220, 140, 170 y 150. Coinciden con [la traza C++](../../tests/pueblo.cpp) hablante, posición del hablante, texto y plazo en 44 páginas para cada una de las cinco variantes. El aviso musical se inicia al decir «Oh, Gobernadora» y el protagonista termina en X=185. Las pausas de guion y las posiciones del interlocutor que permanece en silencio no forman parte del cotejo de las 220 filas.

**Secuestro y guardia, corregidos.** Se despachan las instrucciones de LS 202 que mueven y reducen el barco durante 91 ciclos. Avanza de X=75 a −16. La sonda de LS 203 confirma que 03D3 activa el bit 448, 0406 vuelve a 0252 y la nueva consulta de 0255 salta a 02BB. Tras la primera pregunta, el vigía responde y vuelve a mostrar tres opciones. La carta solo se entrega al continuar por otra respuesta. El [ensayo funcional](../../tests/pueblo.cpp) distingue la llegada desde el agua y por tierra, la posición de escucha al saltar la presentación y al dejarla acabar, el menú repetido, la retirada del primer verbo y el juramento. Los saltos condicionales y los contadores se miden por separado de las acciones del usuario.

**Alcance de las comparaciones de texto.** Cada arranque de [la sonda](../fuentes_muelle.py) dibuja 271 páginas sobre fondo de prueba y contrasta sus 330.502 píxeles VGA de tinta y contorno con la [plantilla de la fuente editable](../../tests/tipografia.py). Se fijan las posiciones iniciales y se omiten la reserva de memoria, el dibujo de trajes y la notificación de área modificada. [El reloj de guiones](../reloj_guiones.md#sc-62-en-el-muelle) compara aparte las ocho páginas y los 22 ciclos de la salida del sheriff, además de las 490 mediciones de lectura del embarque en los diez niveles. Las máscaras del texto contra la rutina de dibujo del motor se verifican en [las 112 páginas de actores](#87--conversaciones-y-espera-del-jugador). La [llamada del vendedor](../transeuntes.md) conserva los 376 píxeles de voz y contorno durante cuatro ciclos después de que LS 201 vuelva a sortear la espera.

**Restricción de cámara, comparación directa.** [LS 201 de 33](../camara_actor.py) se ejecuta desde ambas salidas de 83, con X inicial 308 o 566. Tras la primera cesión se prueban todas las posiciones de 0 a 1.007 y se sustituye la parada por una última cesión observable. Con los límites obtenidos se ejecuta 1570. [Costa](../../tests/costa.cpp) coincide en los 213.696 estados de posición, encuadre, seguimiento y liberación de la restricción.

**Entrada musical corregida.** En la sala 83, LS 203 espera la salida del interlocutor en 05A3, inicia el movimiento en 05AD, arranca SC 140 en 05B4 y solo entonces espera la llegada en 05B7. [La comprobación de sonido](sonidos.md#otras-escenas) distingue la lectura de los bytes y la prueba funcional de que la música ya suena durante la marcha. El cambio de 117 a 118 se mide en el controlador. Las salidas a la sala 33, el objeto 439 y el caso de LS 200 sin llamada identificada están documentados en [transeúntes y objetos](#29-y-165--transeúntes-salidas-y-objetos). Los dos paseantes sobre el agua pertenecen a los guiones 208 y 210 de 42, con [quince páginas y dos interrupciones probadas](pueblo.md#fauna-y-paseantes).

**Pruebas funcionales en Chromium.** Con la aplicación en el puerto 8138, los seis ensayos siguientes pasan en la Web 1.3.0. Verifican el texto del saludo y de los dos regresos al vigía, la lectura de los carteles 995 y 438, el aviso en la calle, el texto en la grieta a oscuras y la entrada del tema del reencuentro. En [el ensayo de audio](../../tests/audio_muelle.py) los picos del analizador fueron 0 antes de la declaración, 0,199 en «Oh, Gobernadora», 0,278 ya en el muelle y 0 al salir al mirador. Los valores dependen del intervalo de captura. Esta prueba solo comprueba actividad y silencio. Las medidas precisas de los 66 pasos de la salida del sheriff y los 42 del aviso del vendedor pertenecen a la prueba nativa.

```powershell
foreach ($p in 'presentacion','vigia','cartel','transeuntes','iluminacion','audio_muelle') {
    python -B "tests/$p.py"
    if ($LASTEXITCODE) { throw $p }
}
```

## 199 · Vigía, clases, apellido y moneda

| Comprobación | Resultado |
|---|---|
| Antes de la marcha | **Coincidente, comparación directa.** [Vigía](../vigia.py) ejecuta LS 203 de 38 desde el `delay(60)` de 000A. El primer destino (257,92) llega a los once ciclos, paso 33 en [el motor](../../tests/vigia.cpp). Se omite la llamada al controlador musical de 000E. Una carga de sonido desde un disco real podría añadir latencia. |
| Clases de los actores | **Coincidente para la colocación observada.** LS 200 en 0029 y LS 201 en 000B fijan los bits de clase 150 y 149 en los actores 2 y 3. La máscara leída es 30h. El vigía queda en (107,106) a escala 239 y la hoguera en (134,97) a 128. No se asignan al protagonista esas clases en la sala. El motor coloca ambos actores en posiciones fijas. El guion no propone una marcha libre de esos actores para medir el efecto de las dos clases en movimiento. |
| Selección del vigía | **Coincidente.** Se ejecuta LS 200 desde 0000 con las ocho combinaciones de cero a tres pruebas y bit 449. Al aislar el cambio de clase 24 de 498 se omite la colocación del actor. [La lectura de selección](../seleccion_dos.py) y el nombre de la orden de C++ coinciden en 5.760 muestras, 40×18 celdas por estado. Solo queda oculto con tres pruebas y bit 449 apagado. El motor usa la posesión de la carta al recuperar el control. La diferencia transitoria entre el comienzo de LS 202 y la entrega de la carta no es comprobable al volver al mirador porque la escena no admite esa salida. |
| Cámara y entradas | **Coincidente.** En el mirador la cámara no se mueve. [Entradas](../entradas_mirador.py) compara el paso por 7BBA y la marcha con [Costa](../../tests/costa.cpp) para las cuatro orientaciones anteriores. Desde 435 a 494 se va de (256,166) a (244,106) en 30 ciclos. Desde 868 a 496 se va de (312,73) a (242,134) en 32. Se omite la llamada a la cámara que se mide en [seguimiento](#29-y-199--seguimiento-texto-y-desplazamiento). |
| Apellido | **Coincidente.** [SC 141](../apellidos.py) coteja con el motor 768 combinaciones y 272 resultados distintos en las llamadas desde 38 y 53. Las esperas de la elección se ensayan aparte. |
| Moneda y Stan | **Corregido y probado.** OC 497 y SC 56 compartían las marcas 29 a 35. El motor ahora consulta esas mismas marcas al repetir una oferta de efectivo. El original calcula el índice restando 672, dando 6, 2 y 3 para los objetos 678, 674 y 675. Se prueban las siete posiciones y 128 máscaras con cuatro operaciones de saldo, 512 casos. Un aumento neto reactiva las ofertas y deja intacto el bit 36. [Stan](../../tests/stan_dialogo.cpp) verifica la continuidad al cargar registros anteriores. |
| Usar y moneda | **Comparado con límite.** OC 497 en 0063 encola la orden 8 con los objetos en orden inverso para los siete valores ensayados. [El reloj de órdenes](../reloj_ordenes.py) coteja 698 estados, 374 ciclos y 32 reinicios. No se ejecutan las reacciones de todas las parejas posibles. El motor deduce la disponibilidad a partir del saldo y no mantiene por separado el propietario temporal 14. |
