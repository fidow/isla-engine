"""Comprobaciones compartidas por el editor y el generador de la presentación."""

COUNTS={'greetings':3,'enter':1,'prompt':1,'variants':3,'spaces':7,'reply':1}
MAX_INT=2**31-1


def require(condition,message):
    if not condition:
        raise ValueError(message)


def width(text,font):
    glyphs=font['glyphs']
    if any(c not in glyphs for c in text):
        raise ValueError('El texto contiene un carácter que falta en la fuente.')
    return sum(glyphs[c]['w'] for c in text)


def rows(text,font,limit):
    # El motor conserva el espacio inicial y descarta los que siguen a un corte.
    count=0
    while text:
        end=0
        pixels=0
        while end<len(text) and text[end]!='\n':
            pixels+=width(text[end],font)
            if pixels>limit:
                space=text.rfind(' ',0,end+1)
                end=space if space>=0 else max(1,end)
                break
            end+=1
        text=text[end:].removeprefix('\n').lstrip(' ')
        count+=1
    return count


def validate_prologue(card,variants,font):
    require(isinstance(variants,list) and 1<=len(variants)<=65536,
            'Cada cartela necesita variantes para el sorteo de 16 bits.')
    for text in variants:
        require(isinstance(text,str) and text.strip() and
                all(c=='\n' or c.isprintable() for c in text),'Texto de cartela inválido.')
        require(card['y']+font['height']*rows(text,font,314)<=200,
                'La cartela sobrepasa el borde inferior de la pantalla.')


def validate_sala90(key,pages,font):
    require(key in COUNTS and isinstance(pages,list) and len(pages)==COUNTS[key],
            f'Número de textos incorrecto en sala90.json, {key}.')
    for text in pages:
        require(isinstance(text,str) and text.isprintable(),'Usa una sola línea en la sala 90.')
        if key=='spaces':
            require(1<=len(text)<=10 and not text.strip(' '),'Se necesitan de 1 a 10 espacios.')
            continue
        require(text.strip(),'El texto no puede estar vacío.')
        require(text.count('{spaces}')==int(key=='reply'),'Conserva {spaces} solo en reply.')
        text=text.replace('{spaces}',' '*10)
        if key=='prompt':
            require(text.endswith('XXXX') and text.find('XXXX')==len(text)-4,
                    'El aviso debe terminar en un único marcador XXXX.')
            digit=max('0123456789',key=lambda c:width(c,font))
            require(width(text[:-4]+digit*4,font)<=320,'El aviso no cabe con las cuatro cifras.')
        elif key=='reply':
            require(5+font['height']*rows(text,font,320)<=140,'La respuesta invade la línea de cifras.')
        else:
            require(92+font['height']*rows(text,font,314)<=200,'El texto de la sala 90 no cabe.')


def validate_opening(data,fonts,tempo):
    require(isinstance(data,dict) and isinstance(data.get('cards'),list) and data['cards'],
            'Faltan las cartelas en prologo.json.')
    def music_tick(value):
        require(type(value) is int and 0<=value<=MAX_INT,'Marca musical inválida en prologo.json.')
        pulses=(120*value*256+tempo-1)//tempo
        tick=(pulses*2521*30+1193181)//1193182
        require(tick<=MAX_INT,'La marca musical excede el reloj del motor.')
        return tick
    for key in ('camera','logo','island','title'):
        music_tick(data.get(key))
    # El recorrido con nubes empieza 60 pasos después y fija el límite superior.
    at=music_tick(data['island'])+60
    names=set()
    for i,card in enumerate(data['cards'],1):
        require(isinstance(card,dict) and
                all(type(card.get(k)) is int for k in ('font','ink','y','ticks')) and
                card['font'] in fonts and 0<=card['ink']<256 and
                0<=card['y']<200 and card['ticks']>0,
                f'Cartela {i} inválida en prologo.json.')
        # El editor identifica las cartelas por su offset, incluso al personalizarlas.
        name=card.get('offset')
        require(isinstance(name,str) and name.isprintable() and name.strip() and name not in names,
                f'Identificador de cartela vacío o repetido en la posición {i}.')
        names.add(name)
        require(type(card.get('fastOnly')) is bool,f'fastOnly inválido en la cartela {i}.')
        start=max(at,music_tick(card.get('music')))
        at=max(start+card['ticks'],music_tick(card.get('until')))
        require(at<=MAX_INT,'La duración acumulada excede el reloj del motor.')
        validate_prologue(card,card.get('variants'),fonts[card['font']])


def validate_historical(book,font):
    require(isinstance(book,dict) and book.keys()==COUNTS.keys(),'Revisa las claves de sala90.json.')
    for key,pages in book.items():
        validate_sala90(key,pages,font)
