"""Validación y compilación de diálogos y reglas de interacción. No requiere el juego DOS."""
import json
import re

TOPICS = ('Inicio','Petición','Búsqueda','Pócima','Detalles','Cuevas','Secreto','Fin')
FLAGS = {1:'Barco', 2:'Dinero', 4:'Pócima', 8:'Cuevas', 16:'Entrada', 32:'Promesa', 64:'Robo', 256:'Barco perdido'}

class GraphError(ValueError):
    pass

def check(ok, message):
    if not ok:
        raise GraphError(message)

def _validate_flag(name,state):
    check(isinstance(name,str) and (not name or re.fullmatch('[a-z][a-z0-9_]{0,23}',name)),
          'Usa hasta 24 letras minúsculas sin acentos, números o guiones bajos. Empieza por una letra.')
    check(type(state) is bool and (name or state),'Revisa el estado de la variable.')

def validate_rule(rule,*,dialogue=False):
    """En un diálogo, la condición controla la visibilidad y la propia respuesta es el mensaje."""
    fields={'required','expected','change','value'}
    if not dialogue:fields.update(('blocked','success'))
    check(isinstance(rule,dict) and set(rule) in (fields,fields|{'mode','extra'}),'Revisa los campos de la regla.')
    _validate_flag(rule['required'],rule['expected'])
    _validate_flag(rule['change'],rule['value'])
    if 'extra' in rule:
        check(rule['required'],'Añade la primera condición antes de incluir otras.')
        check(rule['mode'] in ('all','any'),'Elige si deben cumplirse todas las condiciones o alguna.')
        extra=rule['extra']
        check(isinstance(extra,list) and 1<=len(extra)<=7,'Añade entre una y siete condiciones adicionales.')
        seen={rule['required']}
        for condition in extra:
            check(isinstance(condition,dict) and set(condition)=={'required','expected'},
                  'Cada condición adicional necesita una variable y su estado.')
            name=condition['required']
            _validate_flag(name,condition['expected'])
            check(name,'Indica la variable de cada condición adicional.')
            check(name not in seen,'No repitas una variable en las condiciones de la regla.')
            seen.add(name)
    if dialogue:
        check(rule['required'] or rule['change'],'Añade una condición o un cambio a la pregunta.')
        return
    for key in ('blocked','success'):
        text=rule[key]
        check(isinstance(text,str) and text==text.strip() and len(text)<=72 and text.isprintable() and '@' not in text,
              'Usa mensajes de hasta 72 caracteres sin @ ni espacios al principio o al final.')
    check(rule['required'] or rule['change'] or rule['success'],'Añade una condición, un cambio o un mensaje.')
    check(not rule['required'] or rule['blocked'],'Escribe qué ocurre si no se cumple la condición.')
    check(rule['required'] or not rule['blocked'],'El mensaje de bloqueo necesita una condición.')

def pages(value, book):
    check(isinstance(value,str) and value.strip() and len(value)<=320, 'Escribe una frase de hasta 320 caracteres.')
    if value.startswith('@'):
        key, _, index = value[1:].partition(':')
        check(key in book and isinstance(book[key],list), 'Referencia desconocida '+value)
        if ':' in value:
            check(index.isascii() and index.isdigit() and int(index)<len(book[key]), 'Página desconocida '+value)
            return [book[key][int(index)]]
        return book[key]
    check(all(32<=ord(c)<=255 or c in '…¿¡—’“”' for c in value), 'Usa caracteres de la fuente del juego.')
    return [value]

def validate(graph,book):
    check(isinstance(graph,dict) and 7<=len(graph)<=24 and all(k in graph for k in TOPICS[:-1]), 'Faltan menús originales o hay más de 24.')
    check(len(book.get('villageFavor',[]))==7, 'La apertura del favor requiere siete páginas.')
    for name,rows in graph.items():
        check(isinstance(name,str) and re.fullmatch(r'[\w áéíóúÁÉÍÓÚñÑ-]{1,36}',name) and name.strip()==name and name!='Fin', 'Nombre de menú no válido.')
        check(isinstance(rows,list) and 1<=len(rows)<=16, name+' debe contener entre 1 y 16 ramas.')
        for row in rows:
            check(isinstance(row,dict) and set(row)=={'label','next','require','exclude','mark','reply'}, name+' contiene una rama incompleta.')
            label=pages(row['label'],book)[0]
            check(isinstance(row['next'],str) and (row['next'] in graph or row['next']=='Fin'), name+' tiene un destino desconocido.')
            for field in ('require','exclude','mark'):
                mask=row[field]
                check(type(mask)==int and mask>=0 and not mask & ~(127 if field=='mark' else 383), name+' contiene marcas desconocidas.')
            check(not row['require'] & row['exclude'], name+' exige y excluye la misma condición.')
            check(isinstance(row['reply'],list) and 1<=len(row['reply'])<=32, name+' necesita entre 1 y 32 intervenciones.')
            for pair in row['reply']:
                check(isinstance(pair,list) and len(pair)==2 and type(pair[0])==int and pair[0] in (0,3,4,5), name+' contiene un actor desconocido.')
                pages(pair[1],book)
    # Examinar ambos barcos y volver a empezar con la memoria de cada despedida.
    seen,active,used=set(),set(),set()
    starts=[0,256]
    def walk(topic,bits):
        if topic=='Fin':
            if not bits&32: starts.append(bits)
            return bool(bits&32)
        state=topic,bits
        check(state not in active, topic+' puede repetirse indefinidamente sin cambiar la memoria.')
        if state in seen:return True
        active.add(state)
        visible=[(i,r) for i,r in enumerate(graph[topic]) if bits&r['require']==r['require'] and not bits&r['exclude']]
        check(1<=len(visible)<=4, f'{topic} muestra {len(visible)} opciones. Debe mostrar entre 1 y 4.')
        labels=set()
        possible=False
        for i,row in visible:
            label=pages(row['label'],book)[0]
            check(label not in labels, topic+' muestra dos opciones idénticas.')
            labels.add(label)
            used.add((topic,i))
            after=bits|row['mark']
            check((not after&16 or after&8) and (not after&64 or after&4) and (not after&32 or after&12==12),
                  topic+' guarda conocimientos incompatibles con la partida.')
            possible=walk(row['next'],after) or possible
        check(possible,topic+' no permite llegar a la promesa.')
        active.remove(state)
        seen.add(state)
        return True
    while starts:
        walk('Inicio',starts.pop())
    for name,rows in graph.items():
        for i in range(len(rows)):
            check((name,i) in used,f'{name} tiene una rama inaccesible en la posición {i+1}.')
    return dict(states=len(seen),branches=len(used))

def emit_graph(graph,book,emit):
    validate(graph,book)
    names=list(TOPICS)+[k for k in graph if k not in TOPICS]
    def literal(text):
        return 'U'+json.dumps(text,ensure_ascii=False)
    emit('namespace departure { struct FavorLine {int actor;const char32_t* text;};')
    emit('struct FavorChoice {const char32_t* label;int next,need,exclude,mark;std::vector<FavorLine> reply;};')
    emit('inline const std::vector<std::vector<FavorChoice>> favorGraph={')
    for topic in names:
        emit('{')
        for r in graph.get(topic,[]):
            replies=','.join('{%d,%s}'%(a,literal(p)) for a,v in r['reply'] for p in pages(v,book))
            emit('{%s,%d,%d,%d,%d,{%s}},'%(literal(pages(r['label'],book)[0]),names.index(r['next']),r['require'],r['exclude'],r['mark'],replies))
        emit('},')
    emit('};}')
