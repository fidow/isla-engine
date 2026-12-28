# Cocina, barril y jarras

[Puerta, cacerola y trayecto del cocinero](cierre-taberna.md#r59) · [grog, vertido y gaviota](cierre-taberna.md#r200) · [interacción con el fuego](cierre-mar.md#r69).

## Relojes de los guiones 65, 201 y 215

**Discrepancias corregidas y cubiertas por pruebas.** La [sonda de la cocina](../cocina_dos.py) entrega el código de los discos a la rutina de espera y al planificador de la copia de referencia. Se omiten las órdenes visuales de los cambios de jarra. Se conserva la aritmética original sobre la variable 232, incluido el último descuento que puede dejar un número negativo antes de la cesión. Se lee la variable al comienzo de cada cesión del bucle. Las demás fases se identifican por el paso por las instrucciones 002F, 0083, 009C y 00B3. Los instantes se cuentan desde el inicio de SC 65, después de verter.

| Sala | Pérdida por ciclo | Empieza a fundirse | Casi deshecha | Chatarra | Desaparece |
| --- | ---: | ---: | ---: | ---: | ---: |
| 41, 28 y 31 | 1 | 51 | 551 | 602 | 653 |
| 33 | 2 | 51 | 301 | 352 | 403 |
| 35 | 3 | 51 | 218 | 269 | 320 |
| 34 | 5 | 51 | 151 | 202 | 253 |

Un ciclo a velocidad normal equivale a tres pasos de Isla Engine. La referencia ejecuta cada espera de 300 en 51 ciclos y descuenta una vez por ciclo. La implementación anterior esperaba 150 pasos y descontaba en cada paso. La comparación de [Mugs](../../game/puzzles/grog.hpp) con las seis ejecuciones dio **2.935 muestras coincidentes** de fase y contador. La cuenta de los tramos de espera se deriva del siguiente cambio de fase observado. Se puede repetir con la ruta del ejecutable nativo de prueba.

```powershell
python -B research/cocina_dos.py build/isla-windows-x64/Release/prueba_grog.exe
```

[La prueba de jarras](../../tests/grog.cpp) guarda y restaura cada paso, cambia de sala a mitad de ciclo y trasvasa en ambos sentidos. La marca opcional `@WEAR65` conserva la deducción elegida al entrar en el ciclo y los pasos que faltan. En los guardados antiguos sin marca, la primera actualización inicia un ciclo con la resistencia que conserva la partida. Es una prueba funcional. No se comparan formatos de guardado de ambos juegos.

LS 215 tarda once ciclos entre 000D y 0011. LS 201 tarda uno, dos, tres, cuatro o cinco ciclos entre 0018 y 001B para los valores de entrada 0, 6, 12, 18 o 24. [La prueba de la cocina](../../tests/pueblo.cpp) verifica los 33 pasos del vertido, las cinco pausas posibles, los efectos y la pérdida del jarrón. La sonda fija cada valor tras el sorteo. El orden de esas cinco pausas en una partida anterior depende del estado del generador y de las llamadas previas. No se dispone de una traza desde el arranque que lo reproduzca.

## Posturas del barril y del vuelo

**Comparado y coincidente.** Los operandos de LS 215 en 0005 y 0016 ordenan las acciones 11 y 3. Con el traje 1, D80A selecciona la acción y DAA6 entrega las celdas que se van a dibujar. La prueba de pueblo comprueba que al terminar los 33 pasos se quita la pose 11 y no hay una orden de marcha. Así el actor vuelve a la acción 3. Son 52 composiciones coincidentes al probar las cuatro orientaciones durante once ciclos de vertido y dos de reposo. Durante el vertido se usa la celda 40, 41 o 42 y al regresar se recuperan las parejas de celdas 0 y 1, 2 y 3 o 4 y 5. El ensayo aísla la pose de la boca al hablar.

**Discrepancias corregidas y cubiertas por pruebas.** [La sonda de la gaviota](../vuelo_gaviota.py) ejecuta el planificador y los guiones anidados LS 206 a 212 de la sala 41. Las instrucciones sobre el actor 7 se trasladan a un actor de prueba con las clases 150 y 149 de LS 204, a escala 255. En cada ciclo se ejecutan las rutinas de marcha y selección de celdas. La entrada de LS 205 y las diez variantes de los vuelos dan **784 muestras coincidentes** entre el original y el [motor](../../game/rooms/cocina.hpp). Se contrasta la posición, la elevación, la orientación, la acción, la celda del traje 31, el instante de las llamadas al efecto 70 y la disponibilidad del pescado.

| Valor al saltar | Se bloquea la recogida | LS 206 consulta el dueño | Velocidad al salir | Último ciclo con el pescado retirado |
| ---: | ---: | ---: | --- | ---: |
| 0 | 10 | 11 | 8, 2 | 64 |
| 1 | 15 | 22 | 4, 3 | 83 |
| 2 | 39 | 46 | 4, 4 | 107 |
| 3 | 61 | 68 | 5, 5 | 125 |
| 4 | 83 | 90 | 5, 5 | 147 |

El primer ciclo de LS 206 es el cero. Se corrigieron la entrada de once ciclos, los giros y las fracciones de cada desplazamiento, la posición de dibujo respecto a los pies, la cesión entre los guiones hijo y padre, la conservación de la velocidad al salir y la animación de siete celdas de la pose 7. Las cifras se refieren al vuelo. La prueba no mide la latencia entre el clic físico y el inicio de LS 206.

```powershell
$bin = 'build/isla-windows-x64/Release'
python -B research/cocina_dos.py "$bin/prueba_grog.exe" "$bin/prueba_pueblo.exe"
python -B research/vuelo_gaviota.py "$bin/prueba_pueblo.exe"
python -B tests/gaviota.py
```

[El recorrido web](../../tests/gaviota.py) prueba el orden 0, 1, 2, 3, 4, 2, las recargas, el pescado retirado y el aviso al pisar el tablón de nuevo. En los guardados posteriores a la recogida se conserva el objeto. Si se carga durante la salida del ave, la partida se restablece con el ave ausente. El vuelo de despedida es transitorio. El inventario y el bloqueo del tablón se comprueban de nuevo después de restaurar.
