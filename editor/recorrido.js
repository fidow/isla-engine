'use strict'
// La ruta pertenece al par de piezas elegido. No cambia la cámara ni sortea piezas.
const walkPreview={
  reset(){
    cancelAnimationFrame(this.timer)
    this.timer=null
    this.frames=null
    $('walkTools').hidden=true
  },
  async begin(frames,ticket){
    const sheet=new Image()
    sheet.src='/sprite/0001.png'
    const [res]=await Promise.all([fetch('/animation/0001'),sheet.decode()])
    if(!res.ok)throw Error('No se pudo cargar el personaje.')
    const {data}=await res.json()
    if(ticket!==paths.serial||!paths.active||!paths.testing)return
    this.frames=frames;this.sheet=sheet;this.data=data
    this.at=0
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
  capture(){
    if(!this.frames)return
    this.backdrop.getContext('2d').drawImage(map,0,0)
    this.show(this.at)
  },
  show(i){
    this.at=i
    const [x,y,facing,scale]=this.frames[i]
    const end=i===this.frames.length-1
    ctx.drawImage(this.backdrop,0,0)
    ctx.save()
    ctx.translate(x,y)
    ctx.scale(scale/255,scale/255)
    renderPose(ctx,this.data,this.sheet,(end?12:8)+facing,Math.floor(i/5),0,0)
    ctx.restore()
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
