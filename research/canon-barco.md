# El cañón del Sea Monkey

La sala 19 une el viaje con el vuelo. Desde 0.61.97 el [recorrido](../tests/ruta_barco.hpp) cubre el paso de la cubierta a la playa. Las condiciones siguientes proceden de los guiones recuperados.

## Preparación

* LF 8, OC 95, 0053 y 0070. Al recoger la cuerda se reinicia la cuenta de cortes. Usarla con el cuerpo del cañón (264) inicia LS 250 de cubierta y cambia el nombre según la cuenta anterior. A partir del quinto corte se repite el nombre más corto.
* LF 19, LS 250. El actor 6 usa el traje 81 en (252, 82) y el objeto 260 recibe la clase 24. OC 260, 0031, devuelve la cuerda y retira al actor.
* LF 19, OC 265, 004B a 0079. Aplicar una porción de pólvora (105) a la boquilla activa el bit 399 y retira la porción del inventario. OC 264, 006B, rechaza la misma acción en el cuerpo del cañón. Tras gastar pólvora en el guiso se necesita otra porción.
* LF 14, OC 179, 01E3 a 0203. El fuego permite obtener el objeto encendido 951. OC 951, 003C, reenvía su uso con la mecha a OC 260, que arranca LS 251.

## Tiempo y desenlace

LS 251 reproduce el sonido 30 y cambia la animación del actor 6 tras 24 esperas. Después de la demora de 120 unidades, si hay carga, la consume. Si SC 104 no está en marcha, dispara en vacío con el sonido 29 y el actor 7, traje 82, en (313, 60). Sin carga retira la mecha y detiene el sonido. Falta contrastar los tiempos en DOS.

Al usar la boquilla, OC 265 evalúa estas condiciones en orden desde 0098.

1. Sin LS 251 activo, Guybrush se niega a salir.
2. Con la variable 258 a cero, teme caer al agua. EN de cubierta, 013A, cambia el valor 1 a 2 tras el avistamiento.
3. Sin carga se cancela LS 251 y desaparece la mecha.
4. Sin el objeto 183, Guybrush teme romperse la cabeza. Con la cacerola en el inventario inicia SC 104.

Hay una segunda entrada por OC 183 de cocina, 004C a 0095. Usar la cacerola en cubierta durante la cuenta atrás solicita la acción sobre la boquilla. Con mecha instalada, fuego y carga también puede encadenar el encendido y el uso de la boquilla.

SC 104 camina a (301, 108), desplaza la cámara a 352 y usa el traje 80 antes de pasar a la sala 87. La limpieza de inventario entre 0114 y 0148 debe aplicarse también cuando se salte la secuencia. La bolsa de la isla filtra el inventario del viaje para mantener el historial necesario al cargar.

## Verificación pendiente

Quedan por contrastar con DOS el seguimiento de cámara, la duración de la cuenta atrás, la sincronización del sonido y los casos de salida de la cubierta con la mecha encendida. La máscara de objetos quemados contempla nueve identificadores. No todos los objetos del original están disponibles en el inventario del barco.
