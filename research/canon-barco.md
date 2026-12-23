# El cañón del Sea Monkey

La sala 19 une el viaje con el vuelo. Desde 0.61.97 el [recorrido](../tests/ruta_barco.hpp) cubre el paso de la cubierta a la playa. Las condiciones siguientes proceden de los guiones recuperados.

## Preparación

* LF 8, OC 95, 0053 y 0070. Al recoger la cuerda se reinicia la cuenta de cortes. Usarla con el cuerpo del cañón (264) inicia LS 250 de cubierta y cambia el nombre según la cuenta anterior. A partir del quinto corte se repite el nombre más corto.
* LF 19, LS 250. Guybrush adopta la pose 10. El actor 6 usa el traje 81 en (252, 82), dirección 250 y pose 1. Tras una cesión, Guybrush vuelve a la pose 3 y `setClass(260,[24])` quita la marca de objeto intocable. OC 260, 0031, devuelve la cuerda y retira al actor. Esa rama no cambia la clase ni cancela LS 251.
* LF 19, OC 265, 004B a 0079. Aplicar una porción de pólvora (105) a la boquilla activa el bit 399 y retira la porción del inventario. OC 264, 006B, rechaza la misma acción en el cuerpo del cañón. Tras gastar pólvora en el guiso se necesita otra porción.
* LF 14, OC 179, 01E3 a 0203. El fuego permite obtener el objeto encendido 951. OC 951, 003C, reenvía su uso con la mecha a OC 260, que arranca LS 251.

## Tiempo y desenlace

SC 1 en 0760 fija seis unidades de reloj por ciclo. A 30 Hz, un `breakHere` equivale a tres pasos y `delay(120)` a 63 pasos medidos hasta la reanudación. LS 251 carga el efecto 29, sigue al protagonista con la cámara y arranca el efecto 30 en 0006. Las 24 cesiones de 000B–0022 mantienen la pose 6 del actor 6 durante 72 pasos. La pose 7 empieza en 0023. Al concluir la demora en 0026 han pasado 135 pasos, 4,5 segundos.

* En 002A–0038 se comprueba la carga. Si la hay, se borra el bit 399 antes de consultar SC 104. Si ya está en marcha, se sale por 006A sin lanzar una segunda explosión ni parar aquí el efecto 30.
* Con carga y sin SC 104, en 003D–0068 se reproduce el efecto 29, se retira al actor 6, se vuelve intocable la mecha con clase 152 y aparece el actor 7 con traje 82 en (313,60), dirección 250 y pose 6. Se para el efecto 30. La animación termina por sí sola.
* Sin carga, en 006D–0079 se para el efecto 30, se retira al actor 6 y se vuelve intocable la mecha. En cambio, la cancelación anticipada de OC 265 en 0122 detiene el guion y retira la mecha, pero no contiene una orden explícita de parar el sonido.

Al usar la boquilla, OC 265 evalúa estas condiciones en orden desde 0098.

1. Sin LS 251 activo, Guybrush se niega a salir.
2. Con la variable 258 a cero, teme caer al agua. EN de cubierta, 013A, cambia el valor 1 a 2 tras el avistamiento.
3. Sin carga se cancela LS 251 y desaparece la mecha.
4. Sin el objeto 183, Guybrush teme romperse la cabeza. Con la cacerola en el inventario inicia SC 104.

Hay una segunda entrada por OC 183 de cocina, 004C a 0095. Usar la cacerola en cubierta durante la cuenta atrás solicita la acción sobre la boquilla. Con mecha instalada, fuego y carga también puede encadenar el encendido y el uso de la boquilla.

Ir a la boquilla, 002D, reenvía a Usar solo si LS 251 está en marcha. Aplicar 105 en 0050–0079 ordena el giro 251, pose 12, tres cesiones (nueve pasos), activa la carga, cambia dos veces el propietario de 105 y recupera la pose 3. En OC 264, Encender en 0020 y Usar sin complemento en 00C3 comprueban el **estado** de 260. El directorio 0O da estado inicial 0 y clase 24 activa, datos independientes. Con estado 0 la segunda rama iniciaría LS 251. Al ejecutar SC 4 y 8 con 264 como primer objeto se comprueba que la orden permanece pendiente sin complemento. El clic aislado ya no enciende la mecha. Tanto 260 como 264 tienen la clase 130 que solicita «con» en [SC 4 y SC 8](preposiciones.py). El objeto 265 carece de esa preposición.

## Cuadros y disparo de SC 104

SC 104 camina a (301,108), desplaza la cámara a 352 y espera a que terminen ambos movimientos. En 0022–002C ordena dirección 250 y asigna al actor 1 sonido 29, traje 80 y pose 6. La tabla usa los índices del JSON, con dirección 2. Cada celda visible dura nominalmente un ciclo conforme al avance predeterminado de `Actor::animateCostume` de la referencia local. Las repeticiones de índice sí cuentan.

| Traje | Acción | Secuencia y duración |
| --- | --- | --- |
| 81 | 6 | Celda 0 estática al instalar la mecha. |
| 81 | 26 | 24 celdas, del 1 al 10, de nuevo 9 y del 11 al 23. |
| 81 | 30 | Bucle de 11 celdas, 21, 22, 23, 22, 23, 21, 23, 22, 21, 22, 23. |
| 82 | 26 | Siete celdas del 0 al 6, después 7B, capa vacía. La explosión es visible 21 pasos. |
| 80 | 26 | Ocho celdas, 0 a 6 y 6 repetida. Ocho cesiones en 002F–0036, 24 pasos. |
| 80 | 30 | 29 celdas visibles. Tras 26 aparece la orden 78 hexadecimal y siguen 24, 25, 26. Las 31 cesiones de 003A–0058 mantienen la última hasta el cambio de escena. |

El comando 78 (`control120`) activa el sonido del actor, sin gastar un cuadro. La petición de sonido llega en el paso 99 desde la pose 6, sin sumar el paseo, al procesar la celda 23. La celda 24 se dibuja en el paso 102. En 0059–005E, tras 117 pasos, se retira al actor 6, se para el efecto 30 y se carga la sala 87. El salto de 0009 lleva a 00DD, que también detiene el efecto 30. La [continuación del vuelo](vuelo_isla.md) incluye la limpieza del inventario de 0114 a 0148 incluso al omitir la secuencia.

## Salir de la cubierta

EN 19 en 0021–004B ajusta el recorrido de cámara a 160–640 con `Var[258]` activa o 160–192 en otro caso. En 013A–0149 inicia LS 206 y convierte 1 en 2. No reinicia la mecha. EX 19 retira a los actores 8, 5 y 4, libera los trajes 2, 25 y 13 y detiene el efecto 30 en 0012. No retira al actor 6, no cambia el bit 399 ni la clase de 260.

En la referencia local, `room.cpp` llama a `killScriptsAndResources` después del guion de salida. En `script.cpp` esta función termina los guiones locales, incluido LS 251. Por tanto, si se cambia de sala antes de 002A, la cuenta se cancela sin consumir la pólvora. Las rutinas BB80 y BAF6 de la copia original conservan la continuación de la pose. La cuenta y el sonido permanecen cancelados. El motor lo guarda con la fase de la mecha.

## Verificación

`python -B research/canon_barco.py` verifica los bloques de cubierta del disco 5, el comienzo de SC 104 hasta 005E, la parada de 00DD, los directorios 0O y 0C, las secuencias y geometría de los trajes y los datos AD de los efectos 29 y 30. La sonda complementaria mide los ciclos del guion y la solicitud de inicio del sonido antes de mezclarlo. La máscara de objetos quemados contempla nueve identificadores. No todos los objetos del original están disponibles en el inventario del barco.

[Celdas tras 45 interrupciones, instante del efecto 29 y entrada en el mar](fidelidad/mar.md#r71-y-r125-mecha-lanzamiento-y-vuelo).
