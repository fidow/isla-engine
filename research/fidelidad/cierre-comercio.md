# Comercio, órdenes y cámara VGA

Los identificadores corresponden a las líneas de ROADMAP en `3fa9686`. **Copia** significa que se ejecutaron instrucciones del intérprete del usuario en memoria con estados preparados. **Listados** identifica la lectura de operandos y referencias. **Motor** señala comprobaciones nativas o web de Isla. Un ciclo ordinario son tres pasos de simulación a 30 Hz. Las cifras de píxeles cuentan las posiciones con tinta de cada muestra, incluido el contorno.

## R37

- **Corregido · cadencia de Dar.** [SC 10 en la copia](../ordenes_dos.py) da los pasos 6, 15, 24 y 33 en cuatro casos con y sin objeto y con pose predeterminada o indicada. [La prueba de la llave](../entrega.md) comprueba el cambio de dueño y la pausa a ambos lados del paso 15.
- **Limitación · activación ordinaria.** [Quince escrituras del selector y ocho altas de clase](../entrega.py) y [SC 2 en la copia](../selector_entrega.py) acotan las rutas. Dos entregas preparadas a 31 y 40 píxeles alcanzan SC 10 con el selector de EX 36. Los cuatro clics de la carpa pasan por LS 200, las cinco visitas de Herman por SC 93 y el mono por LS 202. Falta un estado alcanzado jugando que combine el selector 10, la clase y el alcance. [Detalle del selector](../entrega.md#activación-del-selector-10).

## R39

- **Corregido · cacerola y doblones.** El motor agotaba todos los reenvíos al pulsar. La [sonda de la cola](../contraste_comercio_ordenes.py) entrega una sola orden a AB3C y ejecuta SC 2, los bloques de ambos objetos, SC 12 y el rechazo de SC 3. La cola procesa una orden por ciclo. De cero al rechazo transcurren 12 pasos, o 9 al repetir inmediatamente la pareja. Coinciden los 378 despachos en [C++](../contraste_comercio_ordenes.cpp) para los 42 pares ordenados de [siete objetos](../reenvios.py) en dos intentos. El inventario se preparó en memoria. [Pueblo](../../tests/pueblo.cpp) prueba 333 y 497 en ambos sentidos, por páginas y por lista, conserva saldo y cacerola e impide guardar durante el reenvío. [La tienda web](../../tests/recogida_melee.py) incluye la pala en otra página.
- **Coincide · entrada y retorno del control.** Pulsar Mirar durante el reenvío conserva la cola en las cuatro pruebas de 333 y 497. La respuesta deja 132 unidades de voz y restaura Ir a. [SC 3](../cancelacion_respuestas.py) cubre además 384 rechazos, 64 llamadas literales y 32 eventos recibidos sin avanzar el reloj de voz. [Detalle de los mensajes](../respuestas.md).
- **Coincide · reinicio explícito.** [La sonda de SC 2 y 13](../reloj_ordenes.py) y [la prueba nativa](../../tests/ordenes.cpp) coinciden en 698 estados y 374 ciclos. Tras 22 ciclos sin activación, SC 13 instalado a propósito produce 32 reinicios, uno cada 11 ciclos.
- **Limitación · inicio indirecto de SC 13.** [Los cinco destinos calculados](../sc13.md#qué-ocurriría-al-ejecutar-sc-13) y las altas de controladores revisadas no apuntan al 13. SC 1 lo precarga. No hay traza de arranque ordinario que justifique introducir ese sorteo periódico. La comparación de la cola se limita a delegaciones mutuas y a los controles ensayados.

### Inventario, cursor y órdenes asociadas

- **Coincide · selección.** [SC 4, 8 y 9](../cursor_dos.py) cubren 1.000 identificadores, 12 selecciones de Dar, 16 desplazamientos, 24 botones y 16 combinaciones de evento. [El control de seis filas](../inventario_seis.py) incluye teclas y flechas. [Las páginas propias](../../tests/lista_melee.py), [barco](../../tests/lista_barco.py) e [isla](../../tests/lista_isla.py) se prueban en Web.
- **Corregido · sugerencias y tintas.** [SC 12 y 23](../sugerencias.py) y [la sonda de cursor](../cursor_dos.py) distinguen 215 sugerencias fijas, las parejas de tinta 3/11 y 4/12 y los cambios de clase de 332, 972, 310, mono, Herman y 923. [La prueba de comercio](../../tests/ruta_comercio.hpp) y [la de sugerencias web](../../tests/sugerencias.py) comprueban frases y resaltes.
- **Coincide · prioridad y puertas.** [La rutina 4924](../cursor_dos.py) escoge el identificador elegible menor en los 66 pares de actores preparados. Se cotejan los dos estados de 713 y [30 acciones de puerta y la escotilla 784](../puertas_cerradas.py) con [Pueblo](../../tests/pueblo.cpp).
- **Limitación · interfaz.** [Las máscaras de superposición](comercio.md#órdenes-del-inventario-y-sugerencias-del-cursor) son sintéticas y los eventos ya han llegado a SC 4. No miden la repetición física de teclas, una pose precisa de cruce ni la llegada a Herman. La prueba interior de 713 empieza desde F8.

## R47

- **Corregido · cambios sin `arrive`.** [La copia](../bosque_dos.py) confirma en 48 combinaciones de procedencia y verbo la limpieza de SC 11 y el acceso de SC 6 y 7. [Los listados](../transiciones.py) cubren 22 comparaciones de origen y dos de acceso. [Se registraron 46 residuos de Usar entre 499 cambios](ordenes.md#r47-verbo-activo-procedencia-y-primer-paso-en-el-bosque). [Recorrido](../../tests/recorrido.cpp) y [Escenas](../../tests/escenas.cpp) comprueban ahora la limpieza, incluido el salto de capítulo.
- **Corregido · primer paso del bosque.** Con las zonas de [las variantes](../bosque.py), 7BBA y EN 58 desde 0979, [el contraste](../bosque_dos.py) da 205 muestras iguales de pies, dirección y zona en 47 entradas de 20 variantes. La entrada lateral conserva la posición dos pasos y avanza ocho píxeles en el tercero.
- **Limitación · presentación.** La sonda omite la impresión de SC 7 y lee las tintas de SC 12 y 23 en los listados. Los 499 cambios proceden de dos rutas propias.

## R89

- **Corregido · persecución.** [`check_house`](../comercio.py) ejecuta la marcha del original y compara posiciones y giros con [Pueblo](../../tests/pueblo.cpp). La última frase coincide con la carrera. Las órdenes hacia 477 salen en los pasos 9 y 15. Al abrir en el 42 los pies están en (94,109) y (99,112). Se sale un ciclo después.
- **Limitación · acceso antes de LS 207.** [La puerta 477](../meathook.md#retirada-y-recuerdo-de-la-huida) termina en X 111. Al tener control, el borde está en 160 y pasa a 152 al comenzar el retroceso. En las dos ramas observadas queda fuera de vista. La [selección de la copia](../seleccion_dos.py) no incluye entrada física entre instrucciones ni una película de la voz sobre la carrera.

## R113

- **Coincide · ausencias.** [EN 30 en la copia y el motor](../comercio.py) dan 5 de 40 desde la semilla 7919, igualando los dos registros antes de cada visita. [Tienda](../tienda.py) comprueba la ausencia forzada por SC 64.
- **Corregido · saludo, campanilla y vuelta.** [`check_shop`](../comercio.py) mide 33 pasos para el saludo, entrada en el 33 y voz en el 51. LS 207 requiere 30 ciclos y un giro. LS 204 da 15, 11 y 4 ciclos del tendero y 21 de Guybrush. [Pueblo](../../tests/pueblo.cpp) ensaya las órdenes antes y durante la voz y la espera hasta el paso 109. [Campanilla web](../../tests/campanilla.py) conservó el comentario al cargar, con el reloj de voz de 39 a 33 y el de espera de 543 a 537.
- **Corregido · comentarios y devoluciones.** [La copia](../comercio.py) da 320 selecciones de LS 212 en ocho estados, primero a 453 pasos y luego a 303–603. Las 138 muestras de LS 211 dan 42 pasos para reponer la espada y 372 para la pala. [La prueba nativa](../../tests/ruta_comercio.hpp) incluye salto y propiedad. [La Web](../../tests/salida_tienda.py) verifica la reaparición de 14 y 136 píxeles y la carga sin deuda.
- **Limitación · sincronía de entrada.** La semilla se iguala por visita. La sonda aísla el reloj de los clics, del dibujo de la mano y de otros consumidores de azar. Las pulsaciones durante el saludo se comprueban en el motor.

### Fuentes y tiempos compartidos

- **Corregido · voces y menús.** [La sonda de fuentes](../fuentes_comercio.py) revisa 66 instrucciones de selección y distingue 2 en las voces y 1 en las opciones muestreadas. Frente a [marcha_sala](../../tests/marcha_sala.cpp) coinciden los 10.516 píxeles de siete voces, con contornos. [Las siete impresiones fijas](comercio.md#fuentes-de-voz-y-de-menú) suman 2.716 con [la plantilla](../../tests/tipografia.py). [Comercio](../../tests/ruta_comercio.hpp) verifica los tiempos tras partir las líneas.
- **Limitación · superficie.** Se omiten el gestor de etiquetas y el resaltado. Las impresiones fijas se contrastan con la plantilla de píxeles. La ejecución web de [tienda](../../tests/tienda.py) y [Meathook](../../tests/meathook.py) es independiente.

## R123

- **Corregido · tarjeta, brújula y folletos.** [`check_gifts`](../comercio.py) ejecuta seis cuentas de la tarjeta, su consumo en 329, tres valores para la brújula y diez entregas, cinco antes y cinco después de la promesa. Solo 860 permite entregar la guía tras la promesa. [La prueba de comercio](../../tests/ruta_comercio.hpp) usa 683, 800 y 859–861 con visitas, guardados y clics de barco e isla. [Zarpar](../zarpar.py) verifica los textos.
- **Coincide · negociación.** [SC 56](../comercio.py) conserva el cero inicial de las luces y descuenta 450 por cada uno de los otros seis extras, de 10.000 a 7.300 y vuelta. [Stan](../../tests/stan.cpp) prueba dos veces las 128 combinaciones. [Tres impresiones de espacio](../fuentes_comercio.py) retiran los 382 píxeles del saludo y dejan 63 unidades internas sin espera siguiente.
- **Limitación · continuidad entre capítulos.** Los estados se preparan por rama. Falta una partida histórica que conserve todas las clases, dueños y valores entre etapas. [El testigo 137](comercio.md#precio-de-las-luces-de-stan) demuestra que la negociación conserva Var[208], sin acreditar que el 137 se alcance jugando.

## R139

- **Coincide · aviso visible.** [La comparación VGA](../contraste_comercio_puente.py) ejecuta EN 57 y LS 200 y 203, contrasta los 814 píxeles del aviso en (160,40) con [la salida de Isla](../contraste_comercio_puente.cpp) y mide su contador. La superficie y la máscara conservan la tinta 18 ciclos, 54 pasos o 108 unidades. Ambas quedan limpias al vencer. [La sonda del peaje](../comercio.py) verifica intervalos de 123, 153, 183 y 213 pasos.
- **Corregido · oferta, cara y gesto.** [LS 202, 204 y 205](../puente.md) cubren cinco órdenes con repelente, arenque o duende, 28 ciclos de cruce, 225 pasos de reacción y 60 de giros. Además de 580 pares de capa e imagen, [el dibujante VGA](../contraste_comercio_puente.py) coincide con `drawGuard` en 100.432 píxeles de 113 ciclos de las acciones 6–14. [La ruta web](../../tests/puente.py) verifica el pago y la llegada al gimnasio.
- **Coincide · saldo del entrenamiento.** [SC 57 y OC 497](../comercio.py) omiten pagar con 29 y 30 y dejan 1 y 30 al partir de 31 y 60. [Pueblo](../../tests/pueblo.cpp) comprueba cuándo se cobra.
- **Limitación · composición simultánea.** Las imágenes se toman de la memoria VGA con fondo uniforme. Se aísla el aviso de la boca y se adelanta la voz para medir la reacción. Faltan la simultaneidad de ambos sobre el fondo completo y una captura continua de pantalla.

## R141

- **Corregido · retirada del tendero.** [SC 64](../contraste_comercio_seguimiento.py) combina las acciones 2 y 6 de espaldas en 218, 215 y 217. [El dibujante del motor](../contraste_comercio_seguimiento.cpp) mantiene cada una de las cuatro poses tres pasos. Coinciden los 8.190 píxeles de los doce ciclos, con el actor aislado. [El seguimiento](../../game/rooms/seguimiento.hpp) conserva `@BACK` al guardar.

## R143

- **Coincide · marcha y plazos.** [`check_guide`](../comercio.py) contrasta 443 posiciones y miradas en doce tramos. [La prueba de espera](../contraste_comercio_seguimiento.py) ejecuta las doce ramas y el temporizador con Guybrush ausente. Se retira en el paso 1.803 para 33 y 85, en el 903 para los demás.
- **Corregido · cartel en 209.** [El planificador de la copia](../contraste_comercio_seguimiento.py) ejecuta SC 64, LS 203 y LS 205 conjuntamente desde la espera de 502. La apertura ocurre en el paso 66. El primer avance, de (154,126) a (154,124), corresponde al 69. Isla esperaba hasta el 72. [La traza](../contraste_comercio_seguimiento.cpp) coincide en 170 muestras con y sin tema previo. [Pueblo](../../tests/pueblo.cpp) comprueba el guardado tras el movimiento y [el reloj de sonido](../reloj_sonidos.py) mide órdenes en 0, 18, 21, 63, 66 y 84.
- **Corregido · atajo 994.** [La copia y la marcha de Isla](../contraste_comercio_atajo.py) dan 24 ciclos de ida, 26 de vuelta desde Carla y 13 desde el tesoro. LS 203 pide (82,66), pero la colocación proyecta a (82,69) en la zona 44. El motor omitía esa proyección, giraba antes y llegaba un ciclo pronto. [La prueba directa](../contraste_comercio_atajo.cpp) compara 252 muestras de posición, orientación y zona en cuatro direcciones iniciales. [Isla](../../tests/isla.cpp) y [Web](../../tests/atajo.py) comprueban el destino, el bloqueo y la carga.
- **Corregido · visita a Carla.** [SC 121](../comercio.py) da 34 ciclos hasta el escondite, interior y saludo en 21 y 27, salida en 33, cámara libre en 66 y llegada en 75 tras 14 ciclos. [Carla](../carla.py) comprueba dos ramas y 19 páginas. [Pueblo](../../tests/pueblo.cpp) comprueba la memoria de visita y el control antes del regreso. [La lectura del mapa](../../tests/ruta_comercio.hpp) desde 34 o 35 distingue el corte del tema en EX 34.
- **Limitación · fase y sonido.** El caso de referencia coloca SC 64 antes de LS 203. Invertir esas dos ranuras adelanta el primer movimiento al 66 en la copia. La prueba prepara el cartel tras el primer trayecto y omite su dibujo y el dispositivo sonoro. Las [llamadas musicales](../seguimiento.md#cartel-del-barranco) y los guiones no equivalen a comparar la mezcla ni las cargas de sala.

## R149

- **Coincide · cámara automática.** [La rutina 1570](../camara_actor.py) y [la cámara C++](../../tests/seguimiento.cpp) coinciden en 1.508.928 estados de las 26 salas anchas con límites completos. Se verifican además 25.568 estados y 268 pasos de barrido, y [213.696 estados del muelle](../../tests/costa.cpp). [Cámara y texto](../camara_texto.py) coteja 10.852 ciclos en 32, 33 y 64, con o sin tinta.
- **Limitación · movimientos dirigidos.** Se inyectan posiciones y encuadres. [Los barridos](../camara_actor.md) no determinan cortes, restricciones particulares ni una caminata continua. La cámara de Meathook se mide en R151. Cable y señal acústica se tratan en [postes](../postes.md) y [sonidos](sonidos.md).

## R151

- **Corregido · umbral.** [La sonda de sala 37](../comercio.py) ejecuta LS 201 y SC 49 con las 480 abscisas en ambas ramas. Coinciden 960 decisiones. El borde en 160 permanece en X 240 y retrocede a 152 en X 239. [Pueblo](../../tests/pueblo.cpp) comprueba la retirada y la salida.
- **Coincide · puerta y panel.** [La copia](../comercio.py) elige 477 en sus 48 casillas tanto con la puerta abierta como cerrada. [La casa](../meathook.md) y [la prueba nativa](../../tests/pueblo.cpp) cubren Abrir y Cerrar con 596 y el paso abierto a 48 desde un estado preparado. [El panel](../cursor_dos.py) pasa de Abrir a los verbos 18–29 y LS 208 restaura los ordinarios. El límite de acceso natural se detalla en R89.
- **Corregido · retirada, primer plano y vuelta.** [La espera de LS 206](../reloj_meathook.py) coincide en 840 ciclos. [Las ranuras](../ranuras_casa.py) dan 180 órdenes con LS 200 anterior a SC 49 y 60 posteriores. [La comparación con debug](../primer_plano_meathook.py) da retorno en el paso 141 en la referencia, seis imágenes y 47 llamadas al efecto 7. [Escape](../escape_meathook.py) cubre las banderas de salida y [Pueblo](../../tests/pueblo.cpp) los seis pasos del cierre exterior.
- **Limitación · ocupación al volver.** La ocupación inversa devuelve el control en el paso 144. Las 240 combinaciones son preparadas. No se midió su frecuencia en partidas completas ni la mezcla audible del efecto.

## R159

- **Limitación · primera llamada a LS 202.** [La sonda de entrada](../contraste_comercio_entrada.py) despacha EN 59 variando presencia de Stan, bits 51 y 453 y cuatro valores de Var[195]. Hay 32 arranques de LS 205, cuatro aperturas de 682 por LS 201 y ninguno de LS 202. El ensayo termina antes de SC 56 y omite dibujar banderines. [La búsqueda de llamadas](../astillero_luces.py) cubre cinco destinos calculados y cinco altas ajenas a 59. Solo aparecen los dos reinicios internos. Falta una traza de todos los guiones posteriores a la entrada para descartar otro origen.
- **Corregido · luces y banderines.** [`check_flags`](../comercio.py) mide 6, 9 y 12 pasos en ambas ramas de luces y 60 ciclos de LS 205, 180 pasos de imágenes y azar. [La prueba web de luces](../../tests/luces_stan.py) coteja la puerta tras el paseo porque la primera frase de Stan tapaba una parte de la muestra. Así se comprueban los 640 píxeles completos antes de activar 687–689 en F8 y al apagarlos.
- **Corregido · selección y pasos.** [La sonda de objetos](../comercio.py) coteja 1.440 casillas con la brújula presente y otras tantas tras recogerla. Se corrigieron 28 solapamientos, además de la casilla de la brújula. Los accesos 680 y 681 consumen 18 pasos cada uno. [La Web](../../tests/pasos_stan.py) comprueba subida, carga y prioridad del barco.
- **Corregido · máquina de grog.** [OC 671](../comercio.py) verifica 321 centros de cámara y tres ruidos escritos de 9, 9 y 21 pasos. [El espacio final](../maquina_espacio.py) limpia la máscara, conserva 63 unidades sin tinta y permite el clic en el mismo ciclo en cuatro fuentes. [Pueblo](../../tests/pueblo.cpp) cubre seis páginas y el siguiente clic. La sonda aísla el azar de banderines de los sorteos de Stan.

## Reproducción

Los contrastes de la copia requieren `MONKEY`, `src/salas` y las dependencias de investigación. El motor se compila sin esos archivos. Desde la raíz en una consola de desarrollo de Visual Studio, ajustar `$b` al directorio generado que contiene `recursos.hpp`.

```powershell
$b = "build/isla-windows-x64"
$out = "build/comercio"
New-Item -ItemType Directory -Force $out | Out-Null
foreach ($p in "ordenes","atajo","puente","seguimiento") {
    $s = "research/contraste_comercio_$p"
    cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /I. /I"$b" "$s.cpp" /Fo"$out/contraste_$p.obj" /Fe"$out/contraste_$p.exe"
    if ($LASTEXITCODE) { throw $p }
    python -B -X utf8 "$s.py" "$out/contraste_$p.exe"
    if ($LASTEXITCODE) { throw $p }
}
python -B -X utf8 research/contraste_comercio_entrada.py
python -B -X utf8 research/comercio.py "$b/Release/prueba_pueblo.exe"
python -B -X utf8 research/puertas_cerradas.py "$b/Release/prueba_pueblo.exe"
python -B -X utf8 research/reloj_meathook.py "$b/Release/prueba_isla.exe"
python -B -X utf8 research/primer_plano_meathook.py "$b/Release/prueba_debug.exe"
```

[Órdenes](ordenes.md#reproducción), [comercio y Web](comercio.md#reproducción) y [cámara](../camara_actor.md#reproducción) reúnen los demás comandos. Los scripts de navegador usan Chromium y Playwright sobre la web clásica en bucle local. Para esta revisión se sustituyó el puerto fijo por uno libre y se guardaron las capturas en el directorio de pruebas.
