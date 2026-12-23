# Mirador, muelle, calles y presentación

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

[La sonda](../cartelas_pueblo.py) coteja con [el motor](../../tests/cartelas_pueblo.cpp) **122.730 píxeles VGA**. Para las leyendas usa [A422 con la fuente original](../cartela_vga.py) y restablece el primer carácter de cada pantalla. Para el camarote ejecuta [la posición y tinta del actor](../texto_actores.py) usando las coordenadas del motor. Para SC 127 ejecuta cada orden `print(254)` desde 64FE y conserva su formato entre filas. Se omiten la búsqueda de la pantalla ya elegida y el marcado de regiones sucias. En cada caso se contrasta el mapa completo de offsets e índices sobre fondo uniforme. Se comparan aparte los datos de las 66 páginas con los bloques originales de SC 117 y 118.

| Guion | Resultado |
|---|---|
| 38, SC 117 y 118 | **Corregido y comparado**. Inicio del texto sobre negro en los pasos 33 y 63. Aparición de la leyenda del río en 99 y 162. En el río la anchura se limita a X=300. Cuatro líneas de 23, 28, 30 y 8 caracteres en SC 117 y cinco de 28, 24, 27, 27 y 24 en SC 118. La pausa siguiente dura 243 pasos. Coinciden 17.393 píxeles de 35 páginas y 19.796 de 31. |
| Camarote, después del río | **Prueba funcional y límite**. El primer diálogo se alcanza en 441 y 471, el final de la secuencia en 3.048 y 3.249. Se recorren todas las páginas sin saltos, incluido el desafío interrumpido en 02BE de SC 118. Las pausas literales y las cesiones se leen del guion, con los desplazamientos en ciclos de actor. La prueba de tinta inyecta la posición de cada hablante y no reproduce el planificador concurrente con vestuario, música y marcha. Esos cuatro tiempos finales son del motor. |
| 43, SC 57 y 64, LS 200 | **Coincidente**. Las dos leyendas miden 16 y 20 letras. El reloj con `WaitForMessage` da 57 y 63 pasos. Coinciden 2.770 píxeles en (10,10) con tinta 15 y otros 2.770 en el centro a Y=8 con tinta 10. El [reloj de excavación](../reloj_tesoro.py) cubre los desplazamientos de cámara. |
| 70, SC 167 y 25, SC 168 | **Corregido y probado**. Pausa inicial de 18 pasos. El regreso por tierra ocupa dos filas de 30 y 31 caracteres, 126 pasos con espera. El del bote ocupa una de 28 y dura 75 pasos. Coinciden 4.330 y 2.215 píxeles. En ambas fuentes editables, 1 y 4, el carácter de puntos suspensivos equivale al glifo DOS 5E. Se contrastan sus 6 y 48 píxeles. [Isla](../../tests/isla.cpp) comprueba avance automático y por pulsación. |
| 78, SC 129 | **Corregido**. Desde 010C, espera de 33 pasos y cinco intervalos de 12 visibles y 3 ocultos. Final en 108. Coinciden 1.750 píxeles del rótulo y se prueban los cambios de visibilidad en C++. |
| 78, SC 134 | **Corregido**. Centro en (160,160), anchura con el desplazamiento del glifo, 858 píxeles. [El reloj del prólogo y la vista aérea](../reloj_prologo.py) mide la entrada del mapa, el inicio tras tres pasos, los cuatro intervalos de 18 visibles y 3 ocultos y la explosión en 87. Es una medida de ciclos, no de la latencia de presentación física. |
| 89, SC 127 | **Corregido y comparado**. De la primera a la última tarjeta se reproducen las 65 filas visibles con las fuentes 4, 1 y 2, el pie de página izquierdo en (20,180), los tres signos de marca registrada de 09AE y el aviso final en Y=90. Coinciden 70.794 píxeles. La orden 254 admite una fila de 319 píxeles sin partir la última palabra. [Retrato](../retrato.py) contrasta las esperas del listado. [Isla](../../tests/isla.cpp) verifica la tarjeta 1 en 18, cambio de tema en 2.670, tarjeta 16 en 3.033 y dos bucles de 33 pasos visibles y 69 ocultos. Se sigue la llamada normal de SC 135 sin argumento de puntuación. |

En las portadas 95 y 96, el listado de entrada y salida fija 200 y 144 líneas. La comparación de coberturas de [transiciones](#31--transiciones) ensaya esas dos alturas. Las portadas completas y la vuelta a la escena se verifican en [Pueblo](../../tests/pueblo.cpp) e [Isla](../../tests/isla.cpp). El propio ensayo de cobertura usa índices uniformes y no captura el cambio físico de modo de vídeo junto con la tarjeta de sonido.
