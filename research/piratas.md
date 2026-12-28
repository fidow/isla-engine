# Los piratas de la calle baja, la rata y las actas

[Ramas de la calle baja y retorno al pueblo](fidelidad/cierre-pueblo.md#r200).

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

LS 217 se invoca en 05EB, 0797, 0B3E, 0CC4, 117C y 1D1F. Activa la animación 16 del grupo, espera seis ciclos de guion y reemplaza los caracteres 3 y 4 de la cadena 26, `-- aak --`, por dos letras elegidas entre a y z. Imprime el resultado en (70,70) con el color 11 y espera al final del mensaje.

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

## Contraste con la copia VGA

Se corrigieron la distancia de activación, el momento en que vuelve a responder la rata, sus giros y la huida, las capas del traje compartido, los centros de los mensajes y los tiempos y sorteos del loro. Un ciclo del guion son tres pasos de Isla Engine a 30 Hz. Las duraciones de lectura corresponden a la velocidad predeterminada. Se mide con la fuente 2 de los mensajes. Los espacios que A422 convierte en saltos no suman tiempo. El segundo aviso pasó de 90 a 87 pasos. Las opciones del menú usan la fuente 1 a partir de (0,145), con 8 píxeles entre filas.

La [sonda de la copia VGA](reloj_piratas.py) y las [muestras del motor](muestras_piratas.cpp) coinciden en los siguientes puntos.

| Comprobación | Medida |
| --- | --- |
| LS 214, 0009–0036 | 15 posiciones. Con la rata en (72,135), el punto (171,111) da una distancia de 99 y activa la reacción. El punto (172,111) queda fuera y con Y igual a 110 tampoco se activa. |
| LS 214, 0039–0052 | Al terminar el primer texto en el paso 60 por una interrupción controlada, la primera consulta de salida cae en el paso 66. En ocho ensayos con el cursor fuera durante un ciclo, las salidas en 54, 57, 60 y 63 se ignoran. Las de 66, 69, 72 y 75 provocan la siguiente reacción en 69, 72, 75 y 78, respectivamente. |
| LS 215, 000D–01DE | Cada aviso retiene el control durante 75, 87, 132, 111 y 108 pasos, por orden. La rata vuelve a mirar a la izquierda tras 12, 18, 24 y 30 pasos en los cuatro primeros. En el quinto recibe la orden de marcha en el paso 3, aparece la frase en el 33 y la rata desaparece en el 102. Se contrastan las 33 posiciones desde (81,135) hasta (400,135). El traje 42 se reinicia al girar y sigue animado durante la advertencia. En el paso 3 conserva las celdas 2 y 4. La acción 6 arranca en el paso 6 con la celda 11 al llegar a X=81. |
| LS 215, 0005 y LS 216, 0012 | Al ejecutar las dos órdenes, el centro del texto queda en (110,40) y se desactiva la posición relativa al personaje. LS 217, 003C pide (70,70) y color 11. |
| LS 215 y 217. Texto fijo | [A422 en la copia VGA](texto_actores.py) dibuja las siete páginas de los cinco avisos y la plantilla inicial del graznido antes de sustituir las letras aleatorias. El motor prepara las mismas escenas con y sin texto. Coinciden los 7.333 píxeles de voz y contorno y no hay píxeles sobrantes. El fondo y las poses de los dos cuadros proceden del motor. |
| LS 216, menús | Coinciden los dos registros del generador en 30 estados. Se prueban 1, 2, 5, 11 y 45 ciclos por menú. 04C6, 08DE, 0AD8, 0F3C y 1420 sortean una vez por ciclo. En 1945, al reclutar, el guion espera sin sortear. |
| Traje 41 | Se comparan las celdas superpuestas durante 350 ciclos en los cinco avisos y las seis intervenciones del loro. Otros 145 ciclos cubren 14 gestos de los mapas, la rata, las disculpas, la profesión, el barrilete y el rescate. Los desplazamientos y longitudes de cada tramo están en `windows` de la sonda. |

El paso cero de cada fila es el inicio de la frase anterior al graznido, salvo en 078C, que comienza con un silencio. La acción 16 se adelanta 18 pasos al texto. El mensaje dura 45 pasos y LS 216 prosigue tres pasos después. Inicializar los dos registros de la misma manera en cada ensayo da las letras `eu`. En una partida cambian según el tiempo en los menús y los sorteos previos.

| Inicio de LS 216 | Acción 16 | Texto del loro | Continúa LS 216 |
| --- | ---: | ---: | ---: |
| 05C0 | 18 | 36 | 84 |
| 078C | 51 | 69 | 117 |
| 0B12 | 30 | 48 | 96 |
| 0CAD | 18 | 36 | 84 |
| 116B | 6 | 24 | 72 |
| 1CF6 | 18 | 36 | 84 |

**Límite de la comparación.** La sonda ejecuta las ranuras originales del padre y del hijo. Para aislar la entrada se proporciona a `findObject` el resultado 461 o cero. Se miden por separado el reloj de texto A422/0423, la marcha y la selección de celdas D80A/DAA6. Para mover el traje 42 se ejecutan las órdenes de LS 215 en la ranura del actor 1 en lugar de la 2. Cada gesto empieza con el traje en reposo y las órdenes del tramo indicado. En las 14 ventanas adicionales se mantiene activo el texto durante el muestreo. Así quedan sin medir las capas que podrían persistir desde una frase anterior, el retraso del ratón físico y la composición con los transeúntes en una captura continua de DOS. El efecto 68 solo se pide con tarjeta 0. Se omite la llamada al dispositivo en la sonda y no hay una captura sonora de esa configuración para contrastar su mezcla.

## Pruebas del motor y reproducción

[La prueba de costa](../tests/costa.cpp) verifica que saltar el texto respeta el tiempo mínimo del giro, que no se puede guardar en mitad de la carrera y que la ausencia se conserva. También se corrigió una carga rechazada al negociar las actas sin haber hablado antes con el vigía ni visto el barco. El menú puede avanzar el generador incluso al salir sin preguntar. En ese caso se guarda `GANG 0 0 0` y la carga valida el generador después de leer esa marca. La prueba incluye un estado anterior con las actas y sin sorteos, y rechaza contadores, marcas y semillas incoherentes.

Desde la raíz, con la copia local en `MONKEY/`, los guiones en `src/salas/`, Python, Pillow, Unicorn y las herramientas de C++20 de Visual Studio, se puede repetir la comparación.

```powershell
python -B tools/recursos.py build/recursos.hpp
cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /I. /Ibuild research/muestras_piratas.cpp /Fobuild/piratas.obj /Febuild/piratas.exe /link /STACK:16777216
python -B research/reloj_piratas.py build/piratas.exe
cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /I. /Ibuild tests/costa.cpp /Fobuild/costa-prueba.obj /Febuild/costa-prueba.exe /link /STACK:16777216
build/costa-prueba.exe
```

Con la Web en el puerto 8138 y Playwright, `python -B tests/piratas.py` reproduce la [prueba del navegador](../tests/piratas.py). Reinicia WebAssembly para cargar la partida tras la huida y otra vez tras adquirir las actas. Comprueba el saldo, la memoria del grupo, la lectura de las actas y los píxeles del aviso y del graznido. Las capturas `build/piratas-{aviso,ausencia,disculpa,actas,loro}.png` son del motor propio.
