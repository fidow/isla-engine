'use strict'
const maze={
  active:false,pair:null,data:null,
  async load(data){
    const tiles=new Map()
    if(data){
      const ids=new Set(data.layouts.flatMap(p=>p.layers.map(l=>l[0])))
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
    box.replaceChildren(new Option('Mapa base',''))
    for(const pair of data.pairs){
      const [a,b]=pair
      box.add(new Option('Oeste '+a+' · Este '+b,pair.join('-')))
    }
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
  paint(){
    ctx.drawImage(photo,0,0)
    if(!this.pair)return
    this.layers.forEach(({layer},i)=>{
      const [n,x,y]=layer
      const pos=this.active&&this.index===i?this.position:[x,y]
      ctx.drawImage(this.tiles.get(n),...pos)
    })
  },
  close(){
    this.active=false
    $('layersTab').setAttribute('aria-pressed',false)
    $('layers').hidden=$('layerTools').hidden=true
    if(id)$('path').textContent='game/rooms/'+id+'.json'
  },
  open(){
    paths.active=false;paths.load(room)
    this.active=true
    for(const key of ['list','areas','pathTools','objectTools'])$(key).hidden=true
    $('layers').hidden=$('layerTools').hidden=false
    $('layersTab').setAttribute('aria-pressed',true)
    $('objectsTab').setAttribute('aria-pressed',false)
    $('path').textContent='game/rooms/laberinto.json'
    $('map').setAttribute('aria-label','Capas móviles del laberinto')
    $('count').textContent=this.layers.length+' capas · '+this.enabled.size+' zonas activas'
    $('layers').replaceChildren()
    this.layers.forEach(({piece,layer},i)=>{
      const n=layer[0],button=document.createElement('button')
      button.textContent=(piece<=10?'Oeste ':'Este ')+piece+' · '+(this.data.details[n]?.name||(n>=507&&n<=510?'Puerta':'Capa'))+' '+n
      button.onclick=()=>{if(i!==this.index&&allowed())this.select(i)}
      $('layers').append(button)
    })
    for(const key of ['layerX','layerY'])$(key).oninput=()=>{
      this.position=[$('layerX').valueAsNumber,$('layerY').valueAsNumber]
      this.draw()
    }
    this.select(0)
  },
  select(i){
    this.index=i
    const {piece,layer}=this.layers[i]
    this.position=layer.slice(1)
    this.image=this.tiles.get(layer[0])
    this.detail=this.data.details[layer[0]]
    this.toCursor=this.data.layouts[piece-1].walkToCursor?.includes(layer[0])
    Array.from($('layers').children).forEach((b,j)=>b.setAttribute('aria-current',j===i))
    $('object').textContent='Pieza '+piece+' · '+(this.detail?.name||'Capa')+' '+layer[0]
    const count=this.data.pairs.filter(p=>p.includes(piece)).length
    this.info=this.image.width+' × '+this.image.height+' píxeles · '+count+' combinaciones'+
      (layer[0]>=507&&layer[0]<=510?' · El destino de la puerta se mueve con ella.':'')
    this.fields()
  },
  fields(){
    $('layerX').value=this.position[0];$('layerY').value=this.position[1]
    this.draw()
  },
  changed(){return this.position.some((v,i)=>v!==this.layers[this.index].layer[i+1])},
  draw(){
    const [x,y]=this.position,{width,height}=this.image
    const valid=this.position.every(Number.isInteger)&&x>=0&&y>=0&&x+width<=room.width&&y+height<=room.height
    $('save').disabled=busy||!this.changed()||!valid
    $('undo').disabled=!this.changed()
    this.paint()
    ctx.strokeStyle='#ffcd62';ctx.strokeRect(x+.5,y+.5,width-1,height-1)
    let note=this.info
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
    status(!valid?'La capa debe quedar dentro del fondo.':this.changed()?'Cambios sin guardar':'',!valid)
  },
  down(x,y){
    const [a,b]=this.position
    if(x>=a&&x<a+this.image.width&&y>=b&&y<b+this.image.height)start.offset=[x-a,y-b]
  },
  drag([x,y]){
    if(!start.offset)return
    this.position=[Math.max(0,Math.min(room.width-this.image.width,x-start.offset[0])),
                   Math.max(0,Math.min(room.height-this.image.height,y-start.offset[1]))]
    this.fields()
  },
  async save(){
    const {layer,piece,slot}=this.layers[this.index]
    lock(true)
    try{
      const response=await fetch('/save-layer',{method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({room:id,revision,layoutRevision:this.data.revision,piece,slot,position:this.position})})
      const result=await response.json()
      if(!response.ok)throw Error(result.error||'No se pudo guardar la capa.')
      this.data.revision=result.revision
      layer.splice(1,2,...this.position)
      this.draw()
      status('Guardado. Recompila para ver los cambios en el juego.')
    }catch(e){status(e.message,true)}
    finally{lock(false);$('save').disabled=!this.changed()}
  }
}
