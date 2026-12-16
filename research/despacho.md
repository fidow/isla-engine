# El vestíbulo y los ruidos del despacho

Los guiones de la sala 53 están en `src/salas/DISK_0003/LE/LF_0053/RO`. Los desplazamientos están en hexadecimal. Los números de actor, traje, animación y sonido están en decimal.

## Desplazamiento con la cámara

EN (0013–001D) inicia LS 201 y asigna LS 202 a `VAR_SCROLL_SCRIPT` cuando la velocidad de máquina vale 2. EX (0003) borra esa asignación. LS 201 aplica las clases 150 y 148 y la orden 250 a los actores 3 a 7. Los sitúa en la sala con Y igual a 144 y ajusta por separado sus elevaciones y animaciones. LS 202 llama cinco veces a LS 200 con estos parámetros.

| Actor | Traje | X inicial | Elevación | Animación | Factor | Centro de referencia |
| --- | --- | --- | --- | --- | --- | --- |
| 3 | 123 | 366 | 144 | 6 | 5 | 366 |
| 4 | 124 | 31 | 83 | 7 | 5 | 160 |
| 5 | 124 | 16 | 1 | 8 | 5 | 160 |
| 6 | 123 | 420 | −13 | 9 | 6 | 420 |
| 7 | 124 | 567 | −5 | 10 | 3 | 480 |

LS 200 conserva la coordenada vertical del actor. Calcula la nueva posición horizontal como `X inicial − factor × (centro actual / 8 − centro de referencia / 8)`. Cada división es entera y se realiza antes de restar. En una vista de 320 píxeles el centro está 160 píxeles a la derecha del borde izquierdo. Con centro 160, por ejemplo, el actor 3 queda en X igual a 491 y los actores 4 y 5 mantienen sus posiciones iniciales.

## Apariciones del actor 12

LS 207 inicia LS 208 en 0000 y prepara el traje 89 del actor 12. En 0037–00A4 repite una animación aleatoria de 6 a 14 durante 20 a 40 unidades. La posición horizontal se sortea entre el centro de la cámara menos 80 y el centro más 80, con un mínimo de 160. La altura dibujada es 201 menos una elevación de 111 a 191. Retira al actor y espera entre 30 y 60 unidades antes de repetir.

LS 219 recibe una animación concreta. Si LS 207 estaba activo, lo interrumpe y recuerda reanudarlo. En caso contrario inicializa el actor. En 004C–008D lo coloca a un máximo de 40 píxeles del centro, con Y igual a 201 y elevación entre 101 y 141. La aparición dura de 20 a 40 unidades. Después lo retira, espera 60 y solo reinicia el ciclo si lo había interrumpido.

| Llamada desde LS 210 | Animación | Momento |
| --- | --- | --- |
| 0062 | 13 | Pérdida del [jarrón](jarron.md) si aún lo lleva el protagonista tras LS 206. |
| 00E7 | 14 | Botón rojo, seguido del efecto 34 y la sacudida. |
| 0214 y 0415 | 8 | Uso del quitagrapas 892 con el yak y de la silla pesada 928 con el sheriff. |

## Efectos del despacho

EN (004B–0066) carga el traje 89 y nueve sonidos. LS 208 sortea un número de 0 a 8 y guarda la selección en `Local[2]`. La instrucción 009E reproduce esa variable. El [índice de sonidos](sonidos.json) recoge tanto el punto de reproducción común como la asignación de cada variante.

| Variante | Asignación | Efecto |
| --- | --- | --- |
| 0 | 000B | 24 |
| 1 | 001A | 25 |
| 2 | 0029 | 13 |
| 3 | 0038 | 8 |
| 4 | 0047 | 33 |
| 5 | 0056 | 34 |
| 6 | 0078 | 11 en 0065, espera de 30 unidades y después 34 |
| 7 | 0087 | 26 |
| 8 | 0096 | 27 |

Las variantes 7 y 8 detienen el efecto en 00B8 tras una espera de 30 a 60 unidades. Las demás comprueban en 00BE–00C4 si el sonido sigue activo. Todas esperan de 0 a 20 unidades antes de repetir. La variante 6 calcula además un valor de 50 a 110 en 0067 que no determina la espera de 0074.

Detener LS 207 y ocultar al actor 12 permite que LS 208 siga sonando. Así ocurre en LS 210 (0035–0037) durante la visita al jarrón. LS 209 detiene ambos ciclos, retira al actor y ordena parar expresamente los efectos 27, 11 y 26 en 0007–000B. LS 220 inicia el ciclo antes de mover la cámara y lo detiene después de llegar. También hay llamadas desde LS 211 durante el segundo robo.

## Correspondencia en el motor

[Estate](../game/rooms/mansion.hpp) calcula las cinco posiciones al dibujar el primer plano del vestíbulo. Usa el borde izquierdo más 160 como centro de cámara y convierte las elevaciones en las alturas de pantalla 0, 61, 143, 157 y 149. El motor reproduce la variante de velocidad 2 sin consultar la velocidad de la máquina.

[OfficeEffects](../game/cinematics/ruidos.hpp) mantiene por separado el ciclo visual, la reproducción de sonidos y las apariciones puntuales. [La secuencia del despacho](../game/cinematics/despacho.hpp) usa esos estados durante el primer robo. El efecto 34 también se activa directamente en LS 210 (00ED) y LS 203 (0052). Al finalizar o saltar la escena, el motor detiene los nueve efectos para evitar que se sigan oyendo en el vestíbulo.

## Cámara y segundo robo

En LS 220, la espera inicial de 60 unidades precede a la activación de LS 207 y al movimiento de cámara. Tras alcanzar el destino, espera otras 60, detiene el ciclo con LS 209 y espera 60 más. Ambos robos usan `OfficeEffects::pan` a 60 Hz. La cámara avanza hasta tres píxeles por paso y el destino del motor corresponde al borde izquierdo.

| Guion | Llamadas a LS 220 | Centros originales | Destinos del motor |
| --- | --- | --- | --- |
| LS 210 | 00A5, 0101, 0262, 0352, 041B | 240, 290, 360, 440, 480 | 80, 130, 200, 280, 320 |
| LS 211 | 001B, 0098, 00DD, 0170 | 320, 370, 420, 480 | 160, 210, 260, 320 |

En el [segundo robo](../game/cinematics/idolo.hpp), LS 211 inicia el ruido antes del primer desplazamiento (0018). Lo reactiva durante 60 unidades antes del cerrojo (0120–0127) y durante 120 al cerrar la puerta 633 (0184–018B). Al saltar la secuencia, 019F–01A3 interrumpe el movimiento y llama a LS 209. El motor detiene todos los efectos del despacho tanto al terminar como al saltar.

La cobertura es parcial. El motor usa su propio generador y omite el sorteo sin efecto de 0067. Queda comparar la cadencia con la edición original y conectar la aparición del actor 12 en (515,20) y el efecto 34 de LS 215 (002D–0039) al romperse la ventana.
