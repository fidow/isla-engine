# Puertas y orden Usar

[Aviso de SC 25 al abrir las puertas de la choza y el vestíbulo](fidelidad/mirador.md#puertas-cerradas-y-condición-de-depuración).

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

La [prueba de las puertas](puertas_cerradas.py) incluye las clases que regulan el acceso antes de entregar el ídolo. Termina antes de reproducir el sonido y de resolver la pausa hasta la siguiente orden. En la sala 43 se ha [comprobado también Cerrar](fidelidad/duelos.md#puerta-y-clase-de-esgrima). Las pruebas de pueblo y depuración cubren la interacción y el guardado. La prueba web `tests/usar_puerta.py` acciona ambos lados de la puerta de la tienda.

## El mostrador y la puerta de la tienda

`python research/puerta_tienda.py` consulta 000.LFL, los guiones de LF 10, 29, 30 y 34, y el bloque BX de la tienda en DISK03.LEC. Compara las zonas y la tabla de recorridos con `game/rooms/0030.json`. `python research/puerta_vudu.py` verifica además SC 25, 26 y 31 completos.

En LF 30, EN 0075 corta el sonido de la variable 93. EN 0078 activa la clase 23 del protagonista mediante 151. Las instrucciones 007F, 0083 y 0087 fijan las marcas de las zonas 2, 3 y 7 a 160 (0x80 y 0x20). Se ejecutan incluso si SC 120 está activo o si falta el tendero. EX 0000 elimina la clase 23. En la referencia local de ScummVM, `object.cpp` asigna la clase de jugador al número 23 para este formato y `actor.cpp` permite a un actor ajeno al jugador usar esas zonas cuando busca un destino. Los valores de las dos marcas están en `boxes.h`.

En el disco las tres zonas parten de cero. El generador `tools/recursos.py` aplica el bit 128 al mapa del jugador en esta sala. `Shop::keeperMap` lo elimina en una copia para el dependiente. La asociación parcial de EX corresponde a dejar de usar el mapa restringido en cuanto se cambia de sala. Se evita mantener una clase global en el actor. Los siguientes resultados proceden del cálculo de rutas del editor desde la puerta 401 en (80, 126).

| Destino | Jugador | Dependiente |
|---|---|---|
| (281, 131) | (232, 131) en zona 0 | Llega por 0, 2, 3 y 7 |
| (301, 141) y (275, 148) | (232, 141) en zona 0 | Accesibles tras el mostrador |
| Espada (232, 127) y campanilla (232, 135) | Zona 0 | Misma ruta |
| Pala (155, 76) y manija (173, 78) | Por 0, 1, 4, 5 y 6 hasta Y 77 | Misma ruta |

OC 401 entre 003E y 008B coincide con OC 381 entre 002A y 0077 cambiando los dos identificadores de puerta. `InteriorDoor` comparte los gestos. Al abrir desde dentro, Guybrush se gira con 247, cede, pasa a la pose 10, cede dos veces y llama a SC 25. Una cesión después sigue con 3 y 244. Al cerrar empieza por la pose 10 y tras dos cesiones vuelve a 3 y llama a SC 26. Con tres pasos por cesión se abre en el paso 9, se libera el control en el 12 y el cierre termina en el 6. El [planificador de la copia local](reloj_sonidos.py) confirma en ambas puertas los tramos de 3, 6, 3 y 6 pasos. Los [efectos 2 y 3](fidelidad/medidas.md#efectos) se mantienen durante 26 y 36 actualizaciones del controlador.

Las dos caras parten cerradas y sin las clases 6 y 11 según 000.LFL. SC 25 exige que falte la clase 6 en la primera cara. Si se indica segunda cara sin clase 11, ambos guiones sincronizan los estados y suenan los efectos 2 o 3. OC 446 llama a esos guiones directamente desde la calle. Solo sugiere Abrir cuando está cerrada. OC 401 sugiere también Cerrar si está abierta.

Caminar con 401 abierta lanza LS 204. Antes de salir por 446 comprueba si el jugador lleva la espada 402 o la pala 410 sin haber pagado, según los bits 98 y 99. A la entrada, OC 446 abierta carga la tienda por 401 salvo con el bit 453, que desvía hacia la iglesia 447. El alcance parcial se limita a la interacción ordinaria. La transición compartida no demuestra la equivalencia del desvío de la boda, del tránsito de la calle ni de LS 211 en 1113 y 111E, donde el tendero solo indica la cara 401.

[Mediciones y pruebas de regresión de esta escena](fidelidad/pueblo.md#puertas-y-consulta-vudú).
