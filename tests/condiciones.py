"""Reglas de objetos y preguntas del editor, sin servidor ni recursos generados."""
import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from editor.animaciones import validate_dialogue
from tools.ramas import GraphError, validate_rule


def condition(name='llave',expected=True):
    return dict(required=name,expected=expected)


class Condiciones(unittest.TestCase):
    def check_rules(self,valid,**changes):
        for dialogue in (False,True):
            with self.subTest(dialogue=dialogue,changes=changes):
                rule=dict(required='puerta',expected=False,change='abierta',value=True)
                if not dialogue:
                    rule.update(blocked='Falta la llave.',success='Abierta.')
                rule.update(changes)
                original=copy.deepcopy(rule)
                if valid:
                    validate_rule(rule,dialogue=dialogue)
                else:
                    with self.assertRaises(GraphError):
                        validate_rule(rule,dialogue=dialogue)
                self.assertEqual(rule,original)

    def test_existing_rules(self):
        self.check_rules(True)
        self.check_rules(True,change='',value=True)
        validate_rule(dict(required='',expected=True,change='llave',value=False),dialogue=True)
        validate_rule(dict(required='',expected=True,change='',value=True,blocked='',success='Hola'))
        self.check_rules(False,expected=1)
        self.check_rules(False,change='',value=False)
        self.check_rules(False,unknown=True)

    def test_modes_and_limits(self):
        for mode in ('all','any'):
            self.check_rules(True,mode=mode,extra=[condition('x')])
            # La variable modificada puede ser una de las consultadas.
            extra=[condition('abierta',False),condition('a'+'_'*23)]
            extra.extend(condition(f'objeto_{n}',n%2==0) for n in range(5))
            self.check_rules(True,mode=mode,extra=extra)
            self.check_rules(False,mode=mode,extra=extra+[condition('octava')])
            for value in ([],None,False,'llave',condition()):
                self.check_rules(False,mode=mode,extra=value)

    def test_paired_fields(self):
        self.check_rules(False,mode='any')
        self.check_rules(False,extra=[condition()])
        for mode in (None,False,1,'', 'ALL','or',[],{}):
            self.check_rules(False,mode=mode,extra=[condition()])
        # La primera condición es obligatoria incluso en reglas que solo cambiaban estado.
        with self.assertRaises(GraphError):
            validate_rule(dict(required='',expected=True,change='x',value=True,
                               blocked='',success='',mode='all',extra=[condition()]))
        self.check_rules(False,required='',expected=True,mode='all',extra=[condition()])

    def test_extra_schema(self):
        for item in (None,[],True,'llave',{},dict(required='llave'),dict(expected=False),
                     dict(condition(),value=True),dict(condition(),mode='all',extra=[condition()])):
            self.check_rules(False,mode='all',extra=[item])
        for name in ('','X','01','con espacio','ñ','a'*25,None,[],{},7):
            self.check_rules(False,mode='any',extra=[condition(name)])
        for state in (None,0,1,'true',[],{}):
            self.check_rules(False,mode='all',extra=[condition(expected=state)])

    def test_unique_names(self):
        for mode in ('all','any'):
            for state in (True,False):
                self.check_rules(False,mode=mode,extra=[condition('puerta',state)])
                self.check_rules(False,mode=mode,extra=[condition(),condition('otra'),condition('llave',state)])

    def test_dialogue_and_object_fields(self):
        rule=dict(required='mapa',expected=True,change='',value=True,mode='any',extra=[condition()])
        question=dict(question='¿Por dónde?',answer='Al norte.',rule=rule)
        dialogue=dict(name='Guía',greeting='Hola.',choices=[question])
        validate_dialogue(dialogue)
        with self.assertRaises(GraphError):
            validate_rule(dict(rule,blocked='',success=''))
        rule.update(blocked='Falta el mapa.',success='')
        validate_rule(rule)
        with self.assertRaises(ValueError):
            validate_dialogue(dialogue)


if __name__=='__main__':
    unittest.main()
