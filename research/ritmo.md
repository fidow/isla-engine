# Ritmo y profundidad de las escenas

El motor simula 30 pasos por segundo. En los guiones con intervalo 6, una cesión (`breakHere`) corresponde a **tres pasos**, según el [reloj de guiones](reloj_guiones.md). Un `delay` explícito se reanuda al pasar por debajo de cero, según [ScriptClock](../engine/core/script_clock.hpp). Estas equivalencias no se aplican directamente al audio ni a los guiones con otro intervalo.

## Corregido en 1.0.1

- En la taberna, LS 200 y 206 renuevan el fuego y los gestos por ciclo. LS 207 conserva cada imagen durante 33 y 63 pasos. LS 208–210 avanza los comensales por ciclo.
- En la zona 3 del bar se midieron 23 ciclos entre (330,135) y (150,135) con la sonda de [marcha](marcha.py) y los datos de la sala 28. La marcha de Guybrush y el cocinero aplica los límites de 8 y 2 píxeles por ciclo. Se conserva la cadencia anterior al reconstruir una salida del cocinero guardada con 1.0.0.
- En la cocina, LS 206 y 207 permiten coger el pescado durante 10 ciclos en el primer vuelo, unos 30 pasos. También se corrigieron los tiempos de aterrizaje y de búsqueda del pescado.
- El cocinero usa la profundidad del suelo por el que camina. Se corrigieron los cruces con Guybrush en la taberna, tienda, cocina, cárcel durante la fuga de Otis, astillero y circo al cruzarse con Alfredo.

## Desfases pendientes de corrección

Comparación de código y guiones. Los valores siguientes cuentan pasos de simulación, salvo las velocidades de marcha. Falta medir los recorridos completos de estas escenas.

| Escena | Evidencia | Diferencia observada |
| --- | --- | --- |
| Muelle | Sala 33, LS 202, [marcha](../engine/animation/walk.hpp) | En las zonas 0–5 falta el límite especial (12,4). Se usa (8,2). Aquí el problema puede ser **lentitud**. |
| Mapa de Mêlée | Sala 85, LS 203 y OC 994 | El mapa usa (1,1) por paso y el atajo (2,2) por paso. El guion pide (2,2) por ciclo. |
| Calle alta y claro del circo | Sala 34, EN 0027 y sala 52, LS 203 | El límite por paso es la mitad del límite por ciclo. En línea recta puede resultar un 50 % más rápido. |
| Aldea y plaza | Salas 12 y 21, [playa.hpp](../game/cinematics/playa.hpp) | Al recuperar el control, la marcha cambia de ciclos a pasos. |
| Barco fantasma | SC 73, [brillo.hpp](../game/cinematics/brillo.hpp) | Los destellos duran 6 y 19 pasos en lugar de 18 y 57. |
| Cubierta y camarote | Salas 75 y 71, [sonidos_barco.hpp](../game/cinematics/sonidos_barco.hpp) | Comprobar intervalos de aves, martillo y ronquidos. Hay esperas de 10 pasos para pausas de 18. |
| Vuelo y llegada a la playa | SC 104 y sala 20, LS 201 | El vuelo y la incorporación duran 20 pasos cada uno en lugar de 60. |
| Boda | Sala 78, LS 200 y 201 | Las luces se sortean cada paso. Diez cesiones de diálogo ocupan 10 pasos en lugar de 30. |
| Fuegos artificiales | SC 134 y 159 | El estallido avanza en 11 pasos en lugar de 33. La secuencia de SC 134 ocupa 216 pasos en lugar de 297. |
| Tienda y cárcel | Sala 30, LS 200, 207 y 212. Sala 31, LS 208 | Diferencias menores en el saludo, la campanilla y las pausas de Otis. Revisar la lectura de guardados al ajustar la tienda. |

Las llamas de la cocina y la cárcel ya cambian cada tres pasos. La revisión no cubre todos los guiones del juego.
