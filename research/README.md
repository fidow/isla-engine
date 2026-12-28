# Investigación de la edición VGA española

Consulta el [índice de 93 comprobaciones](../ROADMAP.md), [los métodos de contraste y los dos recorridos](fidelidad/cierre-general.md) y el [verificador reproducible](verificar_fidelidad.py). Las fichas de cierre distinguen lo medido en la copia, las pruebas exclusivas del motor y lo que no se pudo observar.

La fuente de evidencia es la copia de MONKEY del usuario. Estos scripts se usan sólo para investigación y migración. El motor y CMake no dependen de esta carpeta.

## Respuestas directas por objeto y verbo

`python research/respuestas.py --check` comprueba [respuestas.csv](respuestas.csv). Sin esa opción regenera el índice. La herramienta verifica las huellas de los listados OC y sigue las entradas de su tabla de verbos. Selecciona solo respuestas directas de Guybrush formadas por páginas literales y una terminación inmediata. Contrasta el texto CP850 y las pausas con `textos.json`. Busca coincidencias completas en las listas de cadenas de `game/dialogues` y registra por separado los fragmentos o variantes tipográficas.

Cada fila representa una entrada de verbo. Un objeto puede compartir una misma respuesta entre varios verbos. La columna `bloque` refleja el estado del bloque completo. La columna `claves` contiene las 205 entradas de texto completo. La columna `fragmentos` permite localizar otras 48 entradas con páginas contiguas o diferencias tipográficas. [R198](fidelidad/cierre-general.md#r198) explica el alcance de ese contraste. Ningún enlace de texto garantiza por sí solo la interacción. Para la bodega, `python tests/respuestas.py` verifica las siete claves nuevas y la prueba nativa de depuración acciona los objetos. [Detalle de la bodega](bodega.md).

## Comprobaciones aisladas de 16 bits

Para contrastar el [arranque y los sorteos del laberinto](laberinto.md#comprobación-del-banco-de-variables), ejecuta `python -B research/inicio_grupo.py`. Añade `--comparar build/isla-windows-x64/Release/prueba_debug.exe` para comprobar los resultados con el motor compilado. En Linux o macOS indica la ruta de `prueba_debug`. Como en `sorteo_duelos.py`, se requieren los originales locales y los paquetes Python `capstone` y `unicorn`. El ensayo ejecuta fragmentos de la imagen verificada en memoria. Queda fuera de la compilación, del juego y del paquete de fuentes jugables.

## Llegada y campanilla de la tienda

EN 00A1–00D7 elige entre cuatro valores. El cero deja la tienda vacía y SC 64 activo fuerza esa misma rama. LS 200 coloca al tendero en (289,135) y espera 60 unidades. El bit 324 cambia la bienvenida. El bit 326 indica un recado pendiente y la variable 246 distingue dos despedidas del relato. [La comparación de 40 entradas](fidelidad/comercio.md#113--tienda) obtuvo las mismas cinco ausencias al igualar los registros del generador en cada visita.

LS 207 interrumpe el seguimiento y reproduce el efecto 21. Transcurridas 60 unidades aparece el tendero en (80,126). Pasadas otras 30 comienza el tramo que se puede saltar. El bit 454 distingue la primera llamada de las siguientes. El tendero vuelve a (289,135) y, si el recado seguía pendiente, transmite la respuesta de Carla. En 0154 borra la marca y abre LS 211. El salto omite el resto del recorrido y pasa al mismo menú. La prueba `python research/tienda.py --check` comprueba la secuencia de llamadas y los textos. El [contraste de fuentes y tiempos](fidelidad/comercio.md#fuentes-de-voz-y-de-menú) mide 58 glifos y 234 unidades en 00DD tras ajustar la frase a dos saltos de línea.

## Salida de la tienda con artículos sin pagar

LS 204 cuenta los artículos pendientes y permite salir cuando no queda deuda. Con el tendero fuera, la entrada arranca en (335,175) y llega a (215,156). En 0087 pregunta si SC 64 está activo. En ese caso lo interrumpe e incrementa la variable 246. Sus primeros seis valores seleccionan seis respuestas distintas. Los siguientes comparten la última. Si SC 64 ya terminó, el reproche distingue la primera vez de las demás por el bit 324.

En 030F los dos personajes vuelven al mostrador. El tendero pasa por (300,143) y acaba en (289,135). Guybrush camina hasta la aproximación de OC 408. Cuando el contador supera uno, el tendero exige el pago directamente. LS 211 omite la pregunta de bienvenida por el bit 309. El menú espera al comprador. La campanilla conserva su efecto exclusivamente al accionarla. [La medición de LS 204](fidelidad/comercio.md#113--tienda) compara por ciclo los tres tramos del tendero, el giro y la marcha de Guybrush.

## Entregas y espera en la tienda

OC 408 lleva el objeto ofrecido a LS 210. Con un artículo pendiente de pago se inicia LS 211. Los ya pagados se conservan. La nota de crédito produce una intervención del protagonista y dos páginas del tendero. LS 208 retira el cartel y la campanilla al volver el tendero. La implementación condiciona ambos puntos interactivos y su dibujo a la presencia del personaje.

LS 212 espera 900 unidades y después intervalos de 600 a 1.200. Excluye la oferta de cada artículo pagado y reserva el reproche por robo para después de la intervención de LS 204 al intentar salir sin pagar con el tendero ausente. `@BROWSE` conserva la semilla, la espera, el saludo y el comentario en curso. [La sonda de LS 212](fidelidad/comercio.md#113--tienda) mide 453 pasos y luego de 303 a 603. Coinciden los 320 sorteos de ocho combinaciones de hurto y compras.

## Luces del bosque

En la sala de archivo 58, EN 002C–0035 carga el traje 114 e inicia LS 201 para los actores 3 y 4. La altura de partida está entre 40 y 140 y los destinos posteriores entre 60 y 120. LS 201 elige otra dirección al llegar o después de diez pasos. LS 202 espera entre 0 y 60 unidades antes de encender la primera luz. Tras seis pausas comprueba la distancia. Mientras sea de 40 o menos no inicia el siguiente destello. Después de la primera secuencia vuelve a 0017 con el traje oculto.

`python research/bosque.py --check` comprueba las llamadas, el azar, las pausas y los cambios de color. La [prueba de marcha y distancia](fidelidad/duelos.md#claro-y-bosque) cotejó 16 trayectos de las luciérnagas a velocidades de 6 a 9, con 125 ciclos coincidentes. En seis consultas al intérprete, la distancia fue la mayor diferencia entre ejes, incluidos los límites de 40 y 41. Isla usa una semilla por sala. La comparación fija el origen y el destino de cada tramo.

## El camino de la carpa

En la sala 52, EN (0052–0061) inicia LS 202, 201 y 203 además de dos instancias de LS 200 para los banderines. LS 202 comprueba en 0005 la zona 6 y en 0011 la coordenada horizontal mayor de 200. Si se cumplen ambas condiciones detiene al actor y cancela la orden. El bucle 001E–0024 espera a que el actor salga, por lo que un segundo clic puede reanudar la marcha. El motor lo detecta comparando la zona antes y después de cada paso. LS 201 cambia el objetivo de la cámara cuando X supera 228 o baja de 228. La igualdad mantiene el destino anterior.

EN en 004E aplica la marca 16 de la zona 7. Al [comparar los recorridos con y sin esa marca](fidelidad/duelos.md#claro-y-bosque), cambió la orientación vertical en 60 muestras y se conservaron las posiciones. Desde (430,130) hacia la carpa la primera orden se detiene en (210,117). Hacia (184,118) termina en (184,116) dentro de la zona 4. `tests/isla.cpp` y `tests/mapa.py` comprueban la cancelación, la continuación y la recarga con la cámara en tránsito.

## La cacerola en el circo

`python research/circo.py --check` comprueba los diálogos de la sala 51, los dos puntos de partida de LS 204 y las pistas frontales del traje 40. Sin la opción de comprobación, el programa vuelve a importar los diálogos.

LS 200 distingue a los hermanos 3 y 4 al entregar un objeto. La negativa la pronuncia el destinatario. Usar la cacerola en 0120 conduce también a 0021. La [comparación del traje 40](fidelidad/duelos.md#carpa-y-cacerola) confirma cinco ciclos de acción 6 y seis de espera hasta la aprobación de Bill. Tras el mensaje, la acción 7 recorre las cinco imágenes en orden inverso. Cada ciclo ocupa tres pasos del motor. LS 210 omite la aprobación. No se encontró una llamada literal a esa variante en la sala 51 y la llamada de SC 99 corresponde a la sala 25.

## Trazabilidad

El [contraste con los ocho discos](bloques.md) distingue 466 objetos sin verbos locales y 31 rutinas de terminación. De los 1.152 bloques con otras instrucciones, 1.141 tienen una asociación parcial con el motor y 11 sólo gestionan recursos. Los [colores del modo 4](colores_modo4.md) proceden de 68 entradas de sala. Los [guiones de cambio de sala](transiciones.md) distinguen la sala de origen del objeto de llegada. La [lista de seis objetos](inventario_seis.md) recupera los atajos y las flechas en el barco. La [salida del agua](salida_agua.md) enlaza la recogida del ídolo, la devolución de la espada y la llegada al muelle. El [inventario de la cocina](inventario_cocina.md) distingue los usos individuales de los objetos y las combinaciones con el caldero y el fuego. El [cañón de cubierta](canon-barco.md) combina una cuenta atrás independiente con la animación del pasajero. La [puerta de la tienda de vudú](puerta_vudu.md) tiene tiempos distintos para el cierre interior, el inicio de la música y el cierre en la calle. La [entrada a la bodega](bodega.md) comprueba la marca 321 tras poner en marcha la animación. Para las [luces del astillero](astillero_luces.md) aún no se ha localizado una llamada inicial. La [comprobación de la gobernadora](gobernadora.py) contrasta las cuatro imágenes del retrato y siete esperas de parpadeo con la sala 23. El [catalejo y la lente](optica.md) cambian de función entre la terraza, la cima y la presa. Véanse las [órdenes del inventario](ordenes.md). Véanse las [respuestas de Guybrush](respuestas.md). Véanse las [puertas](puertas.md). Véase el [vuelo a la isla](vuelo_isla.md). Véase el [inventario de plátanos](platanos.md). Los [encuentros de Herman](herman.md) enlazan la cima, la charca, la explanada, las tres playas y el fuerte. Véanse las [caídas del desenlace](caidas.md). Véase la [salida del invitado de la iglesia](iglesia.md).

### Entrega de fruta

`python research/alimentar.py build/isla-windows-x64/Release/prueba_isla.exe` coteja [184 muestras](mono.md#entrega-de-fruta) del rechazo de la brújula y la entrega de cinco plátanos.

### Subida al árbol

`python research/trepa.py build/isla-windows-x64/Release/prueba_isla.exe` coteja las poses y las alturas de [LS 201](mono.md#subida-al-árbol) hasta el regreso al traje 6.

### Sorteos de la isla

`python research/azar_isla.py build/isla-windows-x64/Release/prueba_isla.exe` verifica 31 esperas de DOS y compara [198 secuencias](mono.md#sorteos-de-la-isla) del claro y los saludos con el motor.

### Gestos del poblado

`python research/gestos_aldea.py build/isla-windows-x64/Release/prueba_isla.exe` coteja el actor, la pose, la espera y los registros de azar de [LS 215](aldea.md#gestos-después-de-la-promesa) con el motor. La prueba nativa guarda y recarga entre dos ciclos del guion.

### Viajes con Guybrush

`python research/viajes.py` ejecuta la lectura de las 157 órdenes `loadRoomWithEgo` de los discos hasta 7B87, justo antes del cambio de sala. Contrasta las 156 órdenes con argumentos fijos y prueba la orden indirecta de SC 118 con los 26 pares de entrada y sala de las transiciones directas. Comprueba los parámetros de marcha y coteja las coordenadas y la orientación de cada objeto de llegada con los JSON. Las salas virtuales del bosque usan los objetos de la sala 58. También se comprueban las ocho cesiones de SC 43 y la condición que coloca al mono en la explanada si Guybrush sigue allí.

Con el argumento `build/isla-windows-x64/Release/prueba_isla.exe` se compara además el trayecto del motor para OC 64, 733 y 78. Los cuatro recorridos suman 84 ciclos de marcha. OC 78 incluye la [bienvenida del poblado](aldea.md#la-bienvenida) y la entrada libre. Las 190 muestras incluyen 88 del protagonista y 102 de los anfitriones. La sonda verifica también cuándo imprime LS 213 la primera frase. La comprobación de parámetros por sí sola no ejecuta el cambio completo de sala ni las condiciones anteriores a cada llamada.

### Agrupación por comportamiento

Para planificar pruebas conjuntas, ejecuta `python research/lotes.py --por-funcion build/funciones.csv`. El comando valida el inventario y exporta las asociaciones parciales agrupadas por archivo C++ y descripción de comportamiento. La primera columna indica cuántos bloques cubre cada descripción. Las referencias conservan la sala física y el identificador de cada bloque. Un grupo puede incluir ramas ya probadas y otras sin comprobar. Su número no mide el trabajo pendiente.

Ejecuta `python research/cobertura.py --check` para comprobar los enlaces y los hashes SHA-256 de los 1.649 listados de src/salas contra cobertura.csv. El índice contiene 939 OC, 376 LS, 170 SC, 82 EN y 82 EX. La sala de archivo es la que contiene físicamente el bloque. Los guiones globales pueden intervenir en otras escenas.

Para registrar trabajo nuevo, revisa el guion, añade una asociación en cobertura.py con el código que realiza esa parte y regenera el CSV sin --check. Revisa antes cualquier cambio en los listados. El estado «parcial» documenta un comportamiento concreto sin certificar la equivalencia del bloque. «Sin revisar» identifica un bloque con lógica sin vínculo al código. Los estados de datos y de terminación verificados solo describen el contenido local. Esta comprobación detecta cambios de los listados y rutas de código inexistentes. No ejecuta los guiones ni estima el porcentaje de aventura jugable.

## Catálogo de textos

`python -X utf8 research/textos.py` convierte src/dialogos.txt a textos.json en UTF-8. La opción --check verifica la regeneración. Se conserva el orden por grupo y se separan las pausas de página. Los marcadores con nombre representan sustituciones, glifos y formato. Los nombres de objetos conservan el relleno con arrobas para su revisión. Hay 4.437 entradas en 975 grupos, con 5.323 páginas. El [cotejo de literales y glifos](fidelidad/mirador.md#87--conversaciones-y-espera-del-jugador) identifica las tres páginas inaccesibles y distingue las sustituciones de variables que no se ejecutaron con todos sus valores. La versión que se compila se edita en game/dialogues.

## Conversaciones del bar

Los [gestos de Mancomb y Esteban](retratos.md) se intercalan con los textos. El catálogo de textos se utilizó para crear game/dialogues/taberna.json mediante research/taberna.py. El importador asigna nombres por el orden de cada listado y omite páginas de borrado y repeticiones del coro. Volver a ejecutarlo reemplaza las ediciones. La lógica C++ utiliza sólo los nombres y los textos editables. Las referencias siguientes explican el alcance de la adaptación.

| Bloques | Comportamiento |
|---|---|
| 28 OC_0332, LS_0220, LS_0221 | La frase de entrada depende de Var 196 y de las tres variables a partir de 198. Los estados de una prueba son desconocida, explicada, conseguida y presentada. Bit 87 retira el insulto y Bit 349 la pregunta del grog. Las poses 6 y 10 usan el color 9, la 7 usa 14 y las 8 y 11 usan 13. El coro se compone en pantalla a partir de una frase. |
| 28 OC_0350, LS_0222 | Dos rondas de ladridos. Tras escuchar la historia completa, Bit 348 sustituye el menú por una respuesta aleatoria. La mención de LeChuck activa Bit 412, compartido con los piratas. |
| 28 OC_0341, 79 SC_0088 | Mancomb recuerda el saludo, el nombre, las autoridades y la gobernadora. Las marcas 403, 404 y 405 cierran el diálogo cuando se han tratado los tres temas. |
| 28 OC_0347, 81 SC_0089 | La historia de Esteban depende de lo que se conoce de la gobernadora y LeChuck. Cambian las preguntas de seguimiento y se ofrece un máximo de tres temas antes de la despedida. |
| 28 OC_0344, 82 SC_0090 | El vendedor recuerda qué comentarios se han seleccionado. [La presentación y el salto con Esc](publicidad.md) dejan disponible una réplica y, al terminar la conversación, cambia cómo responde Guybrush a intentos posteriores. |

Las imágenes de los primeros planos usan los fondos, paletas y celdas de cada sala. El [contraste de los tres primeros planos](fidelidad/taberna.md#r43-y-r85-salas-79-81-y-82) separa las mediciones de los gestos de las pruebas de la insignia. [OC 332](fidelidad/mirador.md#objetos-ofrecidos-al-perro-y-a-los-tres-piratas) se comprobó con 939 identificadores. Las pruebas de inventario demuestran también la entrega directa de 721, 586 y 729.

## Muelle, bar y calle

Las referencias siguientes son locales a cada LF salvo los SC globales. La tabla resume la primera visita. Los cambios tras las pruebas y el secuestro se detallan en [los comensales](comensales.md), [el cocinero sentado](cocinero.md) y [el regreso](vuelta-melee.md).

| Evidencia | Interpretación y límites |
|---|---|
| 33 OC_0436 y OC_0437, 28 OC_0322 | 436 lleva a la entrada 458. Las dos caras de la puerta 437 y 322 comparten estado. Bit 446 activa SC_0117 una única vez. |
| SC_0117, SC_0001 | El río y el camarote usan 70 y 72. Actores 9 y 6 con vestuarios 32 y 54. Se separaron 17 intervenciones de texto en barco.json, con los cortes de espera. Pistas 100 y 101 para barco y bar. Las [cartelas y voces](fidelidad/mirador.md#81--cartelas-camarote-y-créditos) se cotejan en los dos guiones. La [sonda del barco](fidelidad/sonidos.md#r105--barco-fantasma) distingue la orden musical de entrada y los sonidos ambientales. |
| 28 EN, LS_0200 a 0212, LS_0214 a 0218 | La cámara elige entre centros 160 y 480 al cruzar x=320. El cocinero sale con un retardo de 30 a 50 segundos y vuelve a elegir mesa si Guybrush ocupa su destino. El acceso depende de que cruce x=310. Las [dos ramas de los avisos](fidelidad/taberna.md#r59-y-r145-sala-28-y-entrada-en-la-cocina) dependen de X=310 y X=520. [Comensales y selección de mesa](comensales.md). |
| 41 EN, OC_0324, OC_0331, OC_0333, OC_0378, OC_0894, OC_0901 | La puerta trasera activa las zonas 3 y 4. La carne y el pescado pasan de la sala al inventario y al dueño 13, que representa el interior de la olla. LS_0213 y LS_0214 cambian el nombre tras cocinar. El [contraste de la olla y el pétalo](estofado.md) distingue nombre, dueño y clase de la carne y del pescado. |
| 41 EN, EX, LS_0201 a 0212 | La primera llegada de la gaviota depende de la posición del protagonista. El bit 424 recuerda esa visita y el bit 100 bloquea el tablón tras recoger el pescado. Véase [Sonidos de la cocina y vuelos de la gaviota](gaviota.md). |
| 41 OC_0901, LS_0213 y 0214 | La olla conserva el condimento y lo transmite a la carne y al pescado al retirarlos por separado. Véase [Estofado y pétalo](estofado.md). |
| 35 EN, EX, LS_0202, 0204, 0206, 0207, 0210 | Las entradas y salidas cambian la escala entre 18 y 110. La tabla de puertas se inicializa al primer uso asignando 3, 2, 1 y dejando una entrada a cero. La respuesta del reloj cambia al salir tras consultarlo, una vez por visita. |

## Música AD

`python research/musica.py` regenera los JSON y MIDI de assets/music desde los SO de src/salas. Guarda los cambios manuales antes de regenerar. El tamaño del primer bloque en el desplazamiento 6 permite saltar al bloque AD. En el primer volcado, 20 de los 88 recursos tienen el byte 2 a 128. El [directorio completo](indice_audio.py) añade dos efectos a los 88 SO y contiene además 19 RO. En esos casos se leen el tempo en 3, los canales en 11–18 y ocho instrumentos de 16 bytes desde 19. Los eventos empiezan en 147. Tras cada evento se acumula un intervalo de longitud variable en grupos de siete bits. FF 2F marca el final.

El importador conserva para los MIDI la estimación redondeada de 3,2 veces el byte de tempo. `python tests/partituras.py` verifica la concordancia con los JSON. El juego sigue el [reloj del controlador AD](fidelidad/sonidos.md#r197-y-r198--banco-de-sonido-y-eventos). Coinciden los ataques, liberaciones, canales y 13 registros por nota en las 20 partituras, con 15.796 notas incluidas las repeticiones medidas. La [tabla por tema](fidelidad/medidas.md#música) separa estos tiempos de la respuesta acústica de la tarjeta. SC_0001 vincula las variables 85, 81 y 89 a los recursos 108, 104 y 112, usados para la apertura, el capítulo y el mapa.

## Ejecutable

REA open_binary con selección automática reconoció DOS MZ x86. El proveedor de análisis profundo no soporta esta combinación en el entorno actual. Se utilizó Capstone 5.0.7 en modo 16 bits para leer las instrucciones. El SHA-256 de entrada que comprueba analizar.py es 24c73dcd35ae68056789e39ac65a4af147b0aa0f96146a5b9a4cb87e06cc3ff5.

Ejecutar desde la raíz con Python 3.12 y Capstone.

```
python research/analizar.py
python research/dispatch.py
```

La imagen sin cabecera DOS se guarda en build/research/image.bin. Sólo se usa como dato para el análisis. No se genera un ejecutable. El programa de carga comienza en 10B8:000E tras la cabecera de 32 bytes. Su código lee palabras de 16 bits de menor a mayor bit. Un uno indica un literal. Un cero selecciona una referencia corta o larga a datos ya escritos. Las copias permiten solapamiento. Las referencias largas con longitud cero consumen un byte adicional para finalizar el flujo, cambiar de ventana de segmentos o codificar una longitud extendida. El bucle en 00FC recupera las reubicaciones mediante deltas desde 0158. El original arranca en 0F55:5628. Se conservan 604 reubicaciones en layout.json. El SHA-256 de la imagen de 111.721 bytes antes de reubicar es fffaeb90c2d36379f3303fa478532f70956adfcd1955b58db54c93f3d0ceeea5.

## Evidencias de la máquina de scripts

Las direcciones siguientes son posiciones hexadecimales en la imagen plana. entry.asm, handlers.asm y strings.txt en build/research permiten cotejar los resultados. El desensamblado lineal de cada entrada se corta en el primer retorno o tras 512 bytes. No representa todos los caminos de control.

| Dirección | Observación | Interpretación |
|---|---|---|
| 14B85 | La inicialización carga 197B en DI | Base de datos relativa 197B0 |
| 064D8 | Lee ES:BX y aumenta la palabra DS:6F5A | Lectura de un byte |
| 064E4 | Dos lecturas consecutivas en AL y AH | Lectura little endian de 16 bits |
| 064FC | Bucle hasta DS:6000 igual a FF, llamada lejana indexada en 06526 | Despacho del script activo |
| 1A352 | DS:0BA2 más cuatro bytes por opcode, 256 segmentos reubicables | 103 destinos únicos enumerados en dispatch.csv |
| 07262 | Opcode 18, lectura de palabra y ajuste de posición con acarreo | Salto relativo con signo |
| 073A8 | Opcode 80, llama a 06578 y escribe FF en DS:6000 | Cesión de la ejecución |
| 080BC | Opcode 2E, tres lecturas de byte y estado 1 | Espera de 24 bits por ranura |

Pseudocódigo reconstruido del despacho y la espera, con nombres descriptivos inferidos de las lecturas y escrituras. No se enlaza al motor.

```text
mientras ranura != 255
    operacion = leerByte()
    siguiente = punteroActual
    ejecutado[ranura] = 1
    tabla[operacion]()

esperar()
    ticks[ranura] = leerByte() + (leerByte() << 8) + (leerByte() << 16)
    estado[ranura] = 1
    ceder()
```

En DS:6000 se almacena el índice activo. DS:6052 contiene estados y DS:6066 los contadores de cuatro bytes. DS:6F5A es un puntero lejano al programa, DS:729B el código de operación y DS:73C0 el puntero tras leerlo. La [sonda del planificador](reloj_guiones.md) mide las esperas y el [contraste de audio](fidelidad/sonidos.md#r197-y-r198--banco-de-sonido-y-eventos) distingue reloj, registros y salida acústica. Esta tabla de direcciones no describe todos los destinos ni el formato completo de las partidas.

## Recursos

Los importadores de una sola pasada escriben ficheros en el árbol editable. Ejecutarlos sólo sobre una copia limpia del proyecto, porque sustituyen los resultados anteriores. El orden es vestuario.py, escenas.py, mascaras.py e intro.py. Requieren Pillow y los datos del usuario o su extracción anterior en src.

- CO de tipo 58 hexadecimal tiene 16 índices de paleta, una tabla de secuencias y 16 punteros a capas. El bit alto del indicador de tipo se conserva aparte. Cada acción indica con una máscara las capas a actualizar. Las celdas contienen tamaño, desplazamiento y movimiento relativo. El RLE por columnas usa cuatro bits de color y cuatro de longitud, ampliada con un byte si es cero. Se conservan los comandos especiales de las pistas. Su tratamiento aún es parcial.
- BX contiene el número de zonas y 20 bytes por cuadrilátero. Tras sus cuatro vértices hay profundidad, indicadores y escala. Las ternas de rutas describen un intervalo de destinos y el siguiente paso. FF separa las filas. Los nombres de OC se leen en la posición indicada por el byte 18. Las transiciones exportadas son candidatas literales, no una evaluación de sus condiciones.
- En BM, la longitud de los datos de imagen precede a planos con tamaño y desplazamientos por franjas de ocho píxeles. El bit alto distingue repeticiones de literales. La máscara del mirador es visible en assets/masks/0038-1.png.
- Los ficheros de fuente 901 a 904 contienen desde el byte 21 la profundidad, altura, cantidad y tabla de desplazamientos. Se exportan atlas indexados y métricas por glifo.
- Para la escena de entrada se contrastaron SC_0001, LS_0200, LS_0201, LS_0203 y los puntos de aproximación de OC_0494 y OC_0498. Las pausas son aproximaciones hasta medir la cadencia con la edición original. El código de juego se escribe directamente en C++ sin interpretar los listados.

## Circo, venta y bosque

En LF_0051, LS_0207 encadena el trato, el casco y el pago. LS_0200 valida el objeto, LS_0205 y LS_0206 contienen discusión y despedida. OC_0616 a OC_0619 devuelven al objeto 621 de la explanada. En LF_0035, LS_0218 contiene las opciones del ciudadano. LF_0063 aporta los rótulos del pergamino en EN y las reacciones en SC_0120. Los importadores circo.py y vendedor.py sobrescriben los JSON de texto al ejecutarlos. Se usaron para la migración inicial y no forman parte de la compilación.

SC_0001 asigna los índices 73 a 92 a la sala física 58. Con el bit alto corresponden a 201–220. EN coloca las capas en unidades de ocho píxeles y habilita áreas sobre un conjunto inicialmente desactivado. En OC_0666, OC_0668 y OC_0669 están respectivamente las salidas de fondo, derecha e izquierda. OC_0667 delega en OC_0666.

Ejecuta `python research/bosque.py --check` para contrastar game/rooms/bosque.json con los bloques, comprobar la reciprocidad de 44 enlaces y verificar las tres salidas hacia 64, 61 y 85. La secuencia de nueve pasos del mapa pasa por 218 → 215 → 220 → 213 → 212 → 204 → 211 → 216 → 201 → 64. Desde 0.7.0 el motor compone estas variantes. La entrada a 207 desde 212 deja sólo el área 5. Las otras entradas dejan 0 y 28. En 209, empujar el cartel habilita el área 2 y retira la capa 502. La sala 215 sustituye los colores 196 y 197 por 176 y 177. El acceso reconoce el mapa y la exploración previa. La [ruta guiada por el tendero](fidelidad/comercio.md#143--seguimiento-del-tendero) cubre el seguimiento, la pérdida de la pista y el retorno.

La tabla de rutas de la sala física usa zonas desactivadas en algunas variantes. tools/recursos.py deriva la adyacencia de los saltos directos y busca caminos en anchura entre áreas activas. En 201 se añadió el enlace 19 para conectar 0 con 4. Es una decisión de navegación de la reconstrucción. EN no lo habilita explícitamente. La prueba nativa exige un recorrido a pie entre cada par de salidas visibles de cada variante.

## Tienda y excavación

El objeto 446 de LF_0034 conduce a 401 en la tienda 30. La sala 29 es la tienda vudú. En LF_0030, OC_0410 permite recoger la pala. LS_0204 controla la salida con objetos sin pagar. LS_0211 separa el precio indicado anteriormente (Bit 311) del pago de 75 (099F–09AF, objeto monetario 497, Bit 99). La espada cuesta 100 y usa Bit 98. LS_0206 ofrece conservar, preguntar o devolver el artículo.

En LF_0064, EN detiene la música del bosque. Si Guybrush tiene la pala 410, el original carga el traje 43 y los efectos 59 y 60. El motor propio los incorpora al compilar. OC_0726 acepta la pala y evita repetir la prueba con el bit 86. LS_0200 alterna las capas 728 y 730, usa el traje 1 durante el hallazgo y regresa al 43 al rellenar el agujero. Las acciones 11, 7 y 8 del hallazgo preceden a la última frase. La ruta de Escape en 01AF converge con el final normal en 01BE. La entrega de la camiseta 729 en 0219 y la llamada a SC 68 con argumento 3 suceden al terminar la última animación.

`python research/tesoro.py` verifica los textos, los tiempos y las acciones. La [prueba del traje de la pala](cartelas.md#capas-y-sonido-de-la-pala) distingue la asignación del efecto al actor de la orden de reproducirlo. El traje original de esta edición carece de marcas de sonido. `tests/pueblo.cpp` verifica los efectos y la entrega por las dos rutas. `tests/tesoro.py` mide la señal de salida en Chromium.

La presencia del tendero depende del sorteo de EN 30 y del seguimiento. LS 209 muestra el cartel y la campanilla cuando se ausenta. LS 208 los retira al regresar. Al [devolver un artículo sin pagar](fidelidad/comercio.md#113--tienda), LS 211 mueve a Guybrush hasta la espada o la pala, repone la pieza durante el gesto y cambia su propietario al llegar al mostrador.

`python research/tienda.py --check` valida las claves de tienda.json y tesoro.json frente al catálogo. La importación sin opciones crea archivos nuevos y se niega a sobrescribir los guiones editados.

## Puente, entrenamiento y duelos

En LF_0057, EN deshabilita 1 y 2 mientras 636 está bloqueado. LS_0200 sitúa al duende en (135,120) con traje 20. LS_0204 entrega el arenque 378 al propietario 14, habilita 1 y 2, desbloquea 636 y ejecuta la salida tras LS_0205. OC_0635 y OC_0636 devuelven al mapa en (166,131) y (171,135). En LF_0043, SC_0057 ofrece el pago si Var 194 es estrictamente mayor que 30 (0A5D), descuenta 30 (0BC7) y consulta la propiedad de la espada 402 (0CEC). La [prueba del saldo exacto](fidelidad/comercio.md#saldo-exacto-del-entrenamiento) confirma en el original que con 30 no se ofrece el pago y con 31 queda un doblón. Véanse también las [mediciones del duende](fidelidad/comercio.md#139--puente).

En LF_0088, SC_0082 y SC_0083 contienen los insultos y las respuestas. SC_0087 inicializa dos series de 16 asociaciones en la cadena 29 y fija el umbral en cinco para el actor 5 y tres para los demás. SC_0084 consulta tres posiciones por insulto. SC_0078 descarta respuestas de 17 en adelante. SC_0080 puede elegir el ataque 33. Las [tres posiciones de respuesta](duelos.md) se inicializan a cero y no se sobrescriben.

`python research/duelos.py --check` comprueba los identificadores, las asociaciones de las dos series y la estructura de game/duelos.json. Los textos editados pueden variar. tools/recursos.py incorpora los 16 grupos al compilar. game/dialogues/duelos.hpp modela el aprendizaje y la puntuación. Las reglas se prueban por separado en tests/pueblo.cpp.

En LF_0085, EN consulta el script 64, Var 289 > 2 y Var 195 < 3 antes de lanzar LS_0202. El bit 19 habilita dos piratas adicionales. LS_0202 desplaza a los actores 8 a 10 entre los puntos 868, 866, 867 y 865. Si el protagonista está parado a distancia inferior a dos unidades, SC_0111 elige un rival del 2 al 7, conserva la posición y cambia a la sala 49. LS_0200 consulta el entrenamiento para permitir el desafío. En LF_0088, SC_0110 configura los rivales, SC_0079 compara una tirada de 0 a 10 con la habilidad y SC_0071 contabiliza resultados. En LF_0061, SC_0058 comprueba espada, entrenamiento y tres victorias para el desafío a la maestra.

Comprueba las fuentes con `python research/puente.py --check` y `python research/rivales.py --check`. La compilación incorpora la habilidad de los seis perfiles de game/rivales.json. La sala 49 usa las paletas, las poses y los textos de los rivales. game/dialogues/esgrima.json contiene 73 intervenciones, incluidas las frases de la maestra.

### Encuentros en el camino

En la sala 85, LS_0202 asigna el traje 3 y velocidad (1,1). Se comprueba la distancia al jugador parado y SC_0111 conserva su posición mientras el duelo se desarrolla en la sala 49. Dos actores con trajes 44 y 87 aparecen en (134,123) y (184,123). En game/rooms/camino.hpp se mantiene la sala de origen y se pausa la simulación del mapa durante el encuentro. Pulsar sobre un viajero le hace esperar. Es una adaptación para el ratón y las pantallas táctiles.

La opción 127 inicia el desafío con el turno del jugador. Las teclas 7 y 8 desplazan la lista de seis frases. SC 70 activa la pose 12, SC 85 mueve a los dos rivales ocho píxeles dos veces y la combinación 8 cierra el duelo. [SC 97 y 98](reloj_guiones.md) solicitan seis efectos entre 38 y 41 por intercambio. Se cotejaron las peticiones y sus ciclos, sin medir la salida de una tarjeta de sonido. [LS 200](duelos.md#encuentros-en-el-mapa) permite pedir dinero antes de la clase con menos de dos doblones y sin las mentas. El bit 420 da acceso al préstamo de dos doblones. Sin él hay cuatro negativas posibles. EN 85 omite los viajeros al seguir al tendero o completar las tres pruebas. La sonda `python -B research/viajeros.py --original` ejecuta 16 condiciones del menú, dos préstamos, 64 negativas y 32 combinaciones de entrada al mapa. Las esperas de los viajeros duran 6, 21, 36, 51 o 66 pasos. El guardado del mapa conserva las posiciones, los recorridos y los temas agotados. La [comparación de viajeros y duelos](fidelidad/duelos.md#viajeros-y-duelos) fija las condiciones de partida. La animación de [Carla y su carta](fidelidad/duelos.md#retrato-y-carta-de-carla) se comprobó para la instalación en disco fijo.

### Residencia de Carla

`python research/carla.py --check` comprueba la estructura de 45 intervenciones en game/dialogues/carla.json. Se omiten tres textos compuestos solo de espacios. La sala 61 inicia el actor 5 en (384,75), con traje 25 y tinta 10. OC_0720 remite a SC_0113. SC_0058 muestra el [retrato de Carla](retrato_carla.md) en la sala 62 si Var 283 vale cero, alterna el objeto 723 y vuelve a la sala 44 para la conversación. El bit 21 controla la bienvenida y el 518 recuerda la advertencia de entrenamiento. Sin espada, la maestra se retira. Si faltan entrenamiento o victorias vuelve a meditar. Var 283 identifica los intentos tras alcanzar los requisitos.

SC_0113 comprueba Var 282 igual a 1 antes de activar el bit 20 y entregar la camiseta 721. Es distinta de la que se obtiene al excavar. Las siguientes visitas con el bit 20 activo derivan en SC_0061. SC_0121 describe la conversación con el tendero y SC_0136 permite enseñarle un objeto para reclutarla. game/rooms/carla.hpp resuelve las tres respuestas iniciales, la comprobación de requisitos, las revanchas y los diálogos posteriores sin la tripulación. La [visita del tendero](seguimiento.md#visita-a-carla) de SC_0121 se representa en game/rooms/visita.hpp. El control de carla.py también coteja con el listado las 19 páginas de esta escena.

La partida ISLA 10 añade cinco valores antes de la memoria del vendedor. Son la primera visita, la advertencia de entrenamiento, la retirada de Carla, el tramo de reintento (0 a 4) y la semilla del duelo. El estado de la primera prueba ya distingue una recompensa adquirida de una aceptada. Ambas conservan la camiseta 721 y permiten examinarla sin afectar a la camiseta del tesoro. La última pregunta de la maestra no está predeterminada. Se sortea con el resto de la serie y ninguna de las respuestas disponibles gana el punto ante el ataque 33.

### Memoria de los duelos

SC_0087 borra los bits temporales de las series 181 y 263 al comenzar. SC_0080 intenta evitar ataques repetidos con hasta 20 sorteos. Cuando se aprende un ataque se activa también el bit temporal 181 correspondiente, que SC_0157 comprueba antes de ofrecerlo al jugador. SC_0077 impide repetir lo que ya se ha dicho. SC_0158 ofrece las respuestas aprendidas y las cinco opciones finales. SC_0076 reserva la 20 para pedir repetición y la 21 para rendirse. SC_0077 usa la 37 para rendirse al atacar.

LS_0200 de la sala 49 permite alternar turnos (Var 284 igual a 3). SC_0058 de la sala 61 fija Var 284 a 2. En ese caso SC_0087 ejecuta solo el ciclo de respuesta, incluso tras acertar. SC_0113 sitúa la prueba en la sala 44 y entrega el objeto 721 al vencer. La sala 61 es el exterior.

ISLA 9 inserta cinco enteros antes del peaje. Se guardan los bits de los 16 ataques comunes, las 16 réplicas, los 17 ataques de la maestra y los totales de victorias y derrotas. El orden de los bits es fijo aunque se reordene el JSON. El ataque 33 se puede recordar pero no tiene réplica ganadora en la edición analizada. No se guarda una ronda en curso.

## Entrada a la mansión

`python research/mansion.py --check` compara la extracción offline con research/mansion.json. El informe no forma parte del juego. En la sala 34, OC_0440 conduce al objeto 474 de la sala 36 y OC_0474 permite regresar. La entrada EN bloquea las zonas 0 a 5 y oculta 473 hasta que se activa el bit 15. OC_0473 vincula la puerta con 633 del vestíbulo 53.

OC_0659 permite obtener 670 en la variante 215. OC_0670 y OC_0331 permiten combinar el pétalo y la carne en ambos órdenes. La clase 134 de 331 es independiente del estado de cocción. LS_0201 de la sala 36 retira la carne y comprueba la clase. Si no está condimentada, reinicia las cinco animaciones de LS_0202. Si lo está, activa el bit 15, cambia el nombre de 475 y permite el paso. LS_0203 retira el aviso 476 y reenvía la siguiente acción. La implementación parcial se reparte entre game/rooms/mansion.hpp y game/rooms/costa.hpp. El compilador de recursos lee game/rooms/caniches.json y game/dialogues/mansion.json. El informe de investigación queda fuera de la compilación.

Cada pista mantiene su última celda durante la espera entre movimientos. La pose 1 del traje 19 representa el sueño. [Comida y aviso](fidelidad/pueblo.md#mansión-y-caniches) recoge los 58 ciclos de comida, el paso 264, el reenvío de los tres argumentos de LS 203 y el alcance del contraste sonoro. En la sala 28, LS 222 activa el bit 348 en 055B al terminar el relato del perro. OC 162 de la sala 53 lo consulta en 0027 para elegir el comentario del retrato. El motor conserva ese dato en `barTalk.memory.dogStory`. La entrada al despacho se detalla en [LS 210](fidelidad/despacho.md).

## Primera entrada al despacho

`python research/despacho.py --check` comprueba la secuencia de la sala 53 y el inventario de research/despacho.json. La secuencia propia de game/cinematics/despacho.hpp usa los textos editables de game/dialogues/despacho.json. Los archivos de investigación no se cargan durante el juego. La opción adicional `python research/despacho.py --check --comparar` contrasta las 17 órdenes de LS_0210 y las dos de LS_0204 con el orden de las acciones en C++, los textos, los cuatro objetos y las cinco posiciones de cámara. Una edición intencionada puede producir diferencias en esta comprobación opcional.

- OC_0632 inicia LS_0210 si la puerta está abierta. La escena activa el bit 481. Si el protagonista lleva el jarrón, el tramo 0056 a 006C cambia su propietario. El salto de la escena pasa directamente a 042B y evita ese tramo.
- LS_0210 encarga 17 acciones a LS_0218. Los verbos proceden de SC_0022 de la sala 10, salvo el 60, creado durante la escena. LS_0218 presenta primero el verbo, después el objeto y, cuando existe, el segundo objeto. Las pausas son de 50 a 80 unidades y el resaltado final dura 30. El objeto 934 cambia de nombre entre usos del repelente y acaba representando el cerrojo.
- LS_0220 desplaza la cámara a 240, 290, 360, 440 y 480, esperando que llegue a cada posición. LS_0204 recoge el Manual de Estilo en 0048. El resto de objetos permanentes se recoge en LS_0210. La silla 928 solo se usa durante la secuencia.
- Al saltar la escena, el tramo 0477 a 04B0 consulta los propietarios en orden inverso para completar el inventario. El [salto del despacho](fidelidad/despacho.md) restaura cámara, puerta y agujero y bloquea la zona 15. Ambas rutas terminan en LS_0214. El personaje sale por la puerta 634 en (540, 28) y comenta que necesita una lima para sacar el ídolo.

## Dependencias de la lima

El comando `python research/carcel.py --check --comparar` comprueba la ruta, las 22 intervenciones de research/carcel.json y las 30 entradas de la [visita del sheriff](carcel.md). El recorrido se implementa en game/rooms/carcel.hpp, game/rooms/tienda.hpp y game/rooms/costa.hpp. [Otis y la lima](fidelidad/mirador.md#otis-y-la-lima) documenta 2.048 combinaciones de LS 202 y la réplica de OC 414. Las [despedidas y la segunda celda](fidelidad/pueblo.md#callejón-y-cárcel) incluyen los giros y las salidas por 413.

1. OC_0443 de la calle alta lleva a la cárcel 31. El primer intento de conversación con 418 activa el bit 420. El final de LS_0203 también permite activarlo al entregar algo.
2. En la tienda, LS_0211 ofrece la opción 124 si el bit 420 está activo y el 312 está apagado. Exige saldo positivo. Activa 312, entrega la menta 409 y carga un doblón.
3. En la cárcel, LS_0203 retira la clase 6 del preso cuando recibe la menta. A partir de entonces acepta el repelente 889 del despacho y entrega el pastel 893. La frase depende del bit 95.
4. Abrir o usar el pastel ejecuta OC_0893, que cambia la clase y el nombre del mismo objeto. En el vestíbulo, OC_0886 comprueba la propiedad y clase de la lima antes de iniciar LS_0211.

## Segundo robo y encuentro en el vestíbulo

[El vestíbulo y los ruidos del despacho](despacho.md) documenta los cinco actores del primer plano, la selección de efectos y los nueve desplazamientos de cámara de LS 220 repartidos entre los dos robos. Al romperse la ventana en LS 215, el actor 12 aparece con la pose 13 en (515,20) y se reproduce el efecto 34.

`python research/idolo.py --check --comparar` verifica la ruta de LS_0211 y LS_0215 de la sala 53. Compara los seis mandatos de game/cinematics/idolo.hpp y los textos asociados con la copia de referencia. Los archivos de investigación no se enlazan con el motor.

- LS_0213 devuelve al protagonista al agujero. LS_0211 encadena las acciones sobre el manual, el payaso, el fuego, las pezuñas y el cerrojo. El ídolo 884 pasa al inventario. La salida normal y el salto retiran 890, 891 y 893, y cierran la puerta 633. LS_0215 muestra la ventana rota y pide colocar al protagonista en (460, 120). [La orden de aterrizaje](fidelidad/pueblo.md#interrogatorios-del-vestíbulo) lo sitúa en (459, 121), en la zona 6 del suelo.
- LS_0212 coloca al protagonista y al sheriff en (325, 131) y (375, 131) si se omite la introducción. Activa el bit 419. La elección 120 a 124 determina Var 272 de 0 a 4. Después entra la gobernadora por (540, 28). Cada explicación tiene una réplica del sheriff, una respuesta de la gobernadora y una frase relacionada en el primer plano posterior.
- SC_0116 se encuentra en la sala 23. Consulta Var 272 y presenta tres rondas de cuatro respuestas. Su salida por salto vuelve a la sala 53 en (365, 131). research/idolo.json conserva estas correspondencias como referencia. La implementación parcial de LS_0212 y SC_0116 está en game/cinematics/gobernadora.hpp. LS_0200 de la sala 23 alterna las imágenes 955, 956, 955 y 954. El objeto 943 se superpone durante la última ronda.

## Salida de la mansión y fondo del mar

`python research/muelle.py --check --comparar` contrasta el recorrido y los textos de `game/dialogues/muelle.json`. La secuencia de `game/cinematics/muelle.hpp` usa las fases de la caída y del rescate para controlar la disponibilidad del ídolo y de la espada. El inventario de exploración se conserva durante la secuencia y la prueba registrada distingue el ídolo recuperado del inicial.

- OC_0633 de la sala 53 deriva la apertura a LS_0217 si el protagonista lleva el ídolo 884. Tras la elección se retira 884, Var 276 pasa a 1 y se entra en la sala 83 por el objeto 862.
- EN de la sala 83 inicia SC_0062. Su salida sitúa al protagonista en (150, 130) de la sala 42. Allí se carga el traje 38, se bloquea la zona 0 y se activa el temporizador LS_0205. Las cinco esperas suman 36.000 unidades.
- [La cuerda y el aire](aire.md) detalla las coordenadas de los objetos, las ocho poses de la cuerda, los cambios de paleta y el panel final de LS 211. El control de `research/muelle.py` verifica esos guiones y los puntos de aproximación.
- En la sala 42, [la superficie y la fauna submarina](fauna.md) siguen la rama de velocidad 2 de EN. El control de `research/muelle.py` comprueba las cinco imágenes del agua, los giros del traje 61, las capas del banco de peces y la animación de las algas.
- [Los dos paseantes sobre el agua](muelle.md#paseantes-en-la-sala-42) aparecen tras 90 segundos si el protagonista aún no ha recogido el ídolo. El control del muelle compara 114 intervenciones, incluidas las diez de LS 208 y las dos despedidas de LS 210.
- El ídolo bajo el agua es 586. Al cogerlo, OC_0586 llama a LS_0203, que para el temporizador, libera la zona y devuelve el objeto al inventario. LS_0200 llama a SC_0068 con el índice 2 y vuelve al muelle. Var 276 elige entre LS_0201 y LS_0203 de la sala 83 según Var 195.
- Si se completan las tres pruebas en tierra, los objetos 494 de la sala 38, 872 de la 85 y 458 de la 35 comprueban Bit 449. Sin barco visto ni tripulación completa llevan a la sala 83 con Var 276 igual a 2. LS_0202 marca el barco visto, reduce escala y posición. LS_0203 distingue la llegada submarina con Var 276 igual a 5 y termina con la entrega de 940 y Bit 304. OC_0940 contiene el texto de la nota. El motor usa un único indicador de entrega puesto que durante el encuentro no admite guardado. La rama con Var 276 igual a 3 inicia LS_0200 de la sala 83 para el embarque.
- [El regreso al muelle](muelle.md) distingue las salidas 862 y 863 de la sala 83 de las entradas directas en la sala 33. El control de `research/muelle.py` también verifica los límites de cámara de LS 201.

### Tripulación y escondrijo

`python research/tripulacion.py --comparar` verifica las dos entradas de la sala 61. SC 61 usa el indicador 304 para mostrar la noticia en la conversación posterior al duelo. SC 136 revisa el objeto 940 y tiene una redacción ligeramente distinta. Ambas rutas escriben el indicador 89. El objeto 719 suma los indicadores 88, 89 y 76 y consulta el 447 antes de iniciar SC 118. Se ejercitaron [los seis órdenes de incorporación](fidelidad/finales.md) de Carla, Otis y Meathook. El cotejo de las 21 intervenciones de SC 118 deja fuera los tres textos en blanco y la orden de conservar el rótulo. El [ensayo de ambas transiciones](fidelidad/mirador.md#81--cartelas-camarote-y-créditos) mide la cartela y el inicio del camarote por separado.

### Grog y celdas

`python research/grog.py --check --comparar` contrasta los guiones y 54 entradas de texto. [Evidencia](grog.json) · [Modelo independiente](../game/puzzles/grog.hpp) · [Prueba](../tests/grog.cpp).

- La entrada al bar habilita los objetos 373 a 377 al alcanzar tres pruebas. Se reponen los que pertenecen a la sala. El barril 380 en la cocina inicia LS 215 si SC 65 no está activo. La rama del jarrón 630 lo destruye.
- SC 65 espera 51 ciclos por cada pausa de 300. La resistencia empieza en 500 y baja 2 en el muelle, 3 en la calle, 5 en la calle alta y 1 fuera de ellas en cada ciclo de tres pasos. [Comparación de 2.935 muestras y restauración en mitad de ciclo](fidelidad/cocina.md).
- SC 66 admite ambos órdenes de selección. Si una jarra está vacía intercambia origen y destino, retira la jarra gastada y reinicia SC 65. Las celdas 414 y 415 se distinguen también por las cerraduras 416 y 417. Usar la jarra con el preso 418 conduce a 414. [Dar la jarra a Otis](carcel.md#dar-o-usar-la-jarra) activa el indicador 532 incluso si resulta estar vacía.
- [La segunda celda](carcel.md#el-paseo-de-la-rata-y-el-repelente) acepta el repelente 889 sobre la puerta 415. LS 206 detiene el paseo sin gastar el objeto. Tras liberar a la rata con grog, la puerta vuelve a cerrarse y conserva la cerradura corroída. `python research/grog.py --check --comparar` verifica la secuencia y las respuestas.
- SC 67 separa la apertura de la celda de Otis (indicador 76) y la de la rata (134). Con el indicador 477 de la promesa cambia la despedida. Sin promesa pasa a LS 208. La salida por el objeto 413 también consulta 447 y puede iniciar SC 118 con destino 443 de la sala 34. Se probaron [las poses del vertido, las puertas y las dos despedidas](fidelidad/pueblo.md#callejón-y-cárcel). La promesa se ofrece al mostrar la nota en la conversación con Otis.

### Tienda vudú, cruce y casa de Meathook

Ejecuta `python research/meathook.py` para contrastar 250 entradas de dos libros con el catálogo, incluidos los doce verbos de la jaula en una sola lista. La imagen 391 cubre el pollo que ya está en el fondo. LS 200 de la tienda cambia la cámara al entrar en zonas superiores a 4 y vuelve al frente por debajo de 4. LS 210 distingue la primera visión del regreso tras el secuestro.

`python research/vudu.py` contrasta las [visiones de la sala 29](vudu.md), las llamadas de LS 210 a LS 207 y 208 y el tratamiento del índice cero en LS 209.

En la costa LS 201 y 202 alternan las zonas 0–5 y 7–8. LS 207 usa el poste 599 o 598 y encadena LS 203. El cable sigue las esquinas de las zonas 10–15. [Los postes y el cable](postes.md) explica cómo LS 206 conserva el clic al bajar y cómo el traje 35 activa el sonido de la subida. El regreso consulta el indicador 480 para comentar el éxito una vez. La salida 597 comparte la escena 118 con destino 865 del mapa.

En la casa SC 60 delega la prueba en LS 201. OC 486 abre la jaula mediante SC 49 y cambia la interacción al aparecer el ave. LS 200 de la sala 50 muestra los objetos 607–612 sólo la primera vez. La [prueba de la jaula](meathook.md) termina al retirarse por LS 207 o al reclutar a Meathook por LS 205. La [prueba de las ranuras](fidelidad/comercio.md#ranuras-de-la-casa-y-espacio-final-de-la-máquina) mide el retorno del primer plano en 141 pasos con la ocupación de referencia y en 144 al dejar tres huecos iniciales adicionales.

### Caja fuerte y precio del Mono del Mar

Ejecuta `python research/stan.py` para revisar los operandos originales y los listados. El bloque SC 56 está en el desplazamiento 0x489cb de DISK04.LEC tras aplicar XOR 0x69. Los desplazamientos de instrucciones se cuentan después de los seis bytes de cabecera. En 01C4 se fijan 8.000 doblones de mínimo. Se piden 2.000 más. En 35DE se decide si la oferta basta antes de ajustar el mínimo en 500 por cada 1.000 de diferencia respecto a la propuesta anterior. Las tres concesiones al marcharse son de 1.000, 500 y 100. El código inicia siete importes de 450 desde el índice 1, mientras que la conversación recorre 0–6. La [prueba del precio de las luces](fidelidad/comercio.md#precio-de-las-luces-de-stan) confirma cero en el índice 0 con la memoria inicial. Si se altera antes, el valor se conserva. El [letrero de la puerta](fidelidad/comercio.md#159--astillero) depende de LS 202 y su inicio en partida sigue sin confirmarse.

En la tienda LS 205 genera cuatro cantidades de 1 a 4. LS 211 demuestra dos veces la secuencia tirar, empujar, tirar, empujar. LS 201 cambia la imagen entre 404 y 407. LS 202 compara cada tramo al invertir la dirección y abre al acertar el último. El indicador 320 impide volver a recibir la nota 411. La sala 30 consume el modelo de la caja. OC 404 delega en LS 202 con 1 para empujar y 0 para tirar. Cuando el tendero está presente advierte al jugador. OC 932 llama a LS 207 para que el tendero vuelva. La rama de crédito de LS 211 consulta el bit 28, que SC 56 activa en 18B7. En el motor esta condición se llama referred. La prueba de la tienda la prepara directamente. El recorrido del astillero la obtiene al preguntar por la financiación.

El archivo game/dialogues/stan.json conserva 203 entradas con claves descriptivas. Las [tres impresiones en blanco de SC 56](fidelidad/comercio.md#impresiones-en-blanco-de-sc-56) (2, 17 y 204) borran la tinta y la máscara anteriores. El listado las conserva. La herramienta research/stan.py verifica todas las páginas contra la extracción y solo crea el archivo con --extract si no existe. No sobrescribe cambios de edición. La sala 59 utiliza este guion junto con game/dialogues/astillero.json para las 28 entradas de objetos, estados y efectos escritos. [Máquina de grog y banderines](astillero.md).

### Comprar el barco y zarpar

OC 870 del mapa envía al jugador al camino 679 del astillero. EN de la sala 59 activa LS 201 después de las tres pruebas si el bit 51 sigue desactivado. El vendedor usa el traje 21. En SC 56 la rama 1CBE solo admite la carta para el barco 675. Al salir sin comprar, 250C y 251F entregan la tarjeta y la brújula. El regreso con Var[245] distinto de cero pasa directamente al regateo. La venta entrega la brújula si hace falta, activa el bit 51 en 3EA9 y retira la carta 411 en 3EAE. Desde ISLA 20 se conservan el historial de temas y las condiciones de la venta en quince campos antes del estado de la tienda. El [inventario de Stan](fidelidad/comercio.md#123--inventario-de-stan) detalla las entregas, las copias de la tarjeta y los usos de la brújula.

Ejecuta `python research/zarpar.py` para verificar el siguiente tramo. OC 494 del mirador y OC 872 del mapa comprueban tres pruebas y los bits 88, 89, 76 y 51. Con todos activos asignan 3 a Var[276] y cargan la sala 83 por el objeto 862. Su entrada distingue la salida (LS 200) del secuestro (LS 203). LS 200 ofrece cuatro respuestas a Otis y cuatro a Carla, entrega los folletos 859–861 y ejecuta SC 119. La transición muestra las salas 97 y 87, retira los objetos 402, 410, 630, 586, 331 y 373–377 y carga la sala 19. La secuencia usa las 51 entradas de `game/dialogues/zarpar.json`. El estado de la conversación está en `zarpar.hpp` y la representación en `viaje.hpp`. Se aplica el cambio de inventario al entrar en la primera sala jugable tras la travesía. Los objetos que quedaron en tierra se eliminan del inventario y los pagos se conservan.

En la sala 19, LS 200 contiene las trece intervenciones de la discusión. La sala 7 abre con LS 200. OC 89 da el libro al examinar el cajón abierto y SC 145 contiene once grupos de texto del diario. OC 92 describe el marcapágina. Las claves de `game/dialogues/camarote.json` conservan la división de páginas de `research/textos.json`. Las posturas y las pausas de los actores son aproximaciones sin cotejo fotograma a fotograma.

### Rutas del barco

`python research/zarpar.py` verifica los diez sentidos de paso en el disco 5. En 0.24.0 los cinco pares están conectados y se prueban desde tests/pueblo.cpp.

| Sala | Objeto | Destino | Objeto de regreso |
| --- | --- | --- | --- |
| 7 Camarote | 90 | 19 Cubierta | 261 |
| 19 Cubierta | 262 | 9 Entrepuente | 109 |
| 19 Cubierta | 266 | 17 Mástil | 250 |
| 9 Entrepuente | 110 | 8 Bodega | 93 |
| 9 Entrepuente | 111 | 14 Cocina | 184 |

El cereal de la cocina (OC 182, 015E y 0163) entrega a Guybrush el objeto 175 y le pone el nombre «premio». En el camarote, OC 85 comprueba el 175 en 003F y llama a SC 25 para 85 y 86. OC 91 carga la sala 84 en 002F para mostrar el papel. OC 87 mueve el baúl a (156,123) y activa el 83. OC 83 alterna los estados 83 y 84 y entrega el papel 91 y la canela 904. EN de la sala 84 imprime 19 líneas desde y=25 con un paso de 8. La cabecera y el pie van centrados y la lista comienza en x=74. El motor y el editor usan las mismas coordenadas. Al mover el baúl se bloquea el paso 10 y se rodea por las zonas 8 y 9. El parche 86 muestra el baúl en el armario y el 87 lo oculta al retirarlo. [La comparación de OC 87](fidelidad/mar.md#traslado-del-baúl-y-llegada-en-cubierta) confirma las 28 muestras de posición, orientación y celda del traje 67 tras corregir los gestos y la marcha.

La clase Supplies de game/puzzles/receta.hpp conserva el estado en doce dígitos de ISLA 22. El premio y su identificación corresponden a los bits 366 y 367. El objeto 175 funciona en el armario desde el momento de la entrega. Los nombres visibles dependen de la inspección. [La comparación de OC 182](fidelidad/mar.md#frases-habladas-a-bordo) confirma los diez mensajes de los cereales, los veinte sorteos de posición y la pausa hasta el aviso del premio. No se guarda a mitad del traslado, la lectura del papel o la apertura de los cereales.

### Cotejo del pergamino

Con el servidor del paquete web en 8138, ejecuta `python tests/editor.py`, `python tests/viaje.py` y `python research/pergamino.py`. Este último lee las posiciones y los textos directamente de EN de la sala 84 en el disco 5, decodifica los escapes de la edición española y comprueba cada píxel del fondo y de los glifos del atlas 1 frente a las dos capturas de Chromium. Para medir solo el editor usa `python research/pergamino.py editor-receta`. No se utiliza el código C++ ni el JSON del libro para obtener el texto esperado.

Con la copia local, `python -B research/pergamino.py --vga` ejecuta las veinte instrucciones `print(254)` de EN 84 desde 0025 hasta 02B3 y coteja los 4 082 píxeles de texto con el atlas. Las tres frases centradas de ancho impar (155, 157 y 175) empiezan en x=82, 81 y 72. Coincide el redondeo hacia abajo del origen que usan el motor y el editor. Esta medida aísla la impresión sobre la página VGA. Las capturas anteriores comprueban las interfaces web.

### Validar los paquetes

Después de generar las cuatro distribuciones locales, ejecuta `python tests/distribucion.py --servidor --compilacion`. Compara fuentes y recursos con el árbol de trabajo, comprueba los ficheros de los paquetes y sus licencias SDL, los binarios de Windows y web con las salidas locales y las respuestas del servidor en 8138. Escribe el manifiesto JSON con hashes en dist/nativo. Las pruebas de recompilación aislada, arranque y recorrido siguen siendo independientes. No certifica equivalencia con DOS ni macOS.

## Preparación de la receta y avistamiento

[La prueba de correspondencia](sopa.py) compara el código nuevo y los textos de la olla con los volcados de las salas 14 y 19. OC 176 comprueba el bit 531 y suma los indicadores 427 a 434 en la variable 259. Al alcanzar ocho llama a SC 105, que pasa por la sala 87, vuelve a la cocina e instala LS 201 y LS 202 para el despertar. La entrada a cubierta detecta el valor 1 de la variable 258, ejecuta LS 206 y lo cambia a 2. El destino del paseo es (326,121). La reconstrucción conserva el avistamiento en ISLA 23. El [contraste del mareo y el despertar](fidelidad/sonidos.md#tema-115-en-la-receta) distingue dos configuraciones de disco, el efecto 28, el tema 115 y los saltos de escena. Las [pruebas de travesía](fidelidad/mar.md#r45-y-r83-travesía) detallan las combinaciones y tiempos medidos.

## Respuestas de la costa

`python -B research/respuestas_costa.py` contrasta las intervenciones fijas con listados, catálogo y discos. También comprueba los dos textos de OC 497 y el patrón de LS 217 para las letras del loro. Los acentos graves del cartel 451 se conservan como en disco. Solo se normalizan al cotejar el catálogo. Las respuestas de hablar y mirar del objeto 356 se editan por separado.

`python -B research/respuestas.py --check` comprueba el índice de coincidencias literales de objetos. La coincidencia de texto por sí sola no demuestra que se ejecute la acción ni que funcione su condición.

## Paletas de actores

`python -B research/colores_actores.py` coteja las comparaciones de igualdad con el modo 4, las órdenes de paleta de actor y la asignación de traje anterior en los listados. Contrasta los bytes de los discos, los bloques CO señalados por el directorio 0C, las paletas editables y las celdas PNG. La prueba cubre 29 órdenes en 15 guiones. Los trajes 2 y 21 pertenecen a Meathook y Stan, el 3 al viajero del mapa, el 8 a la crecida, el 57 al cañón, el 58 a la escultura, el 89 a los ruidos del despacho y el 117 al impacto final.

La presencia del índice en el atlas no demuestra que aparezca en cada fotograma. El viajero mantiene transparente el índice 0 y el índice 1 del traje 21 ya corresponde al negro. La auditoría comprueba los datos originales por separado de las pruebas de dibujo.

## Iluminación de entrada

`python -B research/iluminacion.py` verifica en los discos el registro de SC 5 en SC 1, su instrucción 70, las tres escrituras locales del mismo valor y la bifurcación de SC 2 en 0140. Solo se ha identificado la máscara 11 en la aventura. La [prueba VGA](escalado.md#iluminación-vga) contrasta los valores 0 a 15. La máscara 2 controla la copia del fondo. La paleta del actor se conserva incluso a oscuras. El panel y la tinta del diálogo siguen visibles. Las [mediciones de luz](fidelidad/finales.md#laberinto-y-guía) incluyen seis posiciones y dos paletas de 256 colores. Se especifican las fases preparadas y la parte de la transición sin captura directa.

## Bloques dedicados a la gestión de recursos

`bloques.py` identifica secuencias lineales de órdenes 0C con identificador inmediato y terminador 00 o A0. Comprueba los desplazamientos, el tipo de operación y cada identificador contra el listado. Contrasta los guiones con el índice físico y las salas, sonidos, música y trajes con los JSON. No se presupone que una referencia válida demuestre que el recurso se reproduce con fidelidad. También reconoce la precarga condicional de [EN 44](lector44.md). La consulta de un guion activo escribe VAR_RESULT y las dos comprobaciones deben saltar exactamente al terminador. Se comprueba que el guion existe y se descarta cualquier otra forma de salto. `python research/carta_carla.py` contrasta las cuatro combinaciones de condiciones y rechaza alteraciones de los operandos y desplazamientos.

Los once bloques se cuentan como revisados y se mantienen en el denominador de 1152 bloques con instrucciones. No se les asigna una implementación C++ ficticia. El motor usa recursos compilados y no necesita replicar las reservas de memoria de DOS.

## Detección de patrones

Para planificar pruebas conjuntas, ejecuta `python research/lotes.py --por-funcion build/funciones.csv`. El comando valida el inventario y exporta las asociaciones parciales agrupadas por archivo C++ y descripción de comportamiento. La primera columna indica cuántos bloques cubre cada descripción. Las referencias conservan la sala física y el identificador de cada bloque. Un grupo puede incluir ramas ya probadas y otras sin comprobar. Su número no mide el trabajo pendiente.

Ejecuta `python research/cobertura.py --check`, `python research/lotes.py --check` y `python tests/lotes.py`. El [inventario de lotes](lotes.json) separa los bloques sin instrucciones visibles y agrupa estructuras semejantes después de sustituir números y textos. Compartir forma no implica tener el mismo efecto. Las entradas sin instrucciones pueden definir objetos con nombre, geometría o respuestas gestionadas por otros scripts.

Para las transiciones directas se exige exactamente una carga de sala y la instrucción de terminación. Se conservan las coordenadas y se contrasta el objeto de llegada con el inventario, resolviendo las variantes 201 a 220 mediante la sala 58. El informe no incorpora automáticamente acciones al juego ni altera la cobertura. Usar `python research/lotes.py --check` para detectar cambios.

## Asignación musical

`python research/temas.py --check` comprueba [la tabla de llamadas](temas.json) frente a las asignaciones de SC 1 entre 0485 y 04DF y a los scripts extraídos. Se usan las partituras AD. La rama de 0423 corresponde a otra configuración. El informe localiza instrucciones directas con número o variable conocida. Las 73 llamadas incluyen ramas condicionales. La presencia de una orden no prueba que se ejecute en una partida. Las órdenes indirectas del [cartel del barranco](seguimiento.md#cartel-del-barranco) se miden por separado.

En [el muelle](muelle.md), SC 140 inicia el tema 117 y lo enlaza con el bucle 118. El control de temas comprueba las llamadas, la repetición de las partituras y su parada al salir de la sala 33. Se mantienen 73 llamadas directas identificadas y 20 temas.

El título de la sala 97 usa la variable 82 (105), el debate de la 19 usa 77 (102) y la entrada del bosque usa 86 (109) salvo durante SC 64. El [seguimiento del tendero](seguimiento.md) usa 93 (114). `python research/seguimiento.py` verifica los doce tramos, los plazos, el puente, las condiciones musicales y el [atajo a casa de Carla](seguimiento.md#atajo-a-casa-de-carla). La variable 94 (115) interviene en la [tienda de vudú](puerta_vudu.md), la [receta y el despertar](fidelidad/sonidos.md#tema-115-en-la-receta) y las [cuevas](fidelidad/sonidos.md#tema-115-en-las-cuevas). En la receta con disco fijo se pide a los 111 pasos, 63 antes del mareo. El despertar conserva la música hasta la salida. Se corrigieron tanto la reanudación indebida al regresar a la cocina como la música ausente del pasillo y el laberinto. El [contraste de controladores](fidelidad/sonidos.md#r197-y-r198--banco-de-sonido-y-eventos) distingue los tiempos medidos de la síntesis y la respuesta física de cada dispositivo.

## Efectos del controlador AD

`python research/controlador_ad.py` contrasta instrucciones y tablas de la imagen descomprimida con Capstone. Los desplazamientos indicados aquí son de esa imagen. `python research/efectos.py --import` crea solo los JSON ausentes de [assets/sounds](../assets/sounds). Sin argumentos compara los archivos existentes con los recursos de la copia local. `python tests/efectos.py` verifica la lectura y escritura, la edición de un operador y el rechazo de datos incompletos.

En 12B5F y 12B6D se leen el grupo y la prioridad tras la cabecera AD de seis bytes. Un grupo admite hasta tres voces. El salto sin signo de 12B88 descarta solicitudes de prioridad menor cuando el grupo está ocupado. Desde 12BF2 el controlador avanza 15 bytes por instrumento y 11 por cambio. FE separa voces y FF termina el recurso. El marcador 80 vuelve al comienzo de la voz en 132E7. La carga del instrumento en 12F9C y 13160 emplea los registros de frecuencia, realimentación y dos operadores. El [último byte](audio_ad.md#último-byte-del-instrumento) se conserva como `extra`. Vale cero en los 125 instrumentos y el controlador no lo leyó durante las 19.079 actualizaciones observadas.

Hay dos modulaciones de cinco bytes por cambio. En 1331D se prepara el bucle y en 133A6 se avanza a la segunda. El primer byte indica activación (80), variación de la espera (40), duración limitada (20), reactivación de la nota (10), repetición (08) y destino (07 como máscara). Las dos primeras fases usan índices de tiempo y valor. El cuarto byte contiene espera y liberación. La duración limitada se calcula con 118 por la mitad alta del quinto byte y 8 por la baja, sumando ambos productos. Los índices remiten a las tablas 1920:044A y 1920:046A. Los siete destinos corresponden a frecuencia baja, realimentación, nivel y multiplicador de la portadora, nivel y multiplicador de la moduladora y un destino sin registro. La rutina de salida en 131A0 escribe en los puertos 388h y 389h.

El inventario inicial de 0.26.0 contenía 68 efectos. La [comprobación actual](fidelidad/sonidos.md) incluye los 70 efectos y sus tiempos, con la señal del sintetizador separada de las mediciones del controlador.

## Temporización de las partituras

[El análisis de reloj](reloj_ad.py) lee 20 partituras y contrasta sus inicios, finales y eventos con los tiempos de las notas JSON. El controlador instala la interrupción 08 en 129A2 y escribe el divisor 09D9 en 129BA. Su rutina encadena el manejador anterior cada 26 interrupciones (12F7D). Para el modelo se ha supuesto un reloj de entrada nominal de 1.193.182 Hz, acumulador inicial cero y ausencia de pausas. La [sonda de partituras](partituras_ad.py) comprueba las interrupciones y los registros con la copia local en esas condiciones.

12ADF fija una espera inicial de 40 pulsos. Cada interrupción suma el byte de tempo y avanza un pulso al cruzar 256 (12DF1–12E1E). Los eventos simultáneos se procesan juntos. Para intervalos positivos, la rutina en 12F60 divide cada intervalo entero entre dos redondeando hacia abajo y aplicando un mínimo de uno. El bucle vuelve al primer evento sin repetir la espera inicial. [La comparación](reloj_ad.json) separa la duración del primer pase y el periodo de los bucles. La cabecera de la segunda parte da 9.185 ms según el modelo frente a 10.612 ms en 0.26.0. El controlador y el motor coinciden en 405.037 muestras para esa cabecera. La [tabla de música](fidelidad/medidas.md#música) incluye las 20 partituras.

## Inventario de audio corregido en 0.27.0

En el [retrato final](desenlace.md#retrato-y-respuestas), `python research/retrato.py` verifica la paleta, las siete capas de gestos, las franjas de respuesta, las teclas asignadas y los 23 textos.

La [selección de acciones identificadas](sonidos.json) vincula 42 efectos a 31 bloques de 15 salas. El [inventario de los 70 efectos](fidelidad/eventos.csv) registra llamadas o asignaciones de 66 en los guiones y referencias directas de 64 en el motor. Los [seis casos restantes](fidelidad/sonidos.md#activaciones-y-límites) distinguen paradas, precargas, configuraciones de tarjeta y ausencia de llamadas. La [carta de Carla](carta_carla.md) permite distinguir la entrega directa y la conversación por el momento de la aceptación. Para los [fuegos artificiales del final](desenlace.md#fuegos-artificiales), `python research/fuegos.py` verifica las poses del traje 113, las esperas y los dos modos de reproducción de los efectos 17 a 20. Para LS 208 del despacho incluye las nueve variantes, sus asignaciones y las paradas de LS 209. LS 215 reutiliza el efecto 34 en la ventana. En la sala 48, LS 204 asigna el efecto 9 al actor y el traje 35 controla su reproducción.

El inventario anterior de 88 recursos procedía del volcado de salas. [El lector del índice](indice_audio.py) parte de 0N en 000.LFL, recorre FO en cada disco y usa el desplazamiento relativo al contenido de LF. Se han contrastado los 88 recursos anteriores byte a byte. El directorio contiene **109 entradas** con sala asignada. De las 90 SO, 20 contienen partituras AD y 70 efectos. Los dos efectos ausentes del primer volcado son 2 y 3 en la sala 10, usados por SC 25 y 26. Las otras 19 entradas son RO de la sala 94.

[La conversión alternativa](roland.py) conserva 12.424 notas, cambios de programa, controles y 2.857 marcadores en JSON y MIDI. Los mensajes de canal se observan en 13948–13970. A0 incrementa el contador en 139B4, FF vuelve al inicio en 13976 y F0 00 termina la pista. Los intervalos utilizan un divisor 13B1h, contrastado en 13810. El JSON conserva el indicador de bucle. El MIDI contiene una pasada. La [prueba de WA](reloj_wa.py) mide por separado [los 90 bloques](fidelidad/medidas.md#altavoz-y-puerto-c0h) en el altavoz y en el puerto C0h. La [sonda de la rama RO](partituras_ro.py) coteja con la copia local las [escrituras en 330h y las marcas](fidelidad/medidas.md#roland). La reproducción del juego sigue usando AD. No se ha medido la equivalencia del timbre en otro dispositivo.

Para verificar sin sobrescribir las ediciones locales ejecuta `python research/indice_audio.py`, `python research/controlador_ad.py`, `python tests/efectos.py`, `python research/roland.py`, `python tests/roland.py` y `python research/sonidos.py --check`. Los importadores de efectos y Roland solo crean archivos ausentes al añadir --import. `python research/entradas_ad.py --check` contrasta el inventario general de órdenes. `python research/reloj_sonidos.py` ejecuta las [compuertas de la jaula](meathook.md#compuertas-y-sonidos) y el [cartel del barranco](seguimiento.md#cartel-del-barranco). Se corrigieron los tiempos y las peticiones repetidas de ambas escenas. El [límite acústico](fidelidad/sonidos.md#r201--salida-de-audio-del-motor) distingue el controlador, la salida del navegador y el dispositivo físico.

## Objetos y conexiones entre salas

El [catálogo de objetos](objetos.json) contiene 939 objetos, 1.329 entradas locales y 117 llamadas a los dos guiones de puertas. Las 12 acciones del panel se identifican con SC 22. Los códigos de acción especiales conservan el número hasta identificar su función. Las expresiones locales de destino siguen simbólicas.

[El análisis de conexiones](conexiones.py) recorre desde cada acción los saltos y las dos ramas de cada condición. Informa de los verbos que podrían alcanzar una transición en el mismo bloque. No evalúa los requisitos del puzle ni recorre subrutinas. El [informe](conexiones.json) distingue 157 viajes con protagonista y 139 cambios de escena. Se excluyen dos precargas de recursos. Se verifican los destinos de entrada de los 156 viajes estáticos. SC 118, SC 125 y SC 106 conservan destinos dinámicos. Se cruzan las 47 conexiones de las variantes del bosque con el mapa editable.

Para actualizar los catálogos ejecuta `python research/objetos.py` y `python research/conexiones.py` en ese orden. Añade --check a cada comando para comparar sin escribir. Ejecuta `python tests/objetos.py` y `python tests/conexiones.py` para contrastarlos con la definición de las salas y del panel C++. Los informes son de investigación y no se consultan durante el juego.

### Auditoría de 0.61.0

El [informe de gráficos](planos-vga.md) incluye la comparación de todos los fondos y objetos con datos de imagen y la comprobación de las máscaras. En `lotes.json`, `solo_fin` exige una cabecera SC, LS, EN o EX, longitud de un byte de código, una sola instrucción de terminación en 0000 y la etiqueta final en 0001. Los registros OC sin instrucciones se cuentan aparte. Ambas categorías tienen estados propios en el índice general y permanecen en las listas de lotes para poder consultarlas.

## Sorteos de los guiones

Desde la raíz, con la copia de referencia y el entorno de investigación, se puede generar un inventario sin compilar el juego.

```sh
python research/sorteos.py --csv build/sorteos.csv
```

El [verificador](sorteos.py) comprueba los hashes de los 1.649 listados. Para cada llamada comprueba el operador 16 o 96 hexadecimal, la variable de destino y el máximo inclusivo en los bloques físicos. El CSV indica la dirección de la sentencia y del operador en hexadecimal y la posición absoluta en el disco en decimal. OC cuenta desde la cabecera. Los demás bloques cuentan desde la primera instrucción.

Hay 333 llamadas en 134 bloques. De ellas, 140 están dentro de expresiones y 33 reciben un máximo variable. En la sala 39, EN contiene una llamada, LS 200 y LS 201 contienen cuatro cada uno, LS 204 contiene una y LS 206 contiene dos. Los guiones globales 106, 169, 170 y 171 que se alcanzan por `startScript` y `chainScript` desde los bloques locales no añaden ninguna. En la sala 65 tampoco se encontraron llamadas locales ni en los globales alcanzados por esas instrucciones.

Para comparar con [ScriptRandom](../engine/core/random.hpp), compilar la [sonda](sorteos.cpp) con un compilador C++20. Ejemplo en la consola de desarrollo de Visual Studio desde la raíz con el directorio build creado.

```powershell
cl /std:c++20 /utf-8 /EHsc /I. research/sorteos.cpp /Fobuild/sorteos.obj /Febuild/sorteos.exe
python research/sorteos.py --comparar build/sorteos.exe
```

La prueba inicializa el generador una vez y ejecuta cada operador original aislado. Para cada máximo variable prueba 0, 1, 4, 232 y 255. En las 465 ejecuciones se comparan el valor escrito y ambos registros de 32 bits. Incluso los dos sorteos con máximo cero de LS 202 de la sala 29 cambian el estado que recibe la siguiente llamada.

El orden de la prueba es el del inventario. La búsqueda estática parte de todos los bloques locales, incluidos los objetos. No demuestra qué ramas se recorren, qué guiones siguen activos desde otra sala ni en qué orden se intercalan en una partida. El motor aún mantiene generadores separados en distintos subsistemas.
