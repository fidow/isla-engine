# La entrada de la casa de Carla y el traje de lectura

[Resultados reproducibles y límites de la comparación](fidelidad/duelos.md#retrato-y-carta-de-carla).

Las posiciones de guion de esta nota son hexadecimales. Las salas, actores y recursos se numeran en decimal. El [cotejo de la carta](carta_carla.py) compara los bytes de EN y EX con la copia de disco y comprueba el traje extraído. Se puede repetir con `python -B research/carta_carla.py`.

## Cuándo se precarga el traje 68

En `src/salas/DISK_0001/LE/LF_0044/RO/EN.sc`, la entrada consulta en 0000 si se está ejecutando SC 136. En 0004 salta al final si está inactivo. En 0009 hace lo mismo si falta `VAR_FIXEDDISK`. Cuando se cumplen ambas condiciones, 000E bloquea el traje 68 en memoria y 0011 lo carga. En 0014 termina. La salida EX lo desbloquea en 0000 sin consultar ninguna de las dos condiciones. Desbloquear permite liberar el recurso más adelante. El guion no ordena descargarlo en ese punto.

La ruta que satisface la primera condición es **dar la carta 940 a Carla**. Los listados de la sala 61 están en el mismo disco. OC 720 en 0059 inicia SC 136 con el objeto recibido. En 000C, SC 136 desvía los objetos distintos de 940 a 0201 sin entrar. Con la carta, coloca a los dos actores en 44 y carga la sala en 0033 mientras el propio guion sigue ejecutándose.

Otras entradas en 44 tienen distinto contexto. SC 1 en 087A pasa por la sala para recoger 721, SC 121 en 0079 muestra la visita del tendero y SC 113 en 000B prepara un duelo. Ninguno de esos pasos inicia SC 136. Tras vencer a Carla, SC 113 en 0122–0139 coloca a ambos en 44 y encadena SC 61. Este último muestra primero la sala 62 y vuelve a seguir al protagonista en 007D. La opción de contarle el secuestro a Carla también puede mostrar el traje 68, aunque EN no lo haya precargado.

## Cuándo se ve

La orden que cambia el traje del protagonista se encuentra en **SC 136, 0068**, y en **SC 61, 0385** para la vía conversada. Los dos tramos comprueban el disco fijo y que el traje actual sea el 1. En SC 136 la pose 6 empieza en 006E y sigue durante las veinte cesiones de 0072–0085 y el acercamiento de Carla. En 00F4–0113, con el traje 68 aún puesto, hay una cesión, la pose 7, cuatro cesiones y el regreso al traje 1. SC 61 repite ese tramo en 0412–0449. Sin disco fijo, SC 136 toma la rama 00A3 con la pose 10 y en 0128 vuelve a la 3. La [descripción de ambas conversaciones](carta_carla.md) detalla sus diferencias y la anulación de la escena.

Fuera de estos encuentros, los listados también asignan el traje 68 al protagonista en SC 120 (0157), SC 60 (077D), SC 162 (001A), SC 164 (009C), LS 202 de 31 (10AB), LS 202 de 16 (0026), LS 201 de 1 (0030), LS 200 de 19 (0158) y OC 940 de 83 (0048). Estas referencias permiten distinguir el recurso compartido de la precarga específica de 44. El listado de asignaciones por sí solo no prueba que cada rama se ejecute en una partida.

## Cómo llega al motor propio

El directorio 0C de `000.LFL` sitúa el traje 68 en LF 19 del disco 5. El verificador compara el bloque con `src/salas/DISK_0005/LE/LF_0019/CO_0068` y coteja paleta, espejo, acciones, geometría y píxeles de las diez celdas con `assets/animations/0068.json` y `assets/sprites/0068.png`.

En [tools/recursos.py](../tools/recursos.py), `costume` lee el JSON y llama a `bitmap` para incorporar los índices del PNG y su paleta a la cabecera generada. Emite las celdas y las pistas de cada acción en un objeto `Costume`. El generador declara el mismo recurso en dos espacios de nombres, `pier::reader` y `departure::reader`. El primero se usa para la carta en [carla.hpp](../game/rooms/carla.hpp), la lectura de 940 en `costa.hpp` y el manual en `viaje.hpp`. El segundo sirve para la nota 291 en `archipielago.hpp`.

`Visit::drawNote` pasa a `Actor::render` el traje alternativo `pier::reader` desde `Note::Show` hasta `Note::Fold`. Mirando a la derecha, las poses 6 y 7 seleccionan las acciones 25 y 29. A 30 pasos por segundo, `noteStep` deja 60 pasos antes de iniciar la aproximación y 15 para plegar la carta, con el cambio a pose 7 tras los tres primeros. Al salir del tramo se vuelve a dibujar el traje habitual. Las comprobaciones de `tests/pueblo.cpp` recorren las fases de lectura y la salida.

**Límite de la equivalencia.** Los datos ya están incorporados al programa cuando empieza la visita. El dibujo reproduce la vía de disco fijo y no implementa una caché con bloqueo, desalojo o tiempos de acceso al disco. Tampoco ofrece aquí la rama de disquete. Ver el traje durante la lectura acredita el cambio visual del guion que lo usa. No demuestra una ejecución de las operaciones de gestión de memoria de EN y EX. La [prueba de capas](capas_melee.py) ejecuta las dos animaciones de lectura y comprueba la cadencia de las celdas del traje 68.
