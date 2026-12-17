# La transición del primer plano al muelle

En la sala 83, EN 0023 elige 8081 en el orden de los bytes del listado (80 para la próxima entrada y 81 para la salida). EX contiene 5C 03 81 81 00. El cambio a 81 llega cuando el motor ya ha elegido la entrada. En cambio, al caer al agua, SC 62 ejecuta 5C 03 81 81 en 024A antes del cambio de cámara y evita el efecto.

## Orden de ejecución

Las direcciones son desplazamientos hexadecimales de la imagen DOS descomprimida, salvo las variables de DS. Se pueden comprobar con `python -B research/efecto_muelle.py` y la copia original.

1. En 08DD6 el intérprete procesa 5C. El subcomando 03 lee una palabra. Si es distinta de cero, 08DF2 guarda AL en DS:4E16 y AH en DS:1F9B. Con cero solicita el efecto ya seleccionado.
2. En 02CB2 se consulta 1F9B para la salida de 0E62A. La rama 81 refresca la imagen tras limpiar el área de trabajo. En 02CC0 se copia 4E16 a 4F73 antes de llamar en 02D37 a 03766, donde se resuelve la salida de la sala.
3. Tras la entrada de 02DD2, 02DD5 marca 4FAF. En 00523 se comprueba esta marca y en 0052A se usa 4F73 para la entrada de 0E5EC. Tanto cero como 81 omiten el barrido. El valor 80 selecciona 0EAFE.

## Barrido por bloques

En 0EB05 se sortean 40 posiciones de inicio entre 0 y 49. En 0EB28 se numeran 50 filas y en 0EB41 se intercambia cada fila con otra elegida en todo el intervalo. Las 40 columnas comparten la misma tabla. En cada una de las 50 pasadas, cada columna consume una fila y avanza su posición circular incluso cuando la fila queda fuera de la vista. El dibujo de 0EEC6 corresponde a bloques de 8 × 4 píxeles.

`engine/graphics/room_reveal.hpp` cubre en negro los bloques pendientes sobre la nueva escena. En el muelle solo afecta a las primeras 144 líneas. La opción de reducir destellos permite ver la escena de inmediato. Se usa una instancia local de ScriptRandom para que la transición no altere los sorteos de los puzles. La secuencia exacta de una partida DOS puede diferir. El ritmo de cinco pasadas por actualización es provisional. El efecto no bloquea la interacción ni se guarda en la partida.

La prueba nativa contrasta las primeras filas y el límite inferior. La prueba web compara una franja de 200 bloques con el fondo de la sala 33 durante y después del cambio. Quedan por contrastar la duración con capturas DOS y los otros efectos de entrada, entre ellos el de LS 200.
