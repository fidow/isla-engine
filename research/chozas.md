# Chozas del poblado · sala 25

La referencia es LF_0025 del disco 8. Los objetos 957 y 959–962 comparten los verbos 9 y 10. En la primera visita, LS 211 asigna la clase 134, incrementa la variable 288 y elige una de cinco frases. En las siguientes, 0009 da una respuesta para Mirar. Los objetos desvían Ir a cuando ya tienen la clase 134. El objeto 963 comparte ambos verbos. Consulta la variable 288 tras la primera frase y añade una segunda si se ha visitado alguna de las otras cinco chozas. Nunca incrementa el contador.

VillageVisit::inspectHut usa una marca por choza. La cantidad de marcas activas sustituye a la variable 288. HUTS es opcional entre GIFT y FAVOR y contiene un entero entre 0 y 31. Los guardados anteriores empiezan sin marcas. Las zonas de los actores conservan prioridad sobre los fondos. La habitación de invitados sigue siendo una sala distinta.

SC 102 en 0160 y 01E2 asigna el estado de 304 más el número previo de capturas, hasta 307. EN en 0074 inicia LS 212 con el estado 307. LS 212 alterna los objetos 964 y 965 con esperas de 60 unidades, modeladas como 30 pasos del motor. LS 205 limpia ambos tras la ofrenda. Se usa el contador de encuentros existente y el reloj de la isla. Queda comparar el instante inicial y la cadencia con DOS, además del gesto 246 en la choza elevada.

OC 164 en 004B comprueba LS 218 antes de describir a Herman. En el encuentro del recogeplátanos el monólogo está activo. Se conserva la otra descripción en el libro para futuros encuentros. Quedan variantes de conversación y de entrega de otros objetos.

Las pruebas de tests/debug.cpp usan los clics sobre el mapa desplazado, las dos respuestas repetidas, el tercer y el quinto descubrimientos, los guardados antiguos y corruptos, la descripción de Herman y las imágenes de la puerta antes y después de la ofrenda. tests/chozas.py usa Chromium con la ranura de depuración y compara las intervenciones antes y después de cargar.

research/orden-chozas.cpp utiliza las 120 permutaciones de las cinco chozas bajas. Llama a la interacción C++ de la sala, guarda y carga tras cada descubrimiento y comprueba la respuesta de los dos verbos y de la choza elevada. En 0.55.0 pasaron los 120 recorridos y las 600 cargas. Es una prueba de estado, complementaria a los clics sobre el escenario de tests/debug.cpp.

    c++ -std=c++20 -I. -Ibuild/isla-web research/orden-chozas.cpp -o /tmp/orden-chozas
    /tmp/orden-chozas
