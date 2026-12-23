'use strict'
// Estado temporal de la edición geométrica. room.areas solo cambia después de guardar.
const paths={
  active:false,
  serial:0,
  load(scene){
    walkPreview.reset()
    this.serial++
    this.index=0
    this.testing=false
    this.linking=false
    this.templates=[]
    this.baseShapes=scene.areas.map(a=>structuredClone(a.corners))
    this.edits=new Map()
    $('addArea').hidden=id==='0039'
    this.pairs=[]
    $('links').hidden=id==='0039'||scene.areas.length<2
    this.points=[]
    this.result=null
    this.shapes=scene.areas.map(a=>structuredClone(a.corners))
    for(const key of ['areas','pathTools'])$(key).hidden=!this.active
    for(const key of ['list','objectTools'])$(key).hidden=this.active
    $('pathsTab').setAttribute('aria-pressed',this.active)
    $('objectsTab').setAttribute('aria-pressed',!this.active)
    $('pathsTab').disabled=!scene.areas.length
    $('map').setAttribute('aria-label',this.active?'Zonas de movimiento y vértices':'Fondo con zona interactiva y punto de llegada')
    $('count').textContent=(this.active?scene.areas.length+' zonas':scene.objects.length+' objetos')+' · '+scene.width+' × '+scene.height
  },
  changed(){return this.templates.length>0||this.edits.size>0||this.shapes.some((v,i)=>JSON.stringify(v)!==JSON.stringify(room.areas[i].corners))},
  restore(){this.load(room);this.show()},
  show(){
    const list=$('areas')
    list.replaceChildren()
    $('links').hidden=id==='0039'||this.shapes.length<2
    $('count').textContent=this.shapes.length+' zonas · '+room.width+' × '+room.height
    this.baseShapes.forEach((corners,i)=>{
      const b=document.createElement('button')
      const count=new Set(corners.map(String)).size
      b.textContent='Zona '+i+' · '+['','Punto','Tramo','Triángulo','Polígono'][count]+(i>=room.areas.length?' · Nueva':maze.blocked(i)?' · Inactiva':'')
      b.value=i
      b.onclick=()=>{this.index=i;this.test(false,this.linking)}
      list.append(b)
    })
    $('vertices').onclick=()=>this.test(false)
    $('addArea').onclick=()=>this.test(false,false,!this.creating)
    $('links').onclick=()=>this.test(false,true)
    $('preview').onclick=()=>this.test(true)
    $('crossing').hidden=!maze.pair
    $('crossing').onclick=()=>this.test(true,false,false,true)
    $('upperPass').onclick=()=>this.cross(53)
    $('lowerPass').onclick=()=>this.cross(117)
    const resetGuide=()=>this.crossOrigin(this.points[0])
    const seedFields=()=>{
      const legacy=$('crossGenerator').value==='legacy'
      $('crossSeed').closest('label').hidden=!legacy
      for(const field of [$('crossSeedFirst'),$('crossSeedSecond')])field.closest('label').hidden=legacy
    }
    seedFields()
    $('crossGenerator').onchange=()=>{seedFields();resetGuide()}
    for(const field of [$('crossSeed'),$('crossSeedFirst'),$('crossSeedSecond')])field.oninput=resetGuide
    $('entryDoor').onchange=resetGuide
    $('guideHead').onchange=resetGuide
    $('caveLight').onchange=()=>{if(walkPreview.frames)walkPreview.show(walkPreview.at)}
    $('entryDoor').replaceChildren(new Option('Sin entrada','0'))
    for(const n of [507,508,509,510,538])$('entryDoor').add(new Option('Puerta '+n,n))
    $('continueCross').onclick=()=>{
      const {nextPair,seed,frames,nextTarget,nextEntry}=this.result
      const phase=(this.lightPhase+frames.length-1)%18
      maze.setPair(nextPair.join('-'))
      this.show()
      this.test(true,false,false,true)
      if(Array.isArray(seed)){
        $('crossSeedFirst').value=seed[0]
        $('crossSeedSecond').value=seed[1]
      }else $('crossSeed').value=seed
      $('entryDoor').value=String(nextEntry)
      this.crossOrigin(frames.at(-1).slice(0,2),nextTarget,phase)
    }
    this.test(false)
  },
  crossOrigin(point,target=null,phase=0){
    this.guideTarget=target
    this.lightPhase=phase
    this.serial++
    walkPreview.reset()
    this.result=null
    this.points=point?[point]:[]
    $('upperPass').disabled=$('lowerPass').disabled=!point
    $('guide').textContent=point?'Elige el paso para cruzar desde el '+(point[0]<320?'oeste.':'este.'):'Marca el punto de partida sobre el mapa.'
    this.draw()
  },
  crossSeed(){
    return $('crossGenerator').value==='legacy'?$('crossSeed').valueAsNumber:
      [$('crossSeedFirst').valueAsNumber,$('crossSeedSecond').valueAsNumber]
  },
  cross(y){
    if(!this.crossing||!this.points.length)return
    const seed=this.crossSeed()
    if(Array.isArray(seed)){
      if(seed.some(n=>!Number.isInteger(n)||n<1||n>4294967295||n===2147483648))
        return status('Usa dos registros de 1 a 4294967295, excepto 2147483648.',true)
    }else if(!$('crossSeed').reportValidity()||!Number.isInteger(seed))
      return status('Introduce una semilla entera de 0 a 4294967295.',true)
    this.crossOrigin(this.points[0],this.guideTarget,this.lightPhase)
    this.points.push([this.points[0][0]<320?319:320,y])
    this.preview()
  },
  test(value,linking=false,creating=false,crossing=false){
    walkPreview.reset()
    this.guideTarget=null;this.lightPhase=0
    this.crossing=crossing
    $('crossing').setAttribute('aria-pressed',crossing)
    $('crossTools').hidden=!crossing
    $('upperPass').disabled=$('lowerPass').disabled=true
    this.creating=creating
    $('addArea').setAttribute('aria-pressed',creating)
    this.linking=linking
    $('neighbors').hidden=!linking
    $('pathNote').hidden=linking
    $('links').setAttribute('aria-pressed',linking)
    this.serial++
    this.testing=value;this.points=[];this.result=null
    $('vertices').setAttribute('aria-pressed',!value&&!linking&&!creating)
    $('preview').setAttribute('aria-pressed',value&&!crossing)
    $('guide').textContent=creating?'Marca dos esquinas opuestas. La zona nueva usará la escala y profundidad de la zona '+this.index+'.':linking?'Marca los pasos que se pueden recorrer en ambos sentidos. Las líneas discontinuas indican pasos cerrados.':value?'Marca primero el origen y luego el destino sobre el fondo.':
      'Elige una zona y arrastra sus puntos amarillos o escribe las coordenadas X e Y.'
    $('corners').hidden=value||linking||creating
    $('object').textContent=creating?'Nueva zona':value?'Probar ruta':'Zona '+this.index+(linking?' · Pasos directos':' · Movimiento')
    for(const b of $('areas').children)b.setAttribute('aria-current',!value&&Number(b.value)===this.index)
    if(crossing){
      $('pathNote').hidden=true
      $('object').textContent='Simular cruce'
      $('guide').textContent='Marca el punto de partida sobre el mapa.'
    }
    this.fields()
    if(linking)this.showLinks()
    this.draw()
  },
  async showLinks(){
    const ticket=this.serial
    this.pairs=[]
    $('neighbors').textContent='Buscando zonas contiguas…'
    try{
      const data=await this.request('/path-links')
      if(ticket!==this.serial)return
      this.pairs=data.links
      for(const [a,b] of this.edits.values())
        if(!this.pairs.some(([i,j])=>i===a&&j===b))this.pairs.push([a,b,false])
      this.linkFields()
      this.draw()
    }catch(e){if(ticket===this.serial)$('neighbors').textContent=e.message}
  },
  linkFields(){
    const list=$('neighbors')
    list.replaceChildren()
    const targets=this.pairs.filter(([a,b])=>a===this.index||b===this.index)
    if(!targets.length)list.textContent='Esta zona no toca ninguna otra.'
    for(const [a,b,original] of targets){
      const other=this.index===a?b:a,key=a+','+b
      const label=document.createElement('label'),box=document.createElement('input')
      box.type='checkbox';box.id='link-'+other
      box.checked=this.edits.get(key)?.[2]??original
      box.onchange=()=>{
        if(box.checked===original)this.edits.delete(key)
        else this.edits.set(key,[a,b,box.checked])
        this.draw()
      }
      label.append(box,' Zona '+other)
      list.append(label)
    }
  },
  center(i){
    const corners=this.shapes[i]
    const padding=9*Math.max(1,map.width/map.clientWidth)
    return [0,1].map(k=>Math.max(padding,Math.min((k?map.height:map.width)-padding,
      Math.round(corners.reduce((sum,p)=>sum+p[k],0)/4))))
  },
  drawLinks(size){
    const connected=new Set()
    for(const [a,b,original] of this.pairs){
      if(a!==this.index&&b!==this.index)continue
      const other=a===this.index?b:a
      const open=this.edits.get(a+','+b)?.[2]??original
      if(open)connected.add(other)
      ctx.strokeStyle=open?'#65ffe3':'#ffb3a3'
      ctx.setLineDash(open?[]:[3,3])
      ctx.lineWidth=2*size
      ctx.beginPath();ctx.moveTo(...this.center(a));ctx.lineTo(...this.center(b));ctx.stroke()
    }
    ctx.setLineDash([])
    ctx.textAlign='center';ctx.textBaseline='middle'
    ctx.font='bold '+10*size+'px sans-serif'
    this.shapes.forEach((_,i)=>{
      const [x,y]=this.center(i)
      ctx.fillStyle=i===this.index?'#ffcd62':connected.has(i)?'#65ffe3':'#152b44'
      ctx.beginPath();ctx.arc(x,y,8*size,0,Math.PI*2);ctx.fill()
      ctx.fillStyle=i===this.index||connected.has(i)?'#152b44':'white'
      ctx.fillText(String(i),x,y)
    })
  },
  fields(){
    const holder=$('corners')
    holder.replaceChildren()
    this.vertices=[]
    const seen=new Set()
    this.baseShapes[this.index].forEach((p,j)=>{
      if(seen.has(String(p)))return
      seen.add(String(p))
      const marker=String.fromCharCode(65+this.vertices.length)
      this.vertices.push(j)
      const row=document.createElement('label'),letter=document.createElement('b')
      letter.textContent=marker;row.append(letter)
      for(let k=0;k<2;k++){
        const field=document.createElement('input')
        field.type='number';field.step=1
        field.id='vertex'+j+'-'+k
        field.value=this.shapes[this.index][j][k]
        field.setAttribute('aria-label','Vértice '+marker+' '+(k?'Y':'X'))
        field.oninput=()=>{
          const next=[...this.shapes[this.index][j]]
          next[k]=field.valueAsNumber
          this.move(j,next)
        }
        row.append(field)
      }
      holder.append(row)
    })
  },
  move(j,next){
    const origin=this.baseShapes[this.index][j]
    this.baseShapes.forEach((corners,i)=>corners.forEach((p,k)=>{
      if(i!==this.index&&(i>=room.areas.length||this.index>=room.areas.length))return
      if(p[0]===origin[0]&&p[1]===origin[1])this.shapes[i][k]=[...next]
    }))
    this.draw()
  },
  down(p){
    if(this.creating){
      if(!this.points.length){
        this.points.push(p)
        this.draw()
        $('guide').textContent='Marca la esquina opuesta. Pulsa Nueva zona para cancelar.'
        return
      }
      const [x,y]=this.points[0],[u,v]=p
      if(x===u||y===v)return status('El rectángulo necesita ancho y altura.',true)
      const left=Math.min(x,u),right=Math.max(x,u),top=Math.min(y,v),bottom=Math.max(y,v)
      const corners=[[left,top],[right,top],[right,bottom],[left,bottom]]
      this.templates.push(this.index)
      this.index=this.shapes.length
      this.baseShapes.push(corners)
      this.shapes.push(structuredClone(corners))
      this.show()
      this.test(false,true)
      $('areas').lastElementChild.scrollIntoView({block:'nearest'})
      return
    }
    if(this.linking){
      const i=this.shapes.findIndex((_,j)=>{
        const [x,y]=this.center(j)
        return Math.hypot(p[0]-x,p[1]-y)<=9*Math.max(1,map.width/map.clientWidth)
      })
      if(i>=0){this.index=i;this.test(false,true)}
      return
    }
    if(this.testing){
      if(this.crossing)return this.crossOrigin(p)
      if(this.points.length===2){this.points=[];this.result=null}
      walkPreview.reset()
      this.serial++;this.points.push(p)
      this.draw()
      if(this.points.length===1)$('guide').textContent='Marca el destino.'
      else this.preview()
      return
    }
    let distance=Infinity
    for(const j of this.vertices){
      const q=this.shapes[this.index][j]
      const d=Math.hypot(p[0]-q[0],p[1]-q[1])
      if(d<distance){distance=d;start.vertex=j}
    }
    if(distance*map.clientWidth/map.width>14)delete start.vertex
  },
  drag(p){
    if(this.creating||this.linking||this.testing||start.vertex===undefined)return
    if(!start.moved&&p[0]===start.x&&p[1]===start.y)return
    start.moved=true
    const j=start.vertex
    this.move(j,p)
    p.forEach((v,k)=>$('vertex'+j+'-'+k).value=v)
  },
  draw(){
    const valid=this.shapes.every((corners,i)=>corners.every((p,j)=>p.every((v,k)=>
      Number.isInteger(v)&&(v===this.baseShapes[i][j][k]||(v>=0&&v<(k?room.height:room.width))))))
    const dirty=this.changed()
    $('save').disabled=busy||!dirty||!valid
    $('undo').disabled=!dirty
    status(!valid?'Revisa las coordenadas de los vértices.':dirty?'Cambios sin guardar':'',!valid)
    maze.paint()
    ctx.save()
    const size=Math.max(1,map.width/map.clientWidth)
    this.shapes.forEach((corners,i)=>{
      const active=!this.testing&&i===this.index
      ctx.strokeStyle=active?'#ffcd62':'#6fffea'
      ctx.fillStyle=active?'#ffb33665':'#00deba20'
      if(maze.pair&&maze.blocked(i)&&!active)return
      ctx.setLineDash(i<room.areas.length&&maze.blocked(i)?[3,3]:[])
      ctx.beginPath()
      for(const [x,y] of corners)ctx.lineTo(x+.5,y+.5)
      ctx.closePath();ctx.fill();ctx.stroke()
    })
    ctx.setLineDash([])
    const mark=(p,color)=>{
      ctx.beginPath();ctx.arc(p[0]+.5,p[1]+.5,3*size,0,2*Math.PI)
      ctx.fillStyle=color;ctx.fill();ctx.strokeStyle='#071d39';ctx.stroke()
    }
    if(this.linking&&valid)this.drawLinks(size)
    else if(!this.testing&&!this.creating){
      this.vertices.forEach((j,i)=>{
        const p=this.shapes[this.index][j]
        if(!p.every(Number.isFinite))return
        mark(p,'#ffcd62')
        const x=Math.min(map.width-10*size,Math.max(1,p[0]+4*size))
        const y=Math.min(map.height-1,Math.max(10*size,p[1]-4*size))
        ctx.fillStyle='#132e4a';ctx.fillRect(x,y-9*size,9*size,10*size)
        ctx.fillStyle='white';ctx.font='bold '+9*size+'px sans-serif'
        ctx.fillText(String.fromCharCode(65+i),x+size,y)
      })
    }else{
      this.points.forEach(p=>mark(p,'white'))
      if(this.result){
        const path=this.result.path
        ctx.strokeStyle='#ffcd62';ctx.lineWidth=2*size;ctx.beginPath()
        for(const [x,y] of path)ctx.lineTo(x+.5,y+.5)
        ctx.stroke();mark(path[0],'#65ffe3');mark(path.at(-1),'#ffcd62')
      }
    }
    ctx.restore()
    walkPreview.capture()
  },
  async request(endpoint){
    const res=await fetch(endpoint,{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({room:id,revision,shapes:this.shapes,templates:this.templates,links:[...this.edits.values()],points:this.points,crossing:this.crossing,
        guide:$('guideHead').checked,entry:Number($('entryDoor').value),guideTarget:this.guideTarget,seed:this.crossSeed(),pair:maze.pair,layoutRevision:maze.data?.revision})})
    const data=await res.json()
    if(!res.ok)throw Error(data.error||'No se pudo procesar el mapa.')
    return data
  },
  async preview(){
    const ticket=++this.serial
    if(!this.shapes.flat(2).every(Number.isInteger))return status('Revisa las coordenadas antes de probar la ruta.',true)
    try{
      const data=await this.request('/preview-path')
      if(ticket!==this.serial)return
      this.result=data;this.draw()
      $('guide').textContent='Zonas '+data.areas.join(' → ')+' · Destino ajustado ('+data.path.at(-1).join(', ')+'). Marca otro origen para cambiar la ruta.'
      if(data.nextPair)$('guide').textContent='Al terminar el cruce se sustituye la pieza que queda fuera de cámara. Puedes repetirlo o continuar con la nueva combinación.'
      if(data.frames)await walkPreview.begin(data.frames,ticket,data.nextPair)
    }catch(e){if(ticket===this.serial)status(e.message,true)}
  },
  async save(){
    lock(true)
    try{
      const data=await this.request('/save-paths')
      revision=data.revision
      room.routes=data.routes
      this.pairs=this.pairs.map(([a,b,old])=>[a,b,this.edits.get(a+','+b)?.[2]??old])
      this.edits.clear()
      if(this.linking)this.linkFields()
      room.areas=data.areas
      this.templates=[]
      this.baseShapes=room.areas.map(a=>structuredClone(a.corners))
      for(const b of $('areas').children)b.textContent=b.textContent.replace(' · Nueva','')
      this.draw()
      status('Guardado. Recompila el juego para aplicar los cambios.')
    }catch(e){status(e.message,true)}
    finally{lock(false);$('save').disabled=!this.changed()}
  }
}
