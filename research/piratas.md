# Los piratas de la calle baja, la rata y las actas

Los guiones locales de la sala 35 están en `src/salas/DISK_0002/LE/LF_0035/RO`. Los desplazamientos son hexadecimales. Los identificadores de actor, objeto, variable, bit y guion son decimales.

## El grupo y la rata

Si el bit 453 está apagado, EN (0053–00A5) coloca al grupo de piratas, actor 10 con traje 41, en (50,123). Si además la variable 234 es menor que cinco, coloca a la rata, actor 2 con traje 42, en (72,135) e inicia LS 214. Al volver con el contador en cinco se conserva la ausencia de la rata. Con el bit 453 activo, EN retira al ciudadano y al grupo y deshabilita los objetos 460, 448 y 461.

OC 460 asigna «Hablar a» como acción predeterminada en 0071. Hablar inicia LS 216 en 0040. Mirar en 0044 provoca una réplica corta del grupo, sin abrir el menú.

LS 214 (0000–0036) exige que LS 216 esté inactivo, que la distancia al actor 2 sea menor que 100, que la coordenada vertical del protagonista supere 110 y que el cursor esté sobre el objeto 461. Incrementa la variable 234 e inicia LS 215. En 0039–004B espera al final de la reacción y a que el cursor abandone la rata antes de volver a comprobarlo.

| Contador | Rama de LS 215 | Reacción |
| --- | --- | --- |
| 1 | 0019–0055 | Primer aviso. |
| 2 | 0058–009D | El dueño repite la advertencia. |
| 3 | 00A0–00F4 | Último aviso en dos frases. |
| 4 | 00F7–014F | El dueño pide ayuda a Frank. |
| 5 | 0152–01C4 | Desactiva 461, dirige a la rata hacia (400,135) a velocidad (10,2), la retira de la sala y detiene LS 214. |

El efecto 68 en 0017 y 017D está condicionado a la tarjeta de sonido 0. En las cuatro primeras reacciones la rata vuelve a orientarse con la orden 248 tras 4, 6, 8 y 10 pausas respectivamente.

Usar el repelente de ardillas 889 con la rata ejecuta OC 461 (001C–002C). Fija el contador en cinco y llama a LS 215 directamente, sin retirar el repelente. OC 889 de la sala 53 reenvía el uso al otro objeto en 0039, lo que permite invertir el orden. El repelente sigue disponible para el intercambio en la cárcel.

## Memoria de la conversación

LS 216 detiene SC 47 de [transeúntes](transeuntes.md) y sustituye temporalmente el controlador de verbos. En 001A–04A8 reconstruye las opciones según las marcas de la conversación. Los bits 384 en adelante habilitan opciones de la página en curso. Los bits 124–130 recuerdan los temas tratados.

| Bit | Escritura | Consecuencia |
| --- | --- | --- |
| 124 | 0C66 | Cierra el tema de las ratas al entrar en el relato. |
| 125 | 1549 | Cierra el tema de la profesión y permite mencionar el circo al rechazar el rescate. |
| 126 | 04FE | Tras preguntar si son piratas, la siguiente entrada permite mostrar interés por la profesión. |
| 127 | 1431 | Retira la pregunta por el contenido del barrilete. |
| 128 | 0B03 o 0B5E | Si sigue pendiente el tema de las ratas, permite disculparse por el comentario anterior. |
| 129 | 054C | Sustituye la pregunta del mapa por la posibilidad de negociar las actas si todavía faltan. |
| 130 | 1761 | La pregunta por el secuestro se ofrece una vez. |

En 009E–00A2 se consulta si LS 214 sigue activo para distinguir las preguntas sobre la rata presente de las alusiones a su huida. La variable 234 cambia las réplicas sobre el elefante (10E6), el circo (16CF) y la búsqueda de la rata (1BFC). En 1D45–1D54 se restauran el controlador de verbos y la entrada del jugador y se reinicia SC 47 con los parámetros 10 y 6.

LS 217 se invoca en 05EB, 0797, 0B3E, 0CC4, 117C y 1D1F. Activa la animación 16 del grupo, espera seis fotogramas y reemplaza los caracteres 3 y 4 de la cadena 26, `-- aak --`, por dos letras elegidas entre a y z. Imprime el resultado en (70,70) con el color 11 y espera al final del mensaje.

## Noticias y vendedor del mapa

LS 216 consulta tres marcas externas. Ninguna de sus respuestas activa estas marcas.

- El bit 16 indica que se ha presentado el menú inicial del ciudadano. LS 218 lo activa en 0557 antes de esperar la elección. En 01FF, LS 216 usa esa marca para preguntar por el individuo sospechoso en lugar de pedir indicaciones para conseguir un mapa.
- El bit 65 indica que se compró el mapa. LS 218 entrega el objeto 449 en 0945, activa la marca en 094C y descuenta 100 doblones en 0953. En 0558, LS 216 decide si el grupo se burla de esa compra o presenta directamente su oferta. Las dos ramas acaban ofreciendo las actas.
- El bit 304 señala que se conoce el secuestro. Lo activan, entre otros, LS 203 de la sala 83 en 0739 y [SC 59 del cocinero](cocinero.md) en 01D6. También lo consulta el [cartel del muelle](cartel.md). En 0405–040A el tema requiere 304 activo y 130 apagado. Tras elegirlo hay tres propuestas. La de vacaciones añade la oferta del crucero en 1950–1AA7. Las tres terminan en una negativa, sin reclutar a los piratas. Los comentarios sobre el circo, la rata y las actas dependen de 125, de la variable 234 y de 129, respectivamente.

## Actas y dinero

El salto de la presentación de los mapas en 0553–0555 conduce a 07B7 y conserva la oferta. En 07D0–08C0 las respuestas se muestran en orden 120, 122, 121. La primera rechaza la oferta y regresa al menú, la segunda termina la charla y la tercera pide dos doblones. También se llega al trato desde la opción 128 del menú principal si el bit 129 está activo y el protagonista aún no posee las actas (02E2–0352).

En 0928 se recoge el objeto 472. En 092B se llama a la acción 250 de [OC 497](vigia.md) con los argumentos 2 y 0. El grupo paga dos doblones al protagonista. El aumento del saldo restablece las siete marcas de gasto. Al reconstruir el menú la propiedad de las actas impide repetir el cobro.

OC 472 (0020) comenta las faltas de ortografía. Usar el Manual de Estilo 890 en 004D–0082 distingue esos errores de los gramaticales. OC 890 de la sala 53 reenvía el uso en 0064. Se conservan ambos objetos.

## Correspondencia en el motor

[StreetPirates](../game/dialogues/piratas.hpp) guarda los bits 124–130 en los siete bits inferiores de `memory`, en ese orden. Las opciones usan las frases de [grog.json](../game/dialogues/grog.json). Al abrir la charla, [Coast](../game/rooms/costa.hpp) consulta `vendor.met`, `vendor.owns` y `heardAbduction || plunge.hasLetter` para los bits 16, 65 y 304. Al adquirir las actas abona dos doblones una sola vez, con el límite de saldo del motor de 32767. Desde el inventario se puede elegir el manual y usarlo con las actas.

[Town](../game/rooms/pueblo.hpp) conserva el contador en `ratCount` y marca con `ratHover` si ya se reaccionó al cursor. `Coast::streetConversation` comprueba la distancia y evita otro aviso durante la conversación, el movimiento entre pasajes o la selección del repelente. La [partida](../game/partida.hpp) guarda en `GANG` la memoria del grupo, la propiedad de las actas y el contador de la rata entre cero y cinco. Rechaza unas actas sin la marca 129.

La cobertura es parcial. El motor calcula la distancia en el plano de la escena y controla los avisos con las páginas de diálogo. Queda contrastar el momento en que vuelve a aceptar el cursor, las poses de los distintos piratas y las pausas de los graznidos. El efecto 68 de la tarjeta 0 queda fuera de esta correspondencia.
