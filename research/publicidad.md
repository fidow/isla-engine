# El vendedor de la taberna

La interacción se inicia desde OC 344 en la sala 28. SC 90 usa la sala 82 como primer plano. Tras oír la oferta, un nuevo intento de hablar con el vendedor desde la taberna produce la queja de Guybrush. La réplica sobre la publicidad se ofrece dentro de la conversación actual.

## Dos recorridos de la oferta

- SC 90, 01FF–0219, marca la tercera opción como consumida y muestra el objeto 853 al acabar la pregunta del jugador.
- 0219–03D8 presenta el producto y enumera sus características. Al terminar el texto, 03DA salta a 04F1 y sigue el cierre común de 04F3.
- Esc durante esa parte conduce a 03DA con la anulación activa. El vendedor añade «Pero espera, ¡aún hay más!» y las tres páginas de la réplica siguiente. Si la animación del rótulo ya estaba en marcha, mantiene su fase.
- Las dos páginas finales son comunes. 0535–053B detiene el rótulo, lo apaga y regresa a 0042. El parpadeo LS 200 dibuja 855, 856, 855 y 858 durante tres pasos cada uno. El menú está disponible mientras parpadea.

## Rótulo y tiempos

SC 22, 031F, define el verbo 62 centrado en (160,160), tinta 10. Su texto se edita en `adLabel` dentro de [taberna.json](../game/dialogues/taberna.json). SC 90, 027C–02CB, espera 30 unidades al comenzar la segunda réplica. El planificador tarda seis ciclos. LS 202 cede dos veces, enciende el rótulo y alterna cada seis ciclos. La primera aparición se produce en el paso 24 de la réplica y cada fase ocupa 18 pasos a 30 Hz.

## Evidencia de R85

**Comparación directa.** [La sonda de los tres retratos](activaciones_retratos.py) ejecuta SC 90 a partir de 000B, justo después de la carga de la sala. El guion instala SC 14, que recibe las opciones del jugador. El planificador de la copia local resuelve las llamadas anidadas a SC 17, SC 32 y los guiones locales del propio bloque de sala. Se recorren 27 secuencias de respuestas desde la primera visita hasta la despedida. Las 22 que contienen la oferta se repiten con Esc en 0219 y en 033A. En esas 71 ejecuciones no se inicia LS 201 ni se escribe en la entrada de 854 o 857 en el directorio de objetos.

**Control de la medida.** Al insertar expresamente LS 201 en una ranura del planificador, la misma sonda detecta 21 dibujos de 857 y 854, alternos cada dos ciclos. F8 permite hacer esta prueba en el motor. Los dos objetos son negros y contienen los mismos 1.152 índices. Por eso se observa el identificador de cada escritura, además de la imagen. Se preparan las entradas de SC 14 y la duración de los mensajes, sin teclado físico ni otros guiones de la partida en segundo plano. La conclusión sobre LS 201 se circunscribe a estas rutas.

**Discrepancia corregida.** En 0134–013E se marca el bit 504 al ofrecer «Vaya publicidad más obvia». La opción 123 solo se ofrece en el menú inmediato a la presentación del producto. Si el jugador elige en su lugar la 120 o la 121, el siguiente menú ya no contiene la 123. Isla Engine la conservaba hasta pulsarla. [La prueba nativa](../tests/taberna.cpp) comprueba las dos elecciones alternativas y el caso de aceptar la réplica.

[La sonda](ordenes_dos.py) comprueba las tres rutas de 03DA según la señal de anulación y la presencia de LS 202, además de los dos intervalos del rótulo. El motor permite retirar la segunda frase con un clic rápido pero espera hasta el paso 18 para presentar la siguiente. Esc durante ese intervalo inicia la oferta adicional y enciende el rótulo seis pasos después. Si ya está activo respeta su fase. [El informe de la taberna](fidelidad/taberna.md) explica qué se ha ejecutado y qué no se ha podido confirmar.

## Pruebas

`tests/taberna.cpp` comprueba la secuencia de imágenes, las páginas normales y los dos momentos de Esc, así como los pasos de encendido y apagado. `tests/publicidad.py` carga la sala 28 en Chromium, habla con el vendedor, pulsa Esc tras la primera pregunta y compara los píxeles de las letras con la fuente editable. Verifica también el regreso al menú sin rótulo.
