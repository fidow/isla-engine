# Del acantilado al muelle de Mêlée

[Comprobación de la llegada y la retirada del acantilado](fidelidad/finales.md#barco-fantasma-bob-y-herman). La revisión distingue las comparaciones directas de las pruebas de juego y actualiza las estimaciones históricas de esta nota.

Registro iniciado en la versión 0.44.0. Las direcciones son desplazamientos de cada guion del disco 6, LF_0070, salvo cuando se indica otro disco.

## Condiciones de salida

- RO/LS_0204, 08EB y 0B11–0C14. Preguntar por la iglesia activa el bit 441. Si no está activo se restauran las órdenes en 0C04. Si lo está, la variable 278 decide si se reproduce la acción adicional con el traje 101. Ambos caminos convergen en 0BDD.
- En 0BDD, el bit 436 elige el acompañante. Con el bit activo Guybrush camina hasta (87,98) y arranca LS_0205. En caso contrario camina hasta (124,98) y arranca LS_0206. El cambio del bit está en el disco 8, LF_0011/RO/LS_0207, 0031, junto al cambio del objeto 952. [El guardado de Isla](../game/partida.hpp) conserva esta elección mediante `HERMAN`. La ausencia de la marca selecciona la tripulación.
- RO/LS_0205, 0004–07C0. Herman usa el traje 75, color 14. La escena usa LS_0207 local de la sala 70. RO/LS_0206, 0008–046C, reúne a los actores 8, 4 y 5 con los trajes 2, 13 y 25 y llama a LS_0208. Ambas rutas terminan en SC_0128.

## Llegada

SC_0128, 002F–005B, activa el bit 453, fija la variable 276 en 6 y carga la sala 95. Espera al final del sonido de la variable 84 antes de situar a Guybrush en la sala 83, en (80,121). Tras SC_0172 la cámara sigue al protagonista. El comentario de llegada de 005C es común. A partir de 00A2 la segunda frase depende del bit 436.

## Hito 45

La versión 0.45 conecta la rama de LS_0206 con SC_0128. En LS_0206, 00BF inicia LS_0208 en paralelo con las opciones de respuesta. LS_0209 interrumpe esa charla cuando se selecciona una frase. La invitación a Bob se confirma en LS_0208, 0275 o LS_0206, 03A7. El orden de las preguntas condiciona la segunda vía. [La sonda de la tripulación](tiempos_cuevas.py) ejecuta las tres órdenes de aproximación de LS 206 y calcula la marcha desde la puerta 745. Entran Carla en el paso 33, Otis en el 51 y Meathook en el 75. El saludo empieza en el 114. Al salir, la marcha de los dos últimos y la despedida de Otis o la marcha de Bob empiezan tres ciclos después de que se mueva Carla. El corte llega en el ciclo 45 sin Bob y en el 50 con él.

En el disco 1, LF_0010/SC_0001, 04A8 asigna 107 a la variable 84 para la rama de audio usada aquí. Con el [reloj del controlador AD](fidelidad/sonidos.md) de 1.193.182/2.521 Hz, el [tema 107](fidelidad/medidas.md#música) dura **405.037 muestras**, unos 9,185 s. Son 276 pasos de juego. [La prueba del motor](../tests/isla.cpp) compara la cartela de la sala 95 con su fondo completo y comprueba la entrada en el muelle cuando termina la música.

En el disco 2, LF_0083/RO/EN, 003D–0081 limita el inventario a los objetos 497, 783 y 907. En la versión 0.45, la vista del muelle presentaba los dos primeros si estaban disponibles. La cerveza de raíz todavía no se podía obtener en el recorrido de ese hito.

tests/debug.cpp cubre las preguntas en ambos órdenes, esperar al final del saludo, salir sin Bob, omitir la transición, caminar y restaurar el progreso. tests/raiz.py comprueba el trayecto en el navegador, la señal de audio del título y el silencio posterior. El estado del barco y los movimientos de LS 205 y 206 se verifican en la [prueba del rescate](tiempos_cuevas.py). La salida del muelle se cubre en [boda.py](../tests/boda.py).

## Salidas de la sala 83

El disco 2, LF_0083/RO, diferencia las visitas tempranas de la última mediante el bit 453. En la última visita, OC_0862, 0038–003E, ordena caminar hacia 863 y activa LS_0205. El mensaje de la iglesia espera a que la coordenada horizontal supere 5. OC_0863, 0038–0047, ejecuta LS_0204 si 863 conserva la clase 6. En otro caso se entra en la sala 35 por el objeto 458. Con el bit 453 apagado, las salidas iniciales de 862 y 863 devuelven a Guybrush a la sala 33 en (308,132) y (566,132), respectivamente. [El muelle del regreso](../game/cinematics/boda.hpp) trata por separado las dos salidas finales.

LS_0204, 0007, presenta al actor 7 con traje 105 y color 11. En 0086–008D las posiciones son (128,121) y (210,121). Las cuatro opciones aparecen en 00BF, 011A, 016B y 01BC. En 03AC se desactiva la clase 6 de 863. [La partida](../game/partida.hpp) conserva el muelle despejado en el primer campo de `WEDDING` (`pierClear`). [La prueba de depuración](../tests/debug.cpp) recorre las cuatro respuestas, comprueba el despeje y pasa a la calle, donde guarda y restaura el progreso. La prueba no recarga en el instante exacto posterior a cada respuesta.

La [comparación de mensajes](fidelidad/finales.md#mensajes-del-laberinto-y-del-barco) incluye LS 208 en 01D1 y SC 128 en 005C, con la marca de la isla y la colocación de la frase sobre el personaje.

## 0.49.0 · Herman y la tripulación

En la sala 70, LS 205 ofrece dos recorridos según la presencia de Bob. Si está, Herman le ofrece el barco y LS 207 llama al marcharse. La opción 018C anticipa la llamada. En su ausencia se abre el menú 0227 y la explicación del viaje con cuatro respuestas (0326–042D). La pregunta sobre la cabeza se comparte entre ambos menús (bit 444). Las preguntas por el barco y las reglas de rescate consumen las opciones de los bits 443 y 445. La opción 05AE inicia el acuerdo. Los textos rescue y rescueCall proceden de LS 205 y 207, decodificados como CP850 en game/dialogues/playa.json.

El estado RootReturn::withHerman se guarda como HERMAN después de ROOT y del FRUIT opcional. Si falta se conserva la ruta de la tripulación. SC 128 usa 00A7 al llegar. En el disco 3, sala 89, SC 135 03B2 y SC 143 0005–014D cambian el comentario y muestran a los tres compañeros en la sala 27. Se reutilizan las líneas de game/dialogues/desenlace.json.

Las pruebas de tests/debug.cpp cubren llamada manual y automática, las cuatro explicaciones, la llegada, la restauración y la choza. La prueba del epílogo arranca en el corte de Stan con el estado restaurado. Se midieron 74 ciclos de marcha, con las limitaciones señaladas para la interrupción de la conversación. La prueba del epílogo prepara ese estado en depuración. Desde 0.61.94 el primer disparo en la posición 2 de la [cima](cumbre.md) también lo activa durante la partida. La ruta alternativa de [recorrido.cpp](../tests/recorrido.cpp) incluye ese disparo y la comprobación del estado del epílogo.
