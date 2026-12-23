# Órdenes del inventario

[Dar objetos al perro y presentar las pruebas a los piratas](fidelidad/mirador.md#objetos-ofrecidos-al-perro-y-a-los-tres-piratas).

En SC 4, 0340 a 037D distinguen la selección de un primer objeto, el destino y un nuevo verbo. En 03BE a 03E1, Usar pide el enlace de SC 8 y Dar fija 132. En 040E se refresca la frase. SC 11 limpia los dos objetos, la preposición y el índice anterior. El motor calcula el destino con el cursor, por lo que solo almacena el primer objeto al preparar la orden. La orden que Guybrush ya está ejecutando conserva sus propios datos.

SC 8 recorre las clases 129 a 132 y conserva la última que se cumple. SC 22 define las palabras en 0216 a 0232. La tabla de clases iniciales se comprobó contra el directorio 0O de 000.LFL con `python research/preposiciones.py`. El argumento opcional `--write` regenera el JSON y sobrescribe los cambios manuales. La compilación solo lee el JSON. El generador produce una tabla de palabras en C++.

SC 12, 0017 y 0035, construye las variantes con y sin primer objeto. En la costa y el barco, `Coast::inventorySlots` genera los nombres que usa `Coast::commandTitle`. El inventario de cocina usa índices locales que se traducen a 331, 333 y 378. En la sala 14 los objetos 409, 449, 721 y 729 usan «con». En cubierta, añadir 129 al pollo no cambia el resultado de su clase superior 131.

En Isla Mono, `Coast::islandActions` reúne la selección de la bolsa, las dos cuerdas de la grieta y las ofertas al mono. La vista recibe una copia de las acciones con el nombre del primer objeto y la preposición. Cada sala resuelve el destino con su propia cámara y las mismas zonas de interacción que emplea al hacer clic. La cabeza del navegante equipada se sigue resaltando sin ocupar la orden.

En la sala 72, EN 0046 a 0070 añade la clase 130 a la brújula mientras la llave 759 esté en la pared. El motor calcula ese enlace al dibujar, por lo que desaparece al recoger la llave o salir. Si primero se elige la llave, el destino puede ser la brújula del inventario. La prueba nativa de depuración recorre ambos órdenes. `tests/orden_isla.py` compara los píxeles de la pluma y de la llave de la cabeza de mono.

Quedan por contrastar el color alternativo de SC 12, la conservación de la selección entre páginas y el resto de rutas del controlador SC 4. La prueba web `tests/orden.py` compara los píxeles de la frase y la selección. La prueba nativa de pueblo incluye Dar, Mirar y Usar.

## Sugerencias del cursor

SC 23 busca el objeto bajo el cursor en la escena o en el inventario. Entre 003F y 009A comprueba la clase 141 para Hablar a y la 133 para el destinatario de Dar. En 00CC a 010B evita repetir el primer objeto y omite el nombre del inventario al andar. De 0110 a 0142 restaura el color anterior y usa la entrada 90 del objeto para resaltar el verbo con el color 14.

`python research/sugerencias.py` compara los archivos editables con las tablas de verbos, los listados de 939 objetos y el directorio 0O. Con `--write` reemplaza ambos JSON. De 286 entradas para el verbo 90, 215 sugieren siempre la misma acción, 35 terminan sin elegir y 36 consultan el estado de la escena. El directorio inicial contiene 46 destinos de conversación y 11 de entrega. En la isla se incluyen además actores como Herman y el mono.

`tests/sugerencias.py` comprueba el color de los doce verbos y el texto de la orden en la tienda. Quedan por contrastar la prioridad de actores superpuestos, los cambios de clase durante la historia, el panel especial del loro y la puerta interior 713. La interfaz mantiene sus propias posiciones de inventario y los atajos de clic derecho ya implementados.
