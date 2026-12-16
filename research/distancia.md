# Interacciones a distancia en el río, el camarote y la taberna

`python research/distancia.py` consulta el directorio de objetos de la copia aportada, las listas de instrucciones y el catálogo de diálogos. Las condiciones reconstruidas están en C++ y los dos indicadores editables en los JSON de las salas. El juego no carga el directorio DOS.

## Distancia

El bloque 0O de 000.LFL contiene 1.000 registros de cuatro bytes. Los tres primeros codifican clases. La máscara inicial del cuadro 301 es 000080h y la del sol 194 es 000082h. Ambos tienen el bit de clase 8. La llave 759, situada al lado del cuadro, no lo tiene.

Cuando un verbo tiene entrada, SC 2 en 02B2 comprueba la clase 136, es decir, clase 8 presente. Esa ruta cede un paso en 02BB y continúa en 0316, sin pasar por la marcha hacia el objeto de 02D9. En la reconstrucción, `interactAtDistance` conserva la orden y cancela el trayecto. Se ejecuta en el siguiente paso de la escena. Solo se ha activado para estos dos objetos. SC 2 también controla otras condiciones de luz, posesión y combinaciones pendientes de revisar.

## Sala 72

LS 201 activa la alarma al pasar a X menor que 180. La llegada del cuadro está en X 139. Seguir ese destino impedía alcanzar las dos respuestas de OC 301. Ahora Mirar y el clic secundario muestran la descripción. La respuesta genérica se utiliza con los demás verbos. Acercarse físicamente a la llave sigue pudiendo iniciar la alarma. La excepción de la brújula permanece en LS 202.

## Sala 15

OC 194 muestra una respuesta para Ir a y otra para Mirar. Al interactuar con el sol se activa el bit 542. El guion de entrada de la sala, desde 00BA, comprueba el bit antes del comentario sobre el calor. Se reconstruyó como `RiverState::noticedSun`, con una marca opcional en las partidas. Los accesos directos de F8 eligen un estado de exploración y omiten la frase de entrada.

Queda contrastar la orientación y duración exactas del gesto de Ir a y la interacción de Usar con un segundo objeto. Las pruebas nativas comprueban posición, texto y carga. `tests/distancia.py` observa la aparición y el cierre de las dos descripciones en Chromium. `tests/editor_salas.py` desactiva y guarda ambas opciones sobre una copia aislada.

## Sala 28 y clase 8

Hay once objetos con la clase 8 inicial. Además del sol y el cuadro, aparecen la franja de suelo y la cortina (328 y 334), el reloj (457), los cables (602 a 605) y dos zonas del laberinto (905 y 906). La clase evita el acercamiento automático previo al verbo. El propio verbo puede ordenar un desplazamiento.

El objeto 328 no tiene nombre y ocupa la franja inferior de la cortina en X 304–343 e Y 128–143. Para Ir a, OC 328 en 001B delega en OC 334. Para los demás verbos termina en 0021. OC 334 decide el destino según la posición de Guybrush al hacer clic. Desde X menor que 320 camina hasta (330, 137) y desde el otro lado hasta (310, 137). La selección de la zona sin nombre se limita a este objeto.

La lista inicial no basta para deducir todas las interacciones. En la sala 48, LS 204 y LS 205 activan y desactivan la clase 8 sobre su argumento. Queda revisar las llamadas y los reinicios de clases.
