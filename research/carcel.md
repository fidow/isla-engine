# La visita del sheriff a la cárcel

Los listados proceden de `src/salas/DISK_0003/LE/LF_0031/RO`. Los números 120 a 123 identifican opciones del guion. Su posición en pantalla puede variar al ocultarse otros temas. `python research/carcel.py --check --comparar` verifica el recorrido y contrasta las páginas de `game/dialogues/carcel.json` con `research/textos.json`.

## Cuándo aparece Fester

Entrar en la sala solo precarga el traje 23 si el bit 93 está libre (EN 0044–004E). Hace falta conversar con Otis después de darle la menta. En LS 202, las instrucciones 030D–0393 ofrecen el tema 122 si Guybrush carece del quitagrapas 892 y aún no ha gastado la pregunta. La primera incursión en la mansión entrega ese objeto incluso al saltar la escena de LS 210 de la sala 53.

Elegir el tema activa el bit 93 en 0BA8. Si el protagonista ya conoce al sheriff (bit 481), critica a Shinetop, Otis replica y el guion salta a 0D98. Si no lo conoce, pregunta por él y escucha la advertencia de Otis. El menú siguiente tiene cuatro salidas.

| Opción | Clave | Resultado en LS 202 |
|---|---|---|
| 120 | festerWhat | Pasa a 0D98. |
| 121 | festerWhy | Salta a 0D98 desde 0F6B. |
| 122 | festerJail | Otis lo niega en 0F78 y continúa en 0D98. |
| 123 | festerBye | Activa el bit 379, pide un abogado y sale por 19E9. Fester no aparece. |

En 0D98 y 0D9D se activan los bits 481 y 478. El primero impide la llamada desde la calle alta (34 EN) y el encuentro inicial del callejón (32 EN). El segundo evita que Otis se presente al escapar (31 LS 208). Preguntar por su nombre también marca 478 y además renombra el objeto 418 en 05D5. La despedida anticipada deja ambos bits como estaban y consume la pregunta. No se ha localizado otra lectura literal del bit 379.

Desde ISLA 23 el campo del pacto admite el sufijo `:1` si intervino el sheriff y `:2` si Otis pidió un abogado. Ambos restauran `askedSheriff`. Solo el primero restaura `introducedBySheriff`. Así, si el jugador se despidió sin preguntar el nombre de Otis, el preso todavía puede presentarse al escapar. Sin sufijo la pregunta sigue disponible mientras el jugador no tenga el quitagrapas.

## Entrada y conversación

Mientras Otis termina su acusación, LS 202 coloca al actor 9 con traje 23 y color de voz 12 en (289,116). Tras tres pausas camina a (262,120), gira con la orden 244 e interrumpe a Otis. Guybrush recibe la orden 245. En 0F37–0F4C se oculta la capa 419, Otis recupera las animaciones 4 y 5 y camina a (15,118). Fester se acerca a 50 unidades del protagonista. En 0F5E se encadena LS 209.

El salto inicial de LS 209 va a 009F y conserva el menú. Las cuatro respuestas desembocan en el aviso de 04A0.

| Opción | Clave | Respuesta | Disculpa en 0493 |
|---|---|---|---|
| 120 | innocentOtis | El sheriff reivindica su autoridad. | Sí |
| 121 | smellsOtis | Otis camina a (45,125) y contesta antes que el sheriff. | Sí |
| 122 | privateOtis | El sheriff amenaza con encerrar a Guybrush. | Sí |
| 123 | lateOtis | El sheriff reprocha que evite a la ley y salta a 04A0. | No |

En 050E Fester vuelve a (262,120), gira y espera dos pasos para la última advertencia. Camina hasta la puerta 413, cuyo punto de acceso es (294,116), antes de salir de la sala. Otis vuelve a (54,125), gira, recupera la capa 419 y la pose 10, espera tres pasos y habla con las animaciones 12 y 13. Tras las dos intervenciones finales, LS 209 restaura los controles y reinicia el paseo de LS 200 en 0647.

## Alcance del contraste

Las 15 entradas de LS 202 corresponden a los índices 7, 8, 32, 33 y 35–45. Las 15 de LS 209 corresponden a 0 y 2–15. Los índices empiezan en cero. Las dos páginas en blanco se conservan en la extracción. La comparación permite omitir el signo ™ de la primera página de `wicked` y `watching`, que corresponde al byte 0x0F.

En el motor, `Prison::advanceVisit` coordina mensajes y trayectos. El acercamiento a Guybrush usa su abscisa más 50 y su misma altura. La orientación, los gestos y la sincronización entre voces y movimiento requieren cotejo en ejecución. Ambos guiones tienen cobertura parcial.
