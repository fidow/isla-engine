# Dar un objeto y el gesto de SC 10

Ejecutar `python -B research/entrega.py` desde la raíz. El [verificador](entrega.py) localiza los bloques en la copia de `MONKEY` mediante [bloques.py](bloques.py). Compara los 69 bytes de instrucciones de SC 10, los tramos de SC 2 que deciden la entrega y los desvíos de sala. Contrasta también las referencias literales en los listados de `src/salas`. Las direcciones son hexadecimales. Los identificadores y tiempos son decimales.

## El gesto

[SC 10](../src/salas/DISK_0001/LE/LF_0010/SC_0010.sc) recibe el objeto en Local[0], el actor que lo ofrece en Local[1], el destinatario en Local[2] y la pose en Local[3]. En 0000 abre una escena con argumento 2. Si la pose vale cero, 0005–000A le asigna 10. En 000F–0014 orienta primero al destinatario hacia quien entrega y luego al emisor hacia el destinatario.

| Dirección | Acción | Unidades transcurridas | Paso de F7 |
|---|---|---:|---:|
| 0019–001B | Dos cesiones y pose del emisor | 12 | 6 |
| 0020–002E | Espera de 15, pose del receptor y cambio de dueño si el objeto es distinto de cero | 30 | 15 |
| 0033–0037 | Espera de 15 y pose 3 del emisor | 48 | 24 |
| 003B–0044 | Espera de 15, pose 3 del receptor y fin de escena | 66 | 33 |

El salto de 0029 omite solo el cambio de dueño. Con objeto cero se conservan ambos gestos. SC 10 no contiene desplazamiento, diálogo, sonido ni una comprobación propia de la distancia.

**R37. Cadencia corregida y cubierta.** [La sonda del planificador](ordenes_dos.py) ejecuta el guion de la copia local con el intervalo 6 fijado por SC 1. Cada espera de 15 se reanuda en el tercer ciclo. En las cuatro combinaciones de objeto 0 o 333 y pose 0 o 7 se miden los ciclos 2, 5, 8 y 11. El punto de cambio de dueño se alcanza solo con objeto. La prueba aísla los efectos de dibujo y de escritura sobre un inventario real. [Handover](../game/cinematics/entrega_objeto.hpp) usa esos tiempos. [El ensayo de la llave](../tests/prueba_salas.cpp) comprueba las poses, el propietario, el final de la acción, la pausa y la cancelación en los pasos 14 y 15. Se prepara con `python tests/editor_crear.py --cxx` y se compila con `build/prueba-salas` como directorio de inclusión de `recursos.hpp`. La activación en partida ordinaria queda limitada a la evidencia de selección que se detalla a continuación.

## Cómo decide SC 2

SC 1 bloquea y carga SC 10 en 054B–054E. En 0794–0799 establece SC 2 como controlador de órdenes y SC 4 como controlador de verbos. En 07AE asigna 10 a **Var[111]**. Esa instrucción no establece el valor de Var[116].

En [SC 2](../src/salas/DISK_0001/LE/LF_0010/SC_0002.sc), Local[0] es el verbo, Local[1] el primer objeto y Local[2] el destino. En 003A copia el protagonista en Local[3]. La rama Dar usa el verbo 3. La prueba de clase 133 corresponde a la presencia de la clase 5, codificada como 128 + 5. El directorio 0O de `000.LFL` contiene ese bit de inicio en 164, 310, 332, 350, 408, 418, 475, 637, 720, 770 y 972, todos superiores a 12.

- **Destino mayor que 12, 0046–00A5.** Sin clase 133 continúa en 0140. Con ella, si el dueño del primer objeto es 15 y tiene la clase 135, encola Dar y Recoger (11). En la vía de aproximación camina salvo que lo impida el bit indicado en 007C, espera y exige distancia de 32 o menos. En 009A ejecuta la entrada 80 del destino con el primer objeto como argumento. Por ejemplo, OC 720 tiene esa entrada en 0059 y llama a SC 136 para [Carla](carta_carla.md).
- **Destino de actor, 00A8–00EB.** Con dueño 15 pasa a 0230 para encolar la orden y Recoger. En otro caso intenta acercarse al actor salvo que el bit de 00B7 lo impida. Tras esperar, admite una distancia máxima igual al ancho del emisor más la mitad entera del ancho del destinatario más 4.
- **Prioridad, 00F2–013D.** Si el primer objeto tiene entrada 3, orienta a los actores y ejecuta esa entrada con el destinatario. Solo en ausencia de esa entrada comprueba la clase 133 del actor. Si falla, encadena SC 3. Si se cumple, en 0127 ejecuta el número de guion de **Var[116]** con tres argumentos, en orden objeto, emisor y receptor. Así, cuando el número es 10 queda sin especificar la cuarta posición que selecciona la pose.

## Desvíos y alcance

El verificador registra las 15 asignaciones literales de Var[116] y la lectura de SC 2. Las siguientes son las direcciones de las instrucciones, sujetas a las condiciones de cada visita.

| Sala | Selección especial | Asignación de 10 |
|---|---|---|
| 1 | EN 015D → 93 | EX 003D |
| 11 | EN 00AC → 93 | EX 0032 |
| 12 | LS 209 000F → 93 | EX 001C |
| 21 | EN 0020 → 202 | EX 0000 |
| 25 | | EX 0074 |
| 36 | | LS 201 006B y EX 0014 |
| 40 | EN 008B → 93 | EX 001C |
| 80 | EN 0093 → 93 | EX 0018 |

Las altas literales de clase 133 en actores afectan a Herman (7) en las cinco salas con selector 93, al mono (2) en la 21 y a los hermanos (3 y 4) en la 51. [Herman](herman.md) tiene su propia entrega. SC 93 en 0023 comprueba el recogedor 321, en 0033 lo retira y en 00BE da la llave 277 al protagonista. LS 202 de la sala 21 en 0010–0017 reconoce el plátano 273 y llama a LS 203.

**El circo.** EN 51 inicia LS 204 en 004E y LS 207 en 0072. Aunque LS 204 en 004C y 0053 asigna clase 133 a ambos hermanos, LS 207 en 0DAC instala LS 200 para los verbos y en 0DBB espera el bit 103. SC 4 en 03D5–03E1 prepara la selección del destinatario. LS 200 comprueba Dar, el objeto y el actor bajo el cursor. Tanto 3 como 4 conducen a 0021. Allí Guybrush camina hasta (243,135), se gira y compara el objeto con 333. Una entrega incorrecta hace hablar al hermano elegido en 0090. La cacerola activa el traje 40, las poses 6 y 7 y el bit 103. Usar la cacerola en el inventario vuelve también a 0021 desde 0125. La retirada de 333 se hace después en LS 203, 00CB. Se conserva la [secuencia propia del circo](circo.md).

## Activación del selector 10

**Comparación directa en una orden preparada.** Ejecutar `python -B research/selector_entrega.py`. [La sonda](selector_entrega.py) ejecuta EX 36 en 0014 y toma las anchuras y clases de la carpa. Inyecta en SC 2 la orden Dar 333 con el emisor 1 en (243,135) y los receptores 3 o 4 en (212,138) o (283,138). Reanuda el guion tras la marcha. Los tres actores tienen ancho 24. Las distancias 31 y 40 pasan el límite de 40 y en 0127 el intérprete abre SC 10 con los locales 333, 1, destinatario y 0. En 0005–000F el último pasa a 10. A distancia 41 se llega a 013D. Con 312 se alcanza 00FE porque el objeto tiene entrada propia.

**Controles de la sala.** Con el controlador instalado por LS 207 y las [franjas del traje 27](hermanos.py), los clics sobre (212,110) y (283,110) inician LS 200. Al reanudar tras la aproximación, ambos hermanos toman 0039 para 333 y 0090 para 497. La reinicialización de los actores 3 y 4 en las salas 36 y 25 quita la clase de entrega.

**Otros actores y límite.** Con la misma orden de SC 2, el monedero y posiciones cercanas preparadas, las cinco altas de Herman seleccionan SC 93. Al despedirse, SC 94 retira la clase. Si se sale durante la visita, EX aparta al actor 7 antes de restaurar 10 y LS 218 de la sala 25 lo reinicializa sin la clase. El mono selecciona LS 202 y EX 21 retira la clase al salir. En todos los casos sin clase se llega a 0137. La prueba aísla los cambios de clase, la selección y la bifurcación, sin reproducir el recorrido completo. No se ha identificado una entrega ordinaria que invoque SC 10 en los ocho casos examinados. La búsqueda literal no excluye escrituras calculadas. Véanse [R37](fidelidad/ordenes.md#r37-dar-un-objeto) y el [resumen de pruebas](fidelidad/comercio.md#selector-de-entrega).
