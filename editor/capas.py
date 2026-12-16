"""Altas y bajas de capas de las piezas de la sala 39."""
if __package__:
    from .caminos import require
    from .laberinto import combinations,move_layer
else:
    from caminos import require
    from laberinto import combinations,move_layer

# Imágenes de las 18 piezas originales. Quitar el último uso no quita la imagen.
AVAILABLE=(
    501,503,504,505,506,507,508,509,510,511,513,514,515,516,517,518,519,520,521,
    523,524,525,526,528,529,530,531,532,534,536,537,539,541,543,544,545,546,547,
    549,551,553,555,556,557,558,559,560,561,562,563,565,566,
)

def edit_layers(room,layouts,request,size):
    number=request.get('piece')
    action=request.get('action')
    require(type(number) is int and 1<=number<=len(layouts),'Pieza desconocida.')
    require(action in ('add','remove'),'Acción desconocida.')
    piece=layouts[number-1]
    layers=piece['layers']
    if action=='add':
        obj=request.get('object')
        require(type(obj) is int and obj in AVAILABLE,'Imagen desconocida.')
    else:
        slot=request.get('slot')
        require(type(slot) is int and 0<=slot<len(layers),'Capa desconocida.')
        obj=layers[slot][0]
    # La entrada del laberinto y la guía de navegación dependen de estas puertas.
    require(not 507<=obj<=510,'Las puertas se pueden mover, pero no añadir ni quitar.')
    if action=='remove':
        require(len(layers)>1,'La pieza debe conservar al menos una capa.')
        layers.pop(slot)
        if obj in piece.get('walkToCursor',[]) and not any(layer[0]==obj for layer in layers):
            piece['walkToCursor'].remove(obj)
            if not piece['walkToCursor']:del piece['walkToCursor']
        return min(slot,len(layers)-1)

    # El motor resuelve los detalles por id en las dos mitades visibles a la vez.
    # El decorado sin interacción sí se puede repetir.
    if 526<=obj<=546:
        visible={number}
        for pair in combinations(layouts):
            if number in pair:visible.update(pair)
        for i in sorted(visible):
            require(not any(layer[0]==obj for layer in layouts[i-1]['layers']),
                    f'El detalle {obj} ya está en la pieza {i} y se vería dos veces.')

    # Validar con las mismas dimensiones que al mover, sin mutar el original si falla.
    slot=len(layers)
    candidate=layouts.copy()
    candidate[number-1]=dict(piece,layers=layers+[[obj,0,0]])
    move_layer(room,candidate,dict(piece=number,slot=slot,position=request.get('position')),size)
    layers.append(candidate[number-1]['layers'][slot])
    return slot
