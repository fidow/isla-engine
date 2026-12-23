# La travesía del Mono del Mar

## Salida del puerto

En SC 119 de la sala 97, 0005–0023, la transición comienza en negro. Después de 60 unidades a 60 Hz carga el título con la fuente 4 y espera a que termine el sonido indicado por la variable 82. En la reconstrucción, el título ocupa las 200 líneas de la pantalla y el juego vuelve al área de 144 líneas en el mar. La espera usa la duración de la pista 105, redondeada al siguiente paso de 30 Hz. No consulta el volumen ni exige una salida de audio en el dispositivo.

En la sala 87, EN 000D–003B prepara el actor 9 solo si SC 119 está en marcha. El barco forma parte del fondo. La acción 9 hacia la izquierda del traje 49, índice 36 en el JSON, oculta las capas 0, 1 y 3. La capa 2 alterna los fotogramas 3, 4, 5, 6 y 1. La posición (156,0) y la elevación de −108 sitúan el anclaje en (156,108). La instrucción de paleta 0 a 6 no afecta a los píxeles visibles de los cinco recortes, que solo usan el índice 5 y la transparencia.

SC 119, 0025–0118, espera 180 unidades antes de la primera frase. Los dos textos empiezan en (20,20), alineados a la izquierda, con límite derecho en 300. La primera frase espera a que se lea y admite un clic. La segunda permanece 480 unidades. Esc sigue llevando a cubierta mediante el cierre común de la secuencia.

## Tras preparar la receta

SC 105 de la sala 14, 0117–023A, reutiliza el fondo de la sala 87 sin la bandera. La primera frase empieza tras 60 unidades en (10,20) con límite 310. La siguiente usa (20,20) y límite 300. La transición a negro espera 30 unidades antes de mostrar «Días después» durante 240 unidades. Esc lleva al despertar en la cocina.

## Qué controla el jugador durante la receta y el avistamiento

SC 1 de LF 10 instala SC 18 al comenzar una secuencia y SC 19 al terminarla, en 060A y 060F. Ambos ajustan el contador 351 y el estado temporal de cursor y entrada. SC 18 acaba con `freezeScripts(127)` y SC 19 usa `freezeScripts(0)`. El cuadro resume las llamadas de LF 14 y LF 19 examinadas aquí.

| Modo | Inicio | Fin |
|---|---|---|
| 1 · SC 105 y LS 206 | Detiene la orden, llama a SC 11 y 12, limpia el resaltado y guarda los verbos 1–128 en el grupo 2. | Restaura los verbos, vuelve a cancelar la orden y devuelve el seguimiento de la cámara al protagonista. |
| 2 · LS 201 | Conserva orden y panel. | Conserva orden y cámara. |

El [reinicio de la orden](transiciones.md) utiliza los mismos guiones 11 y 12. En SC 18, 0009 salta a 003A cuando el argumento es 2. Al salir, SC 19 en 0026 salta directamente a 003F para ese mismo argumento. La asociación parcial en `Coast` y `PassageScene` se limita a estas tres secuencias. La sonda de SC 18 y SC 19 cubre también los modos 0 y 3 y las 16 parejas anidadas. Una simulación por escenas no reproduce el planificador completo.

### Receta y sueño

OC 176 en 0470–0477 inicia SC 105 al llegar a ocho ingredientes. En 0026–002B existe además una llamada de depuración. El modo 1 comienza antes de la nube. El guion detiene los sonidos 66 y 31, solicita el 28 y manda caminar a (197, 136). La nube recorre las escalas 0, 32, 64, 96, 128, 160, 192 y 255 con una cesión por escala. La anulación de 00C3 conduce a 022A. En el recorrido normal espera al actor y al final del sonido 28, deja pasar 30 unidades, inicia la música de la variable 94 si hay disco fijo y espera 120 unidades antes del mareo y otras 120 antes del fundido. La duración real depende del sonido y de la marcha. El motor aproxima esta fase con su reloj y permite adelantarla.

En 022A–025C el guion asegura la música, vuelve a la sala 14, fija 243 en 3 y 258 en 1, pone el traje 110, asigna LS 201 al control de verbos e inicia LS 202 antes de cerrar el modo 1. El panel vuelve mientras Guybrush duerme. El controlador especial limita la interacción. El clic de despertar inicia otra secuencia.

LS 202 espera 30 unidades solo al principio y se reanuda a los 18 pasos del motor a 30 Hz. Sortea un entero entre 1 y 5 sin excluir repeticiones. Muestra «Fsspt.», «Grrfk.», «Psspert.», «Aaak.» o «Blfftp.» en (162, 105) con tinta 15. En 00A6 espera a que el mensaje termine. Solo entonces realiza otro sorteo de 0 a 15 y espera `120 + 16 × n` unidades. Al reanudar el guion en ciclos completos son de 63 a 183 pasos, además de la duración del mensaje. La vuelta de 00C0 a 0004 evita repetir la espera inicial. El generador propio separa los dos sorteos. No se presupone que una partida DOS extraiga la misma secuencia.

LS 201 exige que el primer argumento sea 2. En modo 2 detiene LS 202, vacía el mensaje y aplica la pose 3. En 0017–0022 hay doce cesiones. Con las seis unidades por ciclo de SC 1 en 0760, el motor usa 36 pasos. Recupera el traje 1, orienta al protagonista con 250 y espera 20 unidades, otros doce pasos. Tras «Qué mal me encuentro.» y la espera del mensaje recupera el controlador 4. La animación local de la olla y el fuego se inicia en EN 001A con la marca F. La referencia local de ScummVM, `freezeScripts` en `motor/engines/scumm/script.cpp`, deja activos los guiones resistentes con el valor 127. En el motor esta animación tiene su propio reloj de cocina.

### Primera vista de la isla

EN 19 en 013A–0149 inicia LS 206 solo con 258 igual a 1 y cambia el valor a 2. Durante el modo 1, una cesión precede a la marcha a (326, 121) y al movimiento de cámara hacia el centro 352, desplazamiento 192 con vista de 320. El guion espera al actor y al mensaje de dos páginas antes de terminar. SC 19 pide que la cámara vuelva a seguirlo. El motor propio recupera la vista normal de la escena con desplazamiento 192 en cubierta o 0 en cocina. La sonda de marcha mide 34 ciclos de posición, orientación y zona entre (164,79) y (326,121).

## Tipografía y verificación

El compilador de recursos importa [la fuente 4](../assets/fonts/4.json) y el atlas PNG. El índice 1 usa la tinta 14. El 2 conserva el perfil negro y el 0 deja ver el fondo. El método `Screen::paragraph` acepta una fuente con tabla de colores, respeta las métricas de los glifos y ajusta las líneas al ancho disponible. Los textos se editan en [zarpar.json](../game/dialogues/zarpar.json) y [sopa.json](../game/dialogues/sopa.json).

- `python research/secuencias_barco.py` contrasta los modos 1 y 2, las esperas, los sorteos y los mensajes con los discos. `python research/sopa.py` comprueba la receta y el libro de diálogos.
- `python research/zarpar.py` contrasta los listados, la secuencia del traje y los textos de embarque y del barco.
- `tests/pueblo.cpp` comprueba la tarjeta, las cinco imágenes, la narración y Esc. `tests/sopa.cpp` comprueba que la segunda visita al mar conserva el fondo sin la bandera y mide la transición a negro.
- `python tests/travesia.py` usa el acceso de depuración al embarque y responde a Otis y Carla en Chromium. Comprueba señal en Web Audio durante el título, las imágenes de la bandera, las primeras líneas de ambas páginas y la espera final.

El modo de vídeo 4 tiene un remapeo de color específico en EN 87 que no se aplica al renderizado VGA.

[Medidas de nube, sueño, avistamiento, anidamientos, bandera, texto VGA y transiciones](fidelidad/mar.md#r45-y-r83-travesía).
