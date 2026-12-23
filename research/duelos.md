# Duelos del camino y de Carla

[Resultados reproducibles y límites de la comparación](fidelidad/duelos.md#viajeros-y-duelos).

## Encuentros en el mapa

La entrada de la sala 85 en 00D8–0110 comprueba el contador de visitas antes de incrementarlo. En el recorrido normal, a partir de la cuarta visita aparece un viajero, o tres tras la clase. Se omiten mientras se sigue al tendero o cuando se han completado las tres pruebas. El motor satura el contador en cuatro, suficiente para distinguir las entradas que tienen viajeros.

LS 202 sortea X entre 0 y 64 e Y entre 0 y 200 y proyecta la posición sobre el camino. Repite si ambas coordenadas están a 20 píxeles o menos de Guybrush. Después elige color, nombre y uno de cuatro destinos (868, 866, 867 y 865). Al llegar se retira, espera de cero a cuatro intervalos de 30 unidades a 60 Hz y una cesión. Vuelve a aparecer en uno de esos cuatro puntos o en 871. Se repite el sorteo de destino si coincide con el origen. El planificador da esperas de 6, 21, 36, 51 o 66 pasos a 30 Hz, contando la cesión. Para evitar bloquear una sala modificada sin posiciones válidas, tras 64 intentos iniciales el actor queda en espera.

SC 111 sortea un rival entre 2 y 7 con hasta veinte intentos para evitar repetir el anterior. Tras el encuentro regresa al mapa y se generan los viajeros de la nueva visita. El seguimiento con clic se mantiene como ayuda de control. El actor seleccionado espera a que se llegue a su posición ajustada al camino.

LS 200 de la sala 49 conserva las preguntas agotadas sobre el habla pirata y los caminos a Roma. El tema de Roma aparece a partir del tercer encuentro hasta elegirlo. Si Guybrush no ha aprendido esgrima, tiene menos de dos doblones y no posee las mentas, puede pedir dinero. En 04FE–0550 el bit 420 permite explicar que necesita comprarlas. El rival responde y OC 497 añade dos doblones al terminar. Sin ese dato se sortea una de cuatro excusas.

Con los guiones extraídos disponibles, `python research/viajeros.py` compara los cuatro nombres y las veinte intervenciones con los textos en español. También verifica los colores, los destinos y las condiciones del préstamo.

### Salida y regreso al mapa

SC 111 cambia a la sala 49 para el encuentro y devuelve al protagonista al mapa en el mismo punto. EX 85 retira a los viajeros, detiene el tema del mapa y limpia el rótulo de la variable 354. La vuelta vuelve a ejecutar la entrada de la sala. El nombre aparece tras dos cesiones y se conserva 63 pasos si el cursor no señala otro destino. El sufijo `/N` de `/R` conserva entre 1 y 63 pasos. `/C` registra la fase de SC 24. Las partidas sin `/C` reanudan el ciclo sin gastar tiradas al cargar.

### Continuación de la partida

El sufijo opcional `/R` del campo de temas del instructor guarda visitas, encuentros, último rival y la pregunta sobre el habla. En el mapa también guarda cada espera, nombre, color, posición, orientación, reloj y lista de puntos restantes. [El lector](../game/viajeros.hpp) comprueba los límites antes de aplicar los datos. Una carga con este sufijo no consume sorteos. Las partidas anteriores sin ese estado vuelven a generar los viajeros en la siguiente entrada al mapa o al cargar en él. Si ya hubo clase, se supone alcanzado el umbral de visitas.

## Movimiento

SC 71 de LF 88 asigna el punto y pasa su signo a SC 97. Durante el intercambio, VAR_TIMER_NEXT vale 10. Cada ciclo ocupa cinco pasos del motor a 30 Hz. El [ensayo con el planificador](reloj_guiones.md) comprueba seis ciclos de sonido y uno de espera si el padre se ejecuta primero. La última pose queda fija hasta el intercambio siguiente. Al terminar el punto, delay(30) mantiene el ritmo de combate cuatro ciclos más, equivalentes a 20 pasos.

* SC 98 combina dos acciones por traje. En un punto normal ambos caminan con la acción 2 y superponen sus espadas. SC 85 desplaza a los dos actores ocho píxeles tras el primer ciclo y otros ocho tras el cuarto, según el signo del punto.
* SC 1 de LF 10 inicia Var 279 en 3. SC 97, 007C–0114, añade esa cantidad de intercambios si es mayor que uno y la reduce hasta uno. Cada intercambio adicional puede invertir los papeles. Después se ejecuta la variante 7 con el ganador como atacante.
* El punto decisivo solo usa la variante 8 y no desplaza a los actores. El atacante conserva las acciones 6 y 16 y el perdedor 7 y 13. Cada paso de SC 98 solicita un sonido de 38 a 41.
* El contador se anota tras las derrotas, separado por dos puntos, cuando ya ha bajado a 2 o 1. Los registros anteriores sin sufijo se leen con el valor inicial 3 porque no contienen el número de puntos disputados.

## Diálogo y cierre

SC 72 y 86 eligen los textos que SC 82 y 83 depositan en las cadenas 24 y 25. El motor consulta directamente las tablas editables de game/duelos.json. Desde la raíz del proyecto, ejecutar `python research/contrastar_duelos.py` contrasta el orden y texto con los guiones originales de investigación. El juego y su compilación prescinden de esos archivos.

La respuesta 20 de SC 76 repite el ataque sin puntuar. SC 112 detiene los guiones de elección y libera la cadena 29. En el motor las elecciones son temporales. Contest impide elegir una vez resuelto el duelo, commit registra el resultado una vez y Encounter vuelve al mapa. Un encuentro nuevo sustituye al anterior.

## El ataque 33 de Carla

Se puede aprender la frase y reutilizarla contra otro pirata. Al enfrentarse a Carla no hay réplica ganadora para ella. Pedir que la repita conserva el turno y rendirse termina el combate. Esas dos opciones no cuentan como respuestas acertadas.

En la copia analizada, el opcode 27h lleva a 091EEh. Su suboperación 5 solicita seis bytes de cabecera más la longitud. El bucle 09380h–0939Bh escribe un cero por cada byte de datos. Las operaciones de escritura y lectura en 092C9h y 092FAh usan el mismo desplazamiento de seis bytes. Estas direcciones son posiciones dentro de la imagen descomprimida, antes de reubicarla.

SC 87 crea 200 bytes en la cadena 29. Los dos bucles escriben en posiciones 3, 6, …, 48 y 51, 54, …, 96. SC 84 empieza en el triple del número de ataque y consulta tres bytes. Para 33 obtiene tres ceros en 99, 100 y 101. SC 78 solo permite ganar con una réplica del 1 al 16. El nombre histórico `unresolvedMaster` se conserva en el JSON por compatibilidad con el editor.

## Sorteo del ataque

SC 80 calcula 17 + getRandomNr(16) para Carla. El opcode 16h remite desde 07FDCh a 00E64h. Los registros de 32 bits parten de A943DE35h y 37A9ED27h en 00E4Ah. Se desplazan 8 y 13 veces respectivamente, realimentando el bit bajo con la diferencia binaria entre los bits 29 y 30. La suma de las palabras bajas se trunca a 16 bits. Se multiplica por el máximo más uno y se conserva la mitad alta. El resultado incluye el máximo.

La prueba opcional `python research/sorteo_duelos.py` requiere la copia de referencia, Capstone y Unicorn. Aísla el bucle de borrado y las rutinas aritméticas en memoria local. Verifica los límites de la escritura con bytes centinela y contrasta 512 sorteos con el cálculo independiente. REA identificó la imagen sin cabecera, pero su proveedor no admitió la lectura de instrucciones. Se utilizó Capstone en modo x86 de 16 bits. La prueba no inicia DOS ni forma parte del motor o los paquetes.

SC 80, 97 y 98 comparten el generador del registro de duelos. Este se conserva entre rivales, incluido al guardar y cargar. Los dos valores decimales siguen al contador de práctica en el campo de derrotas. Los guardados sin ellos usan el estado inicial. Desde ese estado y sin otras llamadas, los seis primeros ataques sorteados para Carla son 19, 30, 33, 17, 26 y 28. Es una secuencia de prueba. En DOS las demás escenas también consumen números del generador común. El motor aún no reproduce ese orden global.

### Elección, contraataque y rendición

SC 76 y 77 consumen una tirada de dos valores en 001E al presentar opciones y tras cada ciclo de espera sin elección. Los verbos 109 y 110 vuelven a 0003 después de desplazar la lista una fila. El motor calcula un ciclo como tres pasos a 30 Hz a partir de las seis unidades de SC 1. La lista se abre al terminar la intervención y se vuelve a sortear solo si el desplazamiento cambia la primera fila. Consultar las opciones y dibujar la pantalla no avanza el generador.

SC 79 distingue tres casos. Ante un ataque de 1 a 16 sortea de 0 a 10 y compara con la habilidad del rival. Si falla, sortea una de tres respuestas genéricas. Ante un ataque de 17 a 33 protesta y asigna −1 en 01D1. SC 81 salta de 0011 a 0035 y concede el punto al jugador. Ante un insulto genérico de 34 a 36 se elige una de cuatro burlas y se pierde el punto. La rendición en el ataque 37 o la respuesta 21 termina el duelo antes de evaluar el contraataque.

SC 71 activa el bit 506 al perder por puntos. La primera vez usa una frase fija y a partir de entonces se sortea una de cinco, también al enfrentarse a Carla. Rendirse incrementa el total de derrotas sin activar ese bit. El guardado distingue el caso en que solo hubo rendiciones mediante un `~` después del número de derrotas. Las partidas anteriores con derrotas carecen de ese dato y se interpretan como si ya hubiera ocurrido una derrota por puntos.

SC 14 conserva dos cesiones después de la locución. El motor mantiene el sorteo de las listas mientras el jugador habla y durante esos dos ciclos. La sonda conjunta de SC 14 con SC 76, SC 77 y LS 200 reproduce doce elecciones.

### Orden de los sorteos de cada punto

Con el modo de diagnóstico desactivado, SC 97 sortea el primer ataque en 004E. Cada llamada a SC 98 consume la elección de pose cuando corresponde y seis sorteos independientes de sonido en 020D–026F. Solo después se eligen la orientación en 0093 y el ataque en 00A8 o 00D5 del intercambio siguiente. La variante 3 y el golpe definitivo 8 no sortean pose. La variante 7 sí elige una de dos.

El motor prepara los intercambios al asignar el punto. Cada uno conserva los seis índices de sonido, que se solicitan al mezclador a intervalos de cinco pasos. Saltar la animación deja el generador en el mismo estado que reproducirla entera. La preparación anticipada supone que ningún otro guion consume este generador durante el intercambio.

Desde el estado inicial, con tres intercambios adicionales y un punto ordinario a favor del jugador, la prueba de investigación llama a la rutina de sorteo original. Se obtienen las variantes 2, 3, 3, 5 y 7. El segundo y el cuarto intercambio invierten los papeles. Después de los treinta sonidos, los registros valen 2836606473 y 3554616778. La prueba de pueblo contrasta esos registros, las cinco parejas de poses y el sonido de cada paso con el mezclador vacío.

Con los sorteos de cada punto intercalados, `tests/carla.py` verifica dos partidas de prueba en Chromium. La prueba detiene el reloj del navegador durante la elección para que solo cuenten la apertura y los desplazamientos efectivos. Desde el inicio de la secuencia obtiene 19, 30, 21, 20 y 25. Desde el estado posterior a dos sorteos obtiene 33, 28, 21, 17, 20 y 22. En la segunda se pierde el primer punto. Ambas comprueban las frases aprendidas, la recompensa y los registros finales guardados contra la rutina original.

Los viajeros y sus conversaciones comparten el generador de esgrima. La clase y la [transición del muelle](efecto_muelle.md) comparten estos registros desde 0.62.98. Las partidas anteriores conservan el estado guardado de los duelos. No se pueden recuperar las llamadas de la clase anteriores al guardado.

### Contraste con el código del motor

Para comprobar también los dos registros de C++ después de cada llamada, ejecuta desde la raíz con un compilador C++20 y el directorio `build` creado. La última orden requiere los originales locales y las dependencias de investigación. El fichero de texto debe guardarse en ASCII.

```sh
c++ -std=c++20 -I. research/contrastar_sorteo.cpp -o build/contrastar_sorteo
./build/contrastar_sorteo > build/sorteos.txt
python research/sorteo_duelos.py build/sorteos.txt
```
