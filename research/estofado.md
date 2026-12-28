# Estofado y pétalo en la cocina de la taberna

[Uso del pétalo con carne y pescado](fidelidad/cierre-duelos.md#r103) · [respuesta del fuego en la cocina](fidelidad/cierre-mar.md#r69).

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

[Estate](../game/rooms/mansion.hpp) reserva `seasoned` y `fishSeasoned` para la clase 134 de cada alimento. El pétalo aplicado directamente al pescado cambia su nombre y deja intacta su clase. Al aplicarlo a la carne activa la clase incluso si ya está cocinada. La carne cruda con esa clase se reconoce como condimentada sin guardar información adicional.

## Nombres y compatibilidad de partidas

La etiqueta opcional `TOPPING` guarda una máscara de nombres. Cada bit recuerda una aplicación directa del pétalo que la clase y el estado de cocción por sí solos no permiten reconstruir. Si ambos bits están apagados, se omite la etiqueta.

| Valor | Nombre que se conserva | Condición de carga |
| --- | --- | --- |
| 1 | «carne condimentada» al aplicar el pétalo después de cocinar la carne | La carne está cocinada y tiene la clase 134. |
| 2 | «pescado condimentado» al aplicar el pétalo directamente al pescado crudo o cocinado | El pescado ya se recogió. |
| 3 | Ambos nombres | Se cumplen las dos condiciones. |

Meter un alimento en la olla conserva su marca de nombre durante la cocción, incluso al guardar y volver a cargar. Al extraerlo, se borra solo su bit y se muestra el nombre de estofado. La clase que ya tuviera se conserva y una olla picante la activa si faltaba. La entrega de carne a los caniches también limpia la marca de nombre de esa ración.

En las partidas antiguas, `fishSeasoned` podía representar una aplicación directa del pétalo. Al cargar una partida de Mêlée con esa marca activa, el motor conserva la clase si el pescado está cocinado y la olla es picante. Es una inferencia porque el formato anterior no indicaba el orden de las acciones. En los demás casos comprueba que el pescado se haya recogido, desactiva `fishSeasoned` y añade el bit de valor 2 a `TOPPING`.
