# Catalejo, lente y sol

Véanse las [mediciones y limitaciones de esta revisión](fidelidad/isla.md#grieta-presa-y-óptica).

Este contraste amplía [las siete vistas del catalejo](catalejo.md) y [las acciones a distancia](distancia.md). La copia local contiene OC843 en `DISK_0008/LE/LF_0080/RO`, SC154 en `LF_0016` y el guion de la lente en `LF_0015/RO/LS_0200.sc`. Los desplazamientos de instrucciones son hexadecimales. LS200 de la sala 16 es otro guion, el giro de la escultura.

## Cómo elige la acción OC843

El directorio `0O` da a 843 la máscara inicial `0x008060`, con las clases 134, 135 y 144 y propietario 15. OC843 002C sugiere Mirar. Coger en 0032 ejecuta `pickupObject(843)`. Abrir en 0036–0076 dice «Dentro hay una buena lente.», cambia el nombre a «lente» y ejecuta `setClass(843,[6,130])`. La operación quita 134 y añade 130 sin cambiar el identificador ni el propietario. Volver a abrir deriva a SC3, «No parece que se abra.».

SC4 03BE–03D0 consulta SC8 para Usar. El catalejo entero carece de las clases 129 a 132 y se usa directamente. La lente tiene la clase 130 y espera un segundo objeto con la preposición «con». SC2 020D–023D puede recoger antes el objeto de clase 135 si sigue en el suelo. En 039A entrega el segundo objeto en el primer argumento del OC.

* **Usar**, 0077–00B5, consulta primero la variable 242. Si está activa llama al guion indicado y le pasa el otro objeto tanto con el catalejo entero como con la lente.
* **Mirar**, 00B6–0159, comprueba primero la clase 134. Solo el catalejo entero puede delegar. La lente conserva su descripción en todas las salas.

| Sala | EN | EX | Observación |
|---|---|---|---|
| 11, cima | 001F asigna 154 | 0024 borra 242 | La vista usa el punto de 123. |
| 16, terraza | 0079 asigna 154 | 0000 borra 242 | 007E–008D precarga SC154 si el protagonista tiene 843. OC247 0024 lo libera. La vista usa 248. |
| 15, bifurcación | 00B5 asigna 200 | 0008 borra 242 | 008B–0097 precarga el traje 63 si el protagonista tiene 843. |

Las tres asignaciones se producen con independencia del propietario. SC154 0000 exige la clase 134 y en 0009 sustituye el argumento por cero. LS200 de la bifurcación exige la prueba inversa, clase 6 ausente, y el segundo objeto 194. SC3 0000–0005 recupera el verbo de la variable 107 cuando se le llama sin argumento.

| Estado y verbo de 843 | Cima o terraza | Bifurcación | Sin guion en 242 |
|---|---|---|---|
| Entero, Mirar | Panorama de SC154 | «No veo que tenga nada especial.» | «AVISO:» y «Objetos vistos con un catalejo pueden estar más lejos de lo que parece.» |
| Entero, Usar | Panorama de SC154 | «Eso no parece funcionar.» | «Aquí no hay nada que mirar.» |
| Lente, Mirar | «Mis piés son más grandes a través de ésto.» | La misma frase | La misma frase |
| Lente, Usar | «Eso no parece funcionar.» | Con el sol, LS200. Con otro objetivo, «Eso no parece funcionar.» | «Eso no parece funcionar.» |

La tabla describe órdenes que llegan a OC843. Si el primer objeto es la piedra 163, su propio guion decide. En OC163 01BC–01D5 el catalejo entero sirve como metal y la lente deriva a SC3.

## El sol de la bifurcación

El sol 194 tiene las clases 130 y 136. SC2 02B2–02BC permite ejecutar la acción a distancia sin caminar a su punto de aproximación. Cuando el sol es el primer objeto, OC194 002A–0035 marca el bit 542 e invierte la orden con `doSentence(8,Local[0],VAR_ME)`. Al usar la lente como primer objeto, LS200 recibe 194 y marca ese mismo bit en 0010.

OC194 también marca 542 con Ir a, Mirar y la entrada genérica 255. Ir a ordena las animaciones 246 y 3 y dice «Ah, claro. Caminar hacia el sol.». Mirar dice «¡No quiero que el sol me deslumbre!». El verbo 90 de sugerencia termina sin activar la marca. EN 00BA–00E0, si 542 está apagado, cede una vez y dice «Vaya, sí que hace CALOR aquí.». El comentario por sí solo no activa 542.

### Punto de luz y pólvora

LS200 prepara al actor 12 con traje 63 y escala 255. El protagonista gira a la izquierda con 244, espera a terminar el giro y adopta la pose 10. Tras dos cesiones mide la distancia al objeto 191. En la referencia de `motor/engines/scumm/object.cpp`, `getObjActToObjActDist` ajusta el destino a la zona transitable y `getDist` devuelve el máximo de las diferencias absolutas de ambos ejes. Con la presa intacta el punto (255,136) ya está en la zona 3.

| Condición | Resultado |
|---|---|
| Distancia de hasta 5 | En 0046–005F el foco aparece en (232,115) durante trece cesiones. Se retira antes de comprobar la pólvora. |
| Distancia mayor y X del protagonista menor que 80 | En 0078–00AE se resta 20 a X y se comprueba si el resultado es menor que 60. Dice «Hay demasiada sombra por aquí.» y no se muestra el foco. |
| Distancia mayor y X de al menos 80 | En 00B1–00CF el foco aparece en (X − 20,Y) durante trece cesiones. No se comprueba la pólvora. |

OC191 y OC192 admiten 845. Ambos dibujan 193 y quitan su clase 152 con la operación 24. Solo después del foco cercano, LS200 0062–0072 comprueba la ausencia de esa clase en 193, vuelve a ponerla y encadena SC44. En las rutas sin explosión devuelve al protagonista a la pose 3. La lente se conserva. El uso del pedernal en OC163 es una vía separada para encender la carga.

## Tiempos y comprobación

Con seis unidades de reloj por cesión en SC1 y la adaptación a 30 Hz, cada cesión equivale a tres pasos. En LS200 el foco empieza en el paso 6 desde la pose 10 y termina en el 45. La acción frontal 26 del traje 63 contiene un control, once imágenes y otro control. La rama de sombra se resuelve en el paso 6.

En SC154 la pose 6 ocupa doce cesiones y una espera de 60 unidades, 69 pasos. La inclinación en las vistas 3 a 5 de la terraza, o la espera de la cima, añade cinco cesiones y 30 unidades, 33 pasos. Tras el texto, deshacer la inclinación o su equivalente en la cima ocupa 15 pasos y bajar el catalejo otros 33. Se excluyen el paseo, los giros y la duración de las frases. La referencia de tiempo de la cima procede del listado, aunque el traje 100 carece de las acciones 10 y 11.

En la adaptación, `Atlas::opticRoute` distingue las tres rutas, `Telescope` reproduce la observación y `RiverState::focus` calcula el foco. Desde la raíz, `python -B research/optica.py` compara las clases y tablas de verbos, las asignaciones de 242, las condiciones, los textos y los recuentos de cesiones con los listados y la copia en `MONKEY`. `python -B research/catalejo.py` comprueba las páginas del panorama y la escultura. Ambos son controles estáticos.
