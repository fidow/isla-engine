# L38 · Regreso al mirador y conversación libre

**Corregidos los gestos y las pausas de LS 202.** [La sonda de partida
completa](partida_web_vigia.py) compara el área de juego de 320 × 144
con [la ejecución de Isla](partida_web_vigia.cpp). Las posiciones,
los dos rumbos y el hablante se comprueban además de los colores. La
hoguera se inicia en la fase registrada al comenzar cada tramo y sigue
su ciclo de cuatro dibujos.

| Recorrido | Muestras | Coinciden al ritmo nominal | Coinciden al alinear el reloj |
|---|---:|---:|---:|
| Regreso por el mapa hasta (242,134) | 42 | 42 | 42 |
| Regreso desde el muelle hasta (244,106) | 42 | 42 | 42 |
| Clic derecho sobre el vigía y llegada a (154,106) | 55 | 55 | 55 |
| Primeras opciones 1, 2, 3 y 4 | 580 | 580 | 580 |
| Tras 1, las cinco opciones de identidad | 490 | 448 | 490 |
| Tras 1 y 3, las cuatro opciones con el vigía girado | 441 | 395 | 441 |
| Tras 1 y 4, las cuatro opciones de ocupación | 348 | 348 | 348 |
| **Total** | **1.998** | **1.910** | **1.998** |

Los tres primeros tramos coinciden por la página VGA, sin el cursor.
En las 17 conversaciones se aparca el cursor bajo el escenario y las
1.859 vistas coinciden por la salida física. La página puede estar a
medio pintar al cambiar la variable 11. Se registra también la salida
tres refrescos después y se exige una lectura íntegra coincidente.

## Cambios verificados

- En la primera lista y mientras habla Guybrush, el vigía sigue
  mirando a la izquierda. Antes se giraba al abrir el menú, con
  376 píxeles distintos entre (93,65) y (119,90).
- Tras una opción elegida se esperan tres ciclos antes de la respuesta.
  Entre mensajes hay un ciclo de silencio. Dos páginas consecutivas
  del mismo mensaje siguen sin pausa. La boca avanza una imagen por
  ciclo, reiniciándose al cambiar de página o rumbo.
- El vigía se gira de frente al pedir ayuda y a la derecha al oír
  que Guybrush está ahí. Cuando explica su oficio mira al mar y
  vuelve al rumbo previo. El giro de derecha a izquierda pasa por
  una imagen de frente, también al despedirse.
- La pregunta sobre su vista contiene una orden FF 08 y cuatro
  caracteres @ invisibles. En la ruta 1, 4, 2 se midieron 288
  unidades de demora inicial para esta pregunta. El motor usa
  el recuento 76 del reloj y sigue mostrando los 72 caracteres
  visibles. A la velocidad predeterminada dura 48 ciclos, antes 46.

El [diálogo](../game/dialogues/vigia.hpp) conserva los intervalos
y el [dibujo](../game/rooms/costa.hpp) activa el gesto en el momento
correspondiente. La [prueba nativa](../tests/costa.cpp) incluye
`lookoutDialogueClock`, además del apellido y la moneda que se sortean
después de la espera.

## Límite del tiempo nominal

Las rutas 1, 4 y 1, 3, 3 incluyen un mensaje largo sobre el oficio
de vigía. DS:5978 comienza en 339 unidades. El primer ciclo consume
nueve y los demás seis. El contador llega a cero al cabo de 56 ciclos
en la copia, frente a los 57 del reloj nominal. La sonda conserva la
diferencia sin alinear y adelanta un único ciclo de comparación cuando
el reloj medido ha cruzado el umbral nominal del mensaje. Se conserva
la fase de la hoguera. La decisión se toma con los contadores antes
de leer el color. No se simula el coste de CPU de una máquina concreta
en el juego. La medida cubre las 17 rutas indicadas, sin extender el
resultado a las visitas posteriores al secuestro o a otros diálogos.

## Reproducción

Con la copia, el núcleo y los recursos locales preparados, desde una
consola de desarrollo de Visual Studio. Si se conservan los estados
`mapa` y `muelle` se puede pasar su directorio y omitir el primer paso.

```powershell
python -B -X utf8 research/partida_completa_vga.py --ruta herman --orden MCO --recargas --estados --hasta mapa --salida build/partidas/vigia
cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /I. /Ibuild research/partida_web_vigia.cpp /Fobuild/partida_web_vigia.obj /Febuild/partida_web_vigia.exe /link /STACK:33554432
python -B -X utf8 research/partida_web_vigia.py --motor build/partida_web_vigia.exe --estados build/partidas/vigia
```

El informe local `build/partida_web_vigia/vigia.json` guarda cada lectura,
las diferencias, el ajuste, el reloj, el tiempo de mensaje y las poses.
