# Contraste de bloques con los discos originales

[Resultados de la clasificación de los 1.649 listados y alcance de las pruebas](fidelidad/cierre-general.md#r197).

El [índice físico](bloques.csv) da la sala, el identificador, el disco, la posición absoluta en bytes desde cero, la longitud, el tipo de contenido y el SHA-256 de cada bloque tras deshacer el XOR con 69h. La posición apunta al primer byte de la longitud. El [inventario de lógica](cobertura.csv) conserva por separado la huella de cada listado de texto y los vínculos a las fuentes del juego.

## Qué se ha comprobado

| Contenido físico | Cantidad | Evidencia |
|---|---:|---|
| Objetos sin verbos locales | 466 | La cabecera OC ocupa el registro completo, la tabla de verbos termina de inmediato y los datos coinciden con el JSON de sala. |
| Rutinas que solo terminan | 31 | El único byte tras la cabecera es 00h o A0h. El listado tiene una sola instrucción y una etiqueta final. |
| Bloques con otras instrucciones | 1.152 | El índice comprueba el identificador, la cabecera y la longitud. La cobertura de comportamiento se revisa aparte. |
| Cabeceras de la sala 88 sin cuerpo | 2 | EN y EX miden seis bytes cada una. La extracción las conservó sin extensión y no produjo listados para ellas. |

Los 1.649 listados corresponden a las tres primeras filas. De los 1.152 con otras instrucciones, 1.133 tienen una asociación parcial y 19 siguen sin revisar. Las cantidades describen el contenido local de los registros. Un objeto sin verbos puede ser visible, cambiar de estado o participar en un puzle mediante otro guion. El [informe de objetos](objetos-sin-codigo.md) identifica 197 con referencias directas en su propia sala.

## Cómo interpretar las cifras

`python research/lotes.py --check` calcula tres proporciones a partir del inventario. La primera cuenta los listados revisados al menos en parte, incluidos datos y terminaciones. La segunda mide únicamente los guiones con lógica asociados a código C++. La tercera cuenta los listados cuya estructura local se ha verificado por completo, limitados a datos y terminaciones. Los denominadores son distintos y las categorías se solapan. No se deben sumar los porcentajes.

Una asociación parcial puede cubrir una rama o toda una secuencia probada. Para acreditar la equivalencia completa de un guion faltaría contrastar sus condiciones, cambios de estado, efectos y tiempos en todas las rutas pertinentes. El informe aún no mide esa equivalencia.

## Localización y comprobaciones

[El lector](bloques.py) recorre los ocho contenedores LE y cruza cada sala LF con la tabla FO de su disco. Para obtener los registros de entrada, salida, objetos y guiones locales recorre el primer bloque RO de cada sala. Los 170 guiones globales se buscan mediante el directorio 0S de 000.LFL, cuya posición es relativa al primer byte después del número de sala. Esta separación evita confundir recursos de audio con guiones. Los 939 bloques de imagen OI se cotejan con los archivos extraídos.

Para los 19 EX y el EN de la sala 94 que solo terminan, el byte es 00h. Para ocho SC y tres LS es A0h. En la imagen descomprimida, la entrada 00h llega a 0727Ch y llama a 07282h, destino directo de A0h. El cierre marca el guion actual como inactivo en 072ECh. La etiqueta `halt()` del listado indica el final de esa rutina. No detiene el juego. La llamada de SC 89 a LS 201 de la sala 81, por ejemplo, termina sin dejar una animación activa.

## Reproducción local

El análisis requiere los discos de referencia, el índice 000.LFL y los listados extraídos en `src/salas`. Las pruebas de despacho requieren también la copia del ejecutable y Capstone. El informe de imágenes utiliza Pillow. Ninguno de estos pasos se ejecuta al compilar o jugar.

```sh
python research/bloques.py --check
python research/cobertura.py --check
python research/objetos-sin-codigo.py --check
python tests/bloques.py
python tests/lotes.py
python tests/objetos.py
```

La comprobación física usa los discos como referencia y funciona sin el ensamblador antiguo. En un contraste independiente de la versión 0.62.35 también se reensamblaron en memoria los 1.649 listados con las herramientas históricas de extracción. Los bytes coincidieron en todos los casos. Esa prueba de extracción no certifica que las implementaciones C++ produzcan el mismo comportamiento.
