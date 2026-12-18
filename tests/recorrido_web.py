"""Ejecuta ambas partidas del motor WebAssembly en Chromium sin un servidor externo."""
from pathlib import Path
import sys

from playwright.sync_api import sync_playwright


def run(build, verbose=False, ega=False):
    files = {'prueba_recorrido.js': 'text/javascript', 'prueba_recorrido.wasm': 'application/wasm'}
    for name in files:
        if not (build / name).is_file():
            raise FileNotFoundError(f'Falta {build / name}. Compila el objetivo prueba_recorrido.')

    def serve(route):
        name = route.request.url.partition('?')[0].split('/')[-1]
        if name in files:
            route.fulfill(path=build / name, content_type=files[name])
        elif not name:
            route.fulfill(content_type='text/html', body="""
                <meta charset="utf-8">
                <script>
                var Module = {
                    arguments: location.search === '?ega' ? ['--ega'] : [],
                    onExit: code => window.exitCode = code,
                    onAbort: () => window.exitCode = -1
                };
                </script>
                <script src="prueba_recorrido.js"></script>
            """)
        else:
            route.abort()

    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        try:
            page = browser.new_page()
            logs, errors = [], []
            page.on('console', lambda message: logs.append(message.text))
            page.on('pageerror', lambda error: errors.append(str(error)))
            page.route('http://localhost/**', serve)
            page.goto('http://localhost/' + ('?ega' if ega else ''), timeout=120000)
            page.wait_for_function('window.exitCode !== undefined', timeout=120000)
            assert page.evaluate('window.exitCode') == 0 and not errors
            assert ('VIDEO EGA' in logs)==ega
            for result in ('OK regreso con Herman', 'OK regreso con la tripulación'):
                assert result in logs, result
        finally:
            for line in logs + errors:
                if verbose or not line.startswith(('LOCATION ', 'CAVE ')):
                    print(line)
            browser.close()
        return logs


if __name__ == '__main__':
    root = Path(__file__).resolve().parents[1]
    run(Path(sys.argv[1]) if len(sys.argv) > 1 else root / 'build/isla-web')
