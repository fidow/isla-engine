# Chozas del poblado · sala 25

Véanse las [mediciones y limitaciones de esta revisión](fidelidad/isla.md#poblado).

La [sonda de entregas](entregas_isla.py) comprueba [la réplica del cerrojo y las seis capturas de SC 102](fidelidad/isla.md#entregas-y-respuestas-de-inventario).

La referencia es LF_0025 del disco 8. Los objetos 957 y 959–962 comparten los verbos 9 y 10. En la primera visita, LS 211 asigna la clase 134, incrementa la variable 288 y elige una de cinco frases. En las siguientes, 0009 da una respuesta para Mirar. Los objetos desvían Ir a cuando ya tienen la clase 134. El objeto 963 comparte ambos verbos. Consulta la variable 288 tras la primera frase y añade una segunda si se ha visitado alguna de las otras cinco chozas. Nunca incrementa el contador.

VillageVisit::inspectHut usa una marca por choza. La cantidad de marcas activas sustituye a la variable 288. HUTS es opcional entre GIFT y FAVOR y contiene un entero entre 0 y 31. Los guardados anteriores empiezan sin marcas. Las zonas de los actores conservan prioridad sobre los fondos. La habitación de invitados sigue siendo una sala distinta.

SC 102 en 0160 y 01E2 asigna el estado de 304 más el número previo de capturas, hasta 307. EN en 0074 inicia LS 212 con el estado 307. LS 212 alterna los objetos 964 y 965 con esperas de 60 unidades, medidas en 33 pasos del motor. LS 205 limpia ambos tras la ofrenda. El reloj se inicia al entrar. El campo opcional `DOORCLOCK` conserva el paso 0 a 65 al cargar en el poblado. Las partidas anteriores empiezan en cero. La secuencia 964, 965, 964 empieza en los pasos 0, 33 y 66. La segunda intervención de la choza elevada aplica el giro al frente de 246.

OC 164 en 004B comprueba LS 218 antes de describir a Herman. En el encuentro del recogeplátanos el monólogo está activo. Se conserva la otra descripción en el libro para futuros encuentros. Véanse [la conversación del favor](favor-aldea.md) y [las ramas de Herman](herman.md) para el alcance de las entregas.

Las pruebas de tests/debug.cpp usan los clics sobre el mapa desplazado, las dos respuestas repetidas, el tercer y el quinto descubrimientos, los guardados antiguos y corruptos, la descripción de Herman y las imágenes de la puerta antes y después de la ofrenda. tests/chozas.py usa Chromium con la ranura de depuración y compara las intervenciones antes y después de cargar.

research/orden-chozas.cpp utiliza las 120 permutaciones de las cinco chozas bajas. Llama a la interacción C++ de la sala, guarda y carga tras cada descubrimiento y comprueba la respuesta de los dos verbos y de la choza elevada. En 0.55.0 pasaron los 120 recorridos y las 600 cargas. Es una prueba de estado, complementaria a los clics sobre el escenario de tests/debug.cpp.

    c++ -std=c++20 -I. -Ibuild/isla-web research/orden-chozas.cpp -o /tmp/orden-chozas
    /tmp/orden-chozas

## El agujero de la choza y el regreso al mapa

`python research/chozas.py` consulta 000.LFL y DISK08.LEC. Contrasta los guiones de LF 25 y LF 27, las cinco respuestas de OC 316, el texto de LS 200 y las ocho páginas de SC 99 con `game/dialogues/playa.json`. También verifica la geometría del suelo y los dos recorridos con el cálculo de rutas del editor.

En LF 27, EN 000D cambia el nombre de 316 a «agujero» si su estado es 1. EN 001E prepara los guiones 164 y 163 cuando 294 está a cero. EN 0030 prepara SC 99 si la puerta interior 314 tiene la clase 134. EX 0000 y 0003 solo liberan los guiones 164 y 163. Los recursos estáticos del motor propio no requieren esa operación. EX 27 se mantiene sin asociación de código.

Las puertas 303 y 314 empiezan con clase 134. En LF 25, LS 205 activa el bit 97 y retira el ídolo 738 al inicio. Incluso al omitir la conversación, en 0239–0277 retira a los interlocutores, limpia 304–307, abre ambas puertas, quita su clase 134 y detiene LS 212. El estado abierto y el permiso quedan separados. OC 314, en 0056, solo sale a 303 si la puerta está abierta. Cerrarla tras la aceptación conserva el permiso.

Al caminar hacia el agujero abierto, OC 316 comprueba primero la clase 134 de 314 en 0109. Si falta, responde «Creo que ahora puedo usar la puerta.» incluso con el recoge-plátanos en el inventario. Si la clase está presente, consulta al dueño de 321 en 0112.

- Si lo lleva Guybrush, LS 200 lo orienta con 246, muestra el aviso y lo lleva a (126, 120). Tras el giro 247 cede una vez. Omitir desde 0002 salta a 0064. En ambos recorridos el dueño de 321 pasa por 0 y 15, el estado vuelve a cero y se quita la clase 24. Guybrush regresa a 316, espera la llegada y vuelve a ejecutar Ir a en 0083. El editor conecta (100, 140) y (126, 120) por las zonas 4, 0 y 1, con el orden inverso al regresar.
- Sin la herramienta, en 0124–012F se representa la pose 11 durante dos cesiones. Se midieron seis pasos a 30 Hz con el intervalo normal. En la primera fuga se activa el bit 355 y se inicia SC 99. Las siguientes van directamente a la sala 6 en (126, 64).

SC 99 sitúa al protagonista en la aldea en (299, 102) con escala 38. El salto de 0056 evita las dos esperas de 60 y el avance a (310, 102). Desde 0073 LS 210 corre en paralelo con la cámara y la conversación. En 0047–0070 de LS 210 se detiene SC 99, se retiran los actores y se regresa a (126, 64) de la sala 6. El guion permite que se corte la conversación.

## Salir de la aldea

EX 25 oculta 164 y comprueba SC 101 y SC 100. Si ninguno está activo, oculta 972 y 310, restaura el guion de verbos 4 y retira los actores 3, 4, 5 y 8. Otras ramas liberan recursos según la propiedad de 311 y la ejecución de SC 102. El cierre fija la variable 116 a 10 y retira al actor 7.

LS 215 empieza con el actor 3 y alterna gestos tras una espera de dos a cinco segundos. EX no contiene una orden explícita de parada de LS 215. La asociación parcial cubre la retirada del grupo al cambiar de escena, el reinicio del gesto local en `VillageVisit::leaveVillage` y la vuelta a Ir a sin perder la aceptación ni los objetos. Los gestos usan la secuencia compartida de la isla. No se simulan las liberaciones de memoria del intérprete. Las salidas especiales durante los primeros planos carecen de captura sincronizada.
