"""Crea y comprueba el paquete editable sin los prototipos ni la copia DOS."""
from pathlib import Path
import hashlib, re, subprocess, sys, tempfile, zipfile

root = Path(__file__).resolve().parents[1]
version = re.search(r'set\(CPACK_PACKAGE_VERSION ([\d.]+)\)', (root/'CMakeLists.txt').read_text('utf8'))[1]
folder = f'Isla-{version}-fuentes'
output = root/'dist/nativo'/f'{folder}.zip'
output.parent.mkdir(parents=True, exist_ok=True)
patterns = [
    'CMakeLists.txt', 'docs/objetivo.md', 'docs/motor.md', 'engine/**/*.cpp', 'engine/**/*.hpp',
    'game/**/*.hpp', 'game/**/*.json', 'game/web/index.html',
    'assets/**/*.json', 'assets/**/*.png', 'assets/**/*.mid', 'assets/hd/taberna.wav',
    'research/fidelidad/avisos.json', 'tests/avisos.py',
    'tools/ramas.py','tools/recursos.py','tools/validar_inicio.py', 'tools/jugar.py', 'tools/preparar.ps1', 'tools/motor.ps1', 'tools/nativo.sh',
    'tools/fuentes.py', 'tools/detalle.py', 'tools/taberna.py', 'docs/musica_bar.md', 'tests/paquete_hd.py', 'tests/recorrido_hd.py', 'tests/retratos_hd.py', 'tests/cocina_hd.py', 'tests/audio_bar_hd.py', 'editor/*.js', 'editor/*.css', 'editor/*.html', 'editor/*.py',
    'editor/README.md', 'tests/*.cpp', 'tests/compresion.py', 'tests/escala_trajes.py', 'tests/*.hpp', 'tests/lienzo_320.py', 'tests/tipografia.py', 'tests/recorrido_web.py', 'tests/cobertura_recorrido.py', 'tests/tripulaciones.py', 'tests/canon.py', 'tests/editor.py', 'tests/editor_respuestas.py', 'tests/editor_herman.py', 'tests/editor_inicio.py', 'tests/inspector.py', 'tests/condiciones.py', 'tests/animaciones.py', 'tests/editor_animaciones.py', 'tests/capas_editor.py', 'tests/editor_actores.py', 'tests/editor_ramas.py', 'tests/editor_salas.py', 'tests/editor_colores.py', 'tests/editor_colores_web.py', 'tests/editor_crear.py', 'tests/editor_fondo.py', 'tests/editor_entrega.py', 'tests/visor_salas.py', 'tests/editor_caminos.py', 'tests/editor_laberinto.py', 'tests/camara_laberinto.py', 'tests/contrastar_caminos.py', 'tests/grog.py', 'tests/jarron.py', 'tests/meathook.py', 'tests/puerta_vudu.py', 'tests/visiones.py', 'tests/postes.py', 'tests/web.py', 'tests/vigia.py', 'tests/presentacion.py', 'tests/prologo.py', 'tests/version_vga.py', 'tests/iluminacion.py', 'tests/transeuntes.py', 'tests/calle_alta.py', 'tests/arco.py',
    'tests/debug.py', 'tests/atlas.py', 'tests/aves.py', 'tests/charca.py', 'tests/presa.py', 'tests/cumbre.py', 'tests/lanzamiento.py', 'tests/aldea.py', 'tests/chozas.py', 'tests/explanada.py', 'tests/llave.py', 'tests/favor.py', 'tests/seguimiento.py', 'tests/laberinto.py', 'tests/pluma.py', 'tests/iman.py', 'tests/raiz.py', 'tests/boda.py', 'tests/desenlace.py', 'tests/viaje.py', 'tests/astillero.py', 'tests/maquina.py', 'tests/luces_stan.py', 'tests/pasos_stan.py', 'tests/credito.py', 'tests/audio_web.py', 'tests/audio_cocina.py', 'tests/gaviota.py', 'tests/estofado.py', 'tests/piratas.py', 'tests/audio_despacho.py', 'tests/partituras.py', 'tests/roland.py', 'tests/bosque.py', 'tests/camino.py', 'tests/carcel.py', 'tests/fester.py', 'tests/repelente.py', 'tests/carla.py', 'tests/carta_carla.py',
    'tests/circo.py', 'tests/despacho.py', 'tests/gobernadora.py', 'tests/mansion.py', 'tests/mapa.py', 'tests/luciernagas.py', 'tests/tesoro.py',
    'tests/menta.py', 'tests/muelle.py', 'tests/transeunte_muelle.py', 'tests/salida_agua.py', 'tests/audio_muelle.py', 'tests/fauna.py', 'tests/paseantes.py', 'tests/cuerda.py', 'tests/pueblo.py', 'tests/puente.py', 'tests/primer_plano.py', 'tests/puerta_gimnasio.py', 'tests/publicidad.py', 'tests/retratos.py', 'tests/travesia.py', 'tests/lista_barco.py', 'tests/lista_isla.py', 'tests/lista_melee.py', 'tests/recogida_melee.py', 'tests/recogida_isla.py', 'tests/umbral.py', 'tests/equipaje.py', 'tests/orden_barco.py', 'tests/premio_barco.py', 'tests/secuestro.py',
    'tests/taberna.py', 'tests/comensales.py', 'tests/tendero.py', 'tests/visita.py', 'tests/atajo.py', 'tests/fuegos.py', 'tests/retrato.py', 'tests/audio_retrato.py', 'tests/tienda.py', 'tests/salida_tienda.py', 'tests/campanilla.py', 'tests/usar_puerta.py', 'tests/orden.py', 'tests/orden_isla.py', 'tests/sugerencias.py', 'tests/mascaras_objetos.py', 'tests/bodega.py', 'tests/olor_bodega.py', 'tests/receta.py', 'tests/camisetas.py', 'tests/fuego_cocina.py', 'tests/cartel.py', 'tests/catalejo.py', 'tests/terraza.py', 'tests/motin.py', 'tests/distancia.py', 'tests/callejon.py', 'tests/iglesia.py', 'tests/salida_iglesia.py', 'tests/caidas.py', 'tests/herman.py', 'tests/herman_plaza.py', 'tests/herman_playa.py', 'tests/herman_fuerte.py', 'tests/platanos.py', 'tests/vuelo_isla.py', 'tests/tripulacion.py'
]
paths = sorted({p.relative_to(root).as_posix() for pattern in patterns for p in root.glob(pattern)})
readme = f"""# Isla {version} · Proyecto editable

Reconstrucción en curso. Se pueden completar los dos finales. Queda verificar la fidelidad de todas las escenas. Los recursos artísticos proceden de la copia original y conservan su autoría. El motor y la lógica reconstruida están en C++20. SDL3 es una biblioteca externa que CMake descarga y verifica.

Consulta [la guía](docs/motor.md) para compilar en Windows, web, Linux y macOS. El paquete contiene las fuentes de la versión jugable, una selección de pruebas web y las pruebas nativas. Las referencias de la guía a investigación y otras pruebas corresponden al espacio de trabajo completo.

- El motor está en engine y la lógica en game.
- Para la vista HD y la banda acústica del bar, compila con -DISLA_HD=ON o usa -HD con tools/motor.ps1. Actívala con el botón HD o con F5 en el ejecutable. Consulta [cómo editar la música del bar](docs/musica_bar.md).
- Para cambiar el grog, abre game/puzzles/grog.hpp, game/rooms/costa.hpp y game/rooms/carcel.hpp.
- Para editar textos, ejecuta python editor/servidor.py y abre http://127.0.0.1:8139/. Vuelve a compilar después de guardar.
- Los recursos editables están en assets. La compilación no lee los archivos DOS.
"""
with tempfile.TemporaryDirectory() as name:
    temp = Path(name)
    archive = temp/output.name
    with zipfile.ZipFile(archive, 'w') as package:
        for path in sorted(paths+['README.md']):
            data = readme.encode() if path=='README.md' else (root/path).read_bytes()
            info = zipfile.ZipInfo(folder+'/'+path)
            info.create_system = 3
            info.external_attr = (0o100755 if path.endswith('.sh') else 0o100644)<<16
            package.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(archive) as package:
        if package.testzip():
            raise ValueError('Archivo dañado')
        package.extractall(temp)
    project = temp/folder
    header = project/'recursos.hpp'
    subprocess.run([sys.executable,'tools/recursos.py',str(header)], cwd=project, check=True)
    for platform in ['windows-x64','web']:
        built = root/f'build/isla-{platform}/recursos.hpp'
        if built.exists() and built.read_bytes()!=header.read_bytes():
            raise ValueError(f'Los recursos compilados para {platform} difieren. Recompila antes de empaquetar.')
    output.write_bytes(archive.read_bytes())
print(output, len(paths)+1, 'archivos', hashlib.sha256(output.read_bytes()).hexdigest())
