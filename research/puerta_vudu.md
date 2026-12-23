# Puerta de la tienda de vudú y entrada musical

La copia española contiene la tienda en LF 29 y la calle en LF 35 del disco 2. Los programas comunes están en LF 10 del disco 1. Los desplazamientos de OC incluyen la cabecera y los de EN, EX, LS y SC se cuentan desde la primera instrucción.

## Estados de las dos caras

En el directorio 0O de `000.LFL`, 381 tiene los bytes `00 00 00 0F` y 452 tiene `00 40 00 0F`. Ambos empiezan cerrados, con propietario 15 y sin las clases 6 y 11. En la referencia de lectura de SCUMM, `o5_ifClassOfIs` de `script_v5.cpp` exige ausencia de la clase cuando su bit alto está a cero.

* SC 25 solo abre si el primer objeto tiene estado 0 y carece de clase 6. En 001E lo pone a 1. Si recibe segundo objeto y este carece de clase 11, también lo abre. Reproduce el efecto 2 en 0034. Si la clase 6 impide abrir, 003A muestra el aviso de puerta cerrada.
* SC 26 solo cierra si el primer objeto tiene estado 1. Lo pone a 0 en 0015, aplica la misma condición de clase 11 al segundo objeto y reproduce el efecto 3 en 002B. En ambos programas, si la primera cara ya tiene el estado solicitado, se omiten tanto el sonido como la actualización de la segunda.
* Las dos puertas admiten Abrir (1), Cerrar (2), Usar (8), Ir a (10) y sugerencia (90). Usar llama a SC 31, que selecciona Cerrar si el estado es 1 y Abrir en caso contrario. El verbo 90 devuelve 1 para estado 0 y 2 para puerta abierta.

## De la calle a la tienda

OC 452 llama directamente a SC 25 o 26 con `[452,381]` en 002A y 0034. Ir a comprueba primero el bit 453 en 0042. Si está activo, Guybrush dice «¡Tengo que llegar a la iglesia!», incluso si la puerta está cerrada. De lo contrario, en 006E–0074 solo entra si 452 está abierta. La carga usa la puerta 381 de la sala 29.

EN 29 aplica `RoomColor(3,8)` en modo 4, pone 398 y 399 a cero y 397 a uno. En 0019–001F lanza LS 200, 201 y 205. SC 7 guarda la sala de origen en `Var[101]`.

1. LS 200 cede un ciclo, centra la cámara en 160 y cede otro. SC 1 en 0760 fija seis unidades de reloj por ciclo, equivalentes a tres pasos a 30 Hz.
2. Solo desde la calle 35, en 000C–0017, Guybrush camina hasta (122,106). Al terminar el paseo, SC 26 recibe únicamente `[381]`. Se cierra la cara interior y 452 queda abierta en la calle.
3. Desde cualquier origen, 001D ejecuta `delay(60)`, 33 pasos a 30 Hz según [la medición del planificador](reloj_sonidos.py). En 0021 empieza el tema `Var[94]`. SC 1 comprueba la tarjeta en 041C y selecciona 165 para tarjeta 4 en 046E o 115 para las demás, incluida AdLib, en 04D0. EX 29 detiene ese mismo tema en 0000.
4. LS 200 consulta la zona de paso tras cada cesión. Al superar la zona 4, en 0031–0044 oculta 397, coloca al actor 4 en (327,105), desplaza la cámara a 336 e inicia LS 206 y 210. Al bajar de 4, en 0054–0062 oculta 398 y 399, vuelve a 160, lanza LS 206 y regresa a 0024. La zona 4 conserva el lado actual. El bucle no reinicia la música.

## De la tienda a la calle

En OC 381 las dos animaciones manuales se ejecutan dentro de `cutscene([2])`. Las órdenes 247 y 244 solicitan giros hacia el fondo y hacia la izquierda respectivamente, según `Actor::animateActor` y `oldDirToNewDir` de la referencia local. Los tiempos se cuentan desde la ejecución del verbo, una vez alcanzado el objeto.

| Acción | Paso a 30 Hz | Orden |
| --- | ---: | --- |
| Abrir desde 0 | 0 | 0035, giro 247 |
| | 3 | 003A, pose 10 |
| | 9 | 0040, SC 25 con 381 y 452 |
| | 12 | 004A–0052, pose 3, giro 244 y fin |
| Cerrar desde 1 | 0 | 005F, pose 10 |
| | 6 | 0065–0072, pose 3, SC 26 con 381 y 452 y fin |

Ir a en 0078–007E exige 381 abierta y carga 452 en la calle 35. EN 35 en 0150–015B, si se viene de 29, espera 60 unidades y ejecuta SC 26 con `[452,381]`. En el recorrido normal la primera cara está abierta, así que se oye el cierre y ambas quedan a cero. La puerta interior se había cerrado sin la animación manual al entrar.

## Comprobación

`python -B research/puerta_vudu.py` coteja los bytes de EN, EX y LS 200 de la tienda, ambos OC y SC 25, 26 y 31. Comprueba también el directorio de objetos, los tramos pertinentes de EN 35 y SC 1 y la asignación de SC 7. Esta prueba es estática. Se midieron por separado las [pausas de LS 200 y del gesto interior](reloj_sonidos.py), y el [reloj de AD 115](fidelidad/medidas.md#música). La duración total desde la entrada depende del paseo.

[Mediciones y pruebas de regresión de esta escena](fidelidad/pueblo.md#puertas-y-consulta-vudú).
