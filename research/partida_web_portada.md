# R73 · El prólogo completo en la salida VGA

**Corregida la permanencia de la octava cartela.** En SC 149, la orden
04C9 usa `keepText`. En 055A se imprime un espacio y en 056A se espera
al controlador. El texto sigue en la página y en la salida de vídeo
hasta que 058E lo sustituye. El [motor](../game/cinematics/prologo.hpp)
retiraba el rótulo durante los pasos 1.438 a 1.443. Se mantiene la imagen
en esos seis pasos sin mover el comienzo de la novena orden.

En una ejecución de la copia en el perfil de 2.750 ciclos, el PC guardado
era 056A en la lectura 5.035. Las 4.288 posiciones en que se distingue
el texto del fondo seguían dibujadas a la vez en la página y en pantalla.
El siguiente rótulo comenzó a componerse en la lectura 5.036. La huella
de los 320 × 56 píxeles inferiores fue `1260d7c1`. La [regresión
nativa](../tests/isla.cpp) comprueba esa huella en cada paso del intervalo.

## Imagen completa

[El registro de la copia](partida_web_portada.py) y [el dibujo de
Isla](partida_web_portada.cpp) comparan los 320 × 200 píxeles RGB tras
la conversión del DAC. La referencia incluye el fondo, sus máscaras,
los personajes, la animación y el texto simultáneamente.

| Estado de la sala 10 | Ciclos | Imágenes idénticas |
|---|---:|---:|
| Entrada en negro | 1 | 1 |
| Logotipo fijo | 21 | 21 |
| Barrido de los destellos, LS 204 | 48 | 48 |
| Isla y primeras cartelas | 86 | 86 |
| Título 113, nubes y cartelas restantes | 442 | 442 |
| **Total** | **598** | **598** |

Se toma la última lectura de cada valor de VAR 11. El logotipo
está visible al final del ciclo. La vista de la isla se muestrea dos
refrescos después para que termine el barrido de vídeo. Son dos desfases
fijos según la cámara. No se busca una imagen parecida. El registro
guarda la posición del guion, el reloj, las órdenes de dibujo, la huella
SHA-256 de cada fotograma y sus diferencias.

**Alcance.** En la composición se usa el avance de las nubes indicado
por la X del actor 8, el estado del objeto 113 y el punto alcanzado en
SC 149. El paso de los destellos se cuenta desde la llamada de LS 204.
En la quinta cartela se toma la variante elegida en la copia. La
coincidencia de la imagen a igual fase no acredita que las dos máquinas
lleguen a ella en el mismo milisegundo. [La comprobación nominal del
reloj](reloj_prologo.py) sigue dando los 17 intervalos, el final en el
paso 2.752 y 71.986 píxeles de los 19 textos. [La medición de audio](auditoria_sonido_rutas.md#r73)
documenta las diferencias de reloj en la ejecución completa.

## Reproducción

```powershell
cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /I. /Ibuild research/partida_web_portada.cpp /Fobuild/partida_web_portada.obj /Febuild/partida_web_portada.exe /link /STACK:33554432
python -B -X utf8 research/partida_web_portada.py --motor build/partida_web_portada.exe
```

La sonda arranca la copia local con [el controlador](partida_vga.py) y
escribe `build/partida_web_portada/portada.json`. [La entrada al
mirador](partida_web_inicio.md) se comprueba por separado.
