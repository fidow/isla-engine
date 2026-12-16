# La grieta y los remos

Los bloques proceden de las salas de archivo 2, 18 y 20 del [inventario de guiones](cobertura.csv). La lógica reconstruida se encuentra en [grieta.hpp](../game/puzzles/grieta.hpp) y [playa.hpp](../game/cinematics/playa.hpp).

## Recorrido

| Origen | Regla | Prueba |
|---|---|---|
| Sala 2, OC 32 | Se guardan las dos coordenadas antes de entrar en la grieta. El punto de llegada se proyecta en el borde transitable. | El personaje sale al punto que ocupaba al entrar. |
| Sala 18, EN y LS 200 | El traje 79 se muestra a escalas 255, 140 y 95. Las zonas 0 a 4 forman el borde. La zona 5 representa la cornisa y la 6, el fondo. | Se guarda en la cornisa y en el fondo. La carga comprueba que las cuerdas necesarias siguen colocadas. |
| Sala 18, OC 161, 256, 257 y LS 202 | El árbol sugiere la rama. Las cuerdas 582 y 842 son intercambiables. Al usar una de ellas se reproduce la pose 6 durante 23 pasos. Aparece la cuerda y se mantiene la pose 7 otros 17 pasos. | La prueba nativa coloca primero la segunda cuerda. El navegador lo hace en el orden contrario. |
| Sala 18, LS 201 y 203 | El suelo y las acciones sobre objetos activan el cambio de nivel. Para bajar se usan las poses 8, 9 y 10 durante 5, 18 y 7 pasos. Para subir se usan 8, 11 y 10 durante 5, 17 y 7 pasos. | Pedir los remos sin haber colocado las cuerdas no concede el objeto. Tras colocarlas se pueden recoger y salir por la jungla. |
| Sala 18, OC 253 y 252 | El objeto 253 solo se recoge en el fondo. Al recogerlo se aplica la imagen que cubre los remos del fondo original. | El navegador guarda al recogerlos, reinicia y carga antes de salir. |
| Sala 20, LS 200 y sala 2, EN y OC 26–27 | Los remos pasan a la barca. Se cambia al traje 4 y se parte de (156, 168). Para desembarcar se vuelve a (148, 98) de la playa. | Se guarda y carga en el agua. La vuelta conserva la barca equipada. |

## Alcance

La navegación se limita al mapa sur. El motor separa las zonas terrestres 0 a 8 y las acuáticas 9 a 17. Para los desplazamientos de un píxel por paso, [MapGrid](../engine/navigation/grid.hpp) busca una ruta corta dentro de la máscara transitable. No reproduce necesariamente el recorrido exacto del intérprete antiguo.

Las cuerdas se encuentran en los archivos de las salas 40 y 80. Sus recorridos de obtención siguen pendientes. Los accesos de depuración preparan ambas cuerdas y respetan las que ya se han colocado. Faltan las demás costas, los efectos al remar y la comparación visual cuadro a cuadro con el original.
