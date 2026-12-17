# Duelos del camino y de Carla

## Movimiento

SC 71 de LF 88 asigna el punto y pasa su signo a SC 97. Durante el intercambio, VAR_TIMER_NEXT vale 10. Se usa una duración de cinco pasos del motor a 30 Hz por fotograma y una pausa final de 15 pasos para delay(30). El ajuste temporal exacto sigue pendiente de comparación en DOS.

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

El generador de SC 80 se conserva entre rivales, incluido al guardar y cargar. Los dos valores decimales siguen al contador de práctica en el campo de derrotas. Los guardados sin ellos usan el estado inicial. Desde ese estado y sin otras llamadas, los seis primeros ataques sorteados para Carla son 19, 30, 33, 17, 26 y 28. Es una secuencia de prueba. En DOS las demás escenas también consumen números del generador común. El motor aún no reproduce ese orden global.

### Contraste con el código del motor

Para comprobar también los dos registros de C++ después de cada llamada, ejecuta desde la raíz con un compilador C++20 y el directorio `build` creado. La última orden requiere los originales locales y las dependencias de investigación. El fichero de texto debe guardarse en ASCII.

```sh
c++ -std=c++20 -I. research/contrastar_sorteo.cpp -o build/contrastar_sorteo
./build/contrastar_sorteo > build/sorteos.txt
python research/sorteo_duelos.py build/sorteos.txt
```
