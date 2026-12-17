# Respuestas de Guybrush

SC 3 de la sala de archivo 10 toma el verbo explícito o el que estaba seleccionado. La tabla resume el origen de cada texto de [respuestas.json](../game/dialogues/respuestas.json). Los nombres son los que usa el motor.

| Entrada hexadecimal | Condición | Clave |
|---|---|---|
| 0018 | Órdenes 18 a 29 fuera del loro | parrot |
| 0059 | Abrir | open |
| 0089 | Empujar o tirar | move |
| 00A1 | Mirar | look |
| 00D4 | Coger | take |
| 00F4 | Fuera de alcance, código 79 | reach |
| 010E | Otra orden sin efecto | other |

En la casa, OC 486 admite una acción especial por defecto. El túnel 488 solo define Ir a y el tirador 482 solo define acciones ordinarias. Un verbo especial sobre cualquiera de ellos debe dejar disponible la prueba del loro. En la playa, OC 272 tiene una descripción al mirar y llama a SC 3 con 79 en 006B para la acción por defecto. Se conserva el desplazamiento libre con Ir a.

La ruta de rechazo de la costa limpia la orden pendiente, el objeto elegido y la selección antes de mostrar la frase. Falta comparar la temporización de la cancelación en 0129 con DOS, las variantes de texto de SC 12 y el resto de llamadas en otras salas. Parte de las acciones de la isla aún usa respuestas locales.
