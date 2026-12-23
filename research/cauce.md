# El cauce y la charca · hito 33

Véanse las [mediciones y limitaciones de esta revisión](fidelidad/isla.md#grieta-presa-y-óptica). Esta nota conserva la descripción del hito anterior.

## Estado y alcance

En [archipielago.hpp](../game/rooms/archipielago.hpp) OC 52 de la sala 4 lleva al punto de acceso 186 de la sala 15. OC 186 y OC 190 vuelven a (116,134) y (120,135). La cámara cubre los 480 píxeles de la sala. El EN de la sala 15 bloquea las primeras cuatro cajas cuando el objeto 187 pasa a estado 1. En la charca el EN bloquea la caja 2 al activarse 567. El estado común se guarda junto con la identificación de la piedra y el contador de conversación. Las partidas anteriores al bloque RIVER vuelven al estado seco.

La restitución del agua se prueba desde el menú de depuración. [RiverState](../game/puzzles/charca.hpp) aplica al dibujo los cambios persistentes de SC 44. El encendido con pólvora y la secuencia previa se comprueban en tests/presa.py. No se asigna la cuerda al cambiar el estado.

## Animaciones

- Cauce, LS 201. Tres ciclos simultáneos de tres imágenes comienzan en 195, 198 y 201.
- Cauce, LS 202. Cada paso comienza en 204 más catorce veces el índice del fotograma. Sin el cambio de estado se dibujan las posiciones 0 a 5 y después las posiciones 2 a 13.
- Charca, LS 200 y LS 201. Se dibujan 576 a 578 y 579 a 581 de forma sincronizada sobre las capas 567 a 574. Los objetos que representan la figura colgada y la cuerda elevada dejan de recibir acciones. La figura 584 incluye la cuerda del suelo. Al cogerla se aplica el recorte 582. La zona de la cuerda tiene prioridad sobre la figura y la salida.
- El generador de recursos extrae los orígenes desde cada JSON de sala. [charca.py](charca.py) contrasta las dimensiones y la secuencia con los guiones recuperados. La [prueba del navegador](../tests/charca.py) compara los índices de color de las dos zonas animadas con los PNG originales y verifica el recorte 582 al recoger y cargar. Las cuatro esperas se midieron en tres pasos cada una con [el planificador](reloj_isla.py).

## Inventario y conversación

OC 163 y OC 295 permiten mirar la roca o recogerla junto con la nota. La cuarta nota utiliza el índice 6, tras las de índices 2, 3 y 5. La botella mantiene el índice 7. El nombre colectivo de cinco documentos procede de SC 163. Las respuestas de OC 572 y OC 584 comparten las seis variantes de SC 165, con la respuesta de prisa a partir del noveno intento. La elección usa el [generador compartido de la isla](mono.md#sorteos-de-la-isla).

## Análisis de rutas

[rutas.py](rutas.py) conserva el verbo de partida al seguir llamadas locales a otros objetos o guiones. Los resultados de [rutas.json](rutas.json) describen posibilidades estáticas. Se recorren ambas ramas de cada condición y se guarda un camino por punto de entrada alcanzado. Los 222 registros incluyen 84 viajes con delegación. Las variantes del bosque comparten el archivo 58. Estas cifras no representan conexiones únicas ni nuevas escenas jugables.

[La prueba de rutas](../tests/rutas.py) contrasta cada salto con el texto de origen y comprueba la subida y vuelta entre las salas 15, 16 y 11. Los peldaños 185 y 246 aceptan Usar e Ir a. La subida pasa por LS 203 y LS 201 de sus respectivas salas. Los caminos de vuelta 247 y 122 son directos. La subida y los encuentros con Herman se comprueban en tests/cumbre.py y tests/herman.py.
