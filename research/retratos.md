# Los tres retratos de la taberna

Los desplazamientos son hexadecimales. Los números de objeto, guion, sala y opción son decimales. [OC 341](../src/salas/DISK_0002/LE/LF_0028/RO/OC_0341.sc) inicia SC 88 en 0061 y [OC 347](../src/salas/DISK_0002/LE/LF_0028/RO/OC_0347.sc) inicia SC 89 en 0073. Ambos cargan el primer plano en 0009 y ceden tres veces en 0034–0036 antes de elegir el saludo. El bit 313 distingue la primera visita a Mancomb y el 314 la primera visita a Esteban.

## Espera de los parpadeos

En cada una de las 21 llamadas de SC 88 y SC 89 a LS 200 el guion principal ejecuta `breakHere()`, consulta `isScriptRunning(200)` y vuelve a ceder mientras siga activo. Las tablas dan el inicio y la última instrucción de ese bucle, por sitios de llamada. Un recorrido puede repetir u omitir sitios. Los listados no fijan segundos por imagen. Cada `breakHere()` cede un ciclo, mientras que `WaitForMessage()` espera el mensaje completo, incluidas sus páginas.

Los bucles de menú consultan la opción en la variable 193. SC 88 en 03B5–03BA y SC 89 en 04F6–04FB sortean un valor y ceden mientras esperan. En cambio, la espera del nombre en 07E3–07E4 de SC 88 solo cede. Los dos registros aleatorios conservan 31329B88 y 97565CD3 en 46 visitas a 07E3 al elegir 120, 120 y 123. [La ejecución de las tres conversaciones](activaciones_retratos.py) permite repetirlo. Se corrigió el consumo de un sorteo por ciclo en ese menú.

## Sala 79

[EN](../src/salas/DISK_0002/LE/LF_0079/RO/EN.sc) apaga 837 en 0027. [LS 200](../src/salas/DISK_0002/LE/LF_0079/RO/LS_0200.sc) dibuja 838, 839 y 841 en 0000, 0008 y 0010. Cede una vez después de cada dibujo. [SC 88](../src/salas/DISK_0002/LE/LF_0079/SC_0088.sc) controla 837 por separado.

| Llamada y espera | Punto de la conversación |
| --- | --- |
| 00AB–00B3 | Tras el saludo o al volver por 00A0. Si 837 está activo lo apaga y cede una vez antes de llamar. Luego evalúa los bits 403–405 para decidir entre menú y despedida. |
| 04A9–04B1 | Tras explicar quién manda, antes de ofrecer las preguntas sobre los jefes y el gobernador. Solo si faltan tanto 403 como 404 en 0432–043F. |
| 08FD–0905 | Entre la disculpa por el enfado y la despedida breve. Después pasa a 125A. |
| 0937–093F | Justo después de marcar 403 en 0932, antes del consejo sobre los jefes. |
| 09B2–09BA | Entre ese consejo y la indicación de adónde ir. El salto de 0944 a 09FF evita esta segunda llamada. |
| 0A61–0A69 | Entre la presentación de Marley y la explicación de que las cosas cambiaron. El salto de 0A0E a 0ABF la evita. |
| 0D16–0D1E | Antes del menú sobre el rechazo. También se alcanza al omitir el relato de 0C7A, cuyo salto termina en 0D0F. |
| 0E50–0E58 | Solo al preguntar el nombre del pirata, opción 121 en 0E0E. Tras activar 412 y nombrar a LeChuck se une a la otra pregunta en 0E70. |
| 0EDC–0EE4 | Entre la historia de lo ocurrido y la sugerencia de consultar a Esteban. El salto de 0E70 a 0F6D evita tanto el parpadeo como el segundo gesto de 837. |
| 0FB0–0FB8 | Tras preguntar por el motivo de la visita, antes del menú de 10F3. |
| 121A–1222 | Entre las dos frases de despedida. El salto de 11F6 a 1250 la evita. |
| 1260–1268 | Solo si 837 está apagado en 125A. Precede a la posible frase adicional sobre el grog y al regreso a 28 en 12F6. |

El primer gesto empieza en 064C tras el mensaje de 062A. Se dibuja 837, se cede una vez y llega la risa de 0654. **La expresión sigue durante la primera espera de respuesta** en 07E3–07E4. Al elegir, 07E9 la apaga y 07ED cede antes de procesar la respuesta. Si se defiende el nombre, 0829 vuelve a 069C, sin redibujar 837.

**Comparado y corregido.** El último dibujo del parpadeo, 841, se conserva bajo 837. [La sonda VGA](activaciones_retratos.py) ejecuta 4566 para el fondo, sincroniza los estados con 48FC y recompone los objetos con 4A5A. Los tres menús de la ruta anterior dan exactamente el fondo más 841, más 837 y de nuevo más 841, respectivamente. Sin el último dibujo de los ojos se pierden 82 píxeles de la zona de 64 × 32 en (56, 56). El motor ahora lo conserva desde el primer parpadeo y lo restablece al abrir otra charla. En las salas 81 y 82, las imágenes de reposo 852 y 858 coinciden con todos los píxeles del fondo.

El segundo gesto aparece en 0F4B tras el mensaje de 0EE9. Hay una cesión antes del énfasis de 0F53. La vuelta de 0F74 a 00A0 retira el gesto antes del siguiente parpadeo. Las salidas por enfado y por no revelar el motivo de la visita saltan a 125A desde 092C y 11F0. Pueden tener el parpadeo final sin el de 121A.

## Sala 81

[EN](../src/salas/DISK_0002/LE/LF_0081/RO/EN.sc) apaga 849 en 001A. [LS 200](../src/salas/DISK_0002/LE/LF_0081/RO/LS_0200.sc) comprueba primero si 849 vale 1. En ese caso lo apaga y cede una vez. Si sigue activo LS 201 llama a LS 202. Dibuja 850, 851, 850 y 852 en 0017, 001F, 0027 y 002F, con una cesión tras cada dibujo. [LS 201](../src/salas/DISK_0002/LE/LF_0081/RO/LS_0201.sc) termina inmediatamente. [LS 202](../src/salas/DISK_0002/LE/LF_0081/RO/LS_0202.sc) detiene LS 201 y apaga 897. La retirada de 849 corresponde a otras instrucciones.

| Llamada y espera de [SC 89](../src/salas/DISK_0002/LE/LF_0081/SC_0089.sc) | Punto de la conversación |
| --- | --- |
| 0091–0099 | Al terminar el saludo o volver a la entrevista. Precede a la comprobación de los bits 413, 415, 416 y 414. |
| 0613–061B | Entre la respuesta sobre la diana y el accidente. El salto de 05E7 a 0675 evita esta llamada y se vuelve por 0091. |
| 06F5–06FD | Entre la espera de un trago y el consejo de buscar una jarra. El salto de 0684 a 076D vuelve igualmente por 0091. |
| 0880–0888 | Después de la cena y de apagar 849 explícitamente en 087C, antes de hablar del enamoramiento. |
| 08E0–08E8 | Después del enamoramiento, antes de la réplica de 08ED. |
| 0932–093A | Antes del menú de la muerte. El salto de 081B a 0927 evita los dos anteriores pero conserva el apagado de 849 en 092E y este parpadeo. |
| 0AEE–0AF6 | Después de presentar a LeChuck como pirata temible. Las opciones 120 y 121 de 0A8A–0AA1 pasan por 0ABE. La 122 y la reanudación con 417 activo en 0514 saltan directamente a 0AFB. |
| 0BAC–0BB4 | Después del naufragio y antes de la falsa conclusión. El salto de 0ABE a 0C29 evita ambos parpadeos y el gesto de 0BFD. Las entradas directas a 0AFB no pasan por ese inicio de omisión. |
| 0D76–0D7E | Solo con la opción 121 de 0D42, después de decir que solo LeChuck sabe la respuesta. Las opciones 120 y 122 llegan a 0DBA sin este parpadeo. |

En 0793 se dibuja 849, se inicia LS 201 y se cede una vez antes de la réplica elegida por los bits 407, 404 y 412. El gesto continúa durante la cena de 0820. Tras el mensaje se llama a LS 202 en 0879 y se apaga 849 en 087C. Por ello LS 200 en 0880 no necesita la cesión adicional inicial.

En 0BFD se vuelve a dibujar 849 antes de admitir el error en 0C07. **El gesto puede continuar en el menú y durante el relato del barco fantasma**. La opción 121 lo retira al entrar en LS 200 en 0D76. El relato de 0DBF no vuelve a dibujarlo. En las otras dos ramas puede seguir visible hasta 0E33–0E3A, donde se llama a LS 202, se apaga 849 y se cede antes de la última frase. Si se omite desde 0DBA, el destino 0E81 conserva el apagado de 0E88 y la vuelta a 0091. La despedida de 0E8F conduce al regreso a la sala 28 sin otro parpadeo.

### Qué hace LS 202 con 897

En 000.LFL, 897 empieza en estado cero. Su rectángulo de 48 × 24 está en (192, 56), dentro de la expresión 849, pero tiene dimensiones distintas. OC 897 carece de verbos. Existe una imagen OI 897 en el disco. [La ejecución de SC 89](activaciones_retratos.py) vigila todas las escrituras sobre la entrada de 897 desde 000B hasta 0EA4. Se recorren las nueve parejas de respuestas de los dos submenús, dos variantes del inicio del relato, la reanudación con el bit 417 y tres saltos por Esc en 0820, 0AC3 y 0DBF. En estas 15 rutas 897 sigue a cero. Las dos llamadas de 079A y 0C04 a LS 201 terminan en su primera instrucción. La única escritura observada es el apagado por LS 202, 0002, si SC 89 llega a 0879 o 0E33.

**Control con un estado artificial.** Al encender 897 antes de los dos dibujos de 849, el planificador permite ver cómo LS 202 sí lo apaga. Se repite con Esc durante cada una de las dos frases anteriores a la llamada. Cada salto evita la retirada correspondiente. En [el motor](../game/dialogues/taberna.hpp) la primera imagen posterior a cada espera retira 897. El primer caso coincide con el inicio del parpadeo y el segundo con la cesión previa a la última frase. La prueba nativa comprueba el avance con clic, el paso del tiempo y la omisión de la primera retirada. La expresión visible que se apaga en 087C y 0E36 corresponde a 849.

Para observar el efecto se puede superponer 897 con **F8 → I → 7 → F8** durante una conversación de prueba con Esteban. La sesión se inicia desde **F8 → Mêlée → 3**. El verificador compara los 1.152 píxeles de la capa con DISK02 y los dos saltos de omisión con sus destinos. La superposición de prueba también se retira al cerrar la conversación.

## Sala 82 y anuncio del vendedor

OC 344 de la sala 28 llama a SC 90 en 005E. El retrato se carga en 0009 y cede tres veces en 002F–0031 antes de «Sí.». En 0042 LS 200 empieza sin bloquear la construcción del menú en 0045. Si 853 está activo, lo desactiva y dibuja 855, 856, 855 y 858 con una cesión por cuadro. La otra llamada de 05AA continúa directamente con la vuelta del protagonista a la taberna y carga la sala 28 en 05CD. No hay un bucle de espera de parpadeo como en SC 88 y SC 89.

SC 22 de la sala 10 crea el verbo 62 en 031F con el texto `<PUBLICIDAD>` centrado en (160, 160), tinta 10 e inicialmente apagado. SC 90 presenta dos vías para activar LS 202.

- En la oferta ordinaria espera 30 unidades en 02C4 e inicia LS 202 en 02C8. El guion del rótulo cede dos veces antes de activar el verbo en 0002. [El planificador](ordenes_dos.py) consume seis ciclos con ese retardo y dos más hasta el encendido. La primera aparición se sitúa a 18 + 6 pasos desde el inicio de la espera. Alterna encendido y apagado cada 18 pasos.
- Al saltar desde 0214 se llega a 03DA. En 03DF comprueba si LS 202 ya se está ejecutando. Solo lo inicia en 03E8 si faltaba. La segunda oferta llega a 04F3 por 04EE. En ambas vías, 0535 detiene LS 202, 0537 apaga el verbo 62 y 053B vuelve a 0042.

### Dos pruebas independientes con F8

En la taberna, «Vendedor (modo 4)» permite ensayar los cinco cambios de color de EN 82. Las entradas de destino 1, 6, 8, 9 y 7 reciben, respectivamente, los colores de origen 3, 5, 2, 4 y 3. El motor aplica la tabla de índices del retrato al fondo y a las capas. Esta prueba local afecta únicamente al retrato 82.

Con el retrato del vendedor abierto, «Vendedor (LS 201)» ensaya el bucle de dibujos 857 y 854 en (200, 120). Cada objeto permanece dos cesiones, seis pasos. Los bloques OI coinciden byte a byte tras el identificador y los dos PNG de 48 × 24 contienen exclusivamente 1.152 píxeles de índice cero. La alternancia se comprueba por identificador. [La traza de 71 recorridos del vendedor](publicidad.md) distingue la conversación normal del control en el que se fuerza LS 201. El cierre cancela la prueba.

## Pruebas y alcance

`python research/retratos.py` compara los guiones con DISK02.LEC, los estados con 000.LFL, los gráficos extraídos con los recursos de la aplicación y la configuración del reloj y del rótulo con LF 10.

En [taberna.hpp](../game/dialogues/taberna.hpp), cada cesión del retrato dura tres pasos a 30 Hz por el intervalo de seis unidades de SC 1 en 0760. Los saludos esperan nueve pasos. La secuencia de tres dibujos de Mancomb dura nueve y la de cuatro de Esteban dura doce, más tres si necesita retirar 849. [La sonda de tiempos](taberna_dos.py) mide los ciclos en el planificador original. No mide la frecuencia de refresco de un monitor físico. Durante las pausas bloqueantes el ratón no adelanta imágenes ni se ofrecen respuestas. La cara se conserva mientras el jugador contesta y se reinicia al abrir una conversación. Las entradas EN restablecen 837 y 849 en la versión VGA. El [interruptor global](colores_modo4.md) permite ensayar también las sustituciones de las salas 79 y 81.

[La prueba nativa](../tests/taberna.cpp) coteja los fotogramas del saludo y de varias respuestas con la composición de las capas originales. Recorre las nueve combinaciones de las tres preguntas que llevan a la historia del fantasma y las tres respuestas siguientes. Comprueba también el salto que llega al menú sin dibujar 849. [La prueba de Chromium](../tests/retratos.py) conversa con ambos personajes desde la taberna y compara cada región del gesto con el PNG y su paleta durante más de cuatro segundos.

La [comparación de las salas 79, 81 y 82](fidelidad/taberna.md) cubre los 14 destinos de salto, los cambios de imagen y los diez bucles de espera de opciones. En nueve se consume un sorteo por ciclo mientras se espera. El informe acota qué señales se prepararon al ejecutar cada guion.
