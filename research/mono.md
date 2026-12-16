# Encuentro del mono en la parte III

La referencia de los bloques es [el inventario](cobertura.csv). Las rutas de esta tabla son relativas a la carpeta RO de cada sala. El motor usa [mono.hpp](../game/cinematics/mono.hpp) y [playa.hpp](../game/cinematics/playa.hpp), sin leer los listados durante el juego.

| Sala | Bloques | Comportamiento recuperado | Diferencias conocidas |
|---|---|---|---|
| 2 | LS 200, 202 | El mono camina en torno a (151,126), con desplazamientos aleatorios de −2 a 2 en cada eje y una espera de 40 a 70 unidades del guion. | El motor usa una semilla propia y esperas de 20 a 35 pasos. |
| 2 | LS 203, 201 | Pulsar en el mono o en el personaje a menos de cuatro unidades del mono inicia la visita. Se conserva el punto de entrada y se camina hacia (89,101). | Se amplía la zona de clic del mono para facilitar la interacción con ratón y pantalla táctil. |
| 21 | EN, LS 200, 201 | El mono aparece en (214,106). Alterna paseos, pausas y subida desde (73,103). El guion cambia el traje 6 por el 74, espera seis pasos, sube de 0 a 40 en incrementos de cuatro, baja y espera cuatro pasos. | La variante visual del claro cambia al entrar. No se guarda la fase de animación. |
| 21 | LS 202, 203, 204 | La fruta admitida corresponde a los objetos 273, 274, 275, 298 y 299. El guion incrementa la variable 144 y usa las poses 9 y 10. Otro regalo provoca una negativa. Mientras trepa hay una respuesta distinta. | Se conserva por separado la recogida de 273 y se agrupan las otras cuatro unidades, disponibles por depuración. Las esperas del listado son 4, 3, 6 y 21 instrucciones de espera, más una al iniciar el seguimiento. La versión 0.30.0 pasaba al seguimiento en el paso 33. La 0.31.0 completa las esperas y pasa al seguimiento en el paso 35. Falta contrastar los instantes de cambio en ejecución. |
| 21 | LS 205 | Al mirar, la respuesta cambia en dos y cinco entregas. | Los textos se editan en [playa.json](../game/dialogues/playa.json). |
| 21 | OC 279, OC 280, EX | Ambas salidas restauran el punto del mapa y colocan al mono tres unidades a la izquierda. | Se proyecta a la zona transitable más cercana si el punto cae fuera. |
| 21 | SC 43 | Tras comer se acerca al personaje. Con las cinco entregas permanece cerca al volver al mapa. | Se han conectado el claro y el mapa sur. Queda el seguimiento entre las demás salas y la distancia exacta del juego original. |

Las [pruebas nativas](../tests/debug.cpp) validan los estados. Las [pruebas de navegador](../tests/debug.py) usan el juego compilado y comparan los cambios visibles en el inventario y los diálogos. Las dos usan la entrega de fruta adicional del menú de depuración. No demuestran que se pueda conseguir toda la fruta durante la aventura.
