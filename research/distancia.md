# Interacciones a distancia y movimientos por verbo

`python research/distancia.py` consulta el directorio de objetos de la copia aportada, las listas de instrucciones y el catálogo de diálogos. Las condiciones reconstruidas están en C++ y los dos indicadores editables en los JSON de las salas. El juego no carga el directorio DOS.

## Distancia

El bloque 0O de 000.LFL contiene 1.000 registros de cuatro bytes. Los tres primeros codifican clases. La máscara inicial del cuadro 301 es 000080h y la del sol 194 es 000082h. Ambos tienen el bit de clase 8. La llave 759, situada al lado del cuadro, no lo tiene.

Cuando un verbo tiene entrada, SC 2 en 02B2 comprueba la clase 136, es decir, clase 8 presente. Esa ruta cede un paso en 02BB y continúa en 0316, sin pasar por la marcha hacia el objeto de 02D9. En la reconstrucción, `interactAtDistance` conserva la orden y cancela el trayecto. Se ejecuta tras la cesión de tres pasos de SC 2. Solo se ha activado para estos dos objetos. La matriz de SC 2 contrasta las decisiones de Usar según las clases y los propietarios.

## Sala 72

LS 201 activa la alarma al pasar a X menor que 180. La llegada del cuadro está en X 139. Seguir ese destino impedía alcanzar las dos respuestas de OC 301. Ahora Mirar y el clic secundario muestran la descripción. La respuesta genérica se utiliza con los demás verbos. Acercarse físicamente a la llave sigue pudiendo iniciar la alarma. La excepción de la brújula permanece en LS 202.

## Sala 15

OC 194 muestra una respuesta para Ir a y otra para Mirar. Al interactuar con el sol se activa el bit 542. El guion de entrada de la sala, desde 00BA, comprueba el bit antes del comentario sobre el calor. Se reconstruyó como `RiverState::noticedSun`, con una marca opcional en las partidas. Los accesos directos de F8 eligen un estado de exploración y omiten la frase de entrada.

OC 194 al usar la tinta conserva la posición y marca la observación del sol antes de devolver la orden. Al elegir Ir a desde la orientación de espaldas, Guybrush permanece un ciclo mirando a la izquierda antes del frente. Las pruebas nativas comprueban posición, texto y carga. `tests/distancia.py` observa la aparición y el cierre de las dos descripciones en Chromium. `tests/editor_salas.py` desactiva y guarda ambas opciones sobre una copia aislada.

## Sala 28 y clase 8

Hay once objetos con la clase 8 inicial. Además del sol y el cuadro, aparecen la franja de suelo y la cortina (328 y 334), el reloj (457), los cables (602 a 605) y dos zonas del laberinto (905 y 906). La clase evita el acercamiento automático previo al verbo. El propio verbo puede ordenar un desplazamiento.

El objeto 328 no tiene nombre y ocupa la franja inferior de la cortina en X 304–343 e Y 128–143. Para Ir a, OC 328 en 001B delega en OC 334. Para los demás verbos termina en 0021. OC 334 decide el destino según la posición de Guybrush al hacer clic. Desde X menor que 320 camina hasta (330, 137) y desde el otro lado hasta (310, 137). La selección de la zona sin nombre se limita a este objeto.

La lista inicial no basta para deducir todas las interacciones. En la sala 48, LS 204 y LS 205 activan y desactivan la clase 8 sobre su argumento. La sonda de órdenes ejecuta ambas operaciones sobre los dos postes y valida el nuevo destino de SC 2.

## Sala 35

OC 457 llama a LS 210 para Mirar. Interrumpir el camino pendiente permite mirar desde el lugar del clic. La orientación cambia en X 257. Var 163 marca la consulta y EX incrementa Var 247 una sola vez al salir. El motor conserva tres estados de visita porque LS 210 distingue cero, una y dos o más. En el último grupo, el comentario adicional sale con una posibilidad entre seis.

## Sala 48

OC 602 separa Usar de las acciones que caminan hacia el cursor. Sin el objeto 391, Usar produce una respuesta inmediata. Con él, LS 207 elige el poste según el lado antes de iniciar el cruce. Las demás órdenes siguen el punto pulsado, ajustado al terreno. Al llegar, la clase 24 de la casa 606 determina la orientación. LS 201 y LS 202 cambian esa clase al cambiar de lado. OC 603 termina Ir a directamente en 0024 y delega las demás órdenes normales a OC 602. OC 604 y OC 605 también delegan en OC 602. OC 606 responde a Mirar y reenvía las demás acciones a la puerta 596, incluido el acceso a la casa.

Las respuestas se editan en el libro vudu, con las claves streetClock y shore. La prueba de pueblo comprueba el movimiento pendiente, el tramo 603, el uso sin pollo, el suelo de destino al mirar, el cruce con el pollo y la apertura y cierre desde la fachada. La [medición de los postes](postes.md) recoge los tramos de subida, bajada y cruce.

[Matriz de Usar de SC 2, cambios de clase y orientación en los dos postes](fidelidad/mar.md#r167-postes-clase-dinámica-y-usar).
