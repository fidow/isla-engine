# El cocinero y la puerta de la cocina

Los listados de la sala 28 registrados en [cobertura.csv](cobertura.csv) permiten distinguir las órdenes sobre la puerta de las demás órdenes sobre el escenario.

- EN 009E asigna el control de verbos a LS 202. LS 202 001C–002F entrega a LS 203 las acciones sobre la puerta 323.
- LS 203 0019–0035 distingue las posiciones a ambos lados de X 310. Cuando el cocinero está en la sala y su coordenada X es menor o igual a 310, la acción 255 lo detiene y se cancelan LS 216 y 217. No se reanuda la marcha al terminar de abrir o cerrar.
- LS 202 0032–005B vuelve a iniciar LS 216 al pulsar en otra zona si quedan pruebas por completar y el cocinero está parado en la sala detrás de la cortina. LS 205 0046–0050 inicia también LS 216 al regresar de la cocina.
- LS 216 0041–005C elige un objeto entre 341 y 369 y comienza a vigilar su ocupación. Puede repetirse el destino. Un nuevo sorteo no garantiza una mesa diferente.

En el motor propio, `Service::waitBehindCurtain` borra la ruta y `resume` vuelve a planificar desde el punto de parada. Se conserva la coordenada límite de los listados. El marcador opcional `@CURTAIN` de la partida 23 se interpreta después de reconstruir el movimiento hasta la parada. `@DETOUR` admite cero pasos para poder guardar justo al elegir destino. Las partidas sin el nuevo marcador conservan su movimiento anterior.

Falta contrastar en DOS el instante exacto de cancelación cuando el cocinero atraviesa la cortina durante una orden y el recorrido tras el aviso de LS 215 en el lado visible. El generador de destinos sigue siendo el de la ciudad del motor propio.
