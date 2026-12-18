# Reloj de los guiones de Mêlée

Ejecutar `python -B research/reloj_guiones.py` desde la raíz con los discos y el ejecutable en MONKEY. Esta prueba opcional requiere Unicorn y las dependencias de análisis. El juego usa únicamente [ScriptClock](../engine/core/script_clock.hpp) en C++.

## Del reloj al guion

Los desplazamientos son hexadecimales en la imagen descomprimida. Los controladores en 11467, 11BC4 y 1380C programan el divisor 5041. Las interrupciones incrementan DS:2ED0 en 114B1, 11C39 y 1389C. AdLib usa 2521 en 129B6 y divide por dos en 12D47 antes de incrementar el mismo contador en 12D56. Con una base de 1 193 182 Hz y cuatro incrementos por unidad se obtienen unas 59,17 unidades por segundo. El motor las aproxima a 60 para convertirlas en pasos de 30 Hz.

En 003E8 se divide el contador entre cuatro y en 003FA se compara con DS:7756, la variable 19. SC 1 asigna 6 en 0760. SC 97 conserva ese valor en una variable local, pone 10 en 0005 y lo restaura en 014E. En 00400 se reinicia el contador. El motor limita a 15 el decremento que pasa a 0713C y después llama al planificador en 0046C.

El manejador 080BC de la orden 2E lee tres bytes y pone la tarea en espera. Entre 07155 y 07163 se resta el tiempo transcurrido de un contador de 32 bits. Solo un resultado negativo cambia el estado de 1 a 2. Con intervalos uniformes, una pausa de N unidades necesita la parte entera de N dividida por el intervalo, más un ciclo.

| Guion | Pausa | Intervalo | Ciclos | Pasos a 30 Hz |
| --- | ---: | ---: | ---: | ---: |
| SC 62 en 0046 | 120 | 6 | 21 | 63 |
| SC 97 en 014A | 30 | 10 | 4 | 20 |

## Dos tareas de esgrima

La [prueba](reloj_guiones.py) prepara los fragmentos de SC 97 en 0140 y SC 98 en 020D. Sustituye la búsqueda del recurso en 065B8 por la dirección del guion ya cargado y registra el sonido en 0813F sin acceder a una tarjeta. Se ejecutan las instrucciones originales del planificador, los dos guiones, el bucle de consulta de SC 97, el final de SC 98 y la espera de SC 97. El reloj recibe intervalos exactos sin avance rápido. Las poses y el inicio de la llamada están fuera del ensayo.

El planificador de 0649C avanza por las ranuras en orden ascendente. Los sonidos aparecen en los ciclos 0 a 5. En el ciclo 6, SC 98 termina en 0273. Con SC 97 en la ranura 1 y SC 98 en la 2, el padre ya ha consultado al hijo cuando este termina. Entra en la pausa en el ciclo 7. Al invertir las ranuras entra en la pausa en el ciclo 6. El motor usa el primer caso, coherente con la asignación del primer hueco libre desde 06CA4 si no se ha liberado antes una ranura inferior. Los casos con otra distribución quedan pendientes de comprobar durante una partida completa.

## SC 62 en el muelle

Tras la pausa inicial, el sheriff habla, gira a la derecha y espera dos ciclos antes de explicar sus planes. Gira a la izquierda y espera otro ciclo antes de continuar. Tras la despedida espera cinco ciclos. El lanzamiento del sheriff comienza cuatro ciclos antes que el del protagonista. Pasan otros 25 ciclos hasta la última frase. El sheriff camina hasta (345, 121) antes de entrar en la sala 42. Escape durante la amenaza pasa al lanzamiento y durante este o la despedida pasa al agua. La duración de cada texto y la velocidad de los actores aún necesitan contraste visual.
