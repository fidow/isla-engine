# Visita a la iglesia antes de la boda

Implementada en 0.51.0. En la copia local, LF_0034/RO/OC_0447 002A–005E usa SC 25 y 26 para abrir y cerrar, selecciona el verbo según el estado y carga 78 por 819 hacia (145,142) si está abierta. La vuelta de LF_0078/RO/OC_0819 0022 es por 447 en 34. Coast::shopAction ahora abre y cierra con sonido y solo cruza con la puerta abierta.

LF_0078/RO/EN 0041–0068 inicia LS 200 y el sonido de la variable 78. Los objetos 973 y 974 y LS 201 se activan al llevar 783. LS 200 repite ocho dibujos de objetos elegidos del intervalo 821–837 en cada iteración. La primera visita emplea la ubicación lógica 178 sobre la sala 78. El valor 78 existente en Location e islandLocation se usa para la boda y el cargador rechaza las partidas en esa cinemática. CHURCH guarda la puerta en la primera parte y la visita requiere dicho marcador. EX detiene la música al salir. El objeto 820 ofrece otra salida simétrica por la derecha. La reconstrucción aplica ocho sorteos y conserva las luces anteriores. Como la sala solo contiene 821–836, el resultado 837 deja la imagen intacta. Coinciden 192 órdenes de dibujo agrupadas en 24 ciclos de tres pasos. `@CANDLES` guarda la máscara y la fase. Tras salir, `CHURCH_OPEN` y `CHURCH_SHUT` conservan la visita y el estado de la puerta.

tests/pueblo.cpp cubre ambos lados, puerta cerrada y abierta, luces, guardado y rechazo de estados inválidos. tests/iglesia.py verifica la salida de audio en Chromium, el regreso al silencio, la carga y ambos caminos. tests/boda.py cubre la ruta tardía.

[Mediciones y pruebas de regresión de esta escena](fidelidad/pueblo.md#iglesia).
