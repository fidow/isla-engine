# Comparación de partidas clásicas

El [registro central](../../FIDELITY.md) separa las mediciones del original, las pruebas internas de Isla y las comparaciones de ambos. Esta investigación se ejecuta aparte del motor. El juego y sus paquetes no enlazan con el núcleo de prueba.

## Preparación

Para repetir la medición se usaron Windows x64, Python con Capstone y Pillow y la edición española VGA ya disponible localmente. La firma de la edición se comprueba en [analizar.py](../analizar.py). El adaptador solo escribe en la salida de pruebas y en una carpeta temporal con copias. Conserva los archivos de la instalación original, incluidos sus dos guardados.

El perfil de referencia usa el núcleo DOSBox Pure 1.0-preview8 para Libretro, x64, del [distribuidor de Libretro](https://buildbot.libretro.com/nightly/windows/x86_64/latest/). El índice de distribución puede cambiar. La DLL ensayada en `build/dosbox_pure_libretro.dll` tiene SHA-256 `eb582df47d5e3338764b3f87a169968c6b9198e6580a9e694f1732061cd5a09e`. La prueba verifica el archivo antes de cargarlo. Para otra versión de confianza se pueden declarar su ruta y su firma con `--core` y `--sha256`. Un perfil diferente requiere volver a validar las entradas de arranque y el reloj. La herramienta no descarga ni distribuye el núcleo.

```powershell
python -B research/auditoria.py --check
python -B research/captura_vga.py --estados
python -B research/guardado_vga.py
```

[El controlador](../partida_vga.py) identifica una secuencia única de código de la edición conocida dentro de la RAM convencional y comprueba la cabecera del proceso DOS. Calcula el segmento de datos mediante el desplazamiento 197B0h. La memoria se observa sin sustituir el reloj, las posiciones, las variables ni los registros de azar. Las únicas órdenes externas al iniciar desde cero son de teclado y ratón. El arranque acepta la entrada normal de la copia local. Ninguna pantalla de arranque histórica se añade a Isla.

[El adaptador](../retro_vga.py) usa SVGA con 2.750 ciclos y deja al juego elegir su modo de pantalla. Se reciben fotogramas de 320 × 200 a unos 70,086 Hz y pares de muestras a 48.000 Hz. El tiempo acumulado que acompaña a cada marca es `samples / hz`. Los pasos lógicos del motor y los fotogramas presentados por el núcleo tienen frecuencias distintas. El número de cuadro no indica por sí mismo el ciclo de un guion.

[La ruta](../ruta_vga_inicio.py) deja transcurrir el prólogo, la reunión de los piratas, la visita a la cocina, la presentación del barco y el circo. `--hasta cocina` detiene la prueba en la marca solicitada. `--rapido` envía Escape cuatro veces y sirve para ensayos separados del recorrido sin saltos. En `build/partidas/inicio/`, [la captura](../captura_vga.py) deja un PNG por marca y un JSON con entradas y medidas. El SHA-256 de imagen cubre los bytes RGB por filas, sin cabecera PNG. Con `--estados` se conservan también instantáneas locales y datos de memoria. Una instantánea solo se puede leer con el mismo núcleo, discos y perfil. Estos archivos contienen datos del juego, pertenecen al entorno de pruebas y no se publican.

## Medidas del juego completo en ejecución

Primera pasada al circo desde cero, 75 entradas de teclado y ratón y 42 marcas de observación. En la tabla X e Y indican los pies. La cámara indica el extremo izquierdo. Los números de objeto representan las seis filas visibles. Una fila vacía fuera de la interfaz de inventario no demuestra que se haya perdido un objeto.

| Marca | Cuadro | Sala | X | Y | Cámara | Objetos visibles |
|---|---:|---:|---:|---:|---:|---|
| muelle | 14442 | 33 | 346 | 133 | 184 | — |
| bar | 16342 | 28 | 66 | 126 | 0 | — |
| barrido | 16763 | 28 | 330 | 137 | 200 | — |
| mesa | 16990 | 28 | 330 | 137 | 320 | — |
| cocina | 41450 | 41 | 51 | 129 | 0 | — |
| carne | 41873 | 41 | 75 | 124 | 0 | 331 |
| cacerola | 42296 | 41 | 104 | 124 | 0 | 331, 333 |
| pescado | 43607 | 41 | 237 | 129 | 0 | 331, 333, 378 |
| regreso | 44093 | 28 | 592 | 126 | 320 | 331, 333, 378 |
| claro | 57691 | 52 | 430 | 130 | 176 | 331, 333, 378 |
| curva | 58572 | 52 | 210 | 117 | 0 | 331, 333, 378 |
| casco | 66113 | 51 | 243 | 135 | 64 | 331, 333, 378 |
| caida | 68861 | 51 | 317 | 122 | 112 | 331, 378 |
| doblones | 71535 | 52 | 78 | 87 | 0 | 497, 331, 378 |
| postcirco | 73577 | 85 | 132 | 87 | 0 | 497, 331, 378 |

Al repetir el tramo sin guardar instantáneas, las 42 marcas conservaron sus tiempos, salas, cámara, actores observados, selecciones, texto y ranuras. Coincidieron 41 de los 42 pares de registros de azar y 41 imágenes RGB. La excepción en ambos casos fue el mapa al salir del circo. Se conserva abierta la investigación de R23.

Las lecturas distinguen la sala lógica (variable 4) de la cargada (4F78h), pies (3D1Ch y 3D90h), orientación (4E25h), postura (7673h), borde (394Ah × 8), texto y contador (2FD2h y 5978h), filas 134 a 139, azar (544Ch y 5564h) y ranuras activas (índice, estado, tipo, identificador y contador de programa). Para analizar los tiempos hay que considerar los estados transitorios durante un cambio de sala.

### Guardar y cargar en el muelle

[El ensayo de F5](../guardado_vga.py) abre el menú, elige Salvar y crea la tercera ranura en la instalación temporal. Comprueba que se haya escrito un archivo nuevo. Después hace caminar al personaje y recupera la partida desde Cargar. La cámara y los pies pasan de (184, 346, 133) a (328, 489, 133) y vuelven a (184, 346, 133). Compara también sala, postura, orientación, traje, zona, movimiento, filas, verbo y control. Los instantes antes y después de abrir los menús difieren. El control de reloj, audio y azar al restaurar exige una medición aparte.

## Comparaciones de rutinas originales

### D016 · Cámara de combate

La [sonda de SC 125](../auditoria_final_camara.py) ejercita las 16 parejas de sala previa y siguiente. Se conserva la carga de la vista, el ajuste del suelo y los actores. Se omiten el intercambio físico de recursos y la salida gráfica. Las 1.212 muestras dan bordes 120, 0, 0 y 0 en 59, 43, 32 y 83. En la versión 1.3.3 se obtenía 24 en la tercera posición. La [corrección](../../game/cinematics/desenlace.hpp) se coteja desde [la prueba nativa](../../tests/isla.cpp) y los ensayos de giro y espuma. Se mantiene pendiente el sorteo global de R129.

```powershell
python -B research/auditoria_final_camara.py "$bin/prueba_isla.exe"
python -B research/tiempos_final.py "$bin/prueba_isla.exe"
python -B research/espuma.py "$bin/prueba_isla.exe"
```

En estos comandos, `$bin` designa la carpeta de pruebas compiladas. Pasaron 667 muestras del tramo final, 5.040 celdas de selección, 823 ciclos de pose y 9.438 píxeles de voz y contorno. Cada ensayo acredita los campos que evalúa.

### D017 · Regreso del retrato al acantilado

El ensayo histórico de [SC 137 aislado](../contraste_final_navegante.py) daba 21, 27 o 30 pasos al excluir la entrada del acantilado. [El nuevo ensayo](../auditoria_final_navegante.py) ejecuta EX 86, EN 70, SC 17, la cámara, la proyección al suelo y las llamadas a SC 108. Las 160 variantes combinan cinco puntos, estado inicial en mano o libre, cuatro asignaciones de guion y cuatro orientaciones. En el acantilado se guarda la cabeza tras el retrato aunque ya se llevase al hablar. Se recupera el control en 57, 60, 63 o 63 pasos si se llevaba y 60, 63, 63 o 63 al sacarla para hablar. En las zonas 8, 9 y 12 conserva su estado inicial y tarda 54 o 24 pasos. Se comprueba la congelación de SC 156 y la reactivación de los verbos.

El [ensayo nativo](../../tests/debug.cpp) verifica la pose, el momento del guardado y el bloqueo y retorno del control de juego. El ensayo del original omite la conversación intermedia y el dibujo del retrato. El tiempo de carga física y los fotogramas de la transición siguen abiertos.

### D021 · Posición exacta en una rampa

En la diagonal de (130, 125) a (156, 113), el punto (143, 119) pertenece a la zona 9. Isla lo reasignaba a la 2 al redondear dos veces. [La comparación de CAE2](../auditoria_final_suelo.py) con [scriptFloor](../../engine/navigation/path.hpp) pasó de 53 discrepancias a cero sobre 6.670 puntos de 241 rampas en 43 salas. Se incluyen 482 extremos, 482 prolongaciones exteriores y 5.706 puntos interiores. La comparación del guion conserva la orientación de los polígonos, las rampas de anchura cero y la prioridad de las zonas en sus extremos compartidos.

```powershell
cl /nologo /std:c++20 /utf-8 /EHsc /I. research/auditoria_final_suelo.cpp /Fobuild/suelo.obj /Febuild/suelo.exe
python -B research/auditoria_final_suelo.py build/suelo.exe
python -B research/auditoria_final_navegante.py
python -B research/contraste_final_navegante.py
& "$bin/prueba_debug.exe"
```

## Verificaciones de guiones y actores

### R49 · Puerta del gimnasio

La [medición de LS 200 y OC 592](../ritmo_melee.py) identifica las llamadas a los golpes en los ciclos 0, 2, 4, 5 y 7. El [ensayo nativo](../../tests/pueblo.cpp) los observa en los pasos 1, 7, 13, 16 y 22. Con el actor junto a la puerta abierta, Cerrar llega a SC 3 en 010E. [Depuración](../../tests/debug.cpp) prueba esa respuesta después de salir. Se compara la petición de efecto. Su latencia se evalúa en el bloque de audio.

### R115 · Excavación

[Las cuatro panorámicas](../reloj_tesoro.py) coinciden en 25 eventos hasta el paso 1.329. [El traje 43](../pala.py) da 269 ciclos y ninguna petición de efecto. Al contrastar [el agujero](../agujero.py) con la salida nativa se verificaron 2.401.152 píxeles RGB en 360 ciclos, incluidas las seis frases visibles durante la excavación. Se repitieron [443 interrupciones](../saltos_tesoro.py) con 23 posiciones de cámara y 10.201 ciclos de marcha de regreso.

### R119 · Entrada a la carpa

[Los recorridos controlados](../marcha_melee.py) cotejan 1.224 ciclos de la sala 52. La marca 16 de la zona 7 altera la orientación en 60 muestras. En las dos partidas directas del primer tramo, el clic en (0, 118) desde (430, 130) detuvo la marcha en (210, 117), con la cámara en cero. [La prueba de los cinco guiones](../contraste_duelos.py) conserva los dos estados de azar y las cancelaciones. Para las órdenes de vuelta de la sala 85 se usa la proyección de LS 203 de [la sonda del atajo](../contraste_comercio_atajo.py). Iniciar la caminata en (82, 66) antes de la proyección a (82, 69) provocaba cuatro falsos positivos.

### R141 · Salida del tendero

[SC 64](../contraste_comercio_seguimiento.py) y [el dibujo del motor](../contraste_comercio_seguimiento.cpp) coinciden en las tres retiradas de 12 pasos por el bosque. Se comprobaron los 8.190 píxeles de las posturas de espaldas del actor aislado. La verificación de la composición con los demás elementos se imputa a sus ubicaciones.

### R175 · Detalles de la cueva

[Los quince objetos](../tiempos_cuevas.py) dieron 142 órdenes de Mirar en 30 parejas. Hubo 138 al alcance y cuatro fuera. De las [4.225 posiciones](../distancia_cuevas.py), 1.089 están al alcance. [LS 210](../detalles_laberinto.py) dio los 25 pasos y la respuesta final. La rama 023E no se ejecuta en el dominio de los contadores de ese guion.

### D006 y D007 · Guardián del puente

El [comparador de la sala 57](../auditoria_comercio_puente.py) ejecuta las rutinas originales con el fondo real, el traje 20, la boca, el planificador y el texto simultáneos. Antes, 13 de los 18 primeros ciclos de boca diferían y faltaba un ciclo sin frase tras WaitForMessage. Después coinciden 29 intervalos y 65.802.240 índices de color, uno por píxel en 1.428 ciclos completos de la zona de juego. Se incluyen cuatro demoras, visitas, ofertas y rechazos. La medición excluye a Guybrush, el cursor, el panel, el dispositivo de audio y la presentación. El registro continuo de la partida queda en R139.

### Repetición

Estas sondas de C++ usan la raíz del proyecto y la carpeta de `recursos.hpp` en la ruta de cabeceras. Compilar con las mismas opciones que los ensayos del juego. `$bin` designa la carpeta de pruebas, `$recursos` la que contiene la cabecera.

```powershell
foreach ($s in "marcha_melee","contraste_comercio_seguimiento","muestras_cuevas","auditoria_comercio_puente") {
    cl /nologo /std:c++20 /utf-8 /EHsc /bigobj /I. "/I$recursos" "research/$s.cpp" "/Fobuild/$s.obj" "/Febuild/$s.exe" /link /STACK:8388608
}
foreach ($s in "marcha_melee","ritmo_melee","contraste_duelos","retrato_melee","voces_melee") {
    python -B "research/$s.py" build/marcha_melee.exe
}
foreach ($s in "reloj_tesoro","pala","agujero","saltos_tesoro") {
    python -B "research/$s.py" "$bin/prueba_pueblo.exe"
}
python -B research/contraste_comercio_seguimiento.py build/contraste_comercio_seguimiento.exe
python -B research/tiempos_cuevas.py build/muestras_cuevas.exe
python -B research/distancia_cuevas.py
python -B research/detalles_laberinto.py --check
python -B research/auditoria_comercio_puente.py build/auditoria_comercio_puente.exe
```

## Tramos con cámara y movimiento

### D001, D002, D020, D023 y D025 · Mirador, muelle y bar

[La segunda ejecución del programa completo](../partida_web.md) usa un núcleo diferente con dos velocidades de CPU. Los dos perfiles coinciden con la sonda de Isla en las 74 configuraciones sucesivas de posición, orientación y cámara del mirador, las 189 del muelle y las 72 de la entrada al bar. La comparación incluye 25 páginas, 12 intervenciones y 17 carteles. Persisten diferencias de tiempo absoluto según la CPU. La comprobación de la composición de cada imagen queda separada de la comparación de posiciones.

Al volver de la cocina tras recoger el pescado se cierra la zona 10 antes del segundo ajuste a la malla. La copia completa devuelve (592, 126) en la marca regreso. La posición (593, 127) de la proyección intermedia se utilizaba antes como posición definitiva. [La prueba de la escena](../../tests/pueblo.cpp) verifica la proyección al entrar, el barrido y la recarga de las fases intermedias.

### D013, D014 y D015 · Movimiento por los mapas

[El ensayo de rutas y del claro](../auditoria_mapa.py) ejecuta las rutinas de la copia sobre las áreas del mapa. Los 80 recorridos de siete sectores ofrecen 9.904 ciclos para verificar la primera orden, las cancelaciones y catorce cruces. Se midieron 64 salidas parciales del claro con 1.184 ciclos en el claro y 8.320 en el mapa. El ensayo activa SC 43 y LS 202 juntos, con 32 finales de SC 43. Se compararon además 18.432 clics con dos actores en la zona de OC 32. Se corrigieron la cadencia, las órdenes agotadas y la selección por banda de ocho píxeles. La prioridad de otros guiones, el estado del generador en una partida libre y las visitas que parten de otras condiciones se registran en R23.

### D031 · Respuesta frente al ídolo

[Las pruebas de LS 203 y 204](../auditoria_plaza.py) combinan ocho posiciones, cuatro orientaciones y cuatro movimientos del mono al soltar la nariz. El punto de agarre es (676, 111), con dos ciclos antes de detenerse y con balanceo del traje 74. Coinciden 128 salidas, 10.044 ciclos y 5.952 celdas, con recuperación de control entre los ciclos 46 y 99 según las condiciones. [El ensayo de guardado](../../tests/plaza_mono.hpp) conserva el reloj del balanceo. Estas muestras aún no incluyen la partida que llega desde el capítulo anterior en ambos programas.

### D024 · Entrada en el camarote

[El cotejo de OC 801](../auditoria_final_barco.py) sigue la entrada desde cubierta, los dos órdenes del imán y la llave, el regreso y la alarma. Se incluyen 50 rutas y 1.151 muestras de estado del camarote. Al entrar se camina desde (288, 111) hasta (249, 117) durante siete ciclos y se termina de frente. El regreso normal deja los pies en (93, 116). La alarma irrumpe en (177, 111). Se contrasta el momento de la recogida, sin sustituir el ensayo de continuidad del inventario de la partida real.

```powershell
foreach ($s in "auditoria_mapa","auditoria_plaza","auditoria_final_barco") {
    cl /nologo /std:c++20 /utf-8 /EHsc /bigobj /I. "/I$recursos" "research/$s.cpp" "/Fobuild/$s.obj" "/Febuild/$s.exe" /link /STACK:8388608
    python -B "research/$s.py" "build/$s.exe"
}
```
