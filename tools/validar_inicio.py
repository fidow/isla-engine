"""Comprobaciones compartidas por el editor y el generador de la presentación."""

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
