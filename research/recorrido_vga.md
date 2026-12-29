# Recorridos VGA y menús de esgrima

Hay dos controles distintos. La [traza de Isla](recorrido_vga.cpp) registra las dos partidas completas de [recorrido.cpp](../tests/recorrido.cpp). La [ruta del pueblo](ruta_vga_pueblo.py) juega un tramo en la copia VGA local mediante teclado y ratón. Las coordenadas, la duración de las esperas y el orden del azar pueden cambiar entre ambos.

## Grabar en Isla

Ejecutar desde la raíz en un terminal de desarrollo de Visual Studio x64. La carpeta de inclusión debe contener `recursos.hpp`, generado por la compilación habitual o por `tools/recursos.py`.

```powershell
New-Item -ItemType Directory -Force build/registro | Out-Null
python -B -X utf8 tools/recursos.py build/registro/recursos.hpp
cl /nologo /Od /utf-8 /EHsc /std:c++20 /bigobj /I. /Ibuild/registro /Fo:build/registro/traza.obj /Fe:build/registro/traza.exe research/recorrido_vga.cpp /link /STACK:33554432
python -B -X utf8 research/recorrido_vga.py build/registro/traza.exe
```

Sin opciones se exigen los tiempos exactos de 1.3.3. Para analizar otra versión, añadir `--medir` al grabar, repetir o validar. El resumen conserva todos los pasos y ubicaciones, además de los desfases y del número de desafíos consecutivos a Carla después del bosque. El número de derrotas hasta conseguir su camiseta varía al cambiar las esperas y el azar. En el modo de medida se alinean los reintentos de ese duelo y se exige la visita a la tienda de vudú al terminar la inmersión, antes de elegir al primer recluta. Para ello se comprueba el tramo exacto de cada orden de 1.3.3 y se traslada la visita al itinerario de la copia VGA. Las salas añadidas no tienen un paso histórico con el que calcular desfases. Se verifican todas las transiciones previstas, el orden efectivo de reclutamiento, las recargas y la reproducción byte a byte.

El último comando graba `herman-COM-continua.jsonl` y `tripulacion-OMC-continua.jsonl` en `build/recorrido-vga/`. C, M y O designan a Carla, Meathook y Otis. Los tres comandos siguientes verifican ambos finales, los seis órdenes y la variante con tres recargas reales.

```powershell
python -B -X utf8 research/recorrido_vga.py build/registro/traza.exe --orden todos --sin-recargas
python -B -X utf8 research/recorrido_vga.py build/registro/traza.exe --orden todos
python -B -X utf8 research/recorrido_vga.py build/registro/traza.exe --validar-matriz --resumen build/registro/matriz.json
```

Cada grabación recoge las entradas de la partida principal y los dibujos solicitados por las pruebas. Un segundo motor recién construido consume las órdenes y los tiempos, verifica los estados posteriores y comprueba la huella de cada dibujo. `--validar-matriz` descarta del JSONL las posiciones, textos, objetos, azar y huellas antes de la reproducción. El archivo regenerado debe coincidir byte por byte con el primero. Las marcas de inicio y cambio de ubicación se cotejan con [las dos rutas archivadas](fidelidad/rutas-1.3.3.json) o con [los seis órdenes archivados](fidelidad/tripulaciones-1.3.3.json), según corresponda.

## Lectura y fotogramas

```python
from research.recorrido_vga import inputs

for e in inputs('build/recorrido-vga/herman-COM-continua.jsonl', cursor=False, saves=False):
    if e['type'] == 'click':
        print(e['tick'], e['before']['room'], e['x'], e['y'], e['button'], e['target'])
    elif e['type'] == 'key':
        print(e['tick'], e['key'], e['before']['choices'])
```

Cada línea UTF-8 contiene `v=1`, un número `seq` desde cero, el paso lógico `tick`, el `type`, `before`, `after` y los dibujos desde la entrada anterior, como pares de paso y huella decimal de 64 bits. Respetar el orden de `seq`, incluidos los eventos con el mismo paso.

| Campo | Interpretación |
|---|---|
| `start`, `room`, `end` | Marcas de observación. En un cambio de sala el estado anterior corresponde al paso que lo produjo. |
| `key`, `click`, `cursor` | Carácter ASCII o posición de pantalla 320 × 200. `button` vale `left` o `right`. El barrido de pistas solo mueve el cursor. |
| `save`, `load` | Parejas por `save_id`. Solo `apply=true` sustituye la partida. `ok=false` registra una solicitud rechazada. `inputs()` omite los ensayos sobre copias. |
| `room`, `camera`, `hero`, `phase` | Ubicación lógica, cámara horizontal, coordenadas y animación, y fases internas de los controladores. Algunas fases pertenecen a salas inactivas. |
| `verb`, `object`, `pending`, `pending_verb` | Números de las órdenes de SC 22, selección y acción pendiente. `world_x` suma la cámara. Para el panel se usan `x,y`. `target` es un candidato, puede ser 0 en suelo, paneles o controladores propios de la isla. |
| `inventory`, `slots`, `page`, `coins` | Identificadores disponibles, filas del panel con id, x, y, extremo, altura y nombre, página y saldo. Puede haber filas ocultas por una conversación. |
| `dialogue`, `choices`, `rng` | Páginas activas y opciones que ofrece el controlador, además del estado de los generadores de Isla. Se observan entre entradas, no se registran todas las líneas transitorias. |

```powershell
python -B -X utf8 research/recorrido_vga.py build/registro/traza.exe --entrada build/recorrido-vga/herman-COM-continua.jsonl --fotogramas build/registro/fotos --tick 1868 --tick 1869 --previo 1 --seq 1 --indices
```

`--tick` toma el fotograma antes de las órdenes del paso. `--previo` y `--seq` toman el anterior y posterior al evento. En el primer cambio de sala de Herman deben coincidir, respectivamente, con los pasos 1868 y 1869. Cada `.rgb` contiene 320 × 200 tripletas RGB, por filas desde arriba. `--indices` enumera los colores por orden de aparición, escribe `.idx` de 64 000 bytes y `.pal` de 768 y comprueba la reconstrucción exacta. Los índices así obtenidos son locales al fotograma. Con más de 256 colores, la herramienta conserva el RGB y avisa.

## Alcance del recorrido de referencia

La tabla pertenece a la primera medición interna, sobre la base 1.3.3 con la instrumentación y el desplazamiento de menús. Los pasos de versiones posteriores pueden cambiar. El [cotejo con la copia local](fidelidad/comparacion-vga.md) se registra por separado.

| Orden | Herman, pasos | Ubicaciones | Tripulación, pasos | Ubicaciones |
|---|---:|---:|---:|---:|
| CMO | 279879 | 281 | 275904 | 235 |
| COM | 275355 | 276 | 271380 | 230 |
| MCO | 276745 | 278 | 272770 | 232 |
| MOC | 276685 | 278 | 272710 | 232 |
| OCM | 272278 | 273 | 268303 | 227 |
| OMC | 272218 | 273 | 268243 | 227 |

La [matriz de 24 grabaciones de Isla](recorrido_vga.json) corresponde al motor con los menús de esgrima corregidos, antes del ajuste de la carpa. Los ciclos y ubicaciones se conservaron con y sin recargas. Las huellas identifican esa revisión y cambian si se corrige un dibujo o estado. Se registraron 6 564 940 pasos, 6084 marcas de ubicación, 57 112 entradas, 126 032 eventos y 143 072 dibujos. Cada partida con recargas sustituye el estado tras completar la tripulación y al comenzar los tramos de cuevas y final. Las restantes cargas son controles sobre copias.

Las rutas leen destinos de los objetos, movimientos de viajeros, diálogos y respuestas aprendidas para decidir qué pulsar. También consultan en copias las alternativas de navegación y el resultado del cañón. Los ensayos descartados sobre copias quedan fuera de la traza principal. Ninguna de las dos partidas principales usa `skip()` ni inyecta valores de azar. Hay clics que adelantan texto y esperas largas para las escenas. Un paso de Isla y un fotograma de la copia local miden cosas distintas. Para contrastar hay que sincronizar por menú, sala y estado observable.

## Prueba directa de los menús de esgrima

La [ruta del pueblo](ruta_vga_pueblo.py) recibe una `Partida` en la isla 85 tras el circo. `jugar(g)` visita al sheriff y la iglesia antes de comprar, identifica el barranco, paga con el pescado, recibe la clase y repite combates hasta vencer a Carla. `compras(g, False)` omite el desvío. `esgrima(g)` permite continuar desde el mapa después de haber hecho también el tesoro. En la copia local la lectura del mapa ocupa la sala 63, la iglesia temprana usa 78 y la conversación de combate sale del mapa hacia 49 o 44. El inventario visible tiene seis filas. Cada venta de la tienda vuelve al menú con la opción de salir.

La [sonda directa](recorrido_vga_duelos.py) utiliza el núcleo y los archivos verificados por [Partida](partida_vga.py). Se ejecuta desde el arranque en el perfil de referencia y guarda cuatro instantáneas de la máquina alcanzadas sin restauraciones. Después se bifurca desde ellas para repetir los mismos ensayos sin modificar la memoria del juego. `--reutilizar` repite las bifurcaciones desde las instantáneas locales. El ejecutable de prueba debe compilarse con el mismo `recursos.hpp` de la primera sección.

```powershell
cl /nologo /Od /utf-8 /EHsc /std:c++20 /bigobj /I. /Ibuild/registro /Fo:build/registro/pueblo.obj /Fe:build/registro/pueblo.exe tests/pueblo.cpp /link /STACK:33554432
python -B -X utf8 research/recorrido_vga_duelos.py --motor build/registro/pueblo.exe
```

| Menú | Sala | Guion | Opciones | Entradas |
|---|---:|---:|---:|---:|
| Primer ataque | 49 | 77 | 6 | 14 |
| Ataque con desplazamiento | 49 | 77 | 9 | 42 |
| Respuesta en carretera | 49 | 76 | 8 | 40 |
| Respuesta ante Carla | 44 | 76 | 16 | 56 |

En el original se registran los cambios de Var[193], los desplazamientos independientes 237/238, la lista desde 309 y la frase emitida en 239/240. En [pueblo.cpp](../tests/pueblo.cpp), `--menus-duelo` reproduce las listas de la tabla y usa la entrada pública de Isla. La sonda pasa `--listas` para alimentar al test solo con los identificadores de frase alcanzados en esa sesión. Se verifican con independencia el desplazamiento, la entrada y el resultado. En Isla el código de verbo se infiere del desplazamiento realizado o de la fila realmente elegida.

- **Corregido**. Q y A emiten los verbos 109 y 110 al subir o bajar. Las teclas 7 y 8 dejan el menú intacto. Los límites bloquean el desplazamiento sin emitir verbo.
- **Corregido**. Las flechas ocupan x de 0 a 15 e y de 145 a 168 o de 172 a 195. La primera fila comienza en (16,145), la sexta termina en y=192. Las frases reciben los verbos 120 a 125. El espacio exterior queda inactivo.
- **Coincide**. Las 152 entradas de los cuatro casos dan el mismo desplazamiento, verbo y frase seleccionada. Se comparan además las huellas de los 17 920 píxeles por panel en diez posiciones, con seis bits por componente del DAC. El cursor se aparta de la zona medida.
- **Límite de la comparación RGB**. Antes de la presentación, Isla conserva los niveles 171 para el verde del texto y el azul de las flechas donde la captura de la copia local devuelve 170. Se registra por separado la huella RGB de ocho bits. El resto de la escena, los tiempos de redibujado y el audio quedan fuera de esta prueba.

La [evidencia de la comparación](recorrido_vga_duelos.json) incluye esas 152 entradas. La lista aprendida depende de los encuentros y del tiempo transcurrido. En una segunda partida desde el arranque se obtuvieron 6, 8, 8 y 15 opciones, con 148 entradas coincidentes y los diez paneles coincidentes a seis bits.
La salida local proporciona `build/menus-vga/menus.json` y los PNG. En los resultados cada panel se expresa como desplazamiento, huella de seis bits, píxeles de texto, píxeles de flechas y huella RGB anterior a la presentación. Las parejas de `verbs` de cada entrada dan el fotograma relativo y el código visto en el original. Los controles de la copia local usan teclado y ratón. Restaurar estas instantáneas de la máquina para comparar entradas no acredita las funciones de guardado y carga del juego.

## Carpa del circo

Se cotejaron las cinco decisiones de la sala 51 de [la ruta de inicio](ruta_vga_inicio.py) con las entradas correspondientes del recorrido de Herman. La [tabla de medidas](recorrido_vga_circo.csv) registra cuadro de la copia local, paso de Isla, cámara, héroe, inventario y píxeles distintos. Las capturas internas de Isla excluyen el cursor. La comparación conserva ese puntero en la imagen original. El tiempo acumulado incluye esperas de las dos rutas.

- **Corregido**. En la primera interrupción Guybrush conserva la orientación 0 al llegar a (243,135). Mira a los hermanos hasta que LS 207 pide el giro al frente. Al aparecer las opciones ya se ha iniciado la discusión de LS 205.
- **Corregido**. Los actores 3 y 4 usan la tabla de escala 0 de la sala. La copia local registra 32768 en DS:38C2 + 2 × actor, con cajas 4 y 3. La escala calculada para Y=110, 138 y 115 es 138, 255 y 167 respectivamente. La entrega de la cacerola ocurre en la parte delantera, a escala completa.
- **Corregido**. LS 207, en 0ECF, solicita (318,122). La proyección entera de CE06 sobre el tramo desde (396,119) hasta (308,122) lo deja en (317,122). Se observó directamente esa posición al terminar el paseo, al cambiar al traje 40 y al recuperar el control. El actor 11, que representa la caída, está en (170,105).
- **Coincide**. En las cinco decisiones coinciden la sala, ambas coordenadas, la cámara, la orientación y el orden del inventario. Los [controles de pueblo](../tests/pueblo.cpp) verifican la escala y el momento del giro. Los [dos recorridos](../tests/ruta_circo.hpp) cubren la primera frase, orientación y posición al terminar.

```powershell
python -B -X utf8 research/captura_vga.py --salida build/registro/inicio --estados
@('opcion1 51 1 2','opcion2 51 1 1','opcion3 51 2 2','opcion4 51 1 g','caida 51 3 2') | Set-Content -Encoding ascii build/registro/circo.txt
python -B -X utf8 research/comparar_vga.py build/registro/inicio build/recorrido-vga/herman-COM-continua.jsonl build/registro/tomas build/registro/contraste --marcas build/registro/circo.txt --solo-csv --extraer build/registro/traza.exe
```

La [segunda medición](recorrido_vga_circo.json) repite desde `circo.estado` las acciones de la copia local. La [sonda](recorrido_vga_circo.py) toma el primer cuadro con control y panel inferior idéntico al de su propia captura, sin consultar la imagen de Isla para elegirlo. Además, exige reproducir las cinco capturas archivadas completas, incluidos los ocho bits y el puntero. Las diferencias entre motores se cuentan a seis bits por componente. Las zonas de los actores y del puntero son rectángulos de diagnóstico.

| Marca | Cuadro con panel completo | Píxeles distintos en escena y panel | Cuadro archivado | Píxeles distintos en escena y panel |
| --- | ---: | ---: | ---: | ---: |
| Opción 1 | 61 156 | 0 y 0 | 61 176 | 128 y 0 |
| Opción 2 | 64 351 | 110 y 0 | 64 374 | 24 y 0 |
| Opción 3 | 64 854 | 82 y 0 | 64 881 | 24 y 0 |
| Opción 4 | 66 020 | 62 y 640 | 66 045 | 24 y 640 |
| Caída | 68 825 | 0 y 0 | 68 861 | 24 y 0 |

- **Coincide**. Los 64 000 píxeles de la primera pregunta y de la caída coinciden en el primer cuadro con el panel completo. Veinte cuadros después de la primera pregunta han cambiado 82 píxeles de antorcha, 22 en Alfredo y 24 en la zona del puntero. En las otras capturas archivadas las diferencias de escena se limitan a esos 24 píxeles del puntero.
- **Limitación**. Las opciones 2 a 4 conservan diferencias de fase de la antorcha en el primer cuadro. En la segunda hay también 42 píxeles distintos alrededor de la cabeza del protagonista. El panel del inventario de la cuarta aún difería en 640 píxeles en esta medición, anterior al ajuste global de interfaz. Las duraciones acumuladas y el historial de sorteos son distintos entre los dos recorridos.

```powershell
python -B -X utf8 research/recorrido_vga_circo.py build/registro/inicio build/registro/contraste/medidas.csv build/registro/tomas build/registro/primeros.json
```
