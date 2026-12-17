'use strict'
// El mapa permite editar y la vista de cámara reproduce el cruce sin alterar el documento.
const walkPreview={
  reset(){
    cancelAnimationFrame(this.timer)
    this.timer=null
    this.frames=null
    this.scene=this.after=null
    $('cameraPreview').hidden=true
    $('walkTools').hidden=true
  },
  async begin(frames,ticket,nextPair){
    const sheet=new Image()
    sheet.src='/sprite/0001.png'
    const [res]=await Promise.all([fetch('/animation/0001'),sheet.decode()])
    if(!res.ok)throw Error('No se pudo cargar el personaje.')
    const {data}=await res.json()
    if(ticket!==paths.serial||!paths.active||!paths.testing)return
    this.frames=frames;this.sheet=sheet;this.data=data
    this.at=0
    if(nextPair){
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
    const drawActor=(target,offset)=>{
      target.save()
      target.translate(x-offset,y)
      target.scale(scale/255,scale/255)
      renderPose(target,this.data,this.sheet,(walking?8:12)+facing,Math.floor(tick/5),0,0)
      target.restore()
    }
    ctx.drawImage(this.backdrop,0,0)
    if(this.scene){
      const world=end?this.after:this.scene
      const view=$('cameraView').getContext('2d')
      view.drawImage(world,-camera,0)
      drawActor(view,camera)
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
    drawActor(ctx,0)
    $('walkTime').value=i
    $('walkPosition').textContent='X '+x+' · Y '+y+' · '+Math.round(scale*100/255)+' %'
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
