# Efectos AdLib de la edición DOS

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

## Alcance

Se cotejaron 19.079 actualizaciones. Los efectos 4, 15, 26, 27, 30, 32, 36, 48 y 66 seguían activos tras 1.200 actualizaciones, unos 10,14 segundos. Para los otros 61 se observó el fin de todas las voces.

| Efecto | Actualizaciones hasta el fin | Tiempo nominal |
|---|---:|---:|
| 10 | 612 | 5.172,23 ms |
| 12 | 36 | 304,25 ms |
| 21 | 22 | 185,93 ms |

Los dos canales del 10 comienzan en 187 y bajan a 186 tras la primera modulación. El tono del 12 sube de 118 a 254 en ocho pasos y cae a cero en el siguiente. En el [cruce real](postes.md#animación-y-sonidos), el guion detiene el efecto 10 antes de su fin natural.

La prueba de Windows mide también el número de muestras producidas hasta que dejan de estar activos los efectos 10, 12 y 21. La coincidencia de las órdenes no demuestra equivalencia de la forma de onda, latencia, mezcla con música o prioridad entre efectos simultáneos. La aplicación genera su propia señal FM.
