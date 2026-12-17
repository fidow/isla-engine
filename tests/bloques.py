"""Pruebas del inventario físico y del cierre de los guiones. Solo para investigación."""
from collections import Counter
import csv
from pathlib import Path
import sys
import unittest

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'research'))
from bloques import classify, DATA, STOP, CONTROL, CACHE, EMPTY, read_block, report


class Blocks(unittest.TestCase):
    def test_inventory(self):
        actual=report(True)
        with (root/'research/cobertura.csv').open(encoding='utf8') as f:
            rows=list(csv.DictReader(f))
        self.assertEqual(len(actual),len(rows))
        for row in rows:
            key=int(row['sala_de_archivo']),row['bloque']
            path,kind=actual[key]
            self.assertEqual(path,root/row['origen'])
            if kind==CONTROL:
                self.assertIn(row['estado'],('parcial','sin revisar'))
            else:
                self.assertEqual(row['estado'],kind)
                self.assertFalse(row['fuente_cpp'])
        with (root/'research/bloques.csv').open(encoding='utf8') as f:
            physical=list(csv.DictReader(f))
        self.assertEqual(Counter(row['contenido'] for row in physical),
                         {DATA:466,STOP:31,CONTROL:1142,CACHE:10,EMPTY:2})
        self.assertEqual(Counter(row['bloque'][:2] for row in physical if row['contenido']==STOP),
                         {'EN':1,'EX':19,'LS':3,'SC':8})
        self.assertEqual([(row['sala'],row['bloque']) for row in physical if row['contenido']==EMPTY],
                         [('88','EN'),('88','EX')])

    def test_cache(self):
        body=bytes.fromhex('0a 00 00 00 45 58 0c 0f 44 00')
        text='header 0a 00 00 00 45 58\n# prueba\n0000: Resource.unlockCostume(68);\n0003: halt();\n0004:'
        self.assertEqual(classify('EX',body,text),CACHE)
        with self.assertRaises(ValueError):
            classify('EX',body,text.replace('68','67'))
        for change in ('0c 00 44 00','0c 0f 44 01','0d 0f 44 00'):
            self.assertEqual(classify('EX',body[:6]+bytes.fromhex(change),text),CONTROL)

    def test_stop(self):
        header=bytes.fromhex('08 00 00 00 4c 53 c8')
        text=f'header {header.hex(" ")}\n# prueba\n0000: stopObjectCode();\n0001:'
        self.assertEqual(classify('LS_0200',header+b'\xa0',text),STOP)
        for name,body,listing in [
            ('LS_0201',header+b'\xa0',text),
            ('LS_0200',header+b'\x00',text),
            ('LS_0200',header+b'\xa0',text.replace('0001:', '0002:')),
            ('LS_0200',header+b'\xa0',text.replace('stopObjectCode();','')),
            ('LS_0200',header+b'\xa0',text.replace('stopObjectCode();','breakHere();')),
        ]:
            with self.assertRaises(ValueError):
                classify(name,body,listing)

    def test_object(self):
        body=bytes.fromhex('15 00 00 00 4f 43 71 00 00 06 03 1b 00 00 00 00 00 78 14 00 00')
        text=f'header {body.hex(" ")}\n# prueba\n0015:'
        self.assertEqual(classify('OC_0113',body,text),DATA)
        for bad in (text[:-1],text.splitlines()[0],text.replace('0015:','0014: halt();\n0015:')):
            with self.assertRaises(ValueError):
                classify('OC_0113',body,bad)
        with self.assertRaises(ValueError):
            classify('OC_0114',body,text)
        with self.assertRaises(ValueError):
            classify('OC_0113',body[:-1],text)

    def test_bounds(self):
        for data in (b'',bytes(6),bytes.fromhex('07 00 00 00 45 4e')):
            with self.assertRaises(ValueError):
                read_block(data,0)

    def test_dispatch(self):
        from dispatch import inspect
        handlers,image=inspect()
        self.assertEqual((handlers[0],handlers[0xa0]),(0x727c,0x7282))
        # push cs, call near +2, retf. El destino es el mismo que A0.
        self.assertEqual(image[0x727c:0x7281],bytes.fromhex('0e e8 02 00 cb'))
        self.assertEqual(image[0x72ec:0x72f4],bytes.fromhex('c6 06 00 60 ff 5e 5f cb'))


if __name__=='__main__':
    unittest.main()
