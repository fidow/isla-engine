# La carrera durante la ceremonia

La sala 78 distingue la visita temprana de la boda. En [EN](../src/salas/DISK_0003/LE/LF_0078/RO/EN.sc), 0041 inicia las luces y 0044–004E comprueba la música. La rama de la ceremonia empieza en 0051 si el protagonista lleva el objeto 783. Solo entonces activa 973 y 974 y llama a LS 201.

## Cuándo cruza el actor

En [LS 201](../src/salas/DISK_0003/LE/LF_0078/RO/LS_0201.sc), 0036–0041 lleva al protagonista a (145,142) y lo gira hacia el altar. La lectura empieza en 004A. Al terminar el mensaje o saltarlo mediante la anulación de 0045, el guion llega a 00DE. En la rama de disco fijo, 00E8 inicia LS 203 antes de devolver el control en 00EB.

El recorrido avanza en paralelo con las cuatro respuestas de 0109, 0158, 01A1 y 01DB. LS 201 arranca [LS 202](../src/salas/DISK_0003/LE/LF_0078/RO/LS_0202.sc) en 0226. Su espera de 600 unidades equivale a diez segundos. Si se agota, asigna 124 a Var[193]. Una elección anterior detiene LS 202 en 022F. No hay una orden equivalente para interrumpir LS 203. El diálogo de 0231 y el paso al altar no dependen de que termine la carrera.

## Trayecto de LS 203

| Dirección en [LS 203](../src/salas/DISK_0003/LE/LF_0078/RO/LS_0203.sc) | Operación |
|---|---|
| 0000 | Inicializa al actor 7 con traje 105, velocidad (16,4) y pose de marcha 8. |
| 000B–000E | Lo sitúa en 78 junto a la salida derecha 820, en (341,143). |
| 0012–0016 | Lo envía a la salida izquierda 819, en (−25,143), y espera a que llegue. |
| 0019–001C | Lo retira a la sala 0 y termina el guion. |

Las cabeceras de [OC 820](../src/salas/DISK_0003/LE/LF_0078/RO/OC_0820.sc) y [OC 819](../src/salas/DISK_0003/LE/LF_0078/RO/OC_0819.sc) contienen los puntos de aproximación. Sus zonas de clic solo miden 24 × 144 píxeles. La carrera usa los puntos de aproximación sin ejecutar las salidas que devolverían al protagonista a la calle alta.

En [0078.json](../game/rooms/0078.json), el área 0 se extiende desde x = −25 hasta 345 entre y = 142 y 143. Los extremos de la carrera están fuera del encuadre pero dentro del área. La profundidad 1 corresponde a [la máscara de la iglesia](../assets/masks/0078-1.png). En y = 143 oculta los intervalos 10–62 y 257–309. El borde de la escena recorta el dibujo a partir de y = 144.

## Animación y evidencia

El [traje original 105](../src/salas/DISK_0002/LE/LF_0083/CO_0105) se encuentra en la sala de archivo 83. En esa sala, [LS 204](../src/salas/DISK_0002/LE/LF_0083/RO/LS_0204.sc) ya utiliza la pose 8 y la velocidad (16,4) para la retirada del mismo actor en 037F. LS 203 de 78 vuelve a inicializarlo. No comparte el estado del encuentro del muelle.

Para caminar a la izquierda, la pose 8 selecciona la acción 32 en [0105.json](../assets/animations/0105.json). La capa 0 repite las imágenes 30, 31, 32 y 33. Las capas 1 a 3 contienen únicamente controles de contador. La acción 8 corresponde a la marcha ordinaria de pose 2 y usa otra secuencia. Ni LS 203 ni la acción 32 disparan un efecto de sonido.

Se cotejaron las acciones 32 y 33 con la extracción de [vestuario.py](vestuario.py), así como los índices de color, dimensiones y desplazamientos de cada imagen en [0105.png](../assets/sprites/0105.png). Las imágenes 30 y 32 miden 16 × 21 píxeles, la 31 mide 34 × 20 y la 33 mide 34 × 21.

## Alcance del motor

En [boda.hpp](../game/cinematics/boda.hpp), ChurchExit comienza al terminar la lectura o al llegar directamente a la objeción. La marcha avanza incluso mientras se muestra una respuesta. El actor recorre 366 píxeles en 23 pasos. Al llegar a 819 deja de dibujarse y no se reinicia mientras se espera la elección. La escala interpolada a la altura 143 es 252 sobre 255.

[checkChurchExit](../tests/isla.cpp) comprueba el inicio, las cuatro opciones, el avance durante la objeción y el vencimiento del plazo. La [prueba del navegador](../tests/salida_iglesia.py) busca las imágenes en pantalla y comprueba el sentido del movimiento y la retirada. La cobertura es parcial. El motor reproduce la rama de disco fijo y cambia de imagen cada cinco pasos. El listado de LS 203 no especifica ese intervalo.
