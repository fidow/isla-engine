# Los cinco plátanos

Véanse las [mediciones y limitaciones de esta revisión](fidelidad/isla.md#mono-y-marcha).

Desde la raíz, `python research/platanos.py` comprueba las cabeceras de los
objetos, los guiones de recogida y entrega y los textos de
[`playa.json`](../game/dialogues/playa.json). Lee los listados de
`src/salas` y decodifica los textos en CP850. En la descripción de OC 272
une con un espacio las dos líneas separadas por `newline()`. Conserva los
espacios dobles del resto de las frases. Es una verificación de fuentes,
sin ejecutar el juego ni probar partidas guardadas.

## Identidad y recogida

Los cinco objetos se llaman «plátano». El verbo 90 propone Mirar (9).
Mirar cualquiera de ellos produce «Es amarillo.» y puede usar la misma
clave `beach273`. Solo el 273 tiene una entrada propia para Recoger (11).
SC 1 de LF 10, en la rama 09A7 de inicio especial 4444, recoge expresamente
los tres primeros en la sala 20 y los dos restantes en la 25.

| Objeto | Mirar | Cómo se obtiene en la partida |
|---|---|---|
| 273 | LF 20 OC 273, 002B | Suelto en la playa por 003B o con el racimo si sigue disponible |
| 274 y 275 | LF 20 OC 274 y 275, 0028 | OC 278, bucle 0038–0047 |
| 298 y 299 | LF 25 OC 298 y 299, 0028 | OC 309, bucle 0050–005F |

En [la playa](../src/salas/DISK_0007/LE/LF_0020/RO), OC 270 y 272 describen
el árbol y la fruta aún en él (`beach270` y `beach272`). En LF 11 LS 200,
00ED–010B, la posición 4 activa una sola vez el bit 530 y muestra el racimo
278 con estado 1 y clase 24. Su descripción es `beach278`. Recogerlo
comprueba primero la clase 24 del 273. Solo si la conserva se recoge también
el plátano suelto. Después se recogen 274 y 275, se pone a cero el estado
de ambos y se oculta el racimo mediante estado 0 y clase 152. Así se evita
duplicar el 273 si ya se recogió o se entregó.

En [la aldea](../src/salas/DISK_0008/LE/LF_0025/RO), Mirar y Recoger el
cuenco 975 consultan el estado de 309. Las cuatro ramas corresponden por
orden a `villageBowl`. Si el estado vale 0, recoger el cuenco delega en
`doSentence(11,309,0)`. El 309 también tiene descripción propia
(`villageFruit`). Tras recoger 298 y 299 actualiza el dibujo de 309, le
asigna la clase 152 e inicia LS 202 de la aldea. Si se ofrece cualquiera
de los cinco plátanos a los habitantes, LS 203 de esa sala reúne las cinco
ramas en 02C1, `villageRejectFruit`.

## Entrega al mono

Los guiones locales siguientes pertenecen a [la jungla, LF 21](../src/salas/DISK_0007/LE/LF_0021/RO).
Al entrar, EN asigna 202 a `Var[116]`, activa los guiones de verbos 204 y
frases 205 y asigna la clase 133 al mono (actor 2). EX devuelve 10 a
`Var[116]`. En LS 204, al elegir Dar con un objeto seleccionado y pulsar
sobre el mono, se exige el traje 6. Si aún está arriba responde `monkeyWait`.

SC 2 de LF 10, 003F–0127, tramita Dar (3). Los cinco plátanos carecen de
ese verbo propio y el destinatario tiene la clase 133, así que se llama
al guion de `Var[116]` con el objeto como primer argumento. LS 202 hace
que ambos actores se miren y espera sus giros. Las comparaciones 0010,
0020, 0030, 0040 y 0050 pasan respectivamente 273, 274, 275, 298 o 299 a
LS 203. Cualquier otro objeto llega a `monkeyRefuse` y solo se reanuda
LS 200 si SC 43 está inactivo.

LS 203 cambia el dueño del objeto elegido primero a 0 y después a 14.
Incrementa `Var[144]` una vez antes de la animación y devuelve el control
de verbos a SC 4. Las pausas son instrucciones `breakHere()`.

| Desplazamiento | Acción | Pausas hasta la siguiente acción |
|---|---|---:|
| 0014 | Mono, animación 9 | 4 |
| 001B | Guybrush, animación 10 | 3 |
| 0022 | Guybrush, animación 3 | 6 |
| 002C | Mono, animación 10 | 21 |
| 0044–0047 | Mono, animación 3 e inicio de SC 43 con bandera F | 1 |

SC 43 se inicia en cada entrega. El [seguimiento entre salas](herman.md)
depende del umbral de cinco. Al mirar al mono, LS 205 muestra
`monkeyHungry` con cero o una entrega, `monkeyMore` con dos a cuatro y
`monkeyHappy` a partir de cinco.
