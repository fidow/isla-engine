# R29 · Leer y caminar en la calle baja

**Corregidos el texto durante la marcha, el vendedor y la salida del
transeúnte.** [La sonda de la copia](partida_web_calle.py) pulsa Mirar,
selecciona la espada o la pala y manda caminar a (319,131) mientras
Guybrush habla. [El motor](partida_web_calle.cpp) recibe las mismas
órdenes. Los tres puntos de partida se alcanzan a pie desde el mapa.

| Cámara inicial | Objeto | Ciclos | Páginas idénticas | Primer movimiento y cámara | Última posición y cámara |
|---:|---|---:|---:|---|---|
| 0 | Espada | 33 | 33 | (242,130), 0 | (319,131), 152 |
| 0 | Pala | 33 | 33 | (242,130), 0 | (319,131), 152 |
| 72 | Espada | 33 | 33 | (322,130), 80 | (391,131), 160 |
| 72 | Pala | 32 | 32 | (322,130), 80 | (391,131), 160 |
| 152 | Espada | 78 | 77 | (322,130), 152 | (467,131), 160 |
| 152 | Pala | 77 | 76 | (322,130), 152 | (467,131), 160 |

**Cómo se mide.** Se guarda la última lectura previa al avance del reloj
en DS:7746. Cada ciclo se compara la página completa de 320 × 144 en la
paleta VGA con los seis bits efectivos de cada canal. También se comprueban
cámara, posición, orientación, hablante, puertas 453 y 452 y presencia,
posición y orientación del actor 5. El número de muestras puede variar
un ciclo por el momento de recepción del clic. La tabla corresponde a
una ejecución con 286 lecturas, 284 páginas idénticas y 286 estados
coincidentes. Quedan fuera la mochila y la interfaz inferior.

La descripción no bloquea la marcha. Desaparece al desplazarse la cámara.
Al arrancar con cámara 0, se conserva en (242,130) y se retira en (250,130).
Con cámara 72 desaparece ya al dar el primer paso frente al vendedor.
El vendedor sigue la acción 2 del traje en trece fases. La banda de
piratas no deja los tres puntos grises de una acción de reposo adicional.
Las [pruebas de costa](../tests/costa.cpp) conservan las huellas de
ambos casos con una fase inicial fija.

**Transeúnte.** En el recorrido con cámara 152, SC 47 elige al actor 5.
El motor parte del retardo y los dos registros de azar leídos al inicio
y reproduce el consumo de SC 156 hasta la llamada. Resultan el trayecto
453 → 452, variante 3, camisa 11, pantalón 3 y pelo 16. Al cerrar la
puerta LS 208 ordena andar en el mismo ciclo. La orientación de espaldas
se conserva al aparecer y pasa por izquierda antes de mirar de frente.
El caminante llega a (234,88) un ciclo antes de abrir el destino. La
[prueba del trayecto y la restauración](../tests/pueblo.cpp) reproduce
cada fase, incluida la orientación que toma la siguiente aparición. El
campo opcional `H` de `TRAFFIC R` guarda las cinco orientaciones cuando
alguna difiere de la anterior predeterminada de frente. La lectura de
partidas sin ese campo mantiene la orientación inicial anterior.

**Trayecto ya iniciado.** Se repitieron los seis casos desde la partida
H-CMO continua. En esta ruta el actor 5 lleva doce ciclos de su recorrido
455 → 452 cuando empieza la medida central. SC 47 ya está esperando al
actor 6. Para cada LS 208 activo la sonda retrocede hasta el ciclo previo
a su sorteo, parte de sus dos registros y su orientación y reproduce los
ciclos transcurridos. Así se recupera la variante 0 sin escoger un traje
o fotograma por el color. En una pasada se obtuvieron 288 estados y 288
páginas idénticas. En una segunda fueron 287 de 287. En ambas se cotejaron
78 ciclos centrales con la espada y 78 con la pala.

**Límite visual reproducible.** En ambos recorridos del centro, la copia
pinta el pie en la segunda franja de ocho columnas de su página interna
al pasar por (160,88). Tres puntos en (8,86), (9,86) y (8,87) no llegan
a la salida de vídeo. Un ciclo después, en (162,88), esos puntos aún
siguen en memoria y continúan ausentes de la salida. El motor dibuja el
pie completo en la primera postura y lo retira en la segunda. Así difiere
tres píxeles de la salida en el primer ciclo y tres de la página en el
siguiente. La sonda conserva ambas diferencias. Para esta comparación
de vídeo usa las dos primeras franjas, lejos del cursor. No se imita la
pérdida temporal de esos píxeles en el refresco parcial de la copia.

**Alcance del reloj.** La sonda inicializa desde la primera lectura la
edad del mensaje, el instante de la orden, las fases del vendedor, de la
rata y del grupo, las ventanas, la orientación del actor y el estado de
SC 47. Los siguientes ciclos los calcula el motor. Esta medida no acredita
que los registros de azar coincidan desde el inicio de toda la partida
ni que la duración en una máquina concreta sea exacta al milisegundo.

## Reproducción

Con el estado local `fin_tesoro_mapa` se puede omitir el primer comando y
usar su directorio en el último.

```powershell
python -B -X utf8 research/partida_completa_vga.py --ruta herman --orden MCO --recargas --estados --hasta fin_tesoro_mapa --salida build/partidas/calle
cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /I. /Ibuild research/partida_web_calle.cpp /Fobuild/partida_web_calle.obj /Febuild/partida_web_calle.exe /link /STACK:33554432
python -B -X utf8 research/partida_web_calle.py --motor build/partida_web_calle.exe --estados build/partidas/calle
```

Para repetir la partida con un peatón en marcha se cambia `--orden MCO`
por `--orden CMO`, se omite `--recargas` y se vuelve a pasar en `--estados`
el directorio generado.

El informe local `build/partida_web_calle_vga/calle.json` contiene las
fases iniciales, los relojes, las dos huellas, poses, posiciones, puertas
y las diferencias de página y vídeo por ciclo.
