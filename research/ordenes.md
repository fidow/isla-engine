# Órdenes del inventario

En SC 4, 0340 a 037D distinguen la selección de un primer objeto, el destino y un nuevo verbo. En 03BE a 03E1, Usar pide el enlace de SC 8 y Dar fija 132. En 040E se refresca la frase. SC 11 limpia los dos objetos, la preposición y el índice anterior. El motor calcula el destino con el cursor, por lo que solo almacena el primer objeto al preparar la orden. La orden que Guybrush ya está ejecutando conserva sus propios datos.

SC 8 recorre las clases 129 a 132 y conserva la última que se cumple. SC 22 define las palabras en 0216 a 0232. La tabla de clases iniciales se comprobó contra el directorio 0O de 000.LFL con `python research/preposiciones.py`. El argumento opcional `--write` regenera el JSON y sobrescribe los cambios manuales. La compilación solo lee el JSON. El generador produce una tabla de palabras en C++.

SC 12, 0017 y 0035, construye las variantes con y sin primer objeto. En la costa y el barco, `Coast::inventorySlots` genera los nombres que usa `Coast::commandTitle`. El inventario de cocina usa índices locales que se traducen a 331, 333 y 378. En la sala 14 los objetos 409, 449, 721 y 729 usan «con». En cubierta, añadir 129 al pollo no cambia el resultado de su clase superior 131.

Quedan por trasladar los inventarios especiales de Isla Mono, el cambio de la brújula en la sala 72, el color alternativo de SC 12 y el resto de rutas del controlador SC 4. La prueba web `tests/orden.py` compara los píxeles de la frase y la selección. La prueba nativa de pueblo incluye Dar, Mirar y Usar.
