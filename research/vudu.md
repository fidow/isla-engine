# Las visiones de la adivina

En la sala 29, LS 200 llama a LS 210 cuando Guybrush entra en una zona superior a 4. El guion coordina el diálogo con dos movimientos de la esfera y dos secuencias de color. Los listados se encuentran en `src/salas/DISK_0002/LE/LF_0029/RO`. Los desplazamientos de instrucciones de esta página están en hexadecimal.

## Colores de la paleta

LS 209 recibe un destino y un índice de color de la paleta original. El destino 254 aplica un mismo color a las 256 entradas. Un destino ordinario modifica una entrada. El destino 255 restaura cada índice a su propio color. LS 207 y LS 208 aplican primero el color general, sustituyen la entrada 0 y esperan un paso. Después de cuatro pasos restauran la paleta.

Cada celda de la tabla indica el índice general y, tras la barra, el reservado al índice 0.

| Secuencia | Paso 1 | Paso 2 | Paso 3 | Paso 4 |
|---|---|---|---|---|
| LS 207, azul | 1 / 0 | 9 / 1 | 3 / 9 | 1 / 0 |
| LS 208, verde | 2 / 0 | 10 / 2 | 15 / 10 | 2 / 0 |

El fondo usa el índice 0 para el negro. El archivo `PA.rgb` contiene más entradas negras, pero el fondo no las utiliza. Durante un destello importa el índice de origen de cada píxel. `fortune::Shop::palette` crea una paleta temporal y `game/rooms/costa.hpp` la selecciona al dibujar la sala. El motor conserva intactos los colores originales.

## Llamadas desde LS 210

| Momento | Movimiento | Primer azul | Segundo azul | Verde |
|---|---|---|---|---|
| Primera visión | LS 203 en 090C | 0915 | 0926 | — |
| Despedida sin las tres pruebas | LS 204 en 0BCA | 0BD3 | 0BE4 | 0BFB |
| Reaparición tras las pruebas | LS 201 en 0DC3 | — | — | 0DB9 |
| Visión al regresar | LS 203 en 0EF2 | 0EFB | 0F0C | — |
| Despedida final | LS 204 en 12E4 | 12ED | 12FE | 1315 |

La tabla reúne todas las ramas del listado. En cada ascenso o descenso, LS 210 espera seis pasos antes del primer destello azul. Espera a que termine, deja cuatro pasos de color normal y lanza el segundo. Antes de continuar comprueba que hayan terminado tanto el destello como el movimiento. LS 203 recorre elevaciones de −19 a 0 y espera cuatro pasos adicionales. LS 204 espera primero a LS 203 y recorre las mismas elevaciones en sentido inverso.

Ambas despedidas retiran a la adivina, actor 3, tras dos pasos del destello verde. La reaparición invierte la operación. Después de dos pasos verdes se pone a cero la variable 293 y se llama a LS 201 para situarla en (360,100). La frase de auxilio espera al final del destello.

## Rutas del diálogo

- **Primera visita sin completar las pruebas.** LS 210 entra en 08D2 al aceptar la lectura, cambiar de opinión o preguntar por el viaje. Tras el ascenso, 0B4C consulta si la variable 195 alcanza tres. Si no alcanza ese valor, la adivina pide volver más adelante y desaparece. Guybrush reacciona y la variable 293 queda en 1.
- **Primera visita con las pruebas completas.** El salto de 0B53 a 0F63 encadena la segunda profecía. Se omiten la despedida intermedia, la reaparición y el segundo ascenso.
- **Regreso con 293 igual a 1.** Las opciones 120 y 121 llevan a 0DB0 solo con las tres pruebas. Si faltan pruebas, Guybrush comenta que no hay nadie. La opción 122 termina la conversación. La reaparición empieza tras una espera de 120 unidades. En 0E64 basta con que esté activo uno de los bits 88, 89 y 76 para recibir la respuesta sobre los aliados. Tras el nuevo ascenso Guybrush comenta el destello.
- **Final.** Tras la última desaparición, 1327 asigna 2 a la variable 293. En visitas posteriores, 0C28 dirige a la frase de ausencia definitiva.

## Saltos y límites de la reconstrucción

El listado contiene varios destinos para omitir escenas. El salto de 08D4 lleva a la primera despedida en 0BCA. El de 0DB2 lleva al cierre final en 12E4. Después de la llamada de auxilio, 0DE1 apunta a la despedida breve de 07BF. La salida común de 1330 restaura los verbos y ordena caminar a (200,107).

El motor consulta las tres pruebas y distingue los tres destinos de Escape. Al encadenar la primera despedida conserva 293 en 1, al saltar al cierre definitivo lo deja en 2 y tras la llamada de auxilio devuelve el diálogo breve con la vidente en escena. La sonda mide 25 ciclos para el ascenso y 26 para el descenso antes del verde, con el guion padre en la primera ranura. La ejecución con otros órdenes de ranura se documenta en el informe.

`python research/vudu.py` contrasta las once llamadas de color del listado, los cambios de visibilidad, las pausas, los destinos de salto y los colores de la paleta. `python research/meathook.py` verifica los textos del libro de la tienda.

[Mediciones y pruebas de regresión de esta escena](fidelidad/pueblo.md#puertas-y-consulta-vudú).
