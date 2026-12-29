"""Contrasta LF 2 a 6 y las cuatro playas desde una partida local.

    python research/auditoria_litoral.py build/litoral
    python research/auditoria_litoral.py build/litoral --ruta build/normal --capturar
    python research/auditoria_litoral.py build/litoral --ruta build/normal

La primera orden usa cajas, objetos y guiones con el oráculo de auditoria_mapa.
Para la segunda se necesitan las marcas de ruta_vga_isla en --ruta. Sus
capturas, trazas y estados de la copia local quedan en ese directorio.
La tercera vuelve a cotejar las medidas tomadas sin ejecutar la partida.
"""

import argparse
import json
from pathlib import Path
from struct import unpack_from
import subprocess

from auditoria_mapa import Scene, selector, ENABLED, complete, require


SEAS={(2,2):{26,27,29,30,31},(3,2):{38,40,41},(4,3):{53,55},(4,4):{54,56},(4,5):{57,58},(5,2):{42,65,66},(6,2):{75,76,77}}

def closed(room,sector):
    if room==4:return [i for i in range(22) if i!=19+sector-3]
    return range({2:9,3:25,5:7,6:11}[room])

def points(room,sector):
    sel=selector(room,sector)
    return {(x,y):o for y in range(4,200,8) for x in range(4,320,8) if (o:=sel.hit(x,y))}

def native(exe, rows):
    data=''.join(' '.join(map(str,row))+'\n' for row in rows)
    out=subprocess.check_output([exe,'--marcha'],input=data,text=True)
    for row,line in zip(rows,out.splitlines(),strict=True):
        obj,*raw=map(int,line.split())
        it=iter(raw)
        yield row,obj,list(zip(*[it]*7,strict=True))

def sea_cases():
    for (room,sector),sites in SEAS.items():
        s=Scene(room,{},closed(room,sector))
        start={2:(156,168),3:(249,197),4:(160,100),5:(137,137),6:(291,141)}[room]
        s.actor(1,start,2)
        x,y=s.pose(1)[:2]
        if sector==5:x,y=299,182
        pointsById=points(room,sector)
        targets=[]
        for site in sorted(sites):
            ps=sorted(p for p,obj in pointsById.items() if site==obj)
            targets.extend([ps[0],ps[len(ps)//2],ps[-1]])
        targets+=({2:[(3,83),(151,148),(219,180),(149,123)],3:[(106,174),(280,167)]}.get(room,[]))
        for tx,ty in dict.fromkeys(targets):
            yield room,sector,x,y,2,tx,ty,400

def test_sea(exe):
    ENABLED.update(SEAS)
    rows=list(sea_cases())
    hit=set()
    errors=[]
    total=0
    for case,num,observed in native(exe,rows):
        room,sector,x,y,face,tx,ty,n=case
        s=Scene(room,{},closed(room,sector))
        s.actor(1,(x,y),face)
        obj,_=complete(s,room,sector,tx,ty)
        hit.add(obj)
        if num!=obj:errors.append(("destino",case,num,obj));continue
        for i,row in enumerate(observed,1):
            s.step()
            oo=s.pose(1)
            total+=1
            if row[0]==room and row[1:4]!=oo[:3]:
                errors.append(('posición',case,num,i,row,oo));break
            if row[0]!=room and oo[3]:
                errors.append(('antes',case,num,i,row,oo));break
        else:
            if oo[3] or len(observed)==400:errors.append(('tiempo',case,num,i,row,oo))
    require(not errors, str(errors[:4]))
    require(hit=={0}.union(*SEAS.values()), str(sorted(hit)))
    print("Sonda de guiones",len(rows),"trayectos,",total,"ciclos,",len(hit)-1,"objetos")


def prepare(g):
    from ruta_vga_isla import Isla
    i=Isla(g,lambda name:None)
    keys=[]
    def status(key,sea=False):
        g.move(312,192 if sea else 190).step(290 if sea else 346)
        keys.append("costa_"+key)
        g.dump(keys[-1]).snapshot(keys[-1])

    g.restore("isla_tres_platanos")
    status("20")
    i.paso(145,116,2,tecla="u",mundo=True)
    status("2b")
    i.paso(3,83,3)
    status("3b")
    i.paso(106,174,130)
    status("130")
    g.restore("isla_playa")
    status("20a")
    i.paso(300,50,2,mundo=True)
    status("2")
    i.paso(28,27,3)
    status("3")
    for name,room in [("isla_este",5),("isla_fuga",6),("isla_presa",4),("isla_mono_mapa",2)]:
        g.restore(name)
        require(g.room==room,(name,g.room))
        status(name)
        if room==5:
            i.paso(128,117,131)
            status("131")
        if room==6:
            i.paso(266,157,132)
            status("132")
    g.restore("costa_3b")
    i.paso(276,12,4)
    status("4b3",True)
    g.restore("costa_2b")
    i.paso(302,2,5)
    status("5b",True)
    i.paso(316,172,5)
    status("5b2",True)
    i.paso(61,3,6)
    status("6b",True)
    for name,x,y,beach in [("5b",132,124,131),("6b",266,157,132),("3b",106,174,130)]:
        g.restore("costa_"+name)
        i.paso(x,y,beach)
        i.paso(126,110,int(name[0]))
        status("5b3" if name=="5b" else name+"2",True)
    g.restore("costa_4b3")
    i.paso(36,4,6)
    status("6b3",True)
    g.restore("costa_2").click(151,148,after=560)
    g.move(312,190).step(220)
    g.dump("costa_20edge").snapshot("costa_20edge")
    keys.append("costa_20edge")
    g.restore("costa_2").click(149,132,after=115).click(149,136,after=96)
    g.snapshot("costa_grieta")
    return keys


CASES={
"2b":[(3,83),(151,148),(170,149),(188,148),(316,20),(308,4),(219,180),(149,123)],
"3b":[(106,174),(124,180),(148,173),(156,196),(276,12),(280,167)],
"3b2":[(106,174),(156,196),(316,12),(114,196)],
"4b3":[(36,4),(4,76),(22,18)],
"5b":[(128,117),(132,124),(68,4),(84,196),(190,173)],
"5b3":[(128,117),(68,4),(84,196),(163,128)],
"6b":[(266,157),(268,167),(68,196),(300,196),(266,188)],
"6b2":[(266,157),(68,196),(300,196),(281,139)],
"2":[(151,148),(170,149),(188,148),(28,27),(160,125)],
"3":[(106,174),(124,180)],
"isla_este":[(128,117),(132,124)],
"isla_fuga":[(266,157),(268,167)],
"grieta":[(148,100),(130,102),(158,92)]}


def read(g,key,x,y):
    g.restore("costa_"+key)
    g.move(x,y).step(28)
    a=g.actor(1)
    start=g.room
    box=a["box"]
    sector=(box-16 if start==4 and box>=19 else 2 if a['suit']==4 else 0)
    args=(start,sector,*g.hero,a["face"],x,y,400)
    records=[]
    def record(g):
        a=g.actor(1)
        val=(g.var(11),g.room,*g.hero,a["face"],a['moving'],a['pose'],a['box'])
        if records and val[0]==records[-1][0]:
            records[-1]=val
        else:records.append(val)
    g.observers.append(record)
    try:
        g.click(x,y,after=0)
        for j in range(3300):
            if g.room!=start:break
            if len(records)>6 and all(not row[5] for row in records[-5:]):break
            g.step()
        else:raise AssertionError((key,x,y))
    finally:g.observers.remove(record)
    g.step(142)
    a=g.actor(1)
    end=(g.room,*g.hero,a["face"],a["box"],g.camera)
    return dict(name=key,args=args,end=end,records=records)

def compare_direct(exe,folder):
    data=json.loads((folder/"marcha.json").read_text())
    expected_keys=[(key,x,y) for key,points in CASES.items() for x,y in points]
    require([(r["name"],*r["args"][5:7]) for r in data]==expected_keys,"incompleto")
    cycles=0
    for d,(case,num,rows) in zip(data,native(exe,[q["args"] for q in data]),strict=True):
        # El primer giro o paso inicia la marcha. El cambio de sala conserva
        # la posición de destino una vez que su propio guion de entrada acaba.
        start=list(case[2:5])
        records=d["records"]
        i=next((k for k,r in enumerate(records) if r[5] or r[2:5]!=start),len(records))
        captured=[r[1:5] for r in records[i:]]
        if captured and captured[-1][0]!=case[0]:
            captured[-1]=d["end"][:4]
        while len(captured)>1 and captured[-2]==captured[-1] and d["end"][0]==case[0]:
            captured.pop()
        physical=[list(r[:4]) for r in rows]
        for j,(a,b) in enumerate(zip(captured,physical),1):
            require(a==b,(d["name"],case[5:7],num,j,a,b))
        require(len(captured)==len(physical),(case,len(captured),len(physical)))
        cycles+=len(captured)
    print("Partida",len(data),"trayectos,",cycles,"ciclos")


def model(data, ds, phases=(0,0,0,0), caption=0):
    room=data['room']
    o=lambda id:ds[0x456a+id]
    w=lambda addr:unpack_from('<H',ds,addr)[0]
    signed=lambda v:(v+32768)%65536-32768
    obj=271 if room==20 else 18
    dock=room if room not in (2,3,4,5,6) and o(obj)>>4 else 0
    if room in (2,3,4,5,6):
        dock=next((beach for beach,boat in [(20,33),(130,45),(131,43),(132,79)] if o(boat)>>4),0)
    flags=(o(59)>>4)+2*int(bool(o(273)>>4))+4*int(bool(o(278)>>4))+8*int(not o(293 if room==131 else 296)>>4)
    box=data['hero']['box']
    sector=(3+box-19 if room==4 and box>=19 else 2 if data['hero']['suit']==4 else 1 if (room==4 and box<12) or (room==3 and 19<=box<25) else 0)
    raw=[room,data["camera"],dock,flags,sector,*data['mouse'],caption]
    for i,phase in enumerate(phases,1):
        active=ds[0x5be7+i]==room
        raw.extend([signed(w(0x3d1a+2*i)),signed(w(0x3d8e+2*i)-w(0x207e+2*i)),ds[0x4e24+i],
                    ds[0x3d34+i] if active else 0,ds[0x7672+i],w(0x38c2+2*i),phase])
    return raw

def read_frames(exe, entries):
    import numpy as np
    data='\n'.join(' '.join(map(str,row)) for row in entries)+'\n'
    blocks=subprocess.run([exe],input=data.encode(),stdout=subprocess.PIPE,check=True)
    return np.frombuffer(blocks.stdout,dtype=np.uint8).reshape((len(entries),200,320,4))[:,:, :, 2::-1]

def take(g, label, folder, count=12):
    folder=Path(folder)
    folder.mkdir(exist_ok=True,parents=True)
    records=[]
    previous=None
    for _ in range(50+count*13):
        ds=g.read(0,65536)
        c=unpack_from('<H',ds,0x7730+22)[0]
        if previous is not None and c!=previous[0]:
            tick,row,img=previous
            idx=len(records)
            img.save(folder/f"{label}_{idx:03}.png")
            records.append([tick,row])
            if len(records)==count:
                break
        previous=(c,model(g.status(),ds),g.a.rgb())
        g.step()
    assert len(records)==count
    (folder/f"{label}.json").write_text(json.dumps(records))
    return records


def mask_frame(pic, source, row):
    out=(source!=pic).any(axis=2)
    if row[0]>6:out[144:]=False
    else:
        mx,my=row[5:7]
        for j in (*range(-7,-1),*range(2,8)):
            if 0<=mx+j<320:out[my,mx+j]=False
            if 0<=my+j<200:out[my+j,mx]=False
    return out


def report_frames(exe,folder):
    import numpy as np
    from PIL import Image

    # El primer cuadro tras restaurar puede conservar la página anterior.
    checks=[]
    for path in sorted(folder.glob("costa_*.json")):
        data=json.loads(path.read_text())
        require(len(data)==12,path.name)
        for i,(_,row) in enumerate(data[1:],1):
            checks.append((path.with_name(f"{path.stem}_{i:03}.png"),row))
    require(len(checks)==22*11,len(checks))
    total={}
    for k in range(0,len(checks),40):
        points=checks[k:k+40]
        phases=[]
        rows=[]
        for path,row in points:
            count=(3 if row[19]==2 else 2) if row[18]==73 else 1
            phases.append(count)
            for phase in range(count):
                sample=row.copy()
                sample[21]=phase
                rows.append(sample)
        images=iter(read_frames(exe,rows))
        for (path,row),count in zip(points,phases,strict=True):
            with Image.open(path) as image:
                original=np.asarray(image.convert("RGB"))
            masks=[mask_frame(next(images),original,row) for _ in range(count)]
            difference=min(masks,key=np.count_nonzero)
            room=row[0]
            val=total.setdefault(room,[0,0,0])
            val[0]+=1
            val[1]+=320*144 if room>6 else 320*200-24
            val[2]+=int(difference.sum())
            if difference.any() and val[2]==int(difference.sum()):
                print(path.stem,np.argwhere(difference)[:8].tolist())
    for room,(count,size,bad) in sorted(total.items()):
        print(f"LF {room}: {count} cuadros, {size} píxeles cotejados, {bad} diferencias")
    require(all(v[2]==0 for v in total.values()),total)


def mask10(g,records):
    """Prueba acotada de la lectura de plano de 10 en B8F1 y E24E.

    Solo se usan los bits que se solapan con el traje. La escena no
    proporciona esos planos. No se trasladan al juego de Isla Engine.
    """
    import ctypes as c
    from PIL import Image
    g.check()
    size=next(n for _,base,n,ptr in g.a.maps if ptr==g.ram and not base)

    def bounded(offset,count):
        require(0<=offset<=size-count,(offset,count))
        return c.string_at(g.ram+offset,count)

    def pointer(reg):
        return g.w(reg)+16*g.w(reg+2)+6

    # Encontrar la base del bloque del núcleo cotejando una franja conocida
    # del fondo de la sala en ambas páginas de vídeo.
    with Image.open(Path(__file__).resolve().parents[1]/f"assets/backgrounds/{g.room:04}.png") as bg:
        strip=bg.tobytes()[3200:3264]
    def bias(reg):
        offset=bounded(pointer(reg)-9000,32000).find(strip)
        require(offset>=0,(g.room,reg))
        return offset-12200

    delta=bias(0x6f6e)
    require(delta==bias(0x6f7e),delta)
    plane=g.b(0x1d76+10)
    origin=g.w(0x6f28+2*plane)
    require(plane>1 and not g.b(0x228c+3*10)&24,plane)
    base=delta+pointer(0x6f8e)+origin
    records10=[]
    for _,_,actors in records:
        a=next((v for v in actors if v[0]==10),None)
        if not a:
            records10.append(None)
            continue
        _,x,y,_,_=a
        x0=max(0,x//8-1)
        x1=min(40,x//8+2)
        y0=max(0,y-8)
        y1=min(200,y+9)
        rows=[bounded(base+40*j+x0,x1-x0).hex() for j in range(y0,y1)]
        records10.append([x0*8,y0,rows])
    return dict(plane=plane,offset=origin,masks=records10)


def wake(g,folder,name,x,y,n):
    g.restore("costa_"+name).move(x,y).step(28)
    label="wake_"+name
    data=[]
    def record():
        w=[]
        for i in range(8,12):
            b=g.actor(i)
            if b["room"]==g.room and b["suit"]==4:
                w.append((i,b["x"],b["y"],b["face"],b['pose']))
        ds=g.read(0,65536)
        return [unpack_from('<H',ds,0x7730+22)[0],model(g.status(),ds),w]
    start=record()
    def observe(g):
        row=record()+[g.a.rgb()]
        if not data or data[-1][0]!=row[0]:data.append(row)
        else:data[-1]=row
    g.observers.append(observe)
    try:
        g.click(x,y,after=0)
        g.wait(lambda:g.actor(1)["moving"]!=0,80)
        g.move(312,190)
        g.wait(lambda:len(data)>=n+5,16*(n+5))
    finally:g.observers.remove(observe)
    first=next(k for k,(_,a,_,__) in enumerate(data) if a[12]==2)
    data=data[first:first+n]
    for k,d in enumerate(data):d.pop().save(folder/f"{label}_{k:03}.png")
    require(len(data)==n,name)
    (folder/f"{label}.json").write_text(json.dumps(dict(pre=start,pos=(x,y),frames=data,shade=mask10(g,data))))


WAKE=[("2b",212,173,68),("3b",280,167,35),("4b3",22,18,70),("5b",190,173,141),("6b",266,188,30)]


def animated(exe,d,elapsed,omit):
    import numpy as np
    dtype=np.dtype([("head","<i4",20),("pixels","u1",(200,320,4))])
    s=d["pre"][1]
    args=(s[0],s[4],*s[8:11],*d["pos"],len(d["frames"]),elapsed,s[3],int(omit))
    data=(" ".join(map(str,args))+"\n").encode()
    return np.frombuffer(subprocess.check_output([exe,"--estela"],input=data),dtype=dtype)


def compare_wake(exe,folder):
    import numpy as np
    from PIL import Image
    for name,x,y,count in WAKE:
        path=folder/f"wake_{name}.json"
        d=json.loads(path.read_text())
        rows=d["frames"]
        require(d["pos"]==[x,y] and len(rows)==count,name)
        # Se alinea solo el primer actor de estela. Desde allí el motor
        # calcula por sí mismo el reloj y la posición de cada marca.
        index=next(k for k,f in enumerate(rows) if f[2])
        require(1<=index<=3,index)
        elapsed=((2-index)%3)*3
        full=animated(exe,d,elapsed,False)
        blank=animated(exe,d,elapsed,True)
        size=compared=visible=errors=0
        for i,(frame,hidden,(clock,actual,wake),rect) in enumerate(
                zip(full,blank,rows,d["shade"]["masks"],strict=True)):
            if i:
                require((clock-rows[i-1][0])%65536==6,(name,i,clock))
            head=frame["head"].tolist()
            require(head[:4]==[actual[0],*actual[8:11]],(name,i,head[:4],actual[8:11]))
            marks=[[j+8,*head[4+4*j:7+4*j],7] for j in range(4) if head[7+4*j]>=0]
            require(marks==wake,(name,i,marks,wake))
            with Image.open(path.with_name(f"{path.stem}_{i:03}.png")) as src:
                original=np.asarray(src.convert("RGB"))
            img=frame["pixels"][:,:,2::-1]
            zero=hidden["pixels"][:,:,2::-1]
            affected=(img!=zero).any(axis=2)
            correction=np.zeros_like(affected)
            if rect:
                left,top,payload=rect
                bits=np.unpackbits(np.frombuffer(bytes.fromhex("".join(payload)),dtype=np.uint8))
                bits=bits.reshape(len(payload),-1)
                correction[top:top+len(payload),left:left+bits.shape[1]]=bits
            reference=img.copy()
            reference[correction]=zero[correction]
            expected=mask_frame(img,original,actual)
            check=mask_frame(reference,original,actual)
            size+=320*200-24
            if actual[18]==73:
                # El mono queda aislado en la comparación de poses.
                mx,my=actual[15:17]
                expected[my-2:my+1,mx-1:mx+3]=False
                check[my-2:my+1,mx-1:mx+3]=False
                size-=12
            require(not check.any(),(name,i,np.argwhere(check)[:6].tolist()))
            compared+=int(affected.sum())
            visible+=int((affected&~correction).sum())
            errors+=int(expected.sum())
        require(errors==compared-visible,(name,errors,compared,visible))
        print("Barca",name,count,"cuadros,",size,"píxeles. Plano",d["shade"]["plane"],
              "del actor 10",errors,"ocultos de",compared,"y cero diferencias restantes.")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("motor",type=Path)
    parser.add_argument("--ruta",type=Path)
    parser.add_argument("--capturar",action="store_true")
    args=parser.parse_args()
    exe=args.motor.resolve()
    test_sea(exe)
    if args.capturar and not args.ruta:
        parser.error("--capturar necesita --ruta")
    if args.ruta:
        folder=args.ruta/"litoral"
        if args.capturar:
            from partida_vga import Partida
            folder.mkdir(parents=True,exist_ok=True)
            with Partida(out=args.ruta) as g:
                keys=prepare(g)
                traces=[read(g,key,x,y) for key,points in CASES.items() for x,y in points]
                (folder/"marcha.json").write_text(json.dumps(traces))
                for key in keys:
                    g.restore(key)
                    take(g,key,folder)
                for name,x,y,n in WAKE:
                    wake(g,folder,name,x,y,n)
        compare_direct(exe,folder)
        report_frames(exe,folder)
        compare_wake(exe,folder)


if __name__=="__main__":
    main()
