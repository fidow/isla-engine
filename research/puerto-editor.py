"""Genera un encabezado de prueba para puerto-editor.cpp sin tocar la aventura."""
from pathlib import Path
import tempfile
root=Path(__file__).resolve().parents[1]
test=root/'tests/editor_ramas.py'
# Mantener una copia del encabezado justo antes de que se limpie el proyecto de prueba.
import shutil,runpy
from unittest.mock import patch
original=tempfile.TemporaryDirectory
class PreserveHeader(original):
    def __exit__(self,*args):
        project=Path(self.name)
        if (project/'recursos.hpp').exists() and (project/'backups').is_dir():
            dest=root/'build/puerto54'
            dest.mkdir(exist_ok=True)
            shutil.copyfile(project/'recursos.hpp',dest/'recursos.hpp')
            saved=next((project/'backups').glob('favor-*.json'))
            target=project/'game/dialogues/favor.json'
            shutil.copyfile(saved,target)
            assert target.read_bytes()==(root/'game/dialogues/favor.json').read_bytes()
            print('OK copia restaurada')
        return super().__exit__(*args)
with patch.object(tempfile,'TemporaryDirectory',PreserveHeader):
    runpy.run_path(str(test))
