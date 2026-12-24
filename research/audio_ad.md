# Efectos AdLib de la edición DOS

La [verificación de fidelidad](fidelidad/sonidos.md) reúne la medición de las 20 partituras, las [duraciones y niveles de los 70 efectos](fidelidad/medidas.md) y el [índice de llamadas](fidelidad/eventos.csv). Distingue las escrituras originales de los puertos de la señal sintetizada en Isla Engine.

La [medición del tema 115](fidelidad/sonidos.md#tema-115-en-la-receta) enlaza el final del efecto 28 con el inicio de la música de la receta. La [misma sonda](musica_receta.py) distingue las órdenes de inicio y parada de la cocina, la plaza, el pasillo, el acantilado y la cubierta fantasma.

La [sonda](audio_ad.py) extrae cada bloque AD a partir del índice 0N y ejecuta el controlador descomprimido en memoria. Requiere la copia local y Unicorn. El [motor](../engine/audio/effects.hpp) trabaja con recursos editables y no necesita esa copia.

Desde la raíz, tras compilar las pruebas de Windows, ejecutar

```powershell
python -B research/controlador_ad.py
python -B tests/efectos.py
python -B research/audio_ad.py build/isla-windows-x64/Release/prueba_efectos.exe
```

Sin argumento, el último comando muestra las voces de los efectos 10 y 12. La comparación presupone los 70 JSON sin editar y en el mismo orden que el banco generado. Cada efecto se inicia por separado con el estado inicial del controlador.

## Medición

- En 12B52 se inicia un recurso precargado y se elige el grupo de tres voces. La tabla de punteros está en 197B:656C. El controlador utiliza DS = 1920h. La sonda reduce a una iteración los retardos de acceso al puerto, sin cambiar el número de interrupciones inyectadas.
- En 131BC se cuentan cuatro interrupciones por actualización. El divisor 2521 del reloj de 1.193.182 Hz da unos 8,45 ms por actualización. Las escrituras en 388h seleccionan el registro y las de 389h llevan su valor. El tiempo es nominal y parte del inicio del contador.
- Se cotejan el estado de cada voz, los registros A0 y B0 del canal, los tres bits de realimentación, ambos niveles de seis bits y los dos multiplicadores. También se comprueba si durante ese paso se escribió B0 con el bit de activación. Los tiempos de ataque y caída y las formas de onda de los operadores no se deducen de este cotejo.
- El estado 1 lee órdenes, incluido el fin de voz. El 2 procesa dos controles de modulación. Cuando termina un control, el siguiente paso vuelve a leer órdenes. La última actualización de la curva y el fin de la voz ocupan pasos distintos.

En 134A7 se convierte el valor de cuatro bits mediante una tabla de múltiplos de 1111h. El destino es la mitad alta del producto por el límite del parámetro. Así, la intensidad máxima de una rampa de volumen termina en 62 y el tono máximo en 254. La interpolación por cociente y resto de 135E4 y 1364B se expresa en C++ como una división entera de la distancia acumulada. Al repetir, el valor de partida procede del parche inicial cuando su byte es distinto de cero. En los demás casos se lee el registro actual.

Las pausas variables usan el estado inicial 1 de 1920:0170. En 1377E se desplaza a la derecha y, si salió un uno, se aplica XOR con B8h. Se multiplica por la duración, se divide entre 256 y se suma uno. El estado se comparte entre voces. Es independiente del generador de los puzles.

## Último byte del instrumento

[La misma sonda](audio_ad.py) registra las direcciones de lectura del controlador en la copia de cada bloque AD. En las 19.079 actualizaciones se recorrieron los 125 instrumentos de las 112 voces. En cada orden de 15 bytes se leyeron los desplazamientos 0 a 13. El 14 valía cero en los 125 casos y nunca se leyó. El [importador reversible](efectos.py) conserva ese byte como `extra` para poder reconstruir los recursos. La medición solo cubre los 70 efectos de esta edición y la ventana de hasta 1.200 actualizaciones por efecto.

## Alcance

Se cotejaron 19.079 actualizaciones. Los efectos 4, 15, 26, 27, 30, 32, 36, 48 y 66 seguían activos tras 1.200 actualizaciones, unos 10,14 segundos. Para los otros 61 se observó el fin de todas las voces.

| Efecto | Actualizaciones hasta el fin | Tiempo nominal |
|---|---:|---:|
| 10 | 612 | 5.172,23 ms |
| 12 | 36 | 304,25 ms |
| 21 | 22 | 185,93 ms |

Los dos canales del 10 comienzan en 187 y bajan a 186 tras la primera modulación. El tono del 12 sube de 118 a 254 en ocho pasos y cae a cero en el siguiente. En el [cruce real](postes.md#animación-y-sonidos), el guion detiene el efecto 10 antes de su fin natural.

La prueba de Windows mide también el número de muestras producidas hasta que dejan de estar activos los efectos 10, 12 y 21. La [prueba de prioridad](#prioridad-y-reloj-compartido) contrasta por separado las órdenes simultáneas y las peticiones durante la música. La aplicación genera su propia señal FM. Sin una grabación sincronizada de la tarjeta quedan fuera del contraste la forma de onda, la mezcla analógica y la latencia.

## Prioridad y reloj compartido

Ejecutar `python -B research/mezcla_ad.py build/isla-windows-x64/Release/prueba_efectos.exe` con los datos originales. La sonda precarga cada recurso en una dirección diferente de memoria y sigue la llamada desde 12AFD, incluida la detección del tipo de recurso. La parada entra por 12C31. El estado de las nueve voces se lee en 1920:0176 y la identidad de cada recurso en 1920:01CE.

Se pide el primer efecto, se ejecutan cinco interrupciones y se pide el segundo. El contador de 1920:0172 vale tres al terminar estas órdenes. Se consulta qué recursos siguen activos, se detiene por su identificador el primero y se vuelve a consultar el segundo. El programa C++ repite las parejas dejando transcurrir 500 muestras a 44.100 Hz antes de la segunda orden. Se comparan la aceptación, los dos estados activos y la supervivencia del segundo tras detener el primero.

| Resultado de la segunda orden | Casos |
|---|---:|
| Otro grupo, se mantienen ambos | 882 |
| Misma prioridad o mayor, reemplaza otro recurso | 2.422 |
| Prioridad menor, se conserva el primero | 1.526 |
| Mismo recurso, vuelve a esperar el primer pulso | 70 |

12B84 compara las prioridades solo si alguna de las tres voces del grupo está ocupada. Los archivos de esta edición usan los grupos 0 y 1. Los tres grupos del controlador comparten un divisor, incluso al reemplazar un recurso. La prueba nativa mide la retirada del efecto 12 en siete posiciones del reloj mientras continúa el 36. También compara durante 44.100 muestras la suma de dos ejecuciones independientes de los efectos 10 y 36 con la reproducción conjunta. Se incorpora el 36 en la muestra 500 y se corta el 10 en la 12.000.

### Música

En 12B25 el primer byte de datos tras la cabecera de prioridad y grupo distingue una partitura por el valor 80h. Al iniciar música, 12B3F llama a 12CCC, que limpia las voces de efecto. Mientras la palabra en 1920:0000 es distinta de cero, 12B52 rechaza los efectos y 12DE2 dirige las interrupciones a la rama musical. La sonda de DOS cruza cada una de las 20 partituras con cada uno de los 70 efectos. Comprueba el corte, el rechazo mientras suena la música y la aceptación de una orden nueva después de pararla.

En C++ la selección ocurre al preparar el bloque de salida. Se comparan 16 bloques de 512 muestras de música con y sin solicitudes del efecto 10 y se verifica que al cortar la música no quede ningún efecto pendiente. Una orden nueva vuelve a sonar. La prueba no compara las muestras contra una tarjeta real. La consulta de estado entre una solicitud y la generación del bloque, la fase durante el silencio sin dispositivo activo y la latencia de la cola SDL pueden diferir de DOS. Las duraciones de la tabla anterior parten de un reloj recién inicializado.
