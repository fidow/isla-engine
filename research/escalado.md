# Escalado de los trajes

La sonda de [escalado](escalado.py) usa la edición española descomprimida en memoria. Desde la raíz, ejecuta `python -B research/escalado.py build/isla-windows-x64/Release/prueba_escalado.exe` después de la compilación nativa. El ensayo requiere los originales, Unicorn, Capstone y Pillow. La prueba `escalado` de CTest funciona sin archivos DOS y usa solo la celda sintética.

## Posición y muestreo

B8D1 calcula la coordenada horizontal del personaje en pantalla descontando la cámara. DB27–DB45 selecciona el reflejo si la orientación es 0 y el bit alto de CO+7 está desactivado. Los trajes 47 y 107 mantienen su orientación. DDFC–DE47 aplica los [desplazamientos entre capas](postes.md#desplazamientos-entre-capas).

La tabla de DS:1052 tiene 256 entradas. En la mitad superior, el umbral es el índice relativo con sus ocho bits en orden inverso. En la inferior, la entrada cero vale 255 y las demás recorren los índices 191–128, 223–192, 239–224, 247–240, 251–248, 253–252 y 254 antes de invertir los bits. El motor calcula la tabla al compilar.

DE7B–E028 mide la distancia del origen de la celda al pie. La fase inicial es 128 menos la distancia absoluta de cada eje, salvo en horizontal con reflejo, donde se suma. Se cuentan tantas entradas como unidades de distancia y se conservan las que tienen umbral estrictamente menor que la escala. El signo del desplazamiento se aplica al resultado. Con escala 255 se usa la distancia completa. La primera columna reflejada empieza en el pie menos el desplazamiento horizontal.

En 14860 el dibujante sin máscara recorre la imagen por columnas. Omite las filas cuyo umbral no pasa la prueba. En horizontal pinta la columna actual antes de decidir si avanza. Pueden coincidir varias columnas en un destino. Los píxeles transparentes conservan el color previo. La máscara se consulta en el destino. El editor replica esta secuencia en `rasterPose`.

## Alcance del cotejo

Se omite el registro de rectángulos modificados en E4C6. Se mantienen la selección de la rutina de dibujo, la descompresión por columnas y las escrituras sobre la superficie de 320 × 144. Las firmas FNV incorporan posición y color de cada píxel no nulo y la escala. Se inicializa el fondo en cero. Durante el cotejo del traje 36 se representa el negro opaco de la paleta con el valor 256 para distinguirlo del fondo vacío.

- La celda sintética de 10 × 11 se sitúa a ambos lados del origen, en las dos orientaciones, con y sin una máscara diagonal. Se barren los 255 tamaños en cada caso.
- El modo opcional `--polea` dibuja las diez celdas del traje 36 por separado, con escalas 40, 50, 119, 160, 237 y 255. La sonda obtiene los colores de CO y el motor de los recursos editables.
- El barrido de F7 se contrasta con el editor mediante `tests/editor_fondo.py --cxx` y `tests/prueba_fondo.cpp`. La prueba de cámara del laberinto compara cada fotograma compuesto.

## Recorte y máscaras

DDFC calcula el ancho visible por umbrales y descarta las celdas que quedan fuera. Cuando el dibujo avanza hacia la derecha y empieza en X negativa, DDA8 consume tantas columnas de origen como indica el desplazamiento. El dibujo se reanuda en cero con la fase inicial de escala. En sentido inverso, si X supera 320 se saltan X − 320 columnas y se empieza en 319. Si no se saltan columnas al comienzo, se descuenta del total el exceso del extremo opuesto.

En el caso reflejado que empieza exactamente en 320, la dirección lineal de la primera columna coincide con el inicio de la fila siguiente. El motor y el editor limitan esta escritura a filas válidas de un lienzo de 320 píxeles.

E221–E2E2 selecciona el dibujo según escala, plano (7708, tabla 6F28) y texto (6F58). La rutina 14699 combina mediante OR la máscara del texto y la del plano elegido. La sonda coloca el texto en 50006h y los planos a 5.760 y 11.520 bytes de esa base. El primer plano totalmente opaco permite detectar si se usa por error al seleccionar el segundo. En C++ se pinta después un glifo negro para comparar el resultado visible.

Se añaden 1.600 casos sintéticos con 20 orígenes, diez escalas, dos sentidos, dos opciones de plano y texto activado o desactivado. El traje 36 se prueba en siete posiciones, con 120 dibujos interiores y 720 junto a los bordes. La comparación de capas individuales no acredita una escena completa. El seguimiento del protagonista se midió por separado y también mientras se dibujaba su traje.

### Marcha y cámara en el mismo ciclo

**Comparado y coincidente.** La sala 48 de [la polea](postes.md) tiene 320 × 144 píxeles según HD. La rutina 1570 mantiene el borde en cero para las 320 posiciones horizontales con el seguimiento activo e inactivo. Los 840 dibujos del traje 36 prueban el recorte. [La marcha en el cable](cable.py) dura 35 ciclos en la ida y 40 en la vuelta. [La prueba nativa](../tests/pueblo.cpp) comprueba el borde cero al dibujar cada uno de los 255 pasos de ambos deslizamientos y las dos esperas finales de 15 pasos. En esa sala no cabe un barrido horizontal.

En tres salas más anchas se compararon [las rutinas originales](camara_trajes.py) y [el motor](camara_trajes.cpp) en 18 recorridos de ida o vuelta. Tras seleccionar a Guybrush con 865E, la sonda mantiene la cámara entre ciclos. Sigue el orden de 04AE y 04B3, primero marcha en B81C y después seguimiento en 1570. B8D1 dibuja el traje 1 sobre la máscara de la franja resultante. En cada ciclo coinciden coordenadas, orientación, zona, marcha o reposo, borde izquierdo, escala, plano y posición y color de cada píxel visible del actor. Se incluyen 16 ciclos después del de llegada.

| Sala | Rutas | Ciclos | Cambios de franja entre ciclos | Píxeles visibles |
|---|---:|---:|---:|---:|
| 33 · Muelle | 6 | 771 | 310 | 174.200 |
| 34 · Calle alta | 6 | 493 | 56 | 22.661 |
| 35 · Calle baja | 6 | 523 | 115 | 161.452 |
| **Total** | **18** | **1.787** | **481** | **358.313** |

**Alcance.** Se fijan el origen, el destino y un encuadre inicial centrado dentro de cada sector. Se cotejan CO, BX y SA con los discos. El fondo se limpia con el índice libre 254 y se solicita el redibujo en 7713. La prueba aísla los índices VGA del actor. Al no conservar los demás dibujos entre ciclos, no mide el borrado del fondo, otros personajes ni texto. Los límites temporales de [LS 201 del muelle](camara_actor.md#muelle) y los [cruces del arco y portales](fidelidad/mirador.md#29-y-199--seguimiento-texto-y-desplazamiento) tienen sondas independientes.

Estas órdenes requieren una terminal de desarrollo de Visual Studio en la raíz, el directorio `build/` y las dependencias de la sonda de escalado.

```powershell
python -B tools/recursos.py build/recursos.hpp
cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /I. /Ibuild research/camara_trajes.cpp /Fobuild/camara_trajes.obj /Febuild/camara_trajes.exe /link /STACK:8388608
python -B research/camara_trajes.py build/camara_trajes.exe
```

## Iluminación VGA

El comando de prueba del traje 36 también ejecuta la orden 70 del original en 8B34 con los operandos (valor, 0, 0). En 8B5E queda el valor en DS:7742. El guion SC 5 instala 11 al entrar. El resto de los valores se fuerzan para estudiar el dibujo.

En 4891 se comprueba la máscara 2. Con ella se copia una franja de ocho columnas del fondo y sin ella se escribe cero. La sonda coteja los 65.536 bytes del segmento con y sin texto para tres filas de máscaras 00h, 96h y FFh. El caso oscuro con texto parcial tiene una anomalía. En 1438A se suma DX al destino cuando DH aún contiene bits de la máscara. Para la segunda fila las cuatro escrituras caen en 2D41h, 8542h, 9544h y D547h. La última queda fuera de 320 × 144. Este caso sintético se registra en la sonda. El motor pinta el texto encima sin propagar esas escrituras. La rama de 04F2 con la máscara 4 y el fondo apagado llama a E8B4 y se estudia por separado.

La llamada en B967 prepara la paleta antes del dibujo. BCAE toma las 16 entradas de CO a partir del byte 8 salvo que el actor sustituya un color por un valor distinto de FFh. En 7720 queda la tabla que usa el dibujante. La sonda pasa por BCAE y DDFC y compara los píxeles de las diez celdas del traje 36 en ambos sentidos, a escalas 119 y 255. Se repite para cada máscara de 0 a 15. El fondo de prueba usa 254 para distinguirlo del negro opaco. La firma de cada grupo de 40 dibujos es 75dff84a con la paleta del traje y fce07856 al asignar 12 al índice 1 y 1 al índice 12. Los valores de luz no cambian esas firmas. El cotejo cubre las rutinas aisladas, sin reproducir el bucle completo de vídeo.

### Ventana de luz

Con Unicorn, `python -B research/iluminacion.py` verifica la bifurcación en 04EB para los 16 valores y el primer dibujo de E8B4 en 20 casos. Con el tercer operando igual a 1, la orden 70 configura el ancho y alto en unidades de ocho píxeles. La inicialización de 0993 fija ambos a 7. Un tamaño cero en cualquiera de los ejes suprime la copia.

E951 centra la ventana en el actor indicado por 7732. La coordenada horizontal se redondea a franjas de ocho y se limita a las 40 franjas visibles desde 394A. La vertical se limita en píxeles. EA56 copia filas del fondo y EA95 redondea las cuatro esquinas con las tablas 121E y 125E. De fuera hacia dentro se retiran 8, 5, 4, 3, 2, 1, 1 y 0 píxeles por lado. Se probaron ventanas de 56 × 56 y 32 × 24, ancho o alto cero, dos orígenes de cámara y cinco posiciones por tamaño. La sonda empieza cada dibujo con la ventana anterior desactivada. No comprueba su borrado entre fotogramas. No se ha identificado una activación de este foco en los guiones de la aventura ni se ha añadido al motor.
