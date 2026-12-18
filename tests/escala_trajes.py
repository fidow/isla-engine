"""Referencia independiente de los saltos de fila y columna de los trajes."""

def _threshold(i):
    if i==0:return 255
    if i>=128:
        value=i-128
    else:
        k=128-i
        p=1<<(k.bit_length()-1)
        value=256-2*p+(k-p)
    return int(f'{value:08b}'[::-1],2)

THRESHOLDS=tuple(_threshold(i) for i in range(256))

def points(cell,x,y,scale,flip=False):
    """Produce ((u,v),(x,y)) en orden de escritura, incluso si se repite el destino."""
    assert 1<=scale<=255
    def keep(i):
        return scale==255 or THRESHOLDS[i%256]<scale
    def offset(distance,phase):
        n=sum(keep(phase+i) for i in range(abs(distance)))
        return -n if distance<0 else n

    direction=-1 if flip else 1
    phase_x=128-direction*abs(cell['x'])
    phase_y=128-abs(cell['y'])
    x+=direction*offset(cell['x'],phase_x)
    y+=offset(cell['y'],phase_y)
    rows=[cell['v']+j for j in range(cell['h']) if keep(phase_y+j)]
    for i in range(cell['w']):
        for dest_y,v in enumerate(rows,y):
            yield (cell['u']+i,v),(x,dest_y)
        # La columna se pinta incluso si la siguiente caerá sobre ella.
        if keep(phase_x+i):x+=direction

def pixels(sheet,cell,x,y,scale,flip=False):
    """La transparencia conserva lo que hayan pintado las columnas anteriores."""
    for source,dest in points(cell,x,y,scale,flip):
        code=sheet.getpixel(source)
        if code:yield dest,code
