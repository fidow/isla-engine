# Comparación de la partida VGA

El [piloto del original](../captura_vga.py) toma capturas al jugar mediante teclado y ratón. El [recorrido instrumentado de Isla](../recorrido_vga.md) registra las órdenes de las partidas funcionales y las reproduce en una instancia nueva. El [comparador](../comparar_vga.py) empareja estados previos a órdenes equivalentes. El número de clics puede variar entre juegos.

## Repetición

Seguir la [preparación de la copia local](partidas-vga.md) y compilar `build/registro/traza.exe` según [las instrucciones del recorrido](../recorrido_vga.md#grabar-en-isla). En la raíz del proyecto ejecutar

```powershell
python -B -X utf8 research/captura_vga.py --estados
python -B -X utf8 research/recorrido_vga.py build/registro/traza.exe --ruta herman --medir
python -B -X utf8 research/comparar_vga.py build/partidas/inicio build/recorrido-vga/herman-COM-continua.jsonl build/registro/rgb build/registro/inicio --extraer build/registro/traza.exe --exigir bar regreso opcion1 caida
```

Abrir `build/registro/inicio/contraste.html` localmente. Cada fila contiene la captura RGB de la copia, la de Isla y la máscara de píxeles desiguales en naranja. Los filtros permiten descartar los dos bits inferiores de cada componente y mostrar solo las diferencias de estado o de imagen. La opción `--solo-csv` evita generar las imágenes incrustadas en HTML. El CSV conserva los SHA-256 de los 192.000 bytes RGB de cada fotograma. Las capturas, los archivos de estado y el informe con imágenes quedan en el equipo.

El formato de `--marcas archivo.txt` tiene una línea por captura. Se escribe el nombre sin extensión, la ubicación de Isla, el número de aparición de la orden en esa ubicación desde 1, y una tecla o las coordenadas del clic. Se puede añadir `right` al final para el botón derecho. Una marca ausente o repetida y una traza desordenada detienen la comparación. La comprobación `--exigir` falla si falta alguno de los estados indicados o difieren sus seis campos.

## D030 y D038

[Antes, 1.3.3](inicio-1.3.3.csv) y [después, 1.3.8](inicio-1.3.8.csv). Se usaron las mismas 33 capturas del original. Se comparan sala, X, Y, cámara, orientación e identificadores de las primeras seis entradas del inventario. Los índices visibles no garantizan la misma disposición en pantalla ni la igualdad de los objetos fuera de la vista. Los campos coinciden en 28 y 32 marcas respectivamente.

| Marca | Original | Isla 1.3.3 | Isla 1.3.8 |
|---|---|---|---|
| Entrada al bar | 66, 126 | 67, 125 | 66, 126 |
| Salida de cocina | 592, 126 | 593, 127 | 592, 126 |
| Primera pregunta del circo | dirección 0 | dirección 2 | dirección 0 |
| Fin de la caída | 317, 122 | 318, 122 | 317, 122 |
| Vuelta al mapa | dirección 0 | dirección 1 | dirección 1 |

La orden de LS 207 apunta a (318, 122). La proyección entera al suelo deja a Guybrush en (317, 122). La primera elección lo mantiene a la izquierda. Se verifican ambos casos en [la prueba de circo](../../tests/ruta_circo.hpp). La última orientación sigue abierta hasta comprobar el instante de retorno al mapa.

En estas dos versiones no hay fotogramas RGB completos iguales. En el primer muelle cambian 43.614 píxeles de escena en RGB y 24 tras aplicar la máscara de seis bits. Se cuentan el puntero, los textos y los elementos animados. La suma de cambios no indica cuántos errores hay. El vídeo arranca antes de la partida y los guiones automáticos introducen esperas distintas en los dos juegos. Las columnas de segundos son lecturas acumuladas de muestras de audio a la frecuencia observada y pasos a 30 Hz respectivamente. No permiten inferir por sí solas la velocidad de una acción.

## D019, D027 y D028

[La prueba de la tienda](../auditoria_comercio_ventas.py) entra con la tienda atendida, pulsa sobre el tendero antes del saludo, toma ambos artículos y trata de salir con deuda. En la copia aparecen saludo, orden, pregunta y menú con desfases de 56, 163, 198 y 329 cuadros de vídeo en esta ejecución. Las compras dejan 378, 303 y 203 doblones. El tendero ofrece el menú de nuevo después de cada pago. Con la misma semilla justo antes del sorteo se reproducen cinco despedidas, con una o dos páginas, y los dos registros resultantes.

El [programa de contraste](../auditoria_comercio_ventas.cpp) verifica la colocación y el color a seis bits de 1.280, 1.003 y 692 píxeles en los tres menús y de 639 en el resaltado sin puntero. Los componentes de la paleta interna aún difieren hasta dos unidades de la captura. El sorteo aislado y la intervención en el saludo no cierran la sincronización de todos los guiones simultáneos de R113.

## D026

En los [cuatro menús de duelo](../recorrido_vga.md#prueba-directa-de-los-menús-de-esgrima) se comprobaron 152 acciones físicas y diez paneles de 320 × 56. Se usa la lista de opciones de cada partida. Q, A y las flechas desplazan la lista. Las teclas 7 y 8 no eligen frases de otra página. Se comparan selección y desplazamiento, incluido el área inactiva fuera del texto.

## D029 y D038 en 1.3.10

La [medición de color](../auditoria_dac.py) lee las 42 capturas RGB del arranque hasta el mapa del circo. Las intensidades observadas cubren los 64 niveles del convertidor VGA. El [control de presentación](../auditoria_dac.cpp) recorre las 256 entradas de cada canal, conserva el alfa y comprueba que la textura no modifica la memoria de composición. Los 64 niveles de referencia se guardan en [el control de color de las pruebas web](../../tests/color_vga.py). Se comparan los colores de salida con los valores que deben tener en el navegador, sin tocar las paletas almacenadas en los recursos.

[El acceso al mapa](ampliacion-duelos.md) ya devuelve (132, 87) y la dirección 0. En [el tercer cotejo](inicio-1.3.10.csv) coinciden los seis campos en las 33 marcas. Las diferencias RGB por zona dan los mismos recuentos con y sin recorte a seis bits en los 33 pares. En el primer muelle quedan 24 píxeles de escena y 83 de interfaz. Al volver del circo quedan 24 y 0. Las dos zonas incluyen el cursor del original. Los recuentos de animaciones sin igualar la fase se mantienen visibles en el informe. Ninguna de estas medidas por sí sola cierra toda una sala.

```powershell
cl /nologo /std:c++20 /utf-8 /EHsc /I. research/auditoria_dac.cpp /Fobuild/dac.obj /Febuild/dac.exe /link /STACK:8388608
python -B research/auditoria_dac.py build/partidas/inicio build/dac.exe
python -B research/recorrido_vga_mapa.py build/mapa-vga.json build/partidas/inicio --motor build/isla-windows-x64/Release/prueba_isla.exe
```
