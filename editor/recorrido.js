'use strict'
// El mapa permite editar y la vista de cámara reproduce el cruce sin alterar el documento.
const walkPreview={
  reset(){
    cancelAnimationFrame(this.timer)
    this.timer=null
    this.frames=this.stencils=this.actorLayer=this.atlas=this.frame=null
    this.scene=this.after=this.camera=null
    $('cameraPreview').hidden=true
    $('walkTools').hidden=true
  },
  async begin(frames,ticket,nextPair){
    const sheet=new Image()
    const key=nextPair&&paths.result.guideFrames.length?'0092':'0001'
    sheet.src='/sprite/'+key+'.png'
    const [res]=await Promise.all([fetch('/animation/'+key),sheet.decode()])
    if(!res.ok)throw Error('No se pudo cargar el personaje.')
    const {data}=await res.json()
    if(ticket!==paths.serial||!paths.active||!paths.testing)return
    this.frames=frames;this.data=data
    const source=document.createElement('canvas')
    source.width=sheet.width;source.height=sheet.height
    const paint=source.getContext('2d')
    paint.drawImage(sheet,0,0)
    this.stride=sheet.width
    this.atlas=new Uint32Array(paint.getImageData(0,0,sheet.width,sheet.height).data.buffer)
    this.frame=new ImageData(map.width,map.height)
    this.at=0
    const layer=()=>{
      const surface=document.createElement('canvas')
      surface.width=map.width;surface.height=map.height
      return surface
    }
    this.actorLayer=layer()
    if(paths.result.depths){
      this.stencils=room.customMasks.map(runs=>{
        const mask=layer(),paint=mask.getContext('2d')
        const image=paint.createImageData(map.width,map.height)
        for(const [start,end] of runs)image.data.fill(255,4*start,4*end)
        paint.putImageData(image,0,0)
        return mask
      })
    }
    if(nextPair){
      this.camera=caveCamera(paths.result.art,data)
      this.scene=this.compose(maze.pair)
      this.after=this.compose(nextPair)
      $('cameraPreview').hidden=false
    }
    $('walkTools').hidden=false
    $('walkTime').max=frames.length-1
    $('walkTime').disabled=frames.length===1
    $('walkTime').oninput=()=>{this.pause();this.show($('walkTime').valueAsNumber)}
    $('walkPlay').onclick=()=>this.timer===null?this.play():this.pause()
    $('walkPlay').disabled=frames.length===1
    this.backdrop=document.createElement('canvas')
    this.backdrop.width=map.width;this.backdrop.height=map.height
    this.capture()
    this.pause()
    if(frames.length>1&&!matchMedia('(prefers-reduced-motion: reduce)').matches)this.play()
  },
  compose(pair){
    const scene=document.createElement('canvas')
    scene.width=map.width;scene.height=map.height
    const paint=scene.getContext('2d')
    paint.drawImage(photo,0,0)
    for(const piece of pair)
      for(const [id,x,y] of maze.data.layouts[piece-1].layers)
        paint.drawImage(maze.tiles.get(id),x,y)
    return scene
  },
  capture(){
    if(!this.frames)return
    this.backdrop.getContext('2d').drawImage(map,0,0)
    this.show(this.at)
  },
  show(i){
    this.at=i
    const end=i===this.frames.length-1
    const [x,y,facing,scale,camera,tick=i,walking=!end]=this.frames[i]
    const guide=paths.result.guideFrames?.[i]
    // SC 109 inicia el giro al pararse. Recalcular desde el historial permite
    // mover el control de tiempo hacia atrás sin arrastrar la pose siguiente.
    let headIndex
    if(guide&&!walking){
      let start=i
      while(start>0&&!this.frames[start-1][6]&&this.frames[start-1][2]===facing&&
            paths.result.guideFrames[start-1][1]===guide[1])start--
      headIndex=Math.floor((i-start)/5)
    }
    const action=guide?(walking?17:guide[1]>3?12:13+guide[1]):walking?2:3
    const parts=poseCells(this.data,action*4+facing,Math.floor(tick/5),walking,headIndex)
    const pixels=new Uint32Array(this.frame.data.buffer)
    pixels.fill(0)
    rasterPose(parts,x,y,poseFlipped(this.data,facing),scale,map.width,map.height,(sx,sy,u,v)=>{
      const color=this.atlas[v*this.stride+u]
      if(color)pixels[sy*map.width+sx]=color
    })
    const paint=this.actorLayer.getContext('2d')
    paint.putImageData(this.frame,0,0)
    ctx.drawImage(this.backdrop,0,0)
    if(this.scene){
      const world=end?this.after:this.scene
      const view=$('cameraView').getContext('2d')
      view.putImageData(this.camera(paths.lightPhase+i,end,this.frames[i],guide,$('caveLight').checked,headIndex),0,0)
      const direction=['izquierda','derecha','frente','fondo','sin dirección']
      $('guideDirection').textContent=guide?(guide[0]?
        (guide[0]===905?'Paso superior':guide[0]===906?'Paso inferior':'Puerta '+guide[0])+' · '+direction[guide[1]]:'Sin salida indicada'):''
      if(end)ctx.drawImage(world,0,0)
      ctx.save()
      ctx.fillStyle='rgba(4,13,31,.55)'
      ctx.fillRect(0,0,camera,map.height)
      ctx.fillRect(camera+320,0,320-camera,map.height)
      ctx.strokeStyle='#ffcd62'
      ctx.strokeRect(camera+.5,.5,319,map.height-1)
      ctx.restore()
      const [west,east]=end?paths.result.nextPair:maze.pair
      $('cameraReadout').textContent='Cámara '+camera+' · Oeste '+west+' · Este '+east
      $('continueCross').disabled=!end
    }
    const depth=paths.result.depths?.[i]
    if(depth){
      // Recortar únicamente el personaje. Se conservan el fondo y las guías.
      paint.save()
      paint.globalCompositeOperation='destination-out'
      paint.drawImage(this.stencils[depth-1],0,0)
      paint.restore()
    }
    ctx.drawImage(this.actorLayer,0,0)
    $('walkTime').value=i
    $('walkPosition').textContent='X '+x+' · Y '+y+' · '+Math.round(scale*100/255)+' %'
    if(depth!==undefined)$('walkPosition').textContent+=depth?' · Plano '+depth:' · Delante'
    if(end)this.pause()
  },
  pause(){
    cancelAnimationFrame(this.timer)
    this.timer=null
    $('walkPlay').textContent=this.at===this.frames.length-1?'Repetir':'Reproducir'
  },
  play(){
    if(this.at===this.frames.length-1)this.show(0)
    const start=performance.now(),from=this.at
    $('walkPlay').textContent='Pausar'
    const step=now=>{
      const i=Math.min(this.frames.length-1,from+Math.floor(Math.max(0,now-start)*30/1000))
      if(i!==this.at)this.show(i)
      if(this.timer!==null)this.timer=requestAnimationFrame(step)
    }
    this.timer=requestAnimationFrame(step)
  }
}
