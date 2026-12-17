# La travesía del Mono del Mar

## Salida del puerto

En SC 119 de la sala 97, 0005–0023, la transición comienza en negro. Después de 60 unidades a 60 Hz carga el título con la fuente 4 y espera a que termine el sonido indicado por la variable 82. En la reconstrucción, el título ocupa las 200 líneas de la pantalla y el juego vuelve al área de 144 líneas en el mar. La espera usa la duración de la pista 105, redondeada al siguiente paso de 30 Hz. No consulta el volumen ni exige una salida de audio en el dispositivo.

En la sala 87, EN 000D–003B prepara el actor 9 solo si SC 119 está en marcha. El barco forma parte del fondo. La acción 9 hacia la izquierda del traje 49, índice 36 en el JSON, oculta las capas 0, 1 y 3. La capa 2 alterna los fotogramas 3, 4, 5, 6 y 1. La posición (156,0) y la elevación de −108 sitúan el anclaje en (156,108). La instrucción de paleta 0 a 6 no afecta a los píxeles visibles de los cinco recortes, que solo usan el índice 5 y la transparencia.

SC 119, 0025–0118, espera 180 unidades antes de la primera frase. Los dos textos empiezan en (20,20), alineados a la izquierda, con límite derecho en 300. La primera frase espera a que se lea y admite un clic. La segunda permanece 480 unidades. Esc sigue llevando a cubierta mediante el cierre común de la secuencia.

## Tras preparar la receta

SC 105 de la sala 14, 0117–023A, reutiliza el fondo de la sala 87 sin la bandera. La primera frase empieza tras 60 unidades en (10,20) con límite 310. La siguiente usa (20,20) y límite 300. La transición a negro espera 30 unidades antes de mostrar «Días después» durante 240 unidades. Esc lleva al despertar en la cocina.

## Tipografía y verificación

El compilador de recursos importa [la fuente 4](../assets/fonts/4.json) y el atlas PNG. El índice 1 usa la tinta 14. El 2 conserva el perfil negro y el 0 deja ver el fondo. El método `Screen::paragraph` acepta una fuente con tabla de colores, respeta las métricas de los glifos y ajusta las líneas al ancho disponible. Los textos se editan en [zarpar.json](../game/dialogues/zarpar.json) y [sopa.json](../game/dialogues/sopa.json).

- `python research/zarpar.py` contrasta los listados, la secuencia del traje y los textos de embarque y del barco.
- `tests/pueblo.cpp` comprueba la tarjeta, las cinco imágenes, la narración y Esc. `tests/sopa.cpp` comprueba que la segunda visita al mar conserva el fondo sin la bandera y mide la transición a negro.
- `python tests/travesia.py` usa el acceso de depuración al embarque y responde a Otis y Carla en Chromium. Comprueba señal en Web Audio durante el título, las imágenes de la bandera, las primeras líneas de ambas páginas y la espera final.

Falta comparar directamente con DOS la cadencia de la bandera, la lectura automática del primer texto, el salto de línea y los efectos de transición. El modo de vídeo 4 tiene un remapeo de color específico en EN 87 que no se aplica al renderizado VGA.
