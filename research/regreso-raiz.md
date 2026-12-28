# Regreso con la raíz

[De la raíz al regreso a Mêlée](fidelidad/finales.md#barco-fantasma-bob-y-herman). La revisión distingue las comparaciones directas de las pruebas de juego y actualiza las estimaciones históricas de esta nota.

Hito 44. El objeto 783 tiene dos estados de progreso diferentes. La primera recogida en la sala 75 deja la raíz intacta. El bit 383 se activa al concluir la escena de la aldea.

- LF_0070/RO/OC_0745, 0023–0040. Si Guybrush posee 783 y el bit 383 está desactivado se arranca SC_0167. En otro caso el paso vuelve a la sala 65 por 732. La mera salida de la cubierta por 818 no inicia el traslado.
- LF_0070/SC_0167, 0005–0079. Se guarda la cabeza (bit 426), se recupera el traje 1, se muestra la transición de texto sobre negro con fuente 4 y se restaura la fuente 2. El final de la cartela y el salto convergen en SC_0172 y la entrada a la aldea por 308 en (506,133).
- LF_0025/RO/LS_0200, 0063–0077. La propiedad de 783 con el bit 383 apagado activa SC_0103 al entrar, antes del encuentro habitual con los habitantes.
- LF_0025/SC_0103, 001D–0249. Guybrush camina hasta (446,134). Los tres habitantes arrancan en x=50,20,0 e y=138. El guion invoca LS_0207 antes de la conversación con el mono. Entre 025B y 038B se ofrecen cuatro opciones. La segunda es «Tengo la raíz». A continuación se inicia LS_0208 y se usa el traje 101 para recibir la botella.
- SC_0103, 0518–05AE. El salto de escena coloca al protagonista en (512,143). La salida común retira a los habitantes y cambia el nombre de 783 a «botella mágica de seltz», las clases a 6 y 146, y activa el bit 383. Se restauran el cursor y las órdenes.
- LF_0070/RO/EN, 006B–00B7. En el retorno posterior al acantilado se activan las capas 746–748 y se retira la interacción de embarque. El bit 436 determina qué trajes se precargan para LS_0201. Las luces 908, 911, 914 y 917 solo se animan antes del cambio.

## Implementación y límites

En [RootReturn](../game/cinematics/raiz.hpp), tanto el final de `WalkTitle` como su omisión llaman a `villageEntry`. Se entra en `Meet` desde (506,133) con destino (446,134). La ruta evita el encuentro ordinario de la aldea. En sentido contrario, `RowTitle` lleva al saludo del acantilado. [Las pruebas del motor](../tests/isla.cpp) comprueban la llegada al poblado por avance automático y la vuelta al acantilado por pulsación. El [cotejo de las cartelas](fidelidad/mirador.md#81--cartelas-camarote-y-créditos) mide los textos y la espera inicial de 18 pasos en la copia VGA. Ese ensayo no reproduce la carga de la aldea.

`RootReturn` separa la llegada, la entrega y la conversación de LS_0204. El objeto 308 del poblado activa el traslado de SC_0168. El guardado ROOT conserva la botella y si el jugador ya conoce el destino del barco. Los guardados anteriores sin ese sufijo conservan la raíz en su estado inicial.

En LS_0204, 0076–017F ofrecen los temas de saludo, 0348–05E1 cubren la negociación y 06D9–0825 permiten preguntar por la boda y por el fantasma. La despedida acaba en 0B11. Las protestas usan un sorteo del diálogo. Las dos salidas se describen en [la vuelta a Mêlée](vuelta-melee.md).

tests/debug.cpp recorre las cuatro respuestas del mono, las ramas de negociación, el salto y la restauración de la botella. tests/raiz.py comprueba en el navegador la salida, la entrega, la carga, el fondo del acantilado y el regreso del inventario después de hablar.
