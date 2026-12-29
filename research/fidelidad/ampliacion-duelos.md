# Entradas del mapa, carpa y trayectos de esgrima

Esta ampliación de [las comprobaciones de duelos](cierre-duelos.md) combina observaciones de partidas completas, ramas de esas partidas en la copia local, sondas del código de la copia y regresiones de Isla. Las cifras se refieren a los archivos enlazados.

## D038. Vuelta al mapa de Mêlée

**Corregido**. En la copia local el regreso desde la sala 52 activa OC 623 y `loadRoomWithEgo(867,85,-1,-1)`. El programa coloca al actor en (132,87), dirección 0, caja 22. Isla conservaba la orientación anterior, 1. Se corrigieron los accesos por objeto en [Costa](../../game/rooms/costa.hpp) y [la colocación en el mapa](../../game/rooms/isla.hpp). Los accesos por coordenadas del puente y las reanudaciones de duelos tienen otra lógica.

**Comparación directa**. La [sonda de entradas](../recorrido_vga_mapa.py) lee la posición de seis puntos de control tras cobrar y repite desde `doblones.estado` los dos clics de vuelta al mapa. Hay cuatro pares distintos de registros aleatorios en esas seis partidas. La [traza de cada regreso](../recorrido_vga_mapa.json) guarda cuadro, sala, sala del actor, X, Y, orientación, caja, traje y movimiento. En `inicio` la lectura previa a la colocación todavía es (274,107) con dirección 1. En el cuadro 72 864 el actor ya está en (132,87) con dirección 0. Se conserva hasta el 73 688. La restauración del núcleo avanza un cuadro y por ello se registra por separado la marca de la partida sin interrupciones.

**Coincide**. Al contrastar [la acción de Isla](../../tests/ruta_circo.hpp) anterior al clic (66,124) del paso 18 004 con el cuadro 73 577 de la copia local coinciden posición, dirección, cámara e inventario visible (497, 331 y 378). La escena difiere en 24 píxeles a seis bits por componente y el panel en cero. Es una medición de ese momento, independiente de la comparación de sala 51 de [la carpa](../recorrido_vga.md#carpa-del-circo).

| Objeto de entrada | Salidas | Punto solicitado | BA5F / BA66 | B9A4 / B9AB | Dirección | Caja |
| ---: | --- | --- | --- | --- | ---: | ---: |
| 865 | 597 | 219,21 | 219,21 | 219,21 | 0 | 0 |
| 866 | 668, 719, 727 | 72,87 | 72,86 | 71,86 | 2 | 18 |
| 867 | 623 | 133,87 | 132,87 | 132,87 | 0 | 22 |
| 868 | 496 | 77,119 | 77,119 | 77,119 | 1 | 16 |
| 870 | 679 | 206,147 | 206,146 | 206,146 | 2 | 35 |
| 871 | 593, 595 | 274,107 | 274,107 | 274,107 | 2 | 42 |

**Contraste de rutina**. Se verifican nueve órdenes en OC y se ejecuta 7BBA hasta 7C29 con el índice de objeto resuelto y las tres zonas ocultas del camino de Carla cerradas. Las cuatro orientaciones previas por cada una de las seis entradas dan el mismo resultado. El frente del actor es la dirección del objeto con el bit inferior invertido. Las dos proyecciones sucesivas se distinguen en la entrada 866. En una rama jugada se obtuvo (71,86) al volver directamente desde la sala 218. La salida desde la casa o el tesoro añade LS 203 y una marcha posterior que termina en (72,86).

**Regresión**. [Isla](../../tests/isla.cpp) compara las 24 colocaciones, incluidas las cajas y la ausencia de desplazamiento pendiente. También verifica la salida de la sala 52 después de restaurar una partida. Se terminaron los dos recorridos predeterminados y se reprodujeron sus entradas sin alterar las cuentas del reloj. Frente a los tiempos históricos de 1.3.3, el recorrido de Herman llega a la ubicación 50, sala 218, en el paso 108 743 en vez del 108 741. La diferencia se mantiene en +2 hasta la última de las 276 ubicaciones. En tripulación coinciden las 227 ubicaciones y sus pasos. El comprobador de la referencia histórica sigue señalando el desfase de Herman. El registro independiente repitió los 5 315 y 5 138 eventos, respectivamente.

```powershell
python -B -X utf8 research/recorrido_vga_mapa.py build/mapa-vga.json build/registro/inicio --motor build/isla.exe
```

El ejecutable se compila desde `tests/isla.cpp`. La carpeta de entrada debe proceder de `captura_vga.py --estados` e incluir `doblones.estado`, `postcirco.estado` y `postcirco.json`. Pueden añadirse más carpetas. Sin carpetas se cotejan las rutinas y la prueba nativa.
