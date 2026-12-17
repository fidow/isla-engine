# Acciones en la explanada y el santuario

Fuentes de la copia local en `DISK_0006/LE/LF_0012/RO` y `LF_0069/RO`. Los números de objeto y verbo están en decimal y las posiciones de instrucciones en hexadecimal. Las comillas separan páginas sucesivas. En el JSON, el signo `^` de la oreja se representa con puntos suspensivos y se omite el control `0F` tras «Mêlée Island».

## Sala 69

| Objeto | Verbo y entrada | Efecto o páginas |
|---|---|---|
| 738, mini-ídolo | 6 y 7 en 00C2 | «Toma esto, cacho basura indeseable.» |
| 738 | 9 en 0031 | «Un timo, producido en serie, para turistas.» «Abajo pone 'fabricado por Caralimón'.» |
| 738 | 11 en 0087 | «Dudo mucho que alguien eche de menos esta porquería.» En 00BE recoge el objeto. |
| 742, cabeza | 9 en 0034 | «¡La segunda cabeza de mono más grande que haya visto jamás!» |
| 742 | 8 en 0073 | Con 277, «No puedo ponerlo en ningún sitio.» Con otro objeto ejecuta SC3 en 00A1. Coger carece de respuesta propia. |
| 744, oreja | 9 en 003C | «La segunda oreja más grande que he visto…» «y también la más sucia.» «Qué asco.» Espera el final del mensaje. |
| 744 | 8 en 0095 | Con 277 inicia [SC91](oreja.md) en 009C. En otro caso ejecuta SC3 en 00A2. |

Los tres objetos tienen la acción 13 para SC165. El verbo interno 90 propone Mirar en 738 y 744. La cabecera de 742 no incluye 90. No hay entrada propia de Usar en 738. Las respuestas de 738 son distintas de las de los ídolos cercanos. Por ejemplo, 740 y 743 solo ofrecen Mirar, Coger, Hablar a y la sugerencia de Mirar.

## Sala 12

En OC149, la nariz, **Empujar** (002A) dice «No va en esa dirección.» y **Mirar** (0045) dice «¡Vaya!». **Usar** (004F) acepta 842 o 582 para «Temo no conseguir que se mantenga allí.» En otro caso 0090 llama a SC3. **Tirar** (0026) ejecuta LS204 con bandera F. La nariz no tiene clase 141 ni verbo 13.

LS204 eleva al personaje cinco unidades durante una cesión, muestra 148 y asigna clase 152 a 149. Llama a LS202 para abrir el acceso. Tras esperar su fin y detectar distancia positiva a la nariz, restaura 149, quita esa clase y arranca LS203. La imitación de LS205 está condicionada a que SC43 siga activo.

### Los tres fiambres

En OC157, OC158 y OC159, 0025 propone Mirar, 002B llama a LS206 con el identificador de cada objeto y 0032 a SC165 para Hablar a. El directorio `0O` de `000.LFL` da las clases 134 y 141 a 157 y solo 141 a 158 y 159. La primera mirada determina los tres nombres.

LS206 0000–0043 recorre los objetos en orden ascendente. El elegido recibe 142. El primer objeto distinto recibe 143 y se quita la clase 134 de 157 mediante `setClass(157,[6])`. El otro recibe 144. Las miradas posteriores entran por 004A sin reasignar nombres. Las tres frases de 0053, 006F y 0082 carecen de punto final.

| Primero que se mira | 157 | 158 | 159 |
|---|---|---|---|
| 157 | Pincho Moruno | Pincho Moreno | Pincho Morado |
| 158 | Pincho Moreno | Pincho Moruno | Pincho Morado |
| 159 | Pincho Moreno | Pincho Morado | Pincho Moruno |

`game/puzzles/pinchos.hpp` deduce las tres respuestas a partir del primer identificador. El guardado conserva ese dato en `PINCHOS`.

## Respuestas comunes

SC22 de la sala 10 define los verbos. SC2 016A comprueba si el objeto tiene entrada y en 01F2 puede encadenar SC3 si está al alcance. SC3 0000–0005 usa el argumento recibido o el verbo en la variable 107. Por eso también funcionan las llamadas sin argumentos de 149, 742 y 744. El resultado depende del verbo y de si llegó a ejecutarse la orden.

| Verbo de SC22 | Respuesta de SC3 |
|---|---|
| 6 Empujar y 7 Tirar | 0089 «No lo puedo mover.» |
| 8 Usar | 010E «Eso no parece funcionar.» |
| 9 Mirar | 00A8 «No veo que tenga nada especial.» |
| 11 Coger | 00D4 «No puedo coger eso.» |
| 13 Hablar a | 010E «Eso no parece funcionar.» solo si se deriva a SC3. SC23 003F–0065 filtra por clase 141 y los destinos estudiados con esa clase tienen entrada propia. |

SC3 0129–013A interrumpe la orden y ejecuta SC11 y SC12. La rama de objetivo lejano en SC2 02F0–0314 puede decir «No puedo llegar.» antes de invocar el objeto. La clase inicial 144 de 738 también selecciona la pose 11 durante `delay(20)` en SC2 032C–0394 cuando el dueño es 15 y el verbo no es Ir a, Mirar ni Hablar a. Esta animación previa es independiente de las páginas de respuesta.

## El saludo de SC165

En las dos salas, los objetos con llamadas directas a SC165 son 62, 138, 141–144, 157–159 y 734–744. Todos admiten Hablar a por clase 141. SC165 de la sala 20 sortea un número de 0 a 5, muestra «¡Hola!» y espera. Si la variable 355 vale de 0 a 7 añade la frase correspondiente.

| Sorteo | Página |
|---|---|
| 0 | «He venido para rescatar a la Gobernadora de Mêlée Island.» |
| 1 | «Soy un poderoso pirata.» |
| 2 | «¿Has visto a unos piratas grandes, feos y transparentes por aquí?» |
| 3 | «¿Hay alguna cosa que merezca la pena comer en esta isla?» |
| 4 | «Llévame a tu jefe.» |
| 5 | «¿Siempre hace este calor por aquí?» |

Si la variable supera 7, después del saludo dice «Creo que me estoy volviendo loco.» y «¡Debo darme prisa en rescatar a la Gobernadora y salir cuanto antes de aquí!». En 01DD incrementa la variable incluso en esa rama. OC62 004F la fija a 7 antes de llamar a SC165 y luego el mono responde «Ook», «Ook», «Ayy». Es un contador compartido con la charca. La adaptación en `game/puzzles/charca.hpp` lo limita a 8, suficiente para distinguir las ramas.

## Verificación y límites

Ejecutar `python -B research/santuario.py` desde la raíz con los listados y la copia en `MONKEY`. El comprobador compara las tablas de verbos, las clases iniciales, los destinos de saludo, los tres repartos posibles de LS206 y las páginas de `game/dialogues/playa.json` y `respuestas.json` con los bytes de referencia. No ejecuta la selección del cursor, los desplazamientos ni la gesticulación de SC2.
