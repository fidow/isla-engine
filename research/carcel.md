# La visita del sheriff y la segunda celda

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

## El paseo de la rata y el repelente

Mientras el bit 134 siga libre, EN inicia LS 205. El actor 2 usa el traje 42 a escala 255. Se quitan las clases 22 y 21 mediante 150 y 149, se coloca la rata en (126,112), se ordena la animación 248 y se inicia LS 204.

En cada vuelta LS 204 elige entre (126,112), (150,112) y (166,112). Espera la llegada, hace una pausa, elige 248 o 249 y vuelve a esperar. Cada pausa se calcula por separado con 25 más un valor aleatorio de 0 a 125. Las cantidades son unidades de demora del guion.

OC 889 de la mansión invierte los operandos de usar en 0039. Usar el repelente con la celda 415 llega a 0069 de OC 415 y consulta si LS 204 está activo. La primera vez llama a LS 206. Este guion detiene el paseo, pone la animación de marcha 6 con velocidad (10,2) y envía la rata a (126,112) sin esperar su llegada. Conserva el repelente y deja libre el bit 134. Al repetir aparece la respuesta de 007F. Al volver a entrar en la cárcel se reinicia el paseo si la rata sigue presa.

Abrir o mirar la cerradura 417 equivale a abrir la celda 415. En cambio, usar un objeto sobre 417 llama a OC 414, verbo 8. Por ese camino el repelente no inicia LS 206. El grog sí admite ambos blancos porque SC 66 convierte 415 y 417 en el mismo destino antes de encadenar SC 67.

## La puerta y sus capas

Los 22 bloques OC de la sala empiezan en 0x1ED08 de DISK03.LEC una vez aplicado XOR 0x69. Los padres 11 y 12 son posiciones contadas desde uno en esa secuencia. Corresponden a 414 (0x1EEFC) y 415 (0x1EFD4). La ficha JSON está ordenada por identificador y no sirve para resolver esos índices. El bit alto del byte 10 distingue la fase de puerta abierta. El byte 12 contiene el padre.

| Puerta | Cerradura | Capa corroída con puerta cerrada | Capa corroída con puerta abierta |
|---|---|---|---|
| 414, Otis | 416 | 420 en (72,88) | 421 en (56,96) |
| 415, rata | 417 | 422 en (168,88) | 423 en (160,96) |

El estado de la puerta puede volver a cero aunque la clase 12 siga activa. Las entradas 1 y 9 de OC 415 comprueban 140, la negación de esa clase. Antes de verter el grog la puerta está cerrada con llave. Después aparece soldada. Los objetos de cerradura 416 y 417 tienen el bit alto de la coordenada vertical a cero.

### SC 67 al elegir la segunda celda

| Tramo hexadecimal | Secuencia original |
|---|---|
| 0000–0068 | Rechaza la jarra inservible (clase 12) o vacía (18) antes de elegir celda. |
| 0308–0356 | Detiene LS 204, marca el bit 134 y sitúa al protagonista en (194,120). Tras una demora de 18 usa traje 47 y poses 6 y 7. La rata va a (126,112). Otis vuelve a la mirilla 419. |
| 035A–038D | Para SC 65, retira la jarra y añade la clase 12 a 415 y 417. Tras cinco pasos suena el efecto 47 durante quince pasos. Activa 422. |
| 0391–03AC | Tras una demora de 60 restaura el traje 1, abre 415, lanza el efecto 2 y activa 423. La rata recibe la clase 22 y camina a (173,125). |
| 03B2–03E9 | Ordena 249 a la rata y le añade la clase 21. SC 26 cierra 415 y reproduce el efecto 3. Dos demoras de 60 rodean la orden 244. Con marcha 6 sale por 413 y pasa a la sala 0. |
| 03EA–04C5 | Si Otis sigue preso, hace dos comentarios y reanuda el paseo de LS 200. Con el bit 76 activo termina directamente. |

`python research/grog.py --check --comparar` verifica los operandos, el orden de objetos y los diálogos de las jarras y las fugas. El mismo libro de diálogos contiene otras entradas del cocinero y la calle baja que quedan fuera de esta comparación.

### Alcance del motor

En `game/rooms/carcel.hpp`, `patrol` y `repel` gestionan el paseo y la retirada. La marca opcional `SPRAY` conserva la retirada al cargar una partida de la cárcel mientras la rata sigue presa. Volver a entrar desde otra sala reinicia el paseo. La selección de destinos usa un generador propio y las demoras se cuentan en pasos del motor.

`advanceRat` muestra 422 tras la corrosión, cambia a 415 y 423 mientras la rata cruza la puerta y recupera 422 al cerrar. Reproduce los efectos 47, 2 y 3. La lógica de inventario decide el resultado al aceptar el grog, antes del fotograma del vertido. La secuencia de Otis conserva una representación simplificada de la puerta. Quedan por contrastar la duración real de los giros y los movimientos simultáneos en DOS.
