# La pluma del pollo fantasma

Las referencias corresponden a src/salas. El código ejecutable está en game/puzzles/pluma.hpp y game/cinematics/playa.hpp.

- LF_0077/RO/OC_0804, 0021. El paso baja a 73 por 761. LF_0073/RO/OC_0761 vuelve a cubierta por 804. OC_0760 enlaza con la sala 75 por 782 y LF_0075/RO/OC_0782 vuelve por 760.
- En 75, EN inicia los guiones 201 a 203. LS_0201 alterna las capas 785–790 y LS_0202 cambia el estado de los pollos. LS_0203 coloca al actor con traje 55 en (255,143). Se [midieron las pausas de los animales](fidelidad/sonidos.md#r105--barco-fantasma). El sonido 58 se pide al levantar un pollo en 778 o 779. Las herramientas suspenden LS 202.
- OC_0777 a OC_0779 remiten a LS_0204. La llamada de cada pollo tiene origen propio y el primer intento da 780 (00C5–00F8). OC_0780, 0035 permite recoger directamente la pluma. En 0039–0085 se distingue el pie 764 del resto del cuerpo 763.
- En 73, EN coloca el traje 50 en (96,60). [El reloj de las literas](#pies-y-botella-en-las-literas) reproduce la disponibilidad de los pies y la botella en LS_0201. LS_0200 usa la variable 236. El primer intento reproduce el gesto 10 y el segundo reproduce el 11, activa 762 y termina con el gesto 13. OC_0762 permite recoger la jarra.
- La cola CARGO de ISLA 23 conserva la pluma, el contador de cosquillas y la jarra. Se rechazan estados de jarra sin dos cosquillas y avances sin pluma. Las partidas anteriores fuera de las nuevas salas pueden omitir esta cola.
- tests/debug.cpp recorre las cuatro formas de adquirir la pluma y restaura la partida tras cada interacción. tests/pluma.py verifica en el navegador la recogida, la carga entre cosquillas y la vuelta a cubierta.

Los textos de inspección de 781 y 784 cubren su estado cerrado. OC_0759 de la sala 72 autoriza abrir 784 y OC_0781 requiere 749 para abrir el cajón. Las dependencias se describen en [la llave fantasma](llave-fantasma.md).

## Pies y botella en las literas

**Corregido y comparado.** En la sala 73, EN 0048–0052 inicia LS 201 con la pose 6 si aún no se han hecho las dos cosquillas. Antes el motor decidía si se podían señalar 764 y 765 mirando solo la posición actual del protagonista. Al retroceder, los dos objetos quedaban disponibles demasiado pronto. Ahora el reloj sigue funcionando al andar o hablar y el mismo estado controla tanto el rótulo al pasar el cursor como el clic.

| Desplazamiento en LS 201 | Resultado medido a 30 pasos por segundo |
|---|---|
| 0000–0029 | Los dos objetos empiezan activos. Tras una cesión y después cada tres pasos se comprueba si X es menor que 120. Entonces se activa la clase 24 de exclusión en 764 y 765 y se inicia la pose 7. |
| 002C–003D | Ocho cesiones ocupan 24 pasos. El primer sondeo llega 63 pasos después, al terminar `delay(120)`. Si X sigue en 120 o por debajo, se vuelve a esperar 63 antes de comprobarla. |
| 0044–0056 | Con X mayor que 120 empieza la pose 9. Otras ocho cesiones, 24 pasos, preceden a la reactivación de ambos objetos. |
| 005D–0064 | Tras `delay(60)`, 33 pasos, vuelve la pose 6. Tres pasos después se vuelve a comprobar X. Haber cruzado de vuelta entretanto no cancela la extensión. |

**Comparación directa.** [La sonda](literas.py) ejecuta LS 201 sobre el planificador de la copia local en 649C–64D7. Escribe la X del protagonista en 3D1C y lee los bits de exclusión de 764 y 765 en 2B80 y 2B83. Registra las órdenes de pose sin sustituir el guion. [La rutina de trajes](reloj_barco.py) aplica esas órdenes en un segundo ensayo del traje 50 de frente. La pose 6 retira la capa 1 y las poses 7 y 9 conservan esa decisión. El motor antes volvía a colocar esa capa al cambiar de pose.

Coinciden los dos objetivos, la pose y las tres capas en **726 ciclos de seis recorridos**. Con X inicial 119 y X 121 desde el paso 6, los objetos se desactivan en el 3, empieza la extensión en el 90, se pueden señalar en el 114 y vuelve la pose 6 en el 147. Con X igual a 120 desde el inicio siguen disponibles. Si se alcanza 120 tras ocultarlos y se mantiene hasta el segundo sondeo, la recuperación se retrasa hasta el paso 240. La sonda fija las coordenadas en cada ciclo. No mide la marcha hasta ellas ni compara los píxeles de la sala completa.

**Prueba del motor.** [El ensayo nativo](../tests/literas.hpp) pulsa con la pluma justo antes y después de la reactivación. El segundo intento termina LS 201, retira 764 y 765 y habilita la jarra 762, conforme a LS 200 en 001E–0039. El campo opcional `BUNKCLOCK` va después de `CARGO` solo en la sala 73 mientras el guion sigue activo. Se comprueba la restauración en nueve momentos, la lectura del formato previo y el rechazo de fases o contadores imposibles. Si una partida antigua se guardó con X menor que 120, no consta el tiempo transcurrido. El motor conserva ambos objetos ocultos y espera 63 pasos hasta el próximo sondeo.

**Chromium.** [La prueba de la pluma](../tests/pluma.py) mueve a Guybrush desde la escalera hasta X 185 y mantiene el cursor en (135,55). Comprueba los 56 píxeles de «Mirar» antes de que los pies estén disponibles y los 382 de «Mirar tripulación fantasma durmiendo» una vez recuperados. Al mover el cursor a (72,77) comprueba los 134 de «Mirar botella». Guarda las capturas `debug-literas-retirados.png`, `debug-literas-pies.png` y `debug-literas-botella.png` en `build/`. Con la versión web de depuración en el puerto local 8138, ejecutar `python -B tests/pluma.py`.

Para repetirlo desde la raíz con [la prueba de depuración](../tests/debug.cpp) compilada en Windows y los archivos originales en `MONKEY`, indicar la ruta del ejecutable local.

```bat
build\Release\prueba_debug.exe
python -B research\literas.py build\Release\prueba_debug.exe
```
