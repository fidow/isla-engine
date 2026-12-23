# Del fondo del muelle a la sala 83

Las referencias a los guiones usan desplazamientos hexadecimales. El tiempo nominal se obtiene de SC 1 en 0760, que fija seis unidades de reloj por ciclo. Cada `breakHere` equivale así a tres pasos a 30 Hz. Las esperas de actor y mensaje dependen del recorrido y de la lectura.

## Entrada, objetos y recorrido

En LF 53 LS 217, tanto el tramo ordinario 02F6–0317 como la alternativa 0345–0351 pasan la espada 402 al propietario 14 solo si Guybrush la llevaba. EN de LF 42 en 0034–0044 oculta e inhabilita la espada del escenario 950 cuando 402 **no** pertenece a 14. Por tanto, haber llegado sin comprar espada no permite obtenerla gratis.

EN 004B–0059 asigna el traje 38, velocidad (4,2), guion de verbos 204 y referencia horizontal 128. Crea la cuerda como actor 11 y adapta la fauna a la velocidad de máquina. En 00BD–00C6 inicia LS 201, 205 y 209 y bloquea la zona 0. LS 201 controla la cuerda, LS 205 el aire y LS 209 la llegada de los paseantes.

El bloque BX de LF 42 contiene dos segmentos horizontales con escala 255. La zona 1 va de (184,128) a (74,128) y la 0, de (184,128) a (300,128). Los puntos de llegada de los OC se proyectan sobre esos segmentos.

| Objeto | Punto del OC | Dirección | Destino sobre BX |
| --- | --- | --- | --- |
| 586, ídolo | (137,127) | 0, izquierda | (137,128) |
| 950, espada visible | (252,119) | 1, derecha | (252,128) |
| 585, escalera | (292,120) | 1, derecha | (292,128) |

## Recogida en LS 203

OC 586 en 002C–003E inicia LS 203 al coger el ídolo si su propietario es 15. Al comenzar la secuencia, LS 203 detiene el aire, desbloquea la zona 0 y cancela LS 209. Llama a LS 210 solo si LS 208 sigue activo. Detiene LS 201 y retira al actor 11. El resto de la fauna queda fuera de esta limpieza.

1. En 001B–0024 Guybrush mira al frente con 250 y ejecuta la pose 8. Tras **una** cesión recoge 586, a los tres pasos desde el inicio de la pose. Otras ocho cesiones llevan al paso 27.
2. En 002F–0040 solo si 402 pertenece a 14 camina a la espada 950. Al llegar, en 0044–007C muestra las dos páginas de `replace` y espera a que terminen. Recupera la pose 3 y espera 30 unidades, equivalentes a 18 pasos.
3. En 0086–0092 dibuja 950 para tapar la espada del fondo y entrega **402** al protagonista en ese mismo ciclo. Espera otros 18 pasos. Si no había espada confiscada, desde 0034 se salta directamente a 0096.
4. En 0096–00A0 camina a la escalera 585, espera la llegada, termina la secuencia e inicia LS 200.

En el traje 38 la acción 34 corresponde a la pose 8 frontal. Las capas 2, 6 y 10 tienen 4, 10 y 8 entradas sin bucle. Las capas 11 y 12 repiten ciclos de 8 y 11. El byte 7B, denominado `counter` en los JSON, deja la capa sin dibujo en ese cuadro según la referencia local de `costume.cpp`. Aparece dos veces seguidas en las capas 6 y 10 y tres al final de la 12.

## Escalera y cambio de sala

Ir a 585 llama también a LS 200. Si LS 201 sigue activo, en 0000–0045 Guybrush responde con `tied` y se queda abajo. Una vez libre, en 004A se ejecuta SC 68 con argumento 2. Sus instrucciones 0092–009E incrementan la cuenta de pruebas, activan el bit 85 y ponen la variable 199 a 2. Esta actualización precede a la elección del encuentro en el muelle.

LS 200 en 0050–0061 aplica las clases 150 y 149 y recorre los últimos cinco píxeles hasta (297,128). Sigue vigente la velocidad (4,2). En 0065–0081 solo con `VAR_FIXEDDISK` se usa el traje 35 con sonido 0, orientación 251 y pose 6. La acción 27, capa 3, tiene la secuencia `8 8 control120 9 9 10 10 control120 11 11`. Las marcas 78 hexadecimales indican sonido de actor sin consumir cuadro visible. Al haberse asignado sonido 0 no se reproduce el efecto de la subida al poste de la sala 48. Las ocho cesiones duran 24 pasos. Sin disco fijo se omite este tramo completo.

En 0082–00A9 se elige la variable 276 usando la cuenta **ya incrementada**. Guybrush se reinicializa con traje 1, pasa a la sala 83 en (300,121) y la cámara lo sigue. EX 42 restaura el guion de verbos 4, los colores 12 y 4 y la velocidad (8,2).

| Pruebas | Variable 276 | EN 83 | Secuencia de llegada |
| --- | --- | --- | --- |
| Menos de tres | 4 | 00A1–00A8 | LS 201, 0037–0079 |
| Tres completadas | 5 | 00AE–00B5 | LS 203, 0059–009B |

En la partida ordinaria, sin SC 1 ni SC 120 activos, las dos secuencias de llegada comparten el mismo tramo. Con disco fijo cambian al traje 66, orientación 248, sitúan al actor en (242,152) y muestran la pose 6 durante cuatro cesiones, 12 pasos. La acción 24 tiene una única capa 0 sin bucle, con la secuencia `4 4 3 3`. Cada imagen dura seis pasos. Restablecen el traje 1 y lo colocan en (245,121). Sin disco fijo pasan directamente a este último punto. El [encuentro posterior](muelle.md) depende de la rama elegida.

## Verificación

`python -B research/salida_agua.py` consulta los discos de `MONKEY`, contrasta BX y OC con el mapa de la sala 42, coteja las frases con `game/dialogues/muelle.json` y comprueba los tramos descritos de recogida, restitución y transición, incluido el bloque EX completo de la sala 42. Para los trajes 35, 38 y 66 usa el índice 0C, confirma los bloques CO de las salas 48, 42 y 17 respectivamente y compara sus acciones con los JSON mediante el lector de `vestuario.py`. La sonda de reloj complementa este control estático ejecutando las dos ramas de `VAR_FIXEDDISK` en las salas 42 y 83.

[Mediciones y pruebas de regresión de esta escena](fidelidad/pueblo.md#cuerda-aire-y-salida-del-agua).
