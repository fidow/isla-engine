# El collar y la cubierta del barco fantasma

[Revisión de la mirada, la entrega y el instante en que se recupera el control](fidelidad/cierre-final.md#r109). Los hitos previos se conservan como antecedentes.

[Medidas de los ojos, la entrega del collar y el cambio de traje](fidelidad/finales.md#laberinto-y-guía). La revisión distingue las comparaciones directas de las pruebas de juego y actualiza las estimaciones históricas de esta nota.

La [sonda de entregas](entregas_isla.py) comprueba [la devolución del collar al sacar la cabeza y los bits 357 y 555](fidelidad/isla.md#entregas-y-respuestas-de-inventario).

Evidencias de los archivos extraídos en src/salas. El hito 40 cubre el diálogo, permiso y equipamiento. El hito 41 añade el efecto de SC_0138, el embarque y la huida. La duración del efecto y el movimiento de los actores son aproximados.

## Conversación

- LF_0025/SC_0137.sc, 0000–00AC. La negociación requiere estar en la sala 70 y carecer del permiso que representa la clase 6 del objeto 312. En 0156 se distingue la reanudación del diálogo mediante el bit 473.
- 059A–09B7. Las opciones 120 a 123 permiten insistir, suplicar, amenazar o retirarse. Insistir cambia la contestación mediante el bit 471. Retirarse vuelve al acantilado sin permiso.
- 0A3A–0BA4. Las súplicas y amenazas tienen contadores independientes (variables 285 y 286). La cuarta intervención de una misma serie lleva a la entrega. Al alternar dos súplicas y dos amenazas aún no se consigue el permiso.
- 0BA4–0C51. Tras la animación local 201 se dibuja el objeto 883 y se concede la clase 6 a 312. Se recuperan la posición y el estado anterior del navegante.

## Equipamiento y embarque

- LF_0025/RO/OC_0312.sc, 019A–02CD. Con el navegante en las manos (bit 426) se impide ponerse el collar. En el acantilado, sin permiso se oye una negativa y con permiso se ejecuta SC_0138. Este último activa el bit 357 en 007F y cambia el nombre del collar. El permiso y llevarlo puesto son estados distintos.
- LF_0070/RO/OC_0746.sc, 006F–0082. Se espera a SC_0108, se inicia SC_0172 y se entra en 77 por 818. La entrada no exige llevar el collar.
- LF_0077/RO/EN.sc, 0070 y SC_0075.sc, 0047–0055 y 026E–027B. Al llegar desde 70 se ejecuta SC_0075. Con el bit 357 se inicia SC_0138 y SC_0069. Sin él se produce el encuentro con la tripulación y el retorno por 748 a (114,111) en la sala 70. El bit 435 diferencia el primer encuentro de los posteriores. El bit 317 de EN afecta al nombre de la puerta 803.

En LF_0086, EN inicia el primer plano a 320 × 200. LS_0200 y LS_0201 combinan las capas 873–877 y 878–882. La entrega pasa de la mirada 4 a la 2 y añade la capa 883. La [prueba de las miradas](tiempos_cuevas.py) compara LS 200 y LS 201 en 3.240 pasos y mide dos órdenes de entrega.

Las pruebas de tests/debug.cpp y tests/laberinto.py cubren las siguientes acciones. Se prueban ambas vías de negociación, salir y reanudar, guardar con permiso y sin equipar, y embarcar con y sin collar.

## Desglose de la llegada

- SC_0138, 003E–0078. El efecto temporal usa el actor 12 con el traje 51 a un píxel por debajo del protagonista. Solo se reproduce el gesto 6 si ambos comparten zona transitable. Después se retira al actor 12. Fuera de la cubierta se activa el bit 357 y se elige el comentario según el bit 453. El cambio permanente de traje ocurre en la cubierta, mediante SC_0069.
- LF_0077/SC_0075, 0005–0047. Guybrush aparece en (271,103), el actor 6 en (291,140). Los gestos 7, 6, 8 y 5 preceden a la comprobación del collar. Con el collar SC_0069 asigna el traje 51 y lanza SC_0073.
- Sin collar, 0055–00BE. Se camina a (319,135) y al superar y=130 hacia (368,140). Al cruzar x=320 se detienen el sonido y los guiones de la tripulación. Se espera al actor y a la cámara antes de hablar.
- 00C4–023C. Solo la primera visita ofrece las cuatro excusas. Todas confluyen en LS_0207, que repite el grito durante la huida hacia (319,125). No hay una respuesta correcta para superar este encuentro.

## Puertas de la cubierta

| Cubierta 77 | Interior | Retorno documentado |
| --- | --- | --- |
| OC_0801, 003B–0049 | 72 por 754, posición (249,117) | LF_0072/RO/OC_0754, 0025 |
| OC_0803, 0168–0176 | 71 por 750 | LF_0071/RO/OC_0750, 0041 |
| OC_0804, 0021 | 73 por 761 | LF_0073/RO/OC_0761, 0029 |

En LF_0077/RO/OC_0803, 004C, el operando 134 comprueba la ausencia de la clase 6. Mientras la puerta sigue sin engrasar, se muestra 802 y se suspende LS_0206. [La ronda del marinero](llave-fantasma.md#ronda-y-alarma) comienza tras los chirridos. La imagen 802 se retira en el paso 186 y el marinero vuelve a su sitio en el 267. Entonces se reanuda LS_0206 y se activa el bit 317, que cambia el nombre de la puerta. El intento ruidoso deja el paso cerrado.

Al usar la manteca, LF_0074/RO/OC_0775 asigna la clase 6 a 803 en 00AD. Al abrir, la rama 015F–0163 activa tanto 803 como 750 y permite pasar a la sala 71. [La prueba de partida](../tests/debug.cpp) recarga el estado tras la ronda antes de engrasar la puerta. [La prueba web](../tests/iman.py) observa el cierre de la hoja, la recuperación de los verbos y el paso hasta las herramientas.

El [catálogo de salas](../game/rooms/isla.hpp) distingue la escena narrativa `Location::Ship` (272) del camarote jugable `Location::CaptainRoom` (72). [El guardado](../game/partida.hpp) se bloquea en la escena narrativa. Al cargar el camarote se exige la puerta abierta y una posición con X al menos 180. La carga de la sala 71 exige la puerta engrasada. Las pruebas verifican la restauración de estos estados en Isla. La comparación de la ronda no coteja byte a byte partidas antiguas.

## Inspección y orientación (0.60.0)

- En 25, OC311 00C6–01D2 distingue el objeto en la mano, el uso en la sala 39 y la inspección fuera de 39. SC100 muestra la sala 86 con el guion de entrada SC63. La vista se cierra con una pulsación o Esc. Se conserva la escena y EX devuelve el espacio inferior a la interfaz. LS200 sortea cinco destinos y esperas de hasta 50 unidades. LS201 recorre las capas 873–877 y 878–882 en ambos sentidos. La vista sin conversación se mantiene hasta recibir entrada.
- En 39, EN 008D lanza LS212. Tras 30 unidades y una espera de ejecución, el guion espera a que la variable 273 sea distinta de 4. Si el bit 426 sigue activo y 545 está a cero, marca 545 y examina el objeto. SC107 0145–014F comparte esa marca al sacar el navegante dentro del laberinto. El motor calcula la orientación con la ruta y espera 21 pasos a 30 Hz antes de comprobar el rumbo.
- En 65, LS200 espera a que X sea menor de 900 y a que acabe el paseo. En 70, LS200 espera directamente el final del movimiento. En ambos casos se esperan 60 unidades antes de SC108. Las zonas 8, 9 y 12 del acantilado impiden sacar o guardar el navegante mediante SC107 y SC108. El destino de depuración Lava 6 sigue preparado con el objeto en la mano para probar el diálogo y el collar.
- En el poblado, SC107 0158–020A comprueba el bit 425 y muestra dos frases solo la primera vez. Suena el efecto 22 una vez en 01C1 y cinco en el bucle de 01DC. Se conserva el texto final. Se midieron el inicio de los seis efectos, las posturas y las esperas del traje al sacar y guardar el objeto. La prueba no mide la mezcla de sonido ni el rechazo con otro traje.

## SC 137 y OC 312 en pantalla

El [contraste de los mensajes](fidelidad/finales.md#mensajes-del-laberinto-y-del-barco) verifica el saludo sobre la cabeza, las dos páginas de la negativa y una intervención en el retrato. Se compara la tinta y el contorno de la fuente 2 con la copia VGA.
