# Puertas y orden Usar

En la sala de archivo 10, SC 31 toma el objeto indicado o el objeto actual si el argumento es cero. En 000A consulta su estado. Si vale uno encola Cerrar (2) en 0010. Si está cerrado encola Abrir (1) en 0019. La implementación resuelve el verbo justo al llegar y pasa la acción al mismo código que atiende la orden explícita. Así no se eluden las condiciones de la sala ni se activa automáticamente Ir a.

Se cotejó el desplazamiento de cada llamada con la tabla de verbos de su objeto. Las quince entradas siguientes admiten Usar (8).

| Sala | Objeto | Entrada hexadecimal | Comportamiento |
|---|---|---|---|
| 28 | 322 | 0074 | Puerta de la taberna |
| 28, 41 | 323, 894 | 004D, 003E | Cocina y advertencia del cocinero |
| 29, 35 | 381, 452 | 0074, 003E | Tienda de vudú |
| 30, 34 | 401, 446 | 0088, 003E | Tienda del pueblo |
| 34 | 447 | 0038 | Iglesia |
| 36, 53 | 473, 633 | 003E, 0050 | Mansión |
| 53 | 632, 634 | 003C, 0066 | Despacho y piso superior |
| 43 | 592 | 0028 | Abrir llama a SC 57 |
| 25, 27 | 303, 314 | 005B, 0052 | Choza tras entregar el ídolo |

En la cara exterior 303 también apuntan a 005B Empujar (6) y Tirar (7). El motor guarda el cierre de la choza separado del estado de aceptación para que la entrada vuelva a estar disponible al abrirla.

Quedan por contrastar el sonido de la choza, el tiempo entre órdenes y las clases que regulan el acceso antes de entregar el ídolo. En la sala 43 el motor solo representa la llamada al instructor. Las pruebas de pueblo y depuración cubren la interacción y el guardado. La prueba web `tests/usar_puerta.py` acciona ambos lados de la puerta de la tienda.
