# El vendedor de la taberna

La interacción se inicia desde OC 344 en la sala 28. SC 90 usa la sala 82 como primer plano. Tras oír la oferta, un nuevo intento de hablar con el vendedor desde la taberna produce la queja de Guybrush. La réplica sobre la publicidad se ofrece dentro de la conversación actual.

## Dos recorridos de la oferta

- SC 90, 01FF–0219, marca la tercera opción como consumida y muestra el objeto 853 al acabar la pregunta del jugador.
- 0219–03D8 presenta el producto y enumera sus características. Al terminar el texto, 03DA salta a 04F1 y sigue el cierre común de 04F3.
- Esc durante esa parte conduce a 03DA con la anulación activa. El vendedor añade «Pero espera, ¡aún hay más!» y las tres páginas de la réplica siguiente. Si la animación del rótulo ya estaba en marcha, mantiene su fase.
- Las dos páginas finales son comunes. 0535–053B detiene el rótulo, lo apaga y regresa a 0042. El parpadeo LS 200 dibuja 855, 856, 855 y 858 durante un paso cada uno. El menú está disponible mientras parpadea.

## Rótulo y tiempos

SC 22, 031F, define el verbo 62 centrado en (160,160), tinta 10. Su texto se edita en `adLabel` dentro de [taberna.json](../game/dialogues/taberna.json). SC 90, 027C–02CB, espera 30 unidades al comenzar la segunda réplica. LS 202 cede dos veces, enciende el rótulo y alterna cada 30 unidades. La reconstrucción usa 15 pasos a 30 Hz por cada intervalo de medio segundo. El reloj avanza con la simulación, independientemente de cuántas veces se dibuje la pantalla.

## Evidencia pendiente

LS 201 alterna 857 y 854 durante dos cesiones cada uno. No se encontró una llamada directa en SC 90 ni en la entrada de la sala. Se ha retirado la animación periódica que antes se mostraba durante toda la charla. La rutina queda pendiente de localizar una activación indirecta o confirmar su inactividad. Los recursos siguen disponibles.

Queda contrastar en DOS el ritmo, las tres cesiones de entrada, las pulsaciones rápidas durante la espera inicial y la salida hacia la sala 28. En el motor actual un clic puede adelantar la segunda frase mientras sigue corriendo el temporizador. El consumo de números aleatorios durante la espera de opciones tampoco está reproducido.

## Pruebas

`tests/taberna.cpp` comprueba la secuencia de imágenes, las páginas normales y los dos momentos de Esc, así como los pasos de encendido y apagado. `tests/publicidad.py` carga la sala 28 en Chromium, habla con el vendedor, pulsa Esc tras la primera pregunta y compara los píxeles de las letras con la fuente editable. Verifica también el regreso al menú sin rótulo.
