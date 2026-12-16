# Interacciones a distancia en el río y el camarote

`python research/distancia.py` consulta el directorio de objetos de la copia aportada, las listas de instrucciones y el catálogo de diálogos. Las condiciones reconstruidas están en C++ y los dos indicadores editables en los JSON de las salas. El juego no carga el directorio DOS.

## Distancia

El bloque 0O de 000.LFL contiene 1.000 registros de cuatro bytes. Los tres primeros codifican clases. La máscara inicial del cuadro 301 es 000080h y la del sol 194 es 000082h. Ambos tienen el bit de clase 8. La llave 759, situada al lado del cuadro, no lo tiene.

Cuando un verbo tiene entrada, SC 2 en 02B2 comprueba la clase 136, es decir, clase 8 presente. Esa ruta cede un paso en 02BB y continúa en 0316, sin pasar por la marcha hacia el objeto de 02D9. En la reconstrucción, `interactAtDistance` conserva la orden y cancela el trayecto. Se ejecuta en el siguiente paso de la escena. Solo se ha activado para estos dos objetos. SC 2 también controla otras condiciones de luz, posesión y combinaciones pendientes de revisar.

## Sala 72

LS 201 activa la alarma al pasar a X menor que 180. La llegada del cuadro está en X 139. Seguir ese destino impedía alcanzar las dos respuestas de OC 301. Ahora Mirar y el clic secundario muestran la descripción. La respuesta genérica se utiliza con los demás verbos. Acercarse físicamente a la llave sigue pudiendo iniciar la alarma. La excepción de la brújula permanece en LS 202.

## Sala 15

OC 194 muestra una respuesta para Ir a y otra para Mirar. Al interactuar con el sol se activa el bit 542. El guion de entrada de la sala, desde 00BA, comprueba el bit antes del comentario sobre el calor. Se reconstruyó como `RiverState::noticedSun`, con una marca opcional en las partidas. Los accesos directos de F8 eligen un estado de exploración y omiten la frase de entrada.

Queda contrastar la orientación y duración exactas del gesto de Ir a y la interacción de Usar con un segundo objeto. Las pruebas nativas comprueban posición, texto y carga. `tests/distancia.py` observa la aparición y el cierre de las dos descripciones en Chromium. `tests/editor_salas.py` desactiva y guarda ambas opciones sobre una copia aislada.
