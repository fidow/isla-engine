# El cocinero y la puerta de la cocina

Los listados de la sala 28 registrados en [cobertura.csv](cobertura.csv) permiten distinguir las órdenes sobre la puerta de las demás órdenes sobre el escenario.

- EN 009E asigna el control de verbos a LS 202. LS 202 001C–002F entrega a LS 203 las acciones sobre la puerta 323.
- LS 203 0019–0035 distingue las posiciones a ambos lados de X 310. Cuando el cocinero está en la sala y su coordenada X es menor o igual a 310, la acción 255 lo detiene y se cancelan LS 216 y 217. No se reanuda la marcha al terminar de abrir o cerrar.
- LS 202 0032–005B vuelve a iniciar LS 216 al pulsar en otra zona si quedan pruebas por completar y el cocinero está parado en la sala detrás de la cortina. LS 205 0046–0050 inicia también LS 216 al regresar de la cocina.
- LS 216 0041–005C elige un objeto entre 341 y 369 y comienza a vigilar su ocupación. Puede repetirse el destino. Un nuevo sorteo no garantiza una mesa diferente.

## Qué orden llega a la puerta

En [EN 009E–00A3](../src/salas/DISK_0002/LE/LF_0028/RO/EN.sc) se instala LS 202 y se bloquea la zona 10. [EX 0000](../src/salas/DISK_0002/LE/LF_0028/RO/EX.sc) restaura SC 4. En [LS 202 0000–002F](../src/salas/DISK_0002/LE/LF_0028/RO/LS_0202.sc), un clic de escena vuelve a bloquear esa zona. Con botón secundario y sin preposición pendiente se copia la sugerencia de 181 a 107. Si 108 vale 323 se encadena LS 203. Al pulsar en otra parte se detiene LS 203 y se comprueba si corresponde reanudar al cocinero. Las demás entradas pasan a [SC 4](../src/salas/DISK_0001/LE/LF_0010/SC_0004.sc).

[LS 203](../src/salas/DISK_0002/LE/LF_0028/RO/LS_0203.sc) cancela la frase en curso en 0000. A partir de tres pruebas (variable 195, [SC 68 0092](../src/salas/DISK_0001/LE/LF_0010/SC_0068.sc)) salta directamente a 0055 y encadena SC 4. Antes de ese umbral ordena caminar hacia 323 en 0009 y consulta la sala y la X del actor 6 **antes** de esperar al protagonista.

| Estado del cocinero | Decisión de LS 203 |
| --- | --- |
| En el bar, X mayor que 310 | 0025–002B inicia LS 215 y SC 11 y detiene el guion actual. La orden original no se ejecuta sobre 323. |
| En el bar, X menor o igual que 310 | 0030–0037 detiene al actor y a LS 216 y 217. Continúa por SC 4 en 0055. |
| Fuera del bar | 003A–0053 espera la llegada, consulta la entrada del verbo 107 en 323 y la ejecuta si existe. Tanto si existe como si falta, llama a SC 11 y termina. |

[SC 11](../src/salas/DISK_0001/LE/LF_0010/SC_0011.sc) recupera el verbo de 111 y limpia objetos y preposición. [OC 323](../src/salas/DISK_0002/LE/LF_0028/RO/OC_0323.sc) sugiere Abrir (1) en estado 0 y Cerrar (2) en el otro caso. Usar (8) llama a [SC 31](../src/salas/DISK_0001/LE/LF_0010/SC_0031.sc), que ordena cerrar si está abierta y abrir en otro caso. Ir a (10) solo arranca [LS 218](../src/salas/DISK_0002/LE/LF_0028/RO/LS_0218.sc) si el estado es 1. Este habilita la zona 10, lleva al protagonista a (660,120), espera su llegada, detiene el sonido de la variable 75 y entra en 41 por 894.

## Zona 10 y regreso por la puerta 894

EN 28 en 009E–00A3 instala LS 202 para los verbos y bloquea la zona 10. LS 202 en 0000–0007 repite el bloqueo para cada clic de escena. El bloque BX del bar guarda la zona 10 como un segmento entre (638,116) y (591,126). La restricción se aplica en el guion, por eso el valor de partida del bloque es cero.

El punto de llegada de OC 323 es (595,125). Con la zona 10 bloqueada, las rutinas BD0C y B81C y el motor lo ajustan a (593,127) en la zona 9. Con la puerta abierta, LS 218 empieza una escena de tipo 2, habilita la zona 10 en 0005 y pide caminar a (660,120) en 0009. El fondo mide 640 píxeles de ancho. La marcha desde (550,120) tarda seis ciclos en llegar a la puerta y otros seis en terminar en (638,116). El destino solicitado queda fuera del fondo. LS 218 espera al protagonista en 0010, termina la escena en 0014, detiene el sonido de la variable 75 en 0015 y carga la cocina por 894 en 0018. EX 28 devuelve el control de verbos a SC 4.

La puerta de la cocina tiene su punto de llegada en (51,129), zona 0. En LF 41, OC 894 en 002A–003E llama a SC 25 y 26 con el par 894, 323 y a SC 31 para Usar. Ir a, en 0042–0050, exige estado 1 y regresa al bar por 323. EX 41 retira al actor 7 y libera las reservas de SC 65 y del efecto 48. Al volver al bar se reaplica el bloqueo de la zona 10. Antes de completar las tres pruebas, si se ejecuta LS 205 y la sala anterior es 41, en 0046–0050 inicia LS 216 sin pasar por el cierre de 0053.

`python -B research/cortina.py` verifica en los discos LS 202, 203 y 218, los verbos de ambas puertas, los tramos de EN y LS 205, las salidas y la geometría BX de las dos salas. La proyección (593,128) de esa prueba pertenece al modelo simplificado de `editor/caminos.py`. [El contraste directo del motor](fidelidad/taberna.md#r59-y-r145-sala-28-y-entrada-en-la-cocina) usa [la marcha de la copia local](taberna_dos.py), que da (593,127) y comprueba los doce ciclos.

## Aviso desde la cocina y nueva salida

Abrir en OC 323 002A–0042 consulta si corre [LS 211](../src/salas/DISK_0002/LE/LF_0028/RO/LS_0211.sc). Si corre, activa [LS 214](../src/salas/DISK_0002/LE/LF_0028/RO/LS_0214.sc). Esta condición es más específica que la ausencia del actor. Si LS 211 no corre, Abrir llama a SC 25 con 323 y 894.

1. LS 214 0000–000B inicia una escena de tipo 2, llama a SC 25 con **solo 323** y espera 30 unidades.
2. En 000F–0039 muestra dos páginas de aviso en (280,80), color 11, mediante el emisor 255. Espera al final del mensaje.
3. En 003B–0046 llama a SC 26 con **solo 323**. Cede al menos una vez y vuelve a comprobar mientras siga activo SC 26. En 004B inicia LS 212 y en 004E termina la escena.

[LS 212](../src/salas/DISK_0002/LE/LF_0028/RO/LS_0212.sc) espera 300 unidades en 0000 y otras 300 en 0004. Tras 306 pasos (10,2 s) comprueba primero LS 220 (conversación de los jefes) y después LS 203. Si alguno está activo vuelve a **0004**, con reintentos cada 153 pasos (5,1 s). Cuando ambos están libres inicia LS 216 en 0020. LS 214 no cancela expresamente LS 211. Este tiene su propio sorteo de 30 a 50 segundos y vuelve a 0003 si encuentra LS 220 o LS 203. Al reaparecer el actor, [LS 216 0017–001B](../src/salas/DISK_0002/LE/LF_0028/RO/LS_0216.sc) detiene ambos temporizadores. Por ello los 306 pasos describen el primer intento de LS 212, sin garantizar que sea el primero de los dos guiones.

## Aviso con el cocinero visible

[LS 215](../src/salas/DISK_0002/LE/LF_0028/RO/LS_0215.sc) inicia otra escena de tipo 2. Los tiempos se cuentan desde el primer alto del cocinero. Cada `delay` termina cuando el contador pasa a ser negativo. El [planificador](fidelidad/taberna.md) descuenta seis unidades por ciclo de tres pasos.

| Desplazamiento | Orden | Tiempo acumulado |
| --- | --- | --- |
| 0005–0008 | Detener al cocinero con 255 y orientarlo hacia el protagonista | 0 |
| 000C–0010 | Esperar 18 unidades y comenzar el aviso de dos páginas del actor 6 | 0,4 s, 12 pasos |
| 0033–0037 | Esperar 24 unidades y detener al protagonista con 255 | 0,9 s, 27 pasos |
| 003B–003F | Esperar 6 unidades y orientar al protagonista hacia el cocinero | 1,1 s, 33 pasos |
| 0044–0046 | Esperar a que termine el mensaje y cerrar la escena | Variable |

El aviso se solapa con las dos últimas demoras. En 0047–0056 se vuelve a leer la X del **cocinero**. Por debajo de 520 se inicia LS 216. Desde 520 inclusive, 0059–0089 abre una segunda escena de tipo 2, cancela LS 216 y LS 217 y ordena al cocinero acercarse a 323. Al llegar llama al verbo 1 de 323, aplica las clases 150 y 149 al actor, lo lleva a (660,123) y espera a que llegue. Después llama al verbo 2 de 323, inicia LS 211 y termina la escena. El destino (660,123) difiere del recorrido del protagonista en LS 218.

## Apertura, cierre y control de la escena

[SC 25](../src/salas/DISK_0001/LE/LF_0010/SC_0025.sc) y [SC 26](../src/salas/DISK_0001/LE/LF_0010/SC_0026.sc) usan `VAR_ME` cuando el primer parámetro es cero. SC 25 solo actúa en estado 0. Si se cumple la comprobación de ausencia de clase 6, fija el estado en 1 y reproduce el sonido 2. Si falla muestra la frase de puerta cerrada de 003A. SC 26 solo actúa en estado 1, fija el estado en 0 y reproduce el sonido 3. En ambos casos se copia el estado al segundo objeto solo si se suministra y se cumple la comprobación de ausencia de clase 11. En el directorio 0O de 000.LFL, 323 y 894 parten de los bytes `00 40 00 0f`, con la clase 15 y sin las clases 6 y 11. La puerta normal del bar pasa (323,894) y [la de la cocina](../src/salas/DISK_0002/LE/LF_0041/RO/OC_0894.sc) invierte el orden. El aviso de LS 214 omite el segundo objeto en ambas llamadas.

El `delay(30)` de LS 214 equivale a 0,6 segundos o 18 pasos a 30 Hz. Las esperas de actor y mensaje dependen de la llegada y del texto. Un `breakHere` cede al planificador y no representa otra espera de 30 unidades. [SC 1 0041 y 060A–060F](../src/salas/DISK_0001/LE/LF_0010/SC_0001.sc) asigna Esc (27) y registra [SC 18](../src/salas/DISK_0001/LE/LF_0010/SC_0018.sc) y [SC 19](../src/salas/DISK_0001/LE/LF_0010/SC_0019.sc). La escena 2 deshabilita temporalmente el cursor y la entrada del usuario, congela guiones y al terminar restaura el control. Ese tipo omite la limpieza general de frase de los dos controladores. Ninguno de LS 203, 212, 214, 215 ni SC 25 y 26 contiene un `beginOverride` que señale un destino para saltar la escena. Los listados no justifican usar Esc para cancelar un aviso completo ni para saltarse su cierre o su temporizador.

## Ejecución en el motor propio

En el motor propio, `Service::waitBehindCurtain` borra la ruta y `resume` vuelve a planificar desde el punto de parada. Se conserva la coordenada límite de los listados. El marcador opcional `@CURTAIN` de la partida 23 se interpreta después de reconstruir el movimiento hasta la parada. `@DETOUR` admite cero pasos para poder guardar justo al elegir destino. Las partidas sin el nuevo marcador conservan su movimiento anterior.

Cuando el cocinero se encuentra en la sala, el clic en 323 con X mayor de 310 inicia el aviso. La comprobación de los 520 píxeles distingue el desvío hacia otra mesa de la vuelta a la cocina. Se impiden nuevas órdenes de movimiento y el guardado hasta que acaba el aviso y, en su caso, el regreso al interior. Esc retira las páginas pendientes, sin saltarse las demoras de movimiento ni el cierre de la puerta.

El texto se lee de `kitchenInside` y `kitchenVisible` en el libro de la taberna. El aviso desde dentro utiliza la posición de pantalla (280,80). Tras el cierre, `@WAIT212` conserva la espera corta y `@POLL211` permite recuperar el reinicio de la ordinaria. La lectura sigue admitiendo `@RECHECK`. Los dos plazos se descuentan de forma independiente y LS 216 los cancela al salir. Si el primer intento corto encuentra LS 220 o una orden sobre 323, el plazo de reintento es de 153 pasos.

La [ejecución de ambas ranuras y comparación de recorridos](fidelidad/taberna.md) detalla las dos proyecciones de la puerta, el aviso, el gesto de los jefes y el alcance de las mediciones. La selección de la mesa parte del generador de la ciudad y la sonda fija cada uno de los destinos por separado.
