# Regreso al poblado · conversación sobre el favor

Situación anterior en 0.51.0. En game/cinematics/aldea.hpp, VillageVisit::interact atiende el grupo 972 cuando key está activo y guide no lo está. Hablar solo muestra la primera página de villageFavor. Dar usa las primeras quince de villageGuide y marca guide. Queda reconstruir la conversación sin conceder automáticamente la cabeza por hablar.

El disco 8, LF_0025/RO/LS_0213.sc, es el guion de referencia. El inicio 0007–0191 ofrece pedir algo (0063) o declinar (00B4). La siguiente lista 01AC–0336 permite buscar a alguien, hablar del barco, pedir dinero o despedirse. El bit 436 elige la variante de barco, que ya se representa con home.withHerman. Las respuestas 038D y 043F consumen el tema del barco (508). La de 04D4 consume el de dinero (509). El texto 0515 vuelve al menú. La respuesta 0552 continúa la búsqueda.

En 0DE4–0DEE la decisión de buscar la raíz se ofrece con 510 y 511 activos y 513 libre. El guion guarda 512 en 0ECC, 511 en 0F1B y 513 en 12CF. Las cuatro preguntas de 107E–118E y las cuatro de 13EC–14F6 pertenecen a menús distintos. En 189C se inicia LS 215. 

## Implementación en 0.52.0

VillageFavor guarda ocho indicadores. En orden de menor a mayor peso representan los bits 508, 509, 510, 511, 512, 513, 519 y 540. FAVOR es opcional entre GIFT y PLAZA. Si falta, se parte de cero. Se rechazan estados incompatibles, por ejemplo una promesa sin conocer la pócima y las cuevas. Los menús calculan de nuevo sus índices visibles al retirar opciones. La cola de diálogo conserva las pausas de cada intervención.

LS 200 en 00A7–00D0 distingue el regreso desde el norte de la vuelta desde la choza. LS 214 mueve a los tres actores y a Guybrush antes de iniciar LS 213. LS 217 recoloca al grupo si ya existe la promesa. OC 310, 0035 y 0042, permite preguntar o mirar. LS 216 usa el bit 540 para abreviar la segunda insistencia. La interacción mantiene el identificador interno 972 que ya se usaba para el grupo.

En la reconstrucción, accepted y guide controlan el encuentro. Los gestos se alternan a intervalos fijos en lugar del sorteo de LS 215. La retirada de 18B3 no está animada y con la llave se puede hablar de nuevo sin salir. Falta contrastar tiempos, cámara y posiciones. La variante de pérdida del barco usa home.withHerman, aún sin el evento que la active en el recorrido normal.

tests/debug.cpp cubre ambos órdenes, las cuatro respuestas finales, los dos barcos posibles, la despedida, las dos insistencias y la compatibilidad de guardados. tests/favor.py reproduce en Chromium el inicio táctil, consume barco y dinero, sigue por las cuevas y comprueba la entrega después de recargar.

## Contraste adicional

`research/verificar-favor.py` compara 105 páginas, incluidas 28 opciones, con los textos del disco. Normaliza CP850, el control 0F y los puntos suspensivos. `research/retorno-poblado.py` empieza en Herman, recibe la llave, sale por la jungla, entra desde el norte, rechaza la ayuda y vuelve por el mismo camino. Compara los dos menús capturados. Ambas pruebas pasaron en 0.52.0.

## Recorrido automático de preguntas

El programa research/grafo-favor.cpp recorre en profundidad el diálogo C++ desde ambas variantes del barco. Cada nodo distingue la variante, el tema y la memoria. Comprueba los textos elegidos, la presencia de respuesta, la conservación de los hechos, la ausencia de bucles y la posibilidad de avanzar con las teclas 1 a 4. En 0.52.0 recorre 186 estados y 428 transiciones, con 28 opciones y 20 combinaciones finales de memoria. El recorrido termina al cerrar la conversación y no mide la duración de la animación.

Desde la raíz, después de generar recursos.hpp, se puede ejecutar en Linux con estos comandos.

    c++ -std=c++20 -I. -Ibuild/isla-web research/grafo-favor.cpp -o /tmp/grafo-favor
    /tmp/grafo-favor

## Ramas editables en 0.54.0

El selector por casos se sustituyó por una tabla generada en la compilación. Se mantienen los índices de los siete temas iniciales y Fin. Los menús añadidos empiezan en 8. El bit 256 selecciona la variante del barco solo durante la conversación. La partida conserva el mismo formato y el bit 128 sigue reservado para la insistencia posterior.

La validación de tools/ramas.py cuenta los estados de menú, excluye Fin y añade las aperturas tras una despedida con memoria parcial. research/grafo-favor.cpp cuenta los estados terminales también y arranca con la memoria vacía en cada variante. No son el mismo recuento. tests/editor_ramas.py genera una rama condicional en una copia y revisa sus constantes y textos en la tabla C++.
