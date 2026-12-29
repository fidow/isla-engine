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

En la revisión de las [24 grabaciones de Isla](recorrido_vga.json) los ciclos y ubicaciones se conservaron con y sin recargas. Se registraron 6 564 940 pasos, 6084 marcas de ubicación, 57 112 entradas, 126 032 eventos y 143 072 dibujos. Cada partida con recargas sustituye el estado tras completar la tripulación y al comenzar los tramos de cuevas y final. Las restantes cargas son controles sobre copias.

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

En el original se registran los cambios de Var[193], los desplazamientos independientes 237/238, la lista desde 309 y la frase emitida en 239/240. En [pueblo.cpp](../tests/pueblo.cpp), `--menus-duelo` reconstruye las listas observadas y usa la entrada pública de Isla. La equivalencia de verbos de Isla se infiere del desplazamiento realizado o de la fila realmente elegida.

- **Corregido**. Q y A emiten los verbos 109 y 110 al subir o bajar. Las teclas 7 y 8 dejan el menú intacto. Los límites bloquean el desplazamiento sin emitir verbo.
- **Corregido**. Las flechas ocupan x de 0 a 15 e y de 145 a 168 o de 172 a 195. La primera fila comienza en (16,145), la sexta termina en y=192. Las frases reciben los verbos 120 a 125. El espacio exterior queda inactivo.
- **Coincide**. Las 152 entradas de los cuatro casos dan el mismo desplazamiento, verbo y frase seleccionada. Se comparan además las huellas de los 17 920 píxeles por panel en diez posiciones, con seis bits por componente del DAC. El cursor se aparta de la zona medida.
- **Límite de la comparación RGB**. Antes de la presentación, Isla conserva los niveles 171 para el verde del texto y el azul de las flechas donde la captura de la copia local devuelve 170. Se registra por separado la huella RGB de ocho bits. El resto de la escena, los tiempos de redibujado y el audio quedan fuera de esta prueba.

La [evidencia de la comparación](recorrido_vga_duelos.json) incluye las 152 entradas. La salida local proporciona `build/menus-vga/menus.json` y los PNG. En los resultados cada panel se expresa como desplazamiento, huella de seis bits, píxeles de texto, píxeles de flechas y huella RGB anterior a la presentación. Las parejas de `verbs` de cada entrada dan el fotograma relativo y el código visto en el original. Los controles de la copia local usan teclado y ratón. Restaurar estas instantáneas de la máquina para comparar entradas no acredita las funciones de guardado y carga del juego.
