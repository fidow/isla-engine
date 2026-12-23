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

LS 201 alterna 857 y 854 durante dos cesiones cada uno. No se encontró una llamada directa en SC 90 ni en la entrada de la sala. Se ha retirado la animación periódica que antes se mostraba durante toda la charla. La rutina queda pendiente de localizar una activación indirecta o confirmar su inactividad. Los recursos siguen disponibles.

[La sonda](ordenes_dos.py) comprueba las tres rutas de 03DA según la señal de anulación y la presencia de LS 202, además de los dos intervalos del rótulo. El motor permite retirar la segunda frase con un clic rápido pero espera hasta el paso 18 para presentar la siguiente. Esc durante ese intervalo inicia la oferta adicional y enciende el rótulo seis pasos después. Si ya está activo respeta su fase. [El informe de la taberna](fidelidad/taberna.md) explica qué se ha ejecutado y qué no se ha podido confirmar.

## Pruebas

`tests/taberna.cpp` comprueba la secuencia de imágenes, las páginas normales y los dos momentos de Esc, así como los pasos de encendido y apagado. `tests/publicidad.py` carga la sala 28 en Chromium, habla con el vendedor, pulsa Esc tras la primera pregunta y compara los píxeles de las letras con la fuente editable. Verifica también el regreso al menú sin rótulo.
