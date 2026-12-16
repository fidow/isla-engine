# Herman en la cima y en la charca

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
los textos de otras salas de SC 92 aunque aquí se estudien solo dos entradas.

## Aparición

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
en ambas salas. SC 95 fija la animación 3, espera 900 unidades y llama a
SC 94 con la bandera F. La excepción de la sala 25 omite esta espera.
SC 92 restaura el guion de verbos, el cursor y el control en 1CC4–1CD3.

SC 94 aplica clases 5 y 13. En la cima vuelve a (120,141), espera, aplica
150 y 148 y baja a (120,165). En la charca vuelve a (154,190). Tras
terminar la marcha, 008B retira al actor de la sala. Si el jugador sale
antes, EX de la cima (002B–0037) y EX de la charca (0015–0021) paran
SC 95 y 94, retiran al actor 7, restauran `Var[116]` a 10 y borran el
bit 380. Se conservan las marcas 360 y 363 y el progreso de las preguntas.
