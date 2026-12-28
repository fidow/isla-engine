# Las 23 imágenes de objeto sin vínculo inicial

[Composición de objetos, fondos y máscaras en la revisión actual](cierre-taberna.md#r171).

En la revisión `c749725` había **606** imágenes OI con datos gráficos en los ocho discos. El compilador vinculaba 565. Otras 18 pertenecen a la sala 90, fuera de la partida. Se comprobaron las 23 restantes. La recogida activaba tres imágenes que faltaban en dos salas. Se incorporaron **91, 904 y 759**. Ahora hay 568 imágenes vinculadas, con 574 planos de profundidad. Las otras 20 se explican en la tabla.

## Reproducción

Desde la raíz, con Python, Pillow y Unicorn para la prueba de la copia local. La segunda orden solo usa los archivos del proyecto y Pillow.

```powershell
python -B research/objetos_sueltos.py
python -B tests/mascaras_objetos.py
```

[La sonda](../objetos_sueltos.py) comprueba la lista exacta de imágenes que emite [el compilador](../../tools/recursos.py). Al faltar un vínculo adicional informa del par sala y objeto. [La prueba de máscaras](../../tests/mascaras_objetos.py) verifica los píxeles y los planos que quedan en el paquete. Hay 73 imágenes sin plano, 416 con uno y 79 con dos.

**Comparación directa.** El cargador original 3256 lee cada RO. El directorio 0O de `000.LFL` da estado 0 y dueño 15 en los 23 casos. Se ejecuta 48FC para copiar los estados, 4A5A para repintar y 4AFC para recorrer las franjas de cada objeto. Se cotejan la página y todos sus planos de profundidad antes y después de **forzar** el estado 1 de un solo objeto. Las columnas Δ de la tabla indican cuántos índices de color y cuántos bits de profundidad cambiarían en esa prueba. La última columna documenta por separado qué estados producen los guiones. Los desplazamientos de guion están en hexadecimal.

| Sala | OI | Uso | Δ píxeles | Δ bits | Resultado y referencia |
| ---: | ---: | --- | ---: | ---: | --- |
| 7 | 80 | Libro polvoriento | 64 | 0 | Coincide. OC 89, 00A4, recoge el libro y en 00A7 borra su estado. |
| 7 | 91 | Papel del baúl | 64 | 0 | Corregido. OC 83, 00AF, activa el rectángulo de la esquina. |
| 7 | 92 | Marcapágina | 64 | 0 | Coincide. OC 80, 0042, recoge y en 0045 borra el estado. |
| 7 | 904 | Canela del baúl | 64 | 0 | Corregido. OC 83, 00DF, activa la misma zona que el papel. |
| 8 | 108 | Vino | 48 | 64 | Coincide. OC 96, 0097 y 009A, recoge y borra antes de repintar. |
| 10 | 117 | OC vacío | 512 | 167 | Sin activación localizada. SC 149, 0190, dibuja 113. |
| 10 | 118 | OC vacío | 512 | 167 | Sin activación localizada. EX, 0005, limpia 113. |
| 10 | 119 | OC vacío | 512 | 167 | Sin activación localizada. LS 202 anima las nubes con actores. |
| 10 | 120 | OC vacío | 512 | 167 | Sin activación localizada. El verbo 120 de SC 17 es una opción de diálogo. |
| 10 | 121 | OC vacío | 512 | 167 | Sin activación localizada. El verbo 121 de SC 17 es otra opción de diálogo. |
| 14 | 175 | Llave pequeña | 0 | 0 | Coincide. OC 182, 003A y 00D0, entrega al dueño 14. Queda una copia idéntica al fondo. |
| 14 | 951 | Masa en llamas | 0 | 0 | Coincide. La recogida de OC 179, 0203, activa una imagen idéntica al fondo y a su máscara. |
| 21 | 282 | Variante de la jungla | 3274 | 178 | Sin activación localizada. EN, 002F–0043, alterna 281. Se probaron las dos salidas. |
| 33 | 439 | Muelle | 3072 | 0 | Coincide. EN, 001A, limpia el objeto desde los 16 estados posibles. |
| 58 | 666 | Camino del fondo | 0 | 3840 | Coincide. EN, 0199, lo reinicia. Se midieron 16 dibujos posteriores. |
| 58 | 667 | Segundo acceso del fondo | 0 | 3840 | Coincide. EN, 0858 y 0918, lo coloca en las variantes 218 y 220. |
| 58 | 668 | Camino derecho | 0 | 3456 | Coincide. EN, 01BA, lo reinicia. Se midieron 19 dibujos posteriores. |
| 58 | 669 | Camino izquierdo | 0 | 2304 | Coincide. EN, 01AF, lo reinicia. Se midieron 17 dibujos posteriores. |
| 59 | 800 | Brújula magnética | 64 | 0 | Coincide. SC 56, 251F y 3E8F, recoge y en 2522 y 3E92 borra el estado. |
| 72 | 754 | Puerta del camarote | 2304 | 1088 | Coincide. Abrir y Cerrar terminan en OC 754, 0024. Ir a 0025 carga la cubierta por 801. |
| 72 | 759 | Fondo tras llevarse la llave | 225 | 0 | Corregido. LS 202, 0095, activa el OI al recogerla. En 0098 se retira al actor 5. |
| 75 | 783 | Raíz vudú | 64 | 0 | Coincide. OC 781, 0084 y 0087, recoge y borra el estado. |
| 75 | 791 | OC vacío junto a los efectos | 113 | 574 | Sin activación localizada. LS 201 anima 785–790 y LS 202 elige entre 777–779. |

## Recogidas

La búsqueda de órdenes explícitas de dibujo o de cambio de estado dejaba fuera un efecto de `pickupObject`. Se ejecutaron las doce recogidas de la tabla en su sala, incluida cada ruta de la llave pequeña y de la brújula. En 79E8, la rutina copia el OC al inventario. En 7AA9–7AD2 escribe estado 1 y dueño 1, marca la clase 24 e invalida las franjas. Se aportó un búfer libre para cada OC en lugar de invocar el gestor de memoria. El ensayo se detiene antes de la notificación de inventario y ejecuta la orden inmediata de propietario o estado si existe.

- **Camarote.** El papel y la canela producen el mismo cuadrado de 8 × 8 en (8,8), con índice 69. Sus 64 colores difieren de los del fondo. Una vez recogidos los dos, 4A5A dibuja 904 y luego 91. [El dibujo del camarote](../../game/puzzles/receta.hpp) reproduce ese orden. [La comprobación del baúl](mar.md#camarote-tras-registrar-el-baúl) cubre el paso al vídeo y la prueba de juego.
- **Barco fantasma.** Tras recoger la llave, el recorte de 16 × 16 en (144,56) contiene 252 píxeles de índice 0, dos de índice 23 y dos de índice 89. El negro es opaco en esta orden. Se verificaron 225 cambios RGB. [El imán](../../game/puzzles/iman.hpp) coloca ahora el OI al concluir el vuelo. [La prueba web](../../tests/iman.py) comprueba también la restauración. Véanse [el recorrido de la llave y los efectos](finales.md#barco-fantasma-bob-y-herman).
- **Inventario y estado de sala.** Se midieron las transferencias por separado del cambio visual. En 175 y 951 sí se ejecuta el dibujante, pero los índices y la profundidad ya coinciden con los del fondo. La comprobación de acciones está en [travesía e inventario](mar.md#r169-bodega-y-objetos-sin-imagen-visible).

## Bosque

Se ejecutó EN 58 desde 0065 hasta 0979 con las veinte variantes y las dos alternativas de 207 y 209. Se omitieron las operaciones de precarga, color y zonas de marcha. Las órdenes de los caminos sí llegan a la cola. Modifican primero las máscaras y las capas que les siguen cubren esas zonas. Se comparó la composición de los PNG de las capas emitidas por el compilador tanto con la cola original 4ACA como con el repintado inverso 4A5A. Coinciden **44 páginas de 320 × 144** con su plano de profundidad. La comparación es por índice, anterior a la conversión de paleta. Los destinos y la marcha de las 47 entradas se prueban en [órdenes del bosque](ordenes.md#r47-verbo-activo-procedencia-y-primer-paso-en-el-bosque).

## Activaciones y límites

- **Título.** Los identificadores 117 a 121 son objetos de la sala 10, con cabeceras OC de 21 bytes sin nombre, verbos ni instrucciones. Cada uno tiene una imagen de 16 × 32 en (136,0). Al ejecutar SC 149, 0190, aparece solo 113, tanto en la cola como al repintar. EX, 0005, restaura el fondo. Los destellos de LS 203 y 204 corresponden a actores. [La portada](../../game/cinematics/portada.hpp) usa 113.
- **Jungla.** El OI 282 contiene 84 índices de color diferentes y ocupa 80 × 88 en (120,8). La sonda ejecutó el sorteo de EN con registros iniciales (1,2) y (3,4). Produjo respectivamente el fondo y el fondo con 281 en (88,0). En ambos casos 282 quedó a cero. [El claro del mono](../../game/cinematics/mono.hpp) alterna esas dos imágenes.
- **Muelle.** El ensayo de 439 se repite con la cámara desplazada 320 píxeles para que el objeto esté a la vista. [La prueba de panorámicas](mirador.md#29-y-165--transeúntes-salidas-y-objetos) aporta otros 58 encuadres con la puerta abierta y cerrada.
- **Alcance de la búsqueda.** Se contrastaron los códigos de operación de 986 órdenes con objeto literal y 103 con variable de los listados de `drawObject`, `setState` y `pickupObject`. Se comprobó el número de objeto en los operandos literales. No se encontró una escritura literal que activase 117–121, 282 o 791. Los argumentos calculados y los arranques de depuración de SC 1 no se recorrieron para todos los estados posibles de la partida. Por ese motivo esos siete casos conservan una limitación explícita de accesibilidad. La prueba forzada acredita su efecto potencial. Las pruebas de guion acreditan los estados concretos indicados arriba.
