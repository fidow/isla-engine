# Isla Engine

Motor de aventuras gráficas en **C++20 y SDL3** y reconstrucción de *The Secret of Monkey Island* en español. El mismo código se compila para escritorio y para la web mediante WebAssembly. Puedes cambiar una conversación, editar una sala o reprogramar un puzle y volver a compilar.

**[Descargar la última versión](https://github.com/fidow/isla-engine/releases/latest)** · [Estado del juego](PROGRESS.md) · [Próximos pasos](ROADMAP.md) · [Guía del motor](docs/motor.md) · [Editor visual](editor/README.md)

La [prueba de recorrido](tests/recorrido.cpp) completa dos partidas desde el mirador hasta el desenlace con los controles del jugador, sin activar la depuración. Cambia el orden de las pruebas, el primer recluta y el destino del barco. Puedes [ejecutarla en Chromium](docs/motor.md#dos-partidas-en-chromium) y probar [los seis órdenes de reclutamiento con ambos finales](docs/motor.md#seis-órdenes-de-reclutamiento). Las 12 partidas de la validación local continuaron desde 36 guardados. Hay 84 destinos de depuración agrupados en 14 secciones para probar escenas y puzles por separado.

## Isla Engine 1.0.0

El juego se puede completar con ambos finales. La versión incluye las ramas de conversación de Otis y Stan, la revisión de combinaciones de inventario y un generador aleatorio común. Los recursos y el código editable permiten compilar sin los archivos DOS. Se conservan diferencias de imagen, sonido y temporización con el original.

Los [paquetes de publicación](https://github.com/fidow/isla-engine/releases) incluyen las fuentes, Windows x64, Linux x86_64, macOS para Apple Silicon e Intel y WebAssembly. El [flujo de publicación](.github/workflows/release.yml) ejecuta las pruebas nativas en cada arquitectura y comprueba la versión web en Chromium antes de publicar.

## Editor opcional

Con Git y Python 3.12 puedes abrir los diálogos y las salas antes de compilar el juego.

```sh
git clone https://github.com/fidow/isla-engine.git
cd isla-engine
python -m pip install Pillow==10.2.0
python editor/servidor.py --abrir
```

Abre [diálogos](http://127.0.0.1:8139/) o [salas](http://127.0.0.1:8139/salas). El editor guarda los cambios en el proyecto. Revisa los archivos con `git diff` y recompila para verlos en el juego.

## Compilar en Windows

Instala Visual Studio 2022 con **Desarrollo para el escritorio con C++**, las herramientas de CMake y Ninja, Git y Python 3.12. Ejecuta los comandos desde la raíz en PowerShell. CMake 3.24 o superior descarga SDL 3.2.20 y comprueba su SHA-256 en la primera configuración.

### Web

```powershell
./tools/preparar.ps1 -Web -Pruebas
./build/venv/Scripts/Activate.ps1
./tools/motor.ps1 web -Package
python tools/jugar.py
```

Abre [el juego local](http://127.0.0.1:8138/) e interactúa con la página para activar el audio. El servidor usa el ZIP web de `dist/nativo/`. Vuelve a generar el paquete después de cada cambio. La preparación instala Emscripten 4.0.10 y, con `-Pruebas`, Playwright y Chromium.

### Windows x64

Si ya tienes activo el entorno del paso anterior, empieza en la tercera línea.

```powershell
./tools/preparar.ps1
./build/venv/Scripts/Activate.ps1
./tools/motor.ps1 windows -Package
./build/isla-windows-x64/Release/isla.exe
```

### Linux y macOS

Instala un compilador C++20, CMake y las dependencias de desarrollo de SDL para tu sistema. Consulta la [guía de compilación](docs/motor.md) para los detalles de cada plataforma.

```sh
python3 -m venv build/venv
source build/venv/bin/activate
python3 -m pip install Pillow==10.2.0
bash tools/nativo.sh
```

## Probar una escena

Pulsa **F6** o el botón **Presentación** de la web para ver la secuencia musical de apertura. Esc, un clic o un toque te devuelven a la partida. El ejecutable admite `--prologue` para verla antes de llegar al mirador.

La vista clásica utiliza VGA. Las partidas conservan la posición y el inventario al cambiar de vista.

### Probar el modo HD opcional

Para incluir los gráficos a 1280 × 800, compila con `./tools/motor.ps1 web -HD -Package` o `./tools/motor.ps1 windows -HD -Package`. Con CMake usa `-DISLA_HD=ON`. En el navegador pulsa **HD ×4** o abre [la web local en HD](http://127.0.0.1:8138/?hd=1). En la aplicación nativa usa **F5** o inicia el juego con `--hd`.

El paquete `isla.hd` se carga al activar el modo. Incluye las imágenes de apertura, el mirador, el muelle, el bar con sus tres retratos y la cocina con el embarcadero. El resto de salas mantiene el dibujo clásico.

Para ver el giro de la lámpara, pulsa **F8 → 3**. El pirata, la cadena y la base completan una vuelta en seis posturas. [Las capturas y la prueba de recarga](research/fidelidad/cierre-taberna.md#giro-de-la-lámpara-en-hd-1410) permiten revisar cada una por separado.

Para escuchar [Velada en el bar](assets/hd/taberna.wav), activa **HD ×4** y pulsa **F8 → 3**. La banda toca durante **2 min 28 s** antes de volver al inicio. El violín, el acordeón y la guitarra se turnan en la melodía sobre el mismo acompañamiento. El modo clásico reproduce su propia partitura. Consulta [cómo editar las dos versiones de la mezcla](docs/musica_bar.md).

Los PNG editables están en [assets/hd/](assets/hd/). [game/detalle.hpp](game/detalle.hpp) coloca los dibujos y aplica las máscaras. [tools/detalle.py](tools/detalle.py) crea el paquete.

### Depuración y partidas

Abre **F8** o pulsa **Debug** en la web. Elige un destino y pulsa **I** para añadir objetos al inventario. Cierra el menú con **F8**. Usa **F9** para volver al modo normal. **F2** guarda y **F4** carga la partida.

Pulsa **F8 → V** para consultar las [variables de la partida](docs/motor.md#variables-de-la-partida). Con las flechas puedes ver, por ejemplo, qué ingredientes has echado ya en la olla. Funciona también sin saltar de escena.

Para leer el comentario opcional de la [bodega](research/bodega.md), abre **F8 → Viaje → Bodega** y pulsa **I**, **7** y **F8**. La prueba activa el comentario también en las siguientes entradas de esa sesión. La marca se descarta al cargar la partida o volver con **F9**.

Para probar las [luces del astillero](research/astillero_luces.md), abre **F8 → Equipo → Negociar con Stan**. Pulsa **I**, **7** y **F8**. Repite esas tres teclas para apagarlas. La animación solo se activa a petición en modo debug.

## Dónde hacer cambios

| Directorio | Contenido |
| --- | --- |
| [engine/](engine/) | Renderizado, animación, audio, navegación, inventario, guardado y [entrada de la aplicación](engine/platform/main.cpp). |
| [game/](game/) | [Estado de partida](game/partida.hpp), [salas](game/rooms/), [diálogos](game/dialogues/), [puzles](game/puzzles/), cinemáticas e interfaz web. |
| [assets/](assets/) | Fondos, máscaras, sprites, fuentes, paletas, música y sonidos editables. |
| [editor/](editor/) | Servidor local en Python e interfaz en HTML, CSS y JavaScript. |
| [tools/](tools/) | Conversión de recursos, compilación, empaquetado y servidor web. |
| [tests/](tests/) | Pruebas nativas, recorridos en Chromium y validación de paquetes. |
| [docs/](docs/) | Objetivo, instrucciones técnicas y recorridos de prueba. |
| [research/](research/) | Análisis de la edición VGA española y comparaciones con los datos originales. |

Por ejemplo, para modificar el puzle del grog, empieza por [su lógica](game/puzzles/grog.hpp) y sigue con las interacciones en [la costa](game/rooms/costa.hpp) y [la cárcel](game/rooms/carcel.hpp). Al compilar, [recursos.py](tools/recursos.py) convierte los datos editables en una cabecera de C++ dentro de `build/`.

## Verificar los cambios

Los scripts nativos ejecutan CTest al compilar. Con el entorno de pruebas activo puedes comprobar el editor y, con el servidor web del juego abierto en otra terminal, recorrer el laberinto.

```sh
python tests/editor_laberinto.py
python tests/laberinto.py
```

Para generar un ZIP de fuentes con el motor, el editor y los recursos ejecuta `python tools/fuentes.py`. Los paquetes se escriben en `dist/nativo/`.

## Versiones y releases

Durante el desarrollo, los cambios pequeños incrementan el último número (`0.61.0` → `0.61.1` → `0.61.2`). Se prueban localmente. Un cambio grande incrementa el segundo número y reinicia el último (`0.61.2` → `0.62.0`). La versión `1.0.0` sigue los [ocho criterios funcionales](ROADMAP.md#alcance-de-100). El editor visual queda fuera de estos criterios.

Las compilaciones de GitHub se reservan para cambios grandes y la versión final.

En [GitHub Actions](https://github.com/fidow/isla-engine/actions/workflows/release.yml), usa **Run workflow** para compilar y comprobar Windows, Linux, macOS (Intel y Apple Silicon) y web sin publicar. El artefacto `release` reúne los paquetes, las fuentes editables, el informe y las huellas SHA-256.

La compilación en GitHub es exclusivamente manual. Los commits, los cambios de versión y las etiquetas no la inician. Para publicar, revisa `CPACK_PACKAGE_VERSION` en [CMakeLists.txt](CMakeLists.txt), selecciona la rama `main` en **Run workflow** y marca la opción de publicación. Está desactivada por defecto. El flujo publica los paquetes verificados con la etiqueta `vX.Y.Z` y conserva las releases anteriores.

## Recursos y alcance

El repositorio incluye los recursos editables utilizados por el juego. Algunas comprobaciones históricas en `research/` requieren una copia local de la edición DOS o extracciones intermedias que no se distribuyen aquí. La compilación del juego es independiente de esos archivos.

Proyecto independiente. Los derechos sobre el juego original, sus personajes, textos, música e imágenes corresponden a sus respectivos titulares.
