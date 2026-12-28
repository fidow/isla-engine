# Regreso al poblado · conversación sobre el favor

Véanse las [mediciones y limitaciones de esta revisión](fidelidad/isla.md#poblado).

La [sonda de entregas](entregas_isla.py) comprueba [las dos respuestas al devolver la llave en LS 203 y su guardado](fidelidad/isla.md#entregas-y-respuestas-de-inventario).

Situación anterior en 0.51.0. En game/cinematics/aldea.hpp, VillageVisit::interact atiende el grupo 972 cuando key está activo y guide no lo está. Hablar solo muestra la primera página de villageFavor. Dar usa las primeras quince de villageGuide y marca guide. Hablar abre la conversación. La entrega de la cabeza exige completar el favor y entregar el folleto.

El disco 8, LF_0025/RO/LS_0213.sc, es el guion de referencia. El inicio 0007–0191 ofrece pedir algo (0063) o declinar (00B4). La siguiente lista 01AC–0336 permite buscar a alguien, hablar del barco, pedir dinero o despedirse. El bit 436 elige la variante de barco, que ya se representa con home.withHerman. Las respuestas 038D y 043F consumen el tema del barco (508). La de 04D4 consume el de dinero (509). El texto 0515 vuelve al menú. La respuesta 0552 continúa la búsqueda.

En 0DE4–0DEE la decisión de buscar la raíz se ofrece con 510 y 511 activos y 513 libre. El guion guarda 512 en 0ECC, 511 en 0F1B y 513 en 12CF. Las cuatro preguntas de 107E–118E y las cuatro de 13EC–14F6 pertenecen a menús distintos. En 189C se inicia LS 215. 

## Implementación en 0.52.0

VillageFavor guarda ocho indicadores. En orden de menor a mayor peso representan los bits 508, 509, 510, 511, 512, 513, 519 y 540. FAVOR es opcional entre GIFT y PLAZA. Si falta, se parte de cero. Se rechazan estados incompatibles, por ejemplo una promesa sin conocer la pócima y las cuevas. Los menús calculan de nuevo sus índices visibles al retirar opciones. La cola de diálogo conserva las pausas de cada intervención.

LS 200 en 00A7–00D0 distingue el regreso desde el norte de la vuelta desde la choza. LS 214 mueve a los tres actores y a Guybrush antes de iniciar LS 213. LS 217 recoloca al grupo si ya existe la promesa. OC 310, 0035 y 0042, permite preguntar o mirar. LS 216 usa el bit 540 para abreviar la segunda insistencia. La primera ofrenda usa 972. Al volver, el grupo se selecciona con el objeto 310, que admite tanto Dar como Hablar a. [Áreas y clases medidas en la copia original](fidelidad/comercio.md#órdenes-del-inventario-y-sugerencias-del-cursor).

En 0.52.0, accepted y guide controlaban el encuentro. Los gestos se alternaban a intervalos fijos y era posible hablar de nuevo sin salir. Desde entonces se activó la pérdida del barco con el lanzamiento en el ángulo 2.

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

## Entrada y despedida en 0.61.8

LS 214 desplaza la cámara hasta el centro X 400. En el motor equivale al borde izquierdo X 240. Los actores 5, 4 y 3 llegan desde X 230, 205 y 180 hasta X 380, 355 y 330. El traje 9 usa las poses de marcha 12, 7 y 2.

Al declinar la primera oferta o despedirse en el menú de peticiones, LS 213 converge en 18B3. Los tres se dirigen a (0, 141). Guybrush gira a la izquierda cuando el actor 5 pasa a su izquierda. Cuando el actor 4 baja de X 160, los tres abandonan la sala. El motor bloquea la interacción y el guardado durante esa marcha. Después de la retirada, la llave por sí sola ya no activa el grupo. La siguiente entrada por el norte reabre la oferta y mantiene las preguntas consumidas. Si ya existe la promesa, LS 217 mantiene al grupo disponible para hablar o entregar el folleto.

LS 215 empieza por el actor 3 y elige una duración de dos a cinco segundos. Después sortea uno de los tres actores, con posibilidad de repetición. Se cotejaron 1.200 ciclos del generador compartido, 156 muestras de retirada y 99 de la entrega. Los cambios de paleta de los trajes durante los fundidos carecen de captura sincronizada.

## Entrega del navegante en 0.61.9

SC 101 de la sala 25 recibe el folleto II (860). En 0108 Guybrush se acerca al actor 5 y en 0116 cambia al traje 92. El primer plano usa la sala 86, los pares de imágenes 873–877 y 878–882 y los desplazamientos de mirada de LS 200 y 201. Durante la explicación del collar, una elección aleatoria de 2 se sustituye por 0. Después la mirada vuelve a 2. El dibujo se comparte con la inspección y la negociación del collar.

Las quince primeras páginas son comunes. En 03BB y 03C0 el juego omite las seis últimas si ya se visitó el pasillo (bit 450, EN de sala 65 en 004E) o se preguntó por la entrada (bit 512). Si falta esa pista, el grupo se detiene durante la marcha y responde. Después de la retirada, 04FD y 0504 conceden los objetos 311 y 312. El motor representa ambos mediante la posesión de la cabeza y el estado del collar. El folleto deja de estar disponible durante la escena y el inventario se actualiza al terminar. No se guarda a mitad del intercambio.

La marca opcional HALL tras HEAD recuerda una visita sin llegar hasta las setas. En partidas antiguas se puede inferir la visita al estar en la sala 65 o si ya se vieron las setas. No se puede deducir una visita anterior que no dejó ninguna de esas dos señales. La partida conserva el formato 23.

En 0.61.9 la tecla Esc terminaba el intercambio en una sola acción. El original distingue varios tramos de salto. Los tramos se prueban en verificar-favor.py. Véase [el primer plano](fidelidad/finales.md) para los tiempos de mirada.

## Saltos por tramos en 0.61.10

El guion SC 101 delimita tres tramos. En 0013 el salto lleva a 0172. Guybrush aún debe acercarse al actor 5 y levantar la cabeza con el traje 92 y la pose 18. Las pulsaciones adicionales durante esa recuperación no cancelan la marcha. Al llegar al primer plano empieza el segundo tramo en 019B. Saltar a 024F vuelve a la aldea y conserva las instrucciones. El tercer tramo comienza en 0254 y llega hasta 04B0. Al saltarlo queda la marcha de los tres personajes. Los objetos se incorporan al final de la retirada, fuera de los tres tramos.

La cámara se centra antes de la oferta. Al terminar la explicación del collar, [SC 101 en 0204](verificar-favor.py) ordena una espera de 120 unidades. El [planificador de la copia VGA](fidelidad/isla.md#cómo-repetirlo) reanuda el guion cuando el contador baja de cero. A seis unidades por ciclo son 21 ciclos, es decir, **63 pasos a 30 Hz**. [La entrega en Isla](../game/cinematics/entrega.hpp) usa ese intervalo. El inventario oculta el folleto desde el inicio de la entrega y el guardado queda bloqueado hasta que termina.

El [contraste del poblado](fidelidad/isla.md#poblado) registra tres pasos para iniciar el alzado, doce para la pose siguiente y nueve para la vuelta. Los tres habitantes emprenden la retirada a intervalos de seis pasos. Se cotejaron 156 muestras de retirada y 99 de SC 101 con el centro de la cámara en X=400 y sin demoras de lectura. El guion ordena la transición entre fondos. La sonda no observa la luminancia durante la carga, por lo que queda sin confirmar la intensidad de los fundidos.

Las pruebas de C++ recorren las dos variantes completas y los saltos con y sin pista, incluidos Esc durante la explicación y las pulsaciones repetidas. Las pruebas web de favor y laberinto comprueban que aún se ve el primer plano al saltar la oferta, que se vuelve al poblado desde el retrato y que la cabeza se puede usar después.
