# Inventario de la cocina del barco

## Qué llega a bordo

Las dos camisetas son objetos independientes. SC 113 de LF 61 en 010E entrega la 721 por vencer a la maestra de esgrima. LS 200 de LF 64 en 0219 entrega la 729 al encontrar el tesoro. En el bar, OC 332 en 0048 y 0058 las distingue al llamar a LS 220. La secuencia de embarque de LF 83, LS 200 en 0C5B, inicia SC 119. Entre 0129 y 014D este retira 402, 410, 630, 586, 331 y 373–377 y después carga la sala 19. **Ambas camisetas se conservan** si están en el inventario.

El mismo filtro conserva los caramelos 409 de la tienda (LF 30 LS 211, 1B97), el mapa 449 de la calle (LF 35 LS 218, 0945) y dos objetos cuya presencia depende de lo que haya hecho el jugador.

* **670, pétalo amarillo.** LF 58 OC 659 en 0097–00B1 permite recogerlo de las plantas en la sala virtual 215 si el propietario es 15. Los usos de la cocina del bar en LF 41 OC 331, OC 378 y LS 213 devuelven el propietario a 15, lo que permite recoger otro antes de embarcar.
* **683, tarjeta de visita de Stan.** LF 59 OC 683 en 003C lleva el anuncio de barcos de segunda mano. En SC 56, 24FE–250F, si el contador 277 es menor que cinco, se incrementa, el objeto vuelve al propietario 15 y se recoge una tarjeta. Se repite el mismo identificador. En LF 28 OC 329, 0047–0084, la chimenea del bar retira la tarjeta y reinicia el contador. Ese reinicio no aparece en el fuego del barco.

## Orden de los objetos al usar

LF 14 EN en 001D, 0024, 002B y 0032 activa la clase 130 en 409, 449, 721 y 729. EX en 0000, 0010, 0020 y 0030 quita las cuatro clases de preposición mediante 1, 2, 3 y 4. En los cuatro objetos las clases de preposición del directorio 0O están inicialmente vacías. Los cambios afectan a la forma de introducir las órdenes aunque el jugador no lleve el objeto.

SC 4 en 03BE–03D0 consulta SC 8 para el primer objeto de Usar. Si hay preposición, espera al segundo objeto. SC 2 en 0395–039A ejecuta el verbo del primero y le pasa el segundo. Por ello importa qué objeto reenvía la acción.

| Objeto | Comportamiento desde el inventario |
| --- | --- |
| 409 | OC 409 en 007C reenvía al complemento si existe. Sin él responde que refresca. |
| 449 | OC 449 en 0026 reenvía con clase 130. Fuera de la cocina llama a SC 120. |
| 721 y 729 | En 0055 y 0082 respectivamente, reenvían si tienen clase 130. En otro caso cada prenda tiene su propio comentario. |
| 683 | Clase inicial 129, «en». OC 683 en 0035 reenvía directamente al complemento. |
| 670 | Clase inicial 130, «con». OC 670 en 0054–0089 solo reconoce 331, 378 y 475. Los demás destinos llaman a SC 3. |

El caldero 176 tiene clase 130. Por ello se puede elegir primero el caldero y después el pétalo para llegar a la rama genérica. El fuego 179 carece de preposición y Usar sin complemento responde que está caliente. Aunque OC 179 contiene una rama para 670, no se ha identificado una orden normal que la alcance. Elegir el pétalo primero tampoco reenvía la acción al fuego.

## Caldero y fuego

OC 176 en 00AD–0134 rechaza añadir más cuando la cuenta 259 alcanza ocho, exige la receta (bit 531) y un complemento, y activa la clase 146. OC 179 no exige receta.

| Objeto | Caldero 176 | Fuego 179 |
| --- | --- | --- |
| 409 | 01DD activa 432, suena 31 y se conservan los caramelos. | Sin rama propia, el objeto no prende. |
| 449 | 0405 conserva el mapa y activa 550. | 00E3 lo quema. Si 550 está activo, antes recuerda que son clases de baile. |
| 721 y 729 | Rama genérica 0442. | 007D y 008E queman cada camiseta por separado. |
| 670 | Rama genérica al seleccionar primero el caldero. | 00D2 lo consume si se invoca esa rama. |
| 683 | Rama genérica 0442. | 01B4 anuncia que va a quemarlo todo y retira la tarjeta. |

En 0442 el caldero retira el objeto, activa 382 y reproduce el efecto 31. En 044D suma únicamente los bits 427 a 434. Ni 382 ni 550 completan un ingrediente. Cuando la suma es ocho, 0477 inicia SC 105.

Las ramas que queman algo retiran el objeto antes de saltar a 01E3. Si Guybrush ya tiene el objeto encendido 951, no recibe otro. Si su propietario es 14, se reasigna al protagonista y en los demás casos se recoge.

## Control reproducible

`python -B research/inventario_cocina.py` consulta 0O en `000.LFL` y los bloques de los discos, comprueba los nombres, las clases y los tramos de adquisición, embarque, reenvío, caldero y fuego. La sonda complementaria ejecuta las condiciones de SC 4 y 8 tras seleccionar el primer objeto y comprueba la orden que se encolaría.

[Órdenes medidas con el pétalo, el fuego y el caldero](fidelidad/mar.md#r65-y-r69-tinta-en-tierra-y-pétalo-en-la-cocina).
