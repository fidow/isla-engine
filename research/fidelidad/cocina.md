# Cocina, barril y jarras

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
