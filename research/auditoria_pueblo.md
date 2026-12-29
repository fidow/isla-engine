# Auditoría VGA del pueblo de Mêlée

Las referencias R remiten a [la lista de contraste del pueblo](fidelidad/cierre-pueblo.md). Hay dos mediciones distintas. La partida continua usa el ratón y el teclado sobre la copia local. En la sonda de ciclos se ejecutan las rutinas originales pertinentes con el reparto de ranuras observado y un reloj controlado. Las pruebas nativas cubren las regresiones de Isla.

## R161

**Corregido y contrastado con el planificador original.** Al entrar en la sala 42, SC 62 coloca a Guybrush en (150,130). La caja de marcha lo ajusta a (150,128) antes de devolver el control. El motor conserva ahora esa proyección, reproduce la revelación de la sala y entrega la orden de recoger el ídolo después de la marcha hasta X=137. [Inmersión](../game/cinematics/muelle.hpp) y [regresión de la llegada](../tests/pueblo.cpp#L5729).

[La sonda](auditoria_pueblo.py) carga EN 42, los guiones de la sala y SC 2. Ejecuta las ranuras de 1 a 19 antes de resolver órdenes y mover actores. Con 24 pulsos por ciclo, cada ciclo equivale a tres pasos de Isla. Se dan seis órdenes en ciclos consecutivos y se compara con [la traza C++](auditoria_pueblo.cpp).

| Ciclo de la orden | Resultado del original y de Isla |
| --- | --- |
| 5.999 y 6.000 | Se recoge el ídolo antes del agotamiento. |
| 6.001 | X pasa por 146, 142, 138 y 137. En 6.005 la ranura 1 arranca LS 203, que detiene a LS 205 antes de la ranura 11. Guybrush vive. |
| 6.002 a 6.004 | LS 205 vence en el ciclo 6.005 antes de la siguiente marcha. Guybrush se queda en X=138, 142 o 146 respectivamente. |

El empate queda determinado por las dos ranuras activas en el mismo ciclo. La prueba también enfrenta 27 órdenes de Mirar, Ir a y Coger sobre los objetos 585, 586 y 944–950. Se comprueban posición y primer ciclo de la respuesta en cada caso. [La prueba web de la escalera](../tests/muelle.py) espera la llegada.

## R163

**Corregido y contrastado con las rutinas originales.** [Fauna](../game/cinematics/fauna.hpp) y [paseantes](../game/cinematics/paseantes.hpp) comparten el generador de la escena. Se corrigieron la salida de los peces, los sorteos que se adelantaban a una espera, los cambios de orientación y la primera marcha de los paseantes. La sonda compara los **6.006 estados** de 0 a 6.005, ambas palabras del generador, posiciones y orientaciones de los tres actores marinos, poses de los dos peces, posiciones y orientaciones de ambos paseantes y sus variantes de traje cuando están presentes.

- En este perfil Nick y su compañero entran en 901 ya en marcha. Alcanzan sus destinos en 925. La primera de quince páginas empieza en 926. La visita termina en 1.305.
- Al ordenar Mirar el ídolo en 932, el texto de Guybrush sustituye al del paseante en 936. Su reloj comienza en 186 unidades y llega a cero en 967. La siguiente frase del paseo se reanuda en 968 con 216 unidades. [El contraste](auditoria_pueblo.py) comprueba el emisor y las esperas con los guiones de ambas conversaciones en ejecución.
- Once intentos de recoger el ídolo entre 897 y 931 comprueban la cancelación y el movimiento que estaba en curso. [Prueba nativa del cruce](../tests/pueblo.cpp#L5459).

**Alcance de la medida.** El perfil controlado parte de las semillas de arranque, con los recursos residentes. Excluye la lectura de discos, el fundido y los consumos de azar de los guiones ajenos a la sala. El empate de aire y el cruce de voces se han reproducido directamente. La trayectoria de una partida libre depende del historial de sorteos y de los pulsos efectivos entre ciclos.

## Reproducción del contraste de ciclos

Desde la raíz, en PowerShell para desarrolladores de Visual Studio, con Python, Unicorn, los discos locales en `MONKEY/`, las extracciones de `src/` y el directorio de compilación con `recursos.hpp`.

```powershell
$build = "build/isla-windows-x64"
cl /nologo /std:c++20 /utf-8 /bigobj /EHsc /Od /I. "/I$build" research/auditoria_pueblo.cpp "/Fo:$build/auditoria_pueblo.obj" "/Fe:$build/auditoria_pueblo.exe" /link /STACK:33554432
python -B -X utf8 research/auditoria_pueblo.py "$build/auditoria_pueblo.exe"
cmake --build $build --config Release --target prueba_pueblo prueba_isla
& "$build/Release/prueba_pueblo.exe"
& "$build/Release/prueba_isla.exe"
```
