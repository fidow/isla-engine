Reconstruir completamente Monkey Island mediante ingeniería
inversa y desarrollar un motor propio multiplataforma.

DIRECTORIO DE TRABAJO
Raíz del repositorio isla-engine

OBJETIVO PRINCIPAL

Conseguir que el 100 % del código del motor y de la lógica del
juego sea propio, legible, modificable y compilable desde código
fuente, utilizando los archivos originales proporcionados como
referencia y fuente de recursos.

El resultado debe permitir modificar cualquier aspecto del juego
y generar versiones para Web, Windows, macOS y Linux.

RESTRICCIONES DE ARQUITECTURA

- Eliminar completamente la dependencia de MONKEY.EXE.
- Eliminar DOSBox, js-dos y cualquier emulador.
- No utilizar ScummVM como motor de ejecución.
- No copiar código de otros motores.
- No depender de ejecutables originales para compilar o jugar.
- No depender de bytecode original para ejecutar la lógica final.
- No utilizar Electron como sustituto de una compilación nativa.
- Permitir bibliotecas generales de gráficos, audio y plataforma,
  documentando todas las dependencias externas.
- Conservar intactos los archivos originales.

FASE 1 — INGENIERÍA INVERSA

Utilizar REA y herramientas complementarias para:

- Analizar y descomprimir MONKEY.EXE, identificado como DOS MZ
  x86 con compresión LZ91.
- Desensamblar y decompilar sus rutinas.
- Identificar las estructuras de datos internas.
- Documentar el funcionamiento del intérprete SCUMM v4.
- Identificar los formatos gráficos, animaciones, sonidos,
  scripts, objetos, habitaciones y partidas guardadas.
- Documentar los algoritmos necesarios para su reimplementación.
- Mantener un registro de evidencias y funciones identificadas.

FASE 2 — EXTRACCIÓN COMPLETA DE RECURSOS

Aprovechar el trabajo existente en src/ y completar la extracción.

Convertir todos los recursos a formatos abiertos y editables:

- Fondos y objetos en PNG.
- Personajes y animaciones en sprites y metadatos.
- Paletas de colores.
- Fuentes tipográficas.
- Música y efectos de sonido.
- Máscaras de profundidad.
- Zonas transitables y rutas.
- Habitaciones y conexiones en JSON.
- Inventario y objetos interactivos.
- Diálogos y traducciones en UTF-8.

Eliminar la necesidad de los archivos LEC y LFL en el producto final.

FASE 3 — MOTOR PROPIO

Desarrollar desde cero un motor modular en C++20, utilizando
CMake y Emscripten para la compilación web mediante WebAssembly.

Implementar:

- Renderizado 2D pixel perfect.
- Resolución lógica original de 320x200.
- Sistema de escenas.
- Cámara y desplazamiento.
- Animaciones de personajes.
- Movimiento y pathfinding.
- Escalado por profundidad.
- Oclusiones y máscaras.
- Sistema de verbos y acciones.
- Inventario.
- Interacción entre objetos.
- Diálogos y conversaciones ramificadas.
- Sistema de eventos y temporizadores.
- Ejecución concurrente de secuencias.
- Cinemáticas.
- Música y sonido.
- Guardado y carga de partidas.
- Entrada por ratón, teclado y dispositivos táctiles.
- Herramientas de depuración.

Separar completamente el motor del contenido del juego para poder
crear nuevas aventuras gráficas con la misma tecnología.

FASE 4 — RECONSTRUCCIÓN DE LA LÓGICA

Transformar los 1.649 bloques de scripts recuperados en código
fuente de alto nivel, organizado por habitaciones y funcionalidades.

- Sustituir identificadores numéricos por nombres descriptivos.
- Reconstruir condiciones, bucles y funciones.
- Convertir saltos en estructuras de control legibles.
- Reconstruir los puzles y sus dependencias.
- Reconstruir el comportamiento de los personajes.
- Implementar todas las conversaciones.
- Recuperar todos los estados y variables del juego.
- Eliminar progresivamente las instrucciones binarias opacas.
- Eliminar la dependencia del diccionario de instrucciones
  originales y del ensamblador SCUMM.

El código resultante debe poder modificarse como un videojuego
moderno desarrollado desde cero.

FASE 5 — HERRAMIENTAS DE EDICIÓN

Crear un editor visual propio que permita:

- Modificar habitaciones.
- Colocar personajes y objetos.
- Editar diálogos.
- Crear nuevas conversaciones.
- Modificar zonas transitables.
- Editar animaciones.
- Cambiar eventos y condiciones.
- Crear nuevos puzles.
- Probar directamente una habitación.
- Inspeccionar variables durante la ejecución.

FASE 6 — COMPILACIÓN MULTIPLATAFORMA

Generar compilaciones reproducibles desde el mismo código fuente:

- Web mediante WebAssembly y HTML5.
- Windows x64 mediante ejecutable nativo.
- macOS Apple Silicon e Intel.
- Linux x64.

Proporcionar scripts automatizados de compilación, instalación
de dependencias y generación de paquetes.

FASE 7 — VALIDACIÓN

Comparar sistemáticamente la reconstrucción con la copia original:

- Gráficos.
- Animaciones.
- Movimiento.
- Tiempos.
- Diálogos.
- Sonidos.
- Inventario.
- Puzles.
- Transiciones.
- Progresión completa.
- Final del juego.

Crear pruebas automatizadas y un informe de cobertura real.

ESTRUCTURA DE PROYECTO DESEADA

/engine
    /core
    /graphics
    /animation
    /audio
    /navigation
    /dialogue
    /inventory
    /scripting
    /savegames
    /platform

/game
    /rooms
    /characters
    /objects
    /dialogues
    /puzzles
    /cinematics
    /scripts

/assets
    /backgrounds
    /sprites
    /animations
    /music
    /sounds
    /fonts

/editor
/tools
/tests
/docs
/research
/build
/dist

METODOLOGÍA DE TRABAJO

- Trabajar de forma autónoma y progresiva.
- Aprovechar todo el trabajo realizado anteriormente.
- Utilizar REA durante las investigaciones necesarias.
- Mantener una versión funcional en cada hito.
- Priorizar primero una habitación completamente funcional.
- Comenzar por la escena del mirador, habitación 38.
- Expandir después al resto de habitaciones.
- Mantener un archivo ROADMAP.md actualizado.
- Mantener un archivo PROGRESS.md con avances verificables.
- Documentar decisiones técnicas y limitaciones.
- No considerar implementada una funcionalidad simulada.
- No utilizar porcentajes de progreso inventados.
- No sustituir funcionalidades pendientes por soluciones
  temporales sin identificarlas explícitamente.
- Continuar hasta satisfacer todos los criterios de aceptación.

CRITERIOS DE FINALIZACIÓN

El objetivo solamente puede considerarse completado cuando:

[ ] El juego funciona sin MONKEY.EXE.
[ ] El juego funciona sin DOSBox.
[ ] El juego funciona sin ScummVM.
[ ] El juego funciona sin archivos LEC y LFL.
[ ] Todo el código del motor es propio.
[ ] Toda la lógica del juego está en código fuente editable.
[ ] Todos los recursos están en formatos editables.
[ ] Todas las habitaciones funcionan.
[ ] Todos los puzles pueden completarse.
[ ] El juego puede completarse de principio a fin.
[ ] Se pueden modificar personajes, escenarios y diálogos.
[ ] Se pueden crear habitaciones completamente nuevas.
[ ] La compilación web funciona.
[ ] La compilación nativa de Windows funciona.
[ ] La compilación nativa de macOS funciona.
[ ] La compilación nativa de Linux funciona.
[ ] Existen pruebas automatizadas.
[ ] Existe documentación técnica completa.
[ ] El proyecto puede reconstruirse desde cero exclusivamente
    con nuestras fuentes, recursos y dependencias declaradas.

El resultado final debe ser un proyecto de desarrollo independiente,
mantenible, ampliable y completamente bajo nuestro control.

Mi recomendación es utilizar C++20 + SDL3 + CMake + Emscripten. Permite compartir el motor entre plataformas y generar ejecutables nativos y WebAssembly.

El 100 % de código propio se refiere al motor y a la lógica. Los recursos artísticos originales conservarán su procedencia y las bibliotecas generales seguirán siendo dependencias externas.

Es un proyecto de ingeniería inversa considerable, pero ya tenemos una base importante con los scripts y recursos extraídos.