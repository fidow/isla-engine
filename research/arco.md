# El arco de la calle alta y la reserva

[Tiempo de cruce y seguimiento en el arco](fidelidad/mirador.md#29-y-199--seguimiento-texto-y-desplazamiento).

Las referencias de [cobertura.csv](cobertura.csv) para la sala 34 corresponden a `src/salas/DISK_0003/LE/LF_0034/RO`. Los desplazamientos están en hexadecimal y las posiciones en píxeles de la sala.

## El recorrido y la cámara

EN inicializa dos sectores. Si el personaje llega del jardín de la mansión, sala 36, fija el centro de la cámara en 160 (006E–007B). En las demás entradas permite centros entre 528 y 1121 (007E). El motor guarda la posición del borde izquierdo de una ventana de 320 píxeles. Restar 160 a los centros iniciales da 0 y 368, respectivamente.

| Acción | Evidencia | Destino del protagonista | Borde izquierdo de la cámara |
| --- | --- | --- | --- |
| Ir al arco desde el pueblo, antes de completar las pruebas | OC 445, 002E–004C | (229,98) | 0 |
| Volver al pueblo | OC 444, 001E–0051 | (397,108) | 368 |

En ambos sentidos el guion modifica el intervalo de cámara, ordena caminar, inicia el desplazamiento de la cámara y espera al protagonista antes de reanudar el seguimiento. OC 445 detiene SC 47 en 0039. OC 444 vuelve a solicitarlo con los parámetros 6 y 3 en 0037 si quedan pruebas y la velocidad de máquina es positiva. Véase [tránsito de la calle alta](transeuntes.md#trayectos-de-la-calle-alta).

OC 445 distingue dos excepciones. En la primera parte, al completar las tres pruebas llama a LS 204 en 0028 en lugar de cruzar el arco. En la cuarta parte, con el bit 453 activo, 0050–0076 encamina al personaje a la iglesia por el objeto 447. El regreso se trata por separado en [boda.hpp](../game/cinematics/boda.hpp).

## El encargado de las reservas

EN (00AD–00CD) coloca al actor 8 con el traje 13 en (395,110) tras completar las tres pruebas si el bit 453 está apagado. LS 204 desactiva la entrada normal y selecciona la conversación en función de tres marcas.

| Marca | Lectura y escritura del listado | Efecto |
| --- | --- | --- |
| 551 | 00A8 y 01DD | La primera pregunta menciona la mansión. Tras saber del saqueo se puede hablar directamente de él. |
| 552 | 0068 y 045C | Al volver, el encargado pregunta directamente si hay reserva. |
| 553 | 0019 y 08AD | La reserva aceptada tiene prioridad. En visitas posteriores el encargado recuerda la hora y termina el diálogo. |

La marca 551 también se activa en la taberna. En [SC 59 de la sala 28](cocinero.md), al preguntar por los piratas, 0130–0175 revela el saqueo de la mansión. El bit se activa con esa respuesta concreta, independientemente de las noticias del secuestro.

La pregunta inicial sobre el saqueo permite negarse (02D3–0327) o continuar. Al llegar a la reserva se puede pedir una explicación, afirmar que ya se tiene o admitir que falta. Tras la explicación se vuelve a las dos últimas opciones (051D → 03AB). Si se afirma que existe una reserva, el encargado pide el nombre (052A). Dar el nombre real, escoger el primero de la lista o alegar que figura bajo Shinetop conduce a la misma propuesta que admitir la falta de reserva (076E).

[El cotejo del pueblo](fidelidad/pueblo.md) comprueba en `captions()` las 31 páginas del encargado y las 13 elecciones del protagonista al repetirlas en voz alta. La marcha original de OC 445 termina en (413,110), la cámara empieza en 368 o más y ambas voces quedan en (80,30). La fuente 2 y su contorno coinciden en posición, color, cantidad y firma de los píxeles y en el contador de cada página. El menú usa la fuente 1. Para el nombre real, LS 204 en 0681 espera 60 unidades antes de 0685. Se midieron 11 ciclos completos, equivalentes a 33 pasos a partir del final de la réplica. Se corrigió el contador que arrancaba un paso antes y esperaba 30.

El original propone **las dos** en 07AA y, si el jugador acepta, anota **las dos y media** en 08B2. El recordatorio de 001E mantiene esta segunda hora. Al rechazar la oferta se conserva la fase de solicitud de reserva.

El salto de la secuencia (0014–0016) y la despedida inicial (0945) confluyen en 094C. El cierre común de 095D–0982 retira las opciones, espera el mensaje, devuelve el control y ordena caminar a (479,111). La reserva no abre el paso a la mansión.

### Segundo Escape en la despedida

**Corregido y comparado.** Al pulsar Escape, el controlador original en 11AA lee el destino 0016 y borra la dirección de retorno en 11FA–11FE. LS 204 imprime la despedida de 094C, incluso si se llega al salto tras elegir la despedida en el menú. Otra pulsación encuentra la dirección a cero y se desvía en 11C4 hacia 1236. Conserva la instrucción y el tiempo del mensaje. Se corrigió el cierre inmediato que permitía el motor al pulsar otra vez.

La [sonda de la reserva](escape_reserva.py) usa las asignaciones 0041 y 062D de SC 1 y ejecuta el teclado, el reloj y el despachador de la copia local. Inyecta los contadores obtenidos con la fuente 2 en A422. Prueba la primera pulsación durante el saludo y durante la despedida elegida con la opción 122. Para cada entrada toma una referencia y repite la pulsación en cada uno de los 16 ciclos siguientes. A la velocidad inicial, el aviso de 90 unidades se borra a los 45 pasos. La espera de 0971 termina tres pasos después. En el paso 48 se restaura el guion 4, se habilita el control y se ordena caminar a (479,111).

Con `python -B research/escape_reserva.py build/isla-windows-x64/Release/prueba_pueblo.exe` coinciden las 578 muestras de tiempo restante y control de `--reserva`. La [prueba de integración](../tests/pueblo.cpp) pulsa de nuevo tras seis pasos, exige 39 de texto restantes, impide guardar mientras se espera y verifica el destino del camino y las marcas tras recargar.

## Correspondencia y límites

[HighArch](../game/rooms/arco.hpp) determina el sector inicial a partir de la posición del protagonista. Una X menor que 320 corresponde al sector del jardín. En el cruce mueve la cámara hasta ocho píxeles por ciclo de tres pasos y devuelve el control al llegar el personaje, aunque la cámara pueda seguir desplazándose. La [calle alta](../game/rooms/costa.hpp) detiene los transeúntes al pasar al sector occidental. Al completar las pruebas muestra al encargado con el traje 13, cambiando los índices locales 6 y 8 a 11 y 3 respectivamente.

[Reservation](../game/dialogues/reserva.hpp) usa tres marcas para los bits 551, 552 y 553 y toma las frases de [callejon.json](../game/dialogues/callejon.json). La [partida](../game/partida.hpp) conserva el progreso con la etiqueta `RESERVE` y bloquea el guardado durante el cruce y la conversación.

La [prueba de panorámicas](panoramas.py) coteja 1.120 ciclos del cruce. Las posiciones de inicio inyectadas aíslan la marcha y la cámara de la conversación con el encargado. La sonda de Escape reanuda la segunda ruta en 0945 con la opción 122 ya elegida. Intercepta las operaciones de menú y las llamadas a SC 17. Se detiene en la orden de marcha. El gesto del encargado, la selección física en el menú y las omisiones en otras fases de la conversación quedan fuera de ese cotejo.

[La prueba web del arco](../tests/arco.py) comprueba ambos sentidos antes de completar las pruebas. Luego carga una partida preparada con las tres pruebas superadas y contrasta el saludo y la primera respuesta en (80,30), incluidos los contornos. Guarda ambas imágenes en `build/arco-reserve008F.png` y `build/arco-reserve011E.png`. [La prueba nativa de pueblo](../tests/pueblo.cpp) verifica la despedida, las marcas, el guardado y la restauración.
