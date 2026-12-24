# Callejón de Mêlée · sala 32

Fuentes del disco 3 de la copia local. En LF_0034/RO, OC_0441 entra por 433 antes del regreso de la parte IV. El acceso posterior conserva la respuesta sobre la iglesia. LS_0203 llama al jugador cuando está a menos de 150 unidades. En la [prueba de posición y reloj](fidelidad/pueblo.md#callejón-y-cárcel) se midieron la distancia a 441, las llamadas de 57 y 93 pasos en tres vistas y la espera de 93 a 243 pasos. Las siete frases usan la fuente 2 y el centro de la cámara en la expresión de 001D. Se reinicia al cambiar de sala.

En LF_0032/RO, EN 000D–001A arranca LS_0200 si los bits 453 y 481 están libres. LS_0200 0002 marca el encuentro antes de mover a Guybrush. La primera parte avanza por 100, 150 y 200 en Y 134. El sheriff usa el traje 23 y el color 12. La primera anulación sitúa al sheriff en 150 y a Guybrush en 200. Las opciones 017A, 01DD y 0235 tienen respuestas distintas en 02C8, 02FD y 0313. La segunda ronda, 0370, 03CA y 042F, converge en 04A7. La salida termina con la frase de 0621. Se han contrastado los destinos, el tiempo de las pausas y tramos de marcha y giro del sheriff. El informe separa estas medidas de la sincronización de toda la secuencia.

OC_0433 devuelve al jugador por 441 de la sala 34. OC_0434 y OC_0953 contienen las observaciones del póster y del cartel. No se ofrece el objeto 935 de la secuencia de LeChuck durante la exploración. El marcador opcional ALLEY conserva el encuentro al guardar. Las partidas anteriores no contienen ese marcador. Se reconocen también el encuentro de la mansión y la [visita del sheriff a la cárcel](carcel.md). Despedirse antes de que llegue a la cárcel deja libre el bit 481.

Los textos son editables en game/dialogues/callejon.json. La prueba tests/pueblo.cpp recorre las respuestas y la segunda entrada. tests/callejon.py parte de una posición en la calle principal y usa el navegador para entrar, conversar, guardar, cargar, salir y regresar.

[Mediciones y pruebas de regresión de esta escena](fidelidad/pueblo.md#callejón-y-cárcel).
