# Herman en la cima, la charca, la explanada, las playas y el fuerte

Véanse las [mediciones y limitaciones de esta revisión](fidelidad/isla.md#herman-cumbre-y-desenlace-del-lanzamiento). [La sonda de voces](fidelidad/isla.md#voces-y-rótulos-del-mapa) mide dónde habla Herman en las visitas cuando cambia la escala del personaje y cuánto dura cada frase en el poblado.

La [sonda de entregas](entregas_isla.py) comprueba [los objetos que se pueden ofrecer a Herman y la primera entrada en el fuerte](fidelidad/isla.md#entregas-y-respuestas-de-inventario).

Desde la raíz, `python research/herman.py` compara `game/dialogues/herman.json`
con `src/salas/DISK_0007/LE/LF_0020/SC_0092.sc` y verifica instrucciones
de entrada, conversación y salida de los listados. Es una comprobación de
fuentes y textos. La animación, el reloj y la persistencia del juego requieren
pruebas de ejecución independientes.

## Textos

Cada clave `hermanXXXX` usa el desplazamiento hexadecimal de la instrucción
que contiene `Text`, con cuatro cifras en mayúsculas. Cada `wait()` separa
dos páginas de la misma lista para `RootReturn::page`. Se decodifica CP850,
con 0F como ™, acento grave como comilla doble y ^ como puntos suspensivos.
Hay 108 grupos con 145 páginas. Once son separadores `print(255)` de un
espacio que se conservan en el archivo y se omiten al hablar. Los textos
de `VerbOps` identifican las respuestas del jugador. También se incluyen
los textos de otras salas de SC 92 además de los encuentros estudiados aquí.

## Aparición en la cima y en la charca

En `src/salas/DISK_0008/LE/LF_0011/RO` y `LF_0040/RO`, EN prepara el
traje 75 y los guiones 92 a 95, activa el guion local y asigna 93 a
`Var[116]` si queda pendiente el encuentro de esa sala. Ambos guiones
esperan detectar movimiento de Guybrush, hacen `delay(120)` y esperan a que
termine de andar. La segunda comprobación de la marca evita repetir la
escena. Herman es el actor 7, con color de voz 14 y clases 133, 141, 150 y 148.

| Sala | Entrada | Trayecto hasta SC 92 |
|---|---|---|
| 11, cima | EN 0086, LS 206 0000–0096, bit 360 | Espera además a que termine LS 205. Marca el encuentro, fija escala 140, sale de (120,165) hacia (120,141), aplica clases 22 y 20, se recoloca en sus coordenadas reales y se acerca a distancia 30. Espera al final de SC 92. |
| 40, charca | EN 0083, LS 202 0000–005D, bit 363 | La rama del agua en EN 006C–007F converge antes de la comprobación. Marca el encuentro y sale de (154,190) directamente hacia Guybrush a distancia 30, sin escala explícita. Termina al lanzar SC 92. |

## Explanada de la Cabeza de Mono

En `src/salas/DISK_0007/LE/LF_0005/RO/OC_0064.sc`, la salida de la jungla
carga la sala 12 por el objeto 139 y manda a Guybrush a (224,136). Los
listados de la explanada se encuentran en `DISK_0006/LE/LF_0012/RO`.

### Cuándo impide el mono la aparición de Herman

EN 007A consulta `isScriptRunning(43)`. Si el guion sigue activo, carga
los trajes 6 y 74 y fija el bit 364. En 0094 ese bit impide cargar el
traje 75 y los guiones 92 a 95 e iniciar LS 208. La comprobación precede
a la llegada visible del mono. El estado de la puerta 147 afecta a las
zonas de paso 9 a 12 y ambas ramas llegan a la comprobación de SC 43.

- En `DISK_0007/LE/LF_0021/RO`, LS 202 acepta los plátanos 273, 274, 275,
  298 y 299. LS 203 incrementa `Var[144]` e inicia SC 43 tras cada entrega.
  En `LF_0021/SC_0043.sc`, 004E–0062 distingue el seguimiento desde el
  quinto plátano. Antes de ese umbral, fuera de la sala 21, el guion puede
  detenerse al superar 30 de desplazamiento desde su referencia inicial.
  EX de la sala 2 también lo detiene si el contador sigue por debajo de 5.
- EN de las salas 2 a 5 vuelve a iniciar SC 43 si el actor 2 está en la
  misma sala y el contador alcanza 5. Con ese nivel de seguimiento y al
  pasar a la sala 12, SC 43 espera ocho ciclos en 0180–0187 y comprueba
  que Guybrush siga allí antes de situar al mono en el objeto 139.
- LS 204 de la explanada inicia LS 205 si SC 43 sigue activo en 0054.
  LS 205 lo detiene en 000D y dirige al mono al objeto 149. El bit 364
  se conserva incluso tras salir. Por eso el contador de plátanos por sí
  solo no permite reconstruir si queda pendiente la escena de Herman.

### Recorrido y conversación

1. Con el bit 364 libre, LS 208 espera a que la distancia de Guybrush al
   objeto 140, cuyo destino es (756,126), sea estrictamente menor de 200.
   LS 209 espera después a que el centro de la cámara alcance 684. La
   segunda espera ya no consulta la distancia al objeto.
2. LS 209 abre la escena, fija el bit 364 y asigna 93 a `Var[116]` en
   000A–000F. Detiene a Guybrush con la orden 255. Herman usa el traje 75,
   color de voz 14 y clases 133 y 141. Aparece en (centro de cámara − 180,90).
3. Si Guybrush está en x ≤ 700, Herman se acerca a distancia 30. Si está
   más a la derecha, Herman camina a (660,127) y Guybrush a (693,127).
   El guion espera a ambos en esta última rama, cierra la escena e inicia SC 92.
4. El saludo usa 0155 y 0184. Las opciones 05E8, 0638 y 0727 corresponden
   a los verbos 120, 121 y 122. En la primera charla breve, 05E8 obtiene
   07AB y 07EF y las otras dos obtienen 0806. En la rama de 081E, 05E8
   obtiene 0898, 0638 recibe 0A36 y 0A48 y 0727 sigue la despedida común.
   Al hablar del préstamo en 1ACB–1AD5, Herman ejecuta la orden 249 y
   espera a terminar el giro antes de continuar.

### Salida por la jungla

SC 94 0059–007D dirige a Herman al objeto 139, con destino (167,126).
En cada ciclo comprueba si el centro de la cámara menos la x de Herman
supera 180. En cuanto se cumple, lo retira y termina el guion sin esperar
a que alcance el objeto. EX 0015–0021 para SC 95 y SC 94, retira al actor,
restaura `Var[116]` a 10 y borra el bit 380. Si el mono aún sigue a
Guybrush, OC 139 lo devuelve a la sala 5 en (233,97) antes de cargarla.

## Las tres playas de LF 1

SC 1 de LF 10, en 0737, registra `PseudoRoom(1,2,3,4)`. Los identificadores
de esas tres variantes llevan el bit alto de sala virtual. Las entradas a
pie y en barca de los siguientes objetos coinciden con los tres casos de
`src/salas/DISK_0007/LE/LF_0001/RO/EN.sc`.

| Playa | Acceso | Zona desactivada | Saludo si el barco sigue a flote |
|---|---|---|---|
| 130, oeste | LF 3 OC 41 | 2 | 025B, 0286, 02D5 |
| 131, este | LF 5 OC 42 | 4 | 025B, 0286, 02D5 |
| 132, norte | LF 6 OC 77 | 1 | 02A0, 02D5 |

EN 0137 comprueba un único bit 361 para las tres playas. Si sigue libre,
prepara el traje 75 y SC 92 a 95, inicia LS 200 y asigna 93 a `Var[116]`.
LS 200 espera a detectar movimiento, aplica `delay(180)` (tres segundos)
y espera a que se detenga Guybrush. Solo entonces comprueba de nuevo el bit
y lo fija. Salir antes de que se cumpla la espera deja pendiente el encuentro.

Herman aparece en (241,73), con traje 75, voz 14 y clases 133 y 141. Se
acerca a distancia 30, espera a terminar el trayecto e inicia SC 92. El
guion no fija una escala. En `game/rooms/0001.json` el punto inicial está
en el borde superior de la zona 0, entre x 203 y 243, disponible en las tres
playas. Las zonas 0 a 3 usan la tabla 0 y la zona 4 usa escala fija 255.
Con los parámetros [255,110,128,75], `Room::actorScale` calcula 121 en
y 73, 128 en y 75, 150 en y 81 y 252 en y 109. Estos valores describen
la interpolación del motor a partir del mapa.

### Barco hundido y regreso

El bit 436 indica que se ha hundido el barco de Guybrush. La barca con
remos usa otra variable. EN 0003–001C comprueba `Var[142]` para mostrar
el objeto 18 solo en la playa donde se dejó.

- En LF 11 LS 200, con `Var[241] == 2` se ejecuta LS 207. Su primer
  impacto fija el bit 436 en 0031, reproduce el sonido 43 y dibuja el
  objeto 952. Si ya estaba hundido suena el 46. La posición 4 de LS 200
  afecta al platanero y usa el bit 530.
- LF 16 SC 154, en 012B, describe restos flotantes con el bit 436 activo
  y el barco a la vista en la otra rama. LF 25 LS 213, en 01FF, ofrece
  pedir un barco cuando el bit está activo.
- En LF 70 LS 204, 0BDD–0BF3, Guybrush camina a (87,98) con el bit 436
  activo y a (124,98) en caso contrario. SC 128, en 00A2, elige entre
  preguntar por Toothrot (00A7) y mencionar a la tripulación (00FB).
  Estas dos decisiones corresponden a `home.withHerman` en
  `game/cinematics/raiz.hpp`. El verificador contrasta ambas ramas del
  regreso. No simula el impacto ni comprueba cómo se obtiene ese estado.

### Respuestas y salida

SC 92, en 024B–02D5, usa 02A0 si el barco se ha hundido o la playa es
la 132. En las otras dos con barco intacto, Herman ejecuta la orden 246,
comenta lo que ve en 025B y se vuelve hacia Guybrush antes de 0286.
Las dos ramas terminan el saludo con las dos páginas de 02D5.

Los verbos 120, 121 y 122 son 0673, 06BE y 0727. La charla breve responde
a 0673 con 07AB y 07EF y a las otras opciones con 0806. En la rama de
081E, la respuesta sobre Stan lleva a 0935 y 0977, la pregunta sobre la
valentía a 0A36 y 0A48 y la despedida 0727 sigue las reglas comunes.

SC 94, en 0082–008B, vuelve a (241,73), espera y retira a Herman. EX
restablece las zonas 1, 2 y 4, detiene SC 45, 95 y 94, retira al actor,
restaura `Var[116]` a 10 y borra el bit 380. Se conserva el bit 361.

## El fuerte de la sala 80

En `src/salas/DISK_0008/LE/LF_0080/RO`, EN 0027–0042 carga el traje 75 y
los guiones 92 a 95. EN 0090–0093 inicia LS 202 y asigna 93 a `Var[116]`
en cada entrada, incluso si ya se habló con Herman en el fuerte.

**En esta versión se simula el bit 137 con F8.** En el fuerte se puede
seleccionar «Visita de Herman» para activar `fortReady` y obtener el
catalejo por separado. El origen de la marca en los listados es OC 844
0031 y LS 200 0033. El verificador comprueba esas asignaciones originales,
sin dar por implementado el evento que las produce.

### Condiciones y recorrido

LS 202 espera primero el bit 137 y luego que Guybrush posea el objeto 843.
La lente conserva ese identificador. Tras `delay(60)` espera el final de
la marcha. En 001B divide la diferencia entre x y 185 por 15 con truncado
hacia cero. Desde x 171 hasta 199, ambos incluidos, el resultado es cero y
se repite la espera desde 0013. En los extremos x 170 y 200 ya puede entrar.

Herman entra por el objeto 847 en (319,123) con traje 75, voz 14 y clases
133 y 141. Si Guybrush queda a la izquierda de 185, Herman camina hasta
(211,127). En el otro lado camina hasta (179,129). Ambos se miran.

El verificador compara las ocho páginas de LS 202 con cinco claves de
`game/dialogues/playa.json`. Se mantienen los espacios dobles, las mayúsculas
y los saltos de página. El espacio de `print(255)` en 02BF cierra la escena.

| Condición | Páginas y movimientos |
|---|---|
| Primera visita, bit 362 libre | Si pasa la prueba de clase 134 de 843, abre con `hermanFort009F`. Al separar la lente OC 843 asigna la clase 6 y se omite esa frase. En ambos casos siguen las dos páginas de `hermanFort00CE`. |
| Segunda parte de esa presentación | Herman avanza a (201,127) si Guybrush sigue a la izquierda de 185, o al objeto 848 en (174,128) en el otro caso. Dice `hermanFort0122`, se vuelve y añade las dos páginas de `hermanFort0176`. |
| Visitas con el bit 362 activo | Usa las dos páginas de `hermanFort0244` y omite el segundo recorrido. |

### Respuestas en SC 92

El salto de LS 202 en 008E conduce a 02BD y conserva la llamada a SC 92
en 02C5. SC 92 0144–014B omite el saludo genérico. En 0472 se activa el
bit 362 al preparar el primer menú. Las claves siguientes usan el prefijo
`herman` en `game/dialogues/herman.json`. El orden de presentación de
las dos primeras respuestas cambia respecto a los números de verbo.

| Visita | Primera opción | Segunda opción | Despedida |
|---|---|---|---|
| Primera | 0486, verbo 121 | 04EF, verbo 120 | 0727, verbo 122 |
| Posteriores | 052F, verbo 120 | 0592, verbo 121 | 0727, verbo 122 |

La charla breve de 0789–081B responde al verbo 120 con 07AB y 07EF y al
resto con 0806. En la rama de 081E, el verbo 120 recibe 08F6 y el 121
recibe 0A10. Durante la presentación, 0D7B salta a 0DC7 en esta sala y
omite 0D82 y 0DA6. SC 94 devuelve a Herman por 847 y espera hasta quitarlo.
EX 0011–001D para SC 95 y 94, retira al actor 7, asigna 10 a `Var[116]`
y borra el bit 380. Las marcas 137 y 362 sobreviven a la salida.

## Conversación compartida

En 0021–002C el bit 380 permite retomar las preguntas en 0E3F durante
la misma visita. En la primera charla se puede saltar el saludo hasta 0330.
La cima empieza con 0050 y 0073 y ofrece 0350, 0399 y 0727. La charca
empieza con 00D7 y 0113 y ofrece 03EB, 042F y 0727.

- En 0771–081B, si Guybrush tiene el recoge-plátanos 321 se adelanta
  `Var[260]` de 0 a 1. Si sigue a 0, pasa a 1 y cualquier respuesta
  provoca una despedida inmediata tras 07AB y 07EF o bien 0806.
- En 081E–0A90, 0727 permite una salida diferida con 321 o con el contador
  a 2. Las demás opciones, tras su réplica local, pasan al menú común si
  ya vale 2. En otro caso se fija 2 y se inicia la presentación en 0A9A.
  Las cuatro respuestas de 0B4D a 0C2F llevan a la despedida inmediata
  sin 321. Con 321 se puede seguir preguntando o despedirse con demora.
- En 0E3F–12FD las opciones cambian con los bits 368 a 373. Se recuerda
  la historia del naufragio, los vecinos, el rescate, el préstamo, los
  pantalones y la negativa a entregar la llave. La respuesta sobre el
  rescate activa también el bit 512 en 1615. El bit 561 modifica esa
  explicación y oculta 1039. Las preguntas 0F6C y 1039 confluyen en 1A45.
  Tras conocer el préstamo, con 321 aparece 10B0 y sin 321 ni llave 277
  puede aparecer 110F. En 1277 se invoca SC 93 con 321 y se espera su
  final antes de volver a 0E3F. El intercambio tiene sus textos en SC 93.

## Despedida

En SC 92, 1CA0 lanza SC 94 de inmediato. La alternativa 1CAD lanza SC 95
en las salas descritas. SC 95 fija la animación 3, espera 900 unidades y llama a
SC 94 con la bandera F. La excepción de la sala 25 omite esta espera.
SC 92 restaura el guion de verbos, el cursor y el control en 1CC4–1CD3.

SC 94 aplica clases 5 y 13. En la cima vuelve a (120,141), espera, aplica
150 y 148 y baja a (120,165). En la charca vuelve a (154,190). Tras
terminar la marcha, 008B retira al actor de la sala. Si el jugador sale
antes, EX de la cima (002B–0037) y EX de la charca (0015–0021) paran
SC 95 y 94, retiran al actor 7, restauran `Var[116]` a 10 y borran el
bit 380. Se conservan las marcas 360, 361, 363 y 364 y el progreso de las preguntas.
