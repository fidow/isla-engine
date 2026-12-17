'use strict'
const maze={
  active:false,pair:null,data:null,
  async load(data){
    const tiles=new Map()
    if(data){
      const ids=new Set(data.catalog)
      await Promise.all([...ids].map(async n=>{
        const img=new Image()
        img.src='/0039-'+String(n).padStart(4,'0')+'.png'
        await img.decode()
        tiles.set(n,img)
      }))
    }
    this.close()
    this.data=data;this.tiles=tiles;this.pair=null
    $('layersTab').hidden=$('pair').hidden=!data
    this.note??=$('pathNote').textContent
    $('pathNote').textContent=this.note
    if(!data)return
    const box=$('pair')
    this.listPairs()
    const menu=$('newLayer')
    menu.length=1
    for(const n of data.catalog){
      if(n>=507&&n<=510)continue
      const tile=this.tiles.get(n)
      menu.add(new Option((data.details[n]?.name||'Capa')+' '+n+' · '+tile.width+' × '+tile.height,n))
    }
    menu.onchange=()=>{
      if(!menu.value){this.select(this.index);return}
      const {layer}=this.layers[this.index],n=Number(menu.value),tile=this.tiles.get(n)
      const x=Math.min(layer[1],room.width-tile.width),y=Math.min(layer[2],room.height-tile.height)
      this.previewLayer(n,[x,y],true)
    }
    $('removeLayer').onclick=()=>{
      const {piece,layer}=this.layers[this.index]
      if(confirm('¿Retirar la capa '+layer[0]+' de todas las combinaciones de la pieza '+piece+'?'))this.savePiece('remove')
    }
    $('backwardLayer').onclick=()=>this.reorder(-1)
    $('forwardLayer').onclick=()=>this.reorder(1)
    $('piecePaths').ontoggle=()=>{if(this.active)this.draw(true)}
    $('pieceGroup').onchange=()=>this.draw()
    $('clonePiece').onclick=()=>this.savePiece('clone')
    $('applyGroup').onclick=()=>this.savePiece('group')
    box.onchange=()=>{
      if(this.active&&this.changed()&&!allowed()){box.value=this.pair.join('-');return}
      if(!box.value&&this.active){this.close();paths.load(room);choose(room.objects[0])}
      this.setPair(box.value)
      if(this.active)this.open()
      else if(paths.active)paths.show()
      else refresh()
    }
    $('layersTab').onclick=()=>{
      if(!this.active&&allowed()){
        if(!this.pair)this.setPair(data.pairs[0].join('-'))
        this.open()
      }
    }
  },
  listPairs(){
    const box=$('pair')
    box.replaceChildren(new Option('Mapa base',''))
    for(const [a,b] of this.data.pairs)box.add(new Option('Oeste '+a+' · Este '+b,a+'-'+b))
  },
  east(piece){return piece>=19?this.data.layouts[piece-1].east:piece>=11},
  setPair(value){
    $('pair').value=value
    this.pair=value?value.split('-').map(Number):null
    this.layers=[]
    this.enabled=new Set([0,1,3].filter(i=>!(room.areas[i].flags&128)))
    $('pathNote').textContent=this.pair?
      'Solo se muestran los caminos activos de esta combinación. Editar un vértice compartido afecta a las demás variantes.':this.note
    if(!this.pair)return
    for(const piece of this.pair){
      const p=this.data.layouts[piece-1]
      for(const i of p.areas)this.enabled.add(i)
      p.layers.forEach((layer,slot)=>this.layers.push({piece,slot,layer}))
    }
  },
  blocked(i){return this.pair?!this.enabled.has(i):!!(room.areas[i].flags&128)},
  // La lista y el lienzo comparten el orden provisional. El índice de selección
  // sigue apuntando a la capa original, incluso si hay dos imágenes iguales.
  ordered(items){
    if(!this.active)return items
    const offset=this.target-this.layers[this.index].slot
    if(!offset)return items
    const preview=items.slice()
    preview.splice(this.index,1)
    preview.splice(this.index+offset,0,items[this.index])
    return preview
  },
  reorder(delta){
    if(busy||this.adding||this.zonesChanged()||this.groupChanged())return
    const {piece}=this.layers[this.index],target=this.target+delta
    if(target<0||target>=this.data.layouts[piece-1].layers.length)return
    this.target=target
    $('layers').replaceChildren(...this.ordered(this.buttons))
    this.buttons[this.index].scrollIntoView({block:'nearest'})
    this.draw()
  },
  paint(){
    ctx.drawImage(photo,0,0)
    if(!this.pair)return
    this.ordered(this.layers).forEach(entry=>{
      const {layer,piece,slot}=entry
      const [n,x,y]=layer
      const pos=this.active&&!this.adding&&entry===this.layers[this.index]?this.position:[x,y]
      ctx.drawImage(this.tiles.get(n),...pos)
      if(this.active&&this.adding&&this.layers[this.index].piece===piece&&slot===this.data.layouts[piece-1].layers.length-1)
        ctx.drawImage(this.image,...this.position)
    })
  },
  close(){
    this.active=false
    $('layersTab').setAttribute('aria-pressed',false)
    $('layers').hidden=$('layerTools').hidden=true
    if(id)$('path').textContent='game/rooms/'+id+'.json'
  },
  open(index=0){
    paths.active=false;paths.load(room)
    this.active=true
    for(const key of ['list','areas','pathTools','objectTools'])$(key).hidden=true
    $('layers').hidden=$('layerTools').hidden=false
    $('layersTab').setAttribute('aria-pressed',true)
    $('objectsTab').setAttribute('aria-pressed',false)
    $('path').textContent='game/rooms/laberinto.json'
    $('map').setAttribute('aria-label','Capas móviles del laberinto')
    $('count').textContent=this.layers.length+' capas · '+this.enabled.size+' zonas activas'
    this.buttons=this.layers.map(({piece,layer},i)=>{
      const n=layer[0],button=document.createElement('button')
      button.textContent=(this.east(piece)?'Este ':'Oeste ')+piece+' · '+(this.data.details[n]?.name||(n>=507&&n<=510?'Puerta':'Capa'))+' '+n
      button.onclick=()=>{if(i!==this.index&&allowed())this.select(i)}
      return button
    })
    for(const key of ['layerX','layerY'])$(key).oninput=()=>{
      this.position=[$('layerX').valueAsNumber,$('layerY').valueAsNumber]
      this.draw()
    }
    this.select(index)
  },
  select(i){
    this.index=i
    const {piece,layer,slot}=this.layers[i]
    this.target=slot
    const layout=this.data.layouts[piece-1]
    this.zones=new Set(layout.areas)
    this.focusZone=null
    $('pieceGroup').value=layout.group
    $('newLayer').value=''
    if(this.buttons.some((button,j)=>$('layers').children[j]!==button))
      $('layers').replaceChildren(...this.buttons)
    this.buttons.forEach((b,j)=>b.setAttribute('aria-current',j===i))
    this.zoneControls(piece)
    this.previewLayer(layer[0],layer.slice(1),false)
  },
  previewLayer(n,position,adding){
    const piece=this.layers[this.index].piece
    this.adding=adding?n:null
    this.position=position
    this.image=this.tiles.get(n)
    this.detail=this.data.details[n]
    this.toCursor=!adding&&this.data.layouts[piece-1].walkToCursor?.includes(n)
    $('object').textContent='Pieza '+piece+' · '+(adding?'Nueva capa':this.detail?.name||'Capa')+' '+n
    const count=this.data.pairs.filter(p=>p.includes(piece)).length
    this.info=this.image.width+' × '+this.image.height+' píxeles · '+count+' combinaciones'+
      (n>=507&&n<=510?' · El destino de la puerta se mueve con ella.':'')
    this.fields()
  },
  zoneControls(piece){
    const list=$('pieceAreas')
    list.replaceChildren()
    for(const n of this.data.options[Number(this.east(piece))]){
      const button=document.createElement('button')
      button.textContent=n
      button.dataset.area=n
      button.setAttribute('aria-pressed',this.zones.has(n))
      button.onmouseenter=button.onfocus=()=>{this.focusZone=n;this.draw(true)}
      button.onmouseleave=button.onblur=()=>{this.focusZone=null;this.draw(true)}
      button.onclick=()=>{
        if(this.zones.has(n))this.zones.delete(n)
        else this.zones.add(n)
        button.setAttribute('aria-pressed',this.zones.has(n))
        this.draw()
      }
      list.append(button)
    }
  },
  paintZones(){
    if(!$('piecePaths').open)return
    ctx.save()
    ctx.font='bold 8px sans-serif'
    ctx.textAlign='center'
    for(const n of [...this.zones,this.focusZone]){
      if(n===null)continue
      const points=room.areas[n].corners
      const color=n===this.focusZone?'#ffcd62':'#65ffe3'
      ctx.fillStyle=color+'55';ctx.strokeStyle=color
      ctx.beginPath()
      for(const [x,y] of points)ctx.lineTo(x+.5,y+.5)
      ctx.closePath();ctx.fill();ctx.stroke()
      const [x,y]=[0,1].map(k=>Math.round(points.reduce((sum,p)=>sum+p[k],0)/points.length))
      ctx.fillStyle='#061725';ctx.fillRect(x-6,y-5,13,10)
      ctx.fillStyle=color;ctx.fillText(n,x,y+3)
    }
    ctx.restore()
  },
  zonesChanged(){
    const saved=this.data.layouts[this.layers[this.index].piece-1].areas
    return saved.length!==this.zones.size||saved.some(n=>!this.zones.has(n))
  },
  fields(){
    $('layerX').value=this.position[0];$('layerY').value=this.position[1]
    this.draw()
  },
  moved(){return !!this.adding||this.target!==this.layers[this.index].slot||this.position.some((v,i)=>v!==this.layers[this.index].layer[i+1])},
  groupChanged(){return Number($('pieceGroup').value)!==this.data.layouts[this.layers[this.index].piece-1].group},
  changed(){return this.moved()||this.groupChanged()||this.zonesChanged()},
  draw(keepStatus=false){
    const [x,y]=this.position,{width,height}=this.image
    const valid=this.position.every(Number.isInteger)&&x>=0&&y>=0&&x+width<=room.width&&y+height<=room.height
    const zones=this.zonesChanged(),{piece,layer}=this.layers[this.index]
    const editing=this.moved()||this.groupChanged()
    $('save').disabled=busy||!(zones||this.moved())||!valid
    $('clonePiece').disabled=this.moved()||zones
    $('applyGroup').disabled=this.moved()||zones||!this.groupChanged()
    $('pieceGroup').disabled=zones||this.moved()
    $('newLayer').disabled=zones||editing&&!this.adding
    const fixed=zones||this.groupChanged()||!!this.adding
    $('backwardLayer').disabled=fixed||this.target===0
    $('forwardLayer').disabled=fixed||this.target===this.data.layouts[piece-1].layers.length-1
    $('removeLayer').disabled=zones||editing||this.data.layouts[piece-1].layers.length===1||(layer[0]>=507&&layer[0]<=510)
    $('layerX').disabled=$('layerY').disabled=zones||this.groupChanged()
    const other=this.pair.find(n=>n!==piece)
    const shared=this.data.layouts[other-1].areas
    const base=[0,1,3].filter(n=>!(room.areas[n].flags&128))
    const preview=new Set([...base,...shared,...this.zones])
    $('count').textContent=(this.layers.length+Number(!!this.adding))+' capas · '+preview.size+' zonas activas'
    $('areaSummary').textContent='Zonas transitables · Pieza '+piece+' · '+this.zones.size+' activas'
    $('areaInfo').textContent=editing?'Guarda o restablece los cambios antes de editar las zonas.':
      shared.includes(29)?'La otra pieza también activa la zona 29. Al guardar se revisarán todas las parejas.':
      'Al guardar se revisarán las conexiones de todas las parejas.'
    for(const button of $('pieceAreas').children)button.disabled=editing
    $('undo').disabled=!this.changed()
    this.paint()
    ctx.strokeStyle='#ffcd62';ctx.strokeRect(x+.5,y+.5,width-1,height-1)
    this.paintZones()
    let note=this.info
    if(!this.adding)note+=' · Orden de dibujo '+(this.target+1)+' de '+this.data.layouts[piece-1].layers.length
    if(this.detail&&valid){
      if(this.toCursor)note+=' · Guybrush camina hacia el punto pulsado.'
      else{
        const ax=x+this.detail.approach[0],ay=y+this.detail.approach[1]
        note+=' · Destino ('+ax+', '+ay+')'
        ctx.fillStyle='#061725';ctx.fillRect(ax-3,ay-3,7,7)
        ctx.fillStyle='#65ffe3';ctx.fillRect(ax-2,ay,5,1);ctx.fillRect(ax,ay-2,1,5)
      }
    }
    $('layerInfo').textContent=note
    if(!keepStatus)status(!valid?'La capa debe quedar dentro del fondo.':zones?'Zonas modificadas. Guarda para actualizar los caminos.':
      this.adding?'Arrastra la nueva capa y guarda para añadirla a la pieza.':this.moved()?'Cambios sin guardar. Guarda la capa antes de modificar la pieza.':
      this.groupChanged()?'Elige Crear variante o Cambiar de grupo para aplicar el destino.':'',!valid)
  },
  down(x,y){
    if(this.zonesChanged()||this.groupChanged())return
    const [a,b]=this.position
    if(x>=a&&x<a+this.image.width&&y>=b&&y<b+this.image.height)start.offset=[x-a,y-b]
  },
  drag([x,y]){
    if(!start.offset)return
    this.position=[Math.max(0,Math.min(room.width-this.image.width,x-start.offset[0])),
                   Math.max(0,Math.min(room.height-this.image.height,y-start.offset[1]))]
    this.fields()
  },
  async savePiece(action){
    if(busy||!this.active)return
    if((action==='clone'||action==='group')&&(this.moved()||this.zonesChanged()))return
    const {piece,slot}=this.layers[this.index]
    const group=Number($('pieceGroup').value)
    const opposite=this.pair[this.east(piece)?0:1]
    lock(true)
    try{
      const response=await fetch('/save-piece',{method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({room:id,revision,layoutRevision:this.data.revision,piece,group,action,
          slot,object:this.adding,position:this.position,areas:[...this.zones]})})
      const result=await response.json()
      if(!response.ok)throw Error(result.error||'No se pudo guardar la pieza.')
      const pairs=result.pairs.filter(p=>p.includes(result.piece))
      const pair=pairs.find(p=>p.includes(opposite))||pairs[0]
      if(!pair)throw Error('La pieza no tiene combinaciones disponibles. Recarga el editor.')
      Object.assign(this.data,{layouts:result.layouts,pairs:result.pairs,revision:result.revision})
      this.listPairs()
      this.setPair(pair.join('-'))
      this.open(this.layers.findIndex(l=>l.piece===result.piece&&l.slot===(result.slot??slot)))
      const messages={add:'Capa añadida.',remove:'Capa retirada.',areas:'Zonas guardadas.'}
      status(messages[action]||(action==='clone'?'Variante '+result.piece+' creada en el grupo '+group+'.':'Pieza '+piece+' guardada en el grupo '+group+'.'))
    }catch(e){
      status(e.message,true)
    }finally{
      lock(false)
      this.draw(true)
    }
  },
  async save(){
    if(this.adding)return this.savePiece('add')
    if(this.zonesChanged())return this.savePiece('areas')
    const {layer,piece,slot}=this.layers[this.index]
    const target=this.target
    lock(true)
    try{
      const response=await fetch('/save-layer',{method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({room:id,revision,layoutRevision:this.data.revision,piece,slot,target,position:this.position})})
      const result=await response.json()
      if(!response.ok)throw Error(result.error||'No se pudo guardar la capa.')
      this.data.revision=result.revision
      layer.splice(1,2,...this.position)
      if(target!==slot){
        const layers=this.data.layouts[piece-1].layers
        layers.splice(slot,1)
        layers.splice(target,0,layer)
        this.setPair(this.pair.join('-'))
        this.open(this.index+target-slot)
      }else this.draw()
      status('Guardado. Recompila para ver los cambios en el juego.')
    }catch(e){status(e.message,true)}
    finally{lock(false);$('save').disabled=!this.moved()}
  }
}
