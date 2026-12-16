# Estofado y pétalo en la cocina de la taberna

Los guiones de la sala 41 están en `src/salas/DISK_0002/LE/LF_0041/RO`. Los desplazamientos son hexadecimales. Los números de objeto, propietario y clase son decimales.

## La olla 901

OC 901 consulta primero la carne 331 y luego el [pescado 378](gaviota.md). El propietario 13 indica que el alimento está dentro. Al mirar (008F–00E5) se describe el estofado que contiene. Al recoger (005F–0089) se llama a LS 214 con el alimento. Si está vacía, ambas acciones remiten a 004C, que indica que está hirviendo. Usar un objeto con la olla inicia LS 213 en 00EB.

Empujar y tirar también remiten a 004C. Encender en 00F2 y apagar en 0105 producen respuestas sin alterar el contenido.

| Objeto usado | Rama de LS 213 | Efecto |
| --- | --- | --- |
| Pétalo 670 | 0000–008A | Comenta la receta, retira el pétalo del inventario y asigna la clase 134 a la olla. Si está vacía pasa a llamarse «cocido picante». |
| Carne 331 | 008D–00E1 | Si ya hay pescado, rechaza la mezcla. En otro caso asigna el propietario 13 a la carne y llama a la olla «carne estofada». |
| Pescado 378 | 00E4–0115 | Si ya hay carne, salta al mismo rechazo. En otro caso asigna el propietario 13 al pescado y llama a la olla «pescado estofado». |
| Otros objetos | 0118 | Rechaza el ingrediente. |

LS 214 devuelve el alimento al protagonista y lo llama «estofado de carne» o «estofado de pescado» en 0000–0047. A continuación consulta la clase 134 de la olla. Si está activa, restablece el nombre «cocido picante» y aplica esa clase al alimento en 0065. En otro caso restaura el nombre «cacerola de estofado». La extracción termina con una reacción en dos partes.

La clase de la olla permanece activa después de retirar el alimento. Se puede añadir el pétalo antes o después del primer ingrediente y condimentar las dos comidas por turnos. El nombre del alimento cocinado y la clase que indica el condimento son datos distintos.

## Pétalo aplicado al alimento

En la sala 58, OC 670 reenvía el uso con carne o pescado a OC 331 u OC 378. También se puede elegir primero el alimento. Las dos ramas retiran el pétalo con los propietarios 0 y 15.

- OC 331, 0072–009E, asigna la clase 134 y cambia el nombre a «carne condimentada». El uso con la olla se reenvía en 00A8.
- OC 378, 008F–00B6, cambia el nombre a «pescado condimentado». Esta rama carece de la asignación explícita de clase 134 de LS 214. El uso con la olla se reenvía en 00C0.

La distinción importa en la mansión. LS 201 de la sala 36 exige el objeto 331 para iniciar la secuencia de alimentación de los caniches y comprueba su clase. El pescado condimentado no sustituye a la carne.

## Correspondencia en el motor

[Kitchen](../game/rooms/cocina.hpp) representa el propietario 13 mediante `Stew`. La marca `spicy` pertenece a la olla y `cooked` registra la cocción de cada alimento. [Coast](../game/rooms/costa.hpp) consume el pétalo al añadirlo a la olla y transmite el condimento al extraer cada alimento mediante `seasoned` y `fishSeasoned`. La [partida](../game/partida.hpp) conserva la olla condimentada con la etiqueta `SPICE`.

La cobertura es parcial. [Estate](../game/rooms/mansion.hpp) agrupa bajo `fishSeasoned` la aplicación directa al pescado y el condimento transmitido desde la olla. La diferencia de clase entre estas ramas queda documentada arriba.
