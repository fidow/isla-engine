# Acciones en la explanada y el santuario

[Posturas y respuesta en los nueve ídolos](fidelidad/cierre-isla.md#r77) · [paso de la explanada al santuario](fidelidad/cierre-isla.md#r79).

Véanse las [mediciones y limitaciones de esta revisión](fidelidad/isla.md#santuario-y-cabeza).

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

### Cuándo se ejecuta la pose 11

El directorio `0O` de `000.LFL` contiene los bytes `00 90 00 0F` para los ocho ídolos grandes. El 738 tiene `40 90 00 0F`. Todos empiezan con las clases 141 y 144 y propietario 15. El mini-ídolo añade la clase 135. La orientación de llegada procede de los dos bits bajos del byte 17 de cada OC. Los dos enteros de 16 bits en los bytes 13–16 dan el punto de aproximación.

| OC | Punto | Orientación | Verbos que activan la pose 11 |
|---|---|---|---|
| 734 | (37,126) | 3, espalda | Empujar, Tirar, Coger |
| 735 | (132,106) | 3, espalda | Empujar, Tirar, Coger |
| 736 | (98,143) | 2, frente | Empujar, Tirar, Coger |
| 737 | (139,143) | 1, derecha | Empujar, Tirar, Coger |
| 738 | (220,120) | 3, espalda | Empujar, Tirar, Coger |
| 739 | (240,139) | 3, espalda | Empujar, Tirar, Coger |
| 740 | (272,119) | 3, espalda | Coger |
| 741 | (291,135) | 1, derecha | Empujar, Tirar, Coger |
| 743 | (355,124) | 1, derecha | Coger |

En la referencia local de `motor/engines/scumm`, `o5_walkActorToObject` en `script_v5.cpp` pasa el destino y la dirección a la marcha. `getObjectXYPos` en `object.cpp` usa las coordenadas del OC en versión 4. `oldDirToNewDir` en `util.cpp` transforma 0, 1, 2 y 3 en 270°, 90°, 180° y 0°. Corresponden a izquierda, derecha, frente y espalda en `engine/animation/actor.hpp`. Estos datos describen la llegada al objeto. La rama de objetivo inaccesible en 02F0 usa otra orden, `faceActor`.

Los ídolos grandes delegan Mirar en LS200, «Parece algún tipo de ídolo sagrado.», y Coger en LS201, «Demasiado pesado para poder cogerlo...» «imagínate para pasearlo por esta isla por quien sabe que extraña razón.». En 734–737, 739 y 741, Empujar y Tirar también tienen entrada y llaman a LS202, «Pesan demasiado como para moverlos.» «Es más, por qué iba a ser tan estúpido como para profanar la tierra sagrada de un grupo de caníbales cazadores de cabezas.» En 740 y 743 esos dos verbos reciben la negativa de SC3 si se llega al objeto.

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

Tras el reparto, cada objeto conserva la clase 141 y obtiene exactamente una de las clases 142, 143 o 144. En SC2 esas clases seleccionarían respectivamente las poses 12, 10 u 11. La primera mirada hace el reparto **después** de la selección de gesto. Tampoco se llega a ejecutar una de esas poses en miradas posteriores. Las únicas entradas de los tres OC son 9 y 13, que excluyen el gesto, y 90, que se ejecuta desde SC23. Los puntos de llegada de 157, 158 y 159 son (456,90), (486,91) y (514,94), todos con orientación 3.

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

SC3 0129–013A interrumpe la orden y ejecuta SC11 y SC12. Para interpretar los gestos hay que separar dos rutas de SC2.

* **Sin entrada de verbo.** 016A–0171 consulta la tabla del OC. Ninguno de los objetos estudiados tiene entrada comodín 255. En la ruta ordinaria todavía se puede caminar hasta el objeto en 01D4. Con distancia de hasta 16, 01EB–01FE deriva a SC3 salvo para Ir a. Con mayor distancia, 01FB salta a 02F0, donde el actor se vuelve hacia el objeto, dice «No puedo llegar.» y detiene el guion en 0314. Las salidas anticipadas por las clases 136 y 138 también evitan 032C.
* **Con entrada.** Tras la aproximación y los controles de alcance, 032C–035C examina las clases de `Local[1]` en orden 144, 143 y 142. Puede llegar a esta selección con Mirar y Hablar a. Los filtros 0361–037B omiten el gesto si el dueño no es 15 o si el verbo es 10, 9 o 13. El verbo 90 se lanza directamente desde SC23 0132. Para las órdenes de la tabla de ídolos, 0382–0394 usa la pose 11, espera `delay(20)` y vuelve a la pose 3 antes de ejecutar el OC en 039A. `PlazaGate::handling` usa diez pasos a 30 Hz y devuelve al actor al reposo.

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

Ejecutar `python -B research/santuario.py` desde la raíz con los listados y la copia en `MONKEY`. El comprobador compara las tablas de verbos, las clases iniciales, los puntos de llegada, las orientaciones y los destinos de saludo. Contrasta las páginas de `game/dialogues/playa.json` y `respuestas.json` con los bytes de referencia. Calcula los verbos con gesto para los nueve ídolos y comprueba que los tres repartos posibles de LS206 mantienen a los fiambres sin gesto. No ejecuta la selección del cursor, los desplazamientos ni la gesticulación de SC2.
