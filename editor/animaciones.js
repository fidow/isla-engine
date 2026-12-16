'use strict'
const $=id=>document.getElementById(id)
const labels={1:'Guybrush',4:'Barca',6:'Mono',9:'Poblado',11:'Novia',17:'Gaviota',49:'Barco',51:'Fantasma',54:'Marinero',58:'Escultura',72:'Arena',73:'Mono del mapa',75:'Herman',77:'Gobernadora',83:'Vuelo a la isla',92:'Navegante',100:'Catalejo'}
const command={pause:'Pausa',resume:'Reanudar',counter:'Contador',control120:'Control 120'}
const directions=['izquierda','derecha','frente','espalda']
const names={1:'Base',2:'Marcha',3:'Reposo',4:'Hablar'}
let id,action,layer,data,source,revision,sheet,index=0,timer=null,busy=false
const track=()=>data.actions[action][layer]
const current=()=>track().frames[index]
const changes=()=>data.frames.flatMap(({x,y},frame)=>{
  const old=source.frames[frame]
  return x===old.x&&y===old.y?[]:[{frame,x,y}]
})
function dirty(){
  return !!data&&(changes().length>0||JSON.stringify(track())!==JSON.stringify(source.actions[action][layer]))
}
function status(text='',error=false){
  $('status').textContent=text
  $('status').className=error?'error':''
}
function stop(){
  if(timer)$('selection').hidden=!Number.isInteger(current())
  clearInterval(timer);timer=null
  $('play').textContent='Reproducir'
  $('play').setAttribute('aria-pressed','false')
}
function editable(t){return t?.frames.some(Number.isInteger)}
function lock(value){
  busy=value
  $('animationEditor').inert=value
  $('save').disabled=value||!dirty()
}
async function load(key){
  stop();lock(true)
  try{
    const img=new Image()
    img.src='/sprite/'+key+'.png'
    const [response]=await Promise.all([fetch('/animation/'+key),img.decode()])
    if(!response.ok)throw Error('No se pudo leer el traje.')
    const result=await response.json()
    source=result.data;revision=result.revision;sheet=img;id=key
    $('costume').value=id
    $('path').textContent='assets/animations/'+id+'.json'
    const actions=Object.keys(source.actions).filter(k=>Object.values(source.actions[k]).some(editable))
    $('action').replaceChildren(...actions.map(k=>{
      const pose=Math.floor(k/4)
      return new Option((names[pose]||'Acción '+pose)+' · '+directions[k%4]+'  ('+k+')',k)
    }))
    setAction(actions.includes('9')?'9':actions[0])
    library()
  }catch(e){
    $('costume').value=id||''
    status(e.message,true)
  }finally{lock(false)}
}
function setAction(key){
  action=key
  $('action').value=key
  const layers=Object.keys(source.actions[key]).filter(k=>editable(source.actions[key][k]))
  $('layer').replaceChildren(...layers.map(k=>new Option('Capa '+k,k)))
  reset(layers[0])
}
function reset(key){
  stop()
  data=structuredClone(source)
  layer=key;$('layer').value=layer
  index=0
  $('loop').checked=track().loop
  sequence()
  status()
}
for(const field of ['costume','action','layer']){
  $(field).onchange=()=>{
    stop()
    if(dirty()&&!confirm('¿Descartar los cambios sin guardar?')){
      $(field).value={costume:id,action,layer}[field]
      return
    }
    const key=$(field).value
    if(field==='costume')load(key)
    else if(field==='action')setAction(key)
    else reset(key)
  }
}
// La misma prioridad de capas que Actor::renderActions. Los controles no son imágenes.
function draw(){
  const ctx=$('stage').getContext('2d')
  ctx.clearRect(0,0,320,200)
  ctx.imageSmoothingEnabled=false
  const side=Number(action)%4,pose=Math.floor(Number(action)/4),parts=Array(16).fill(null)
  const apply=k=>{
    for(const [slot,t] of Object.entries(data.actions[k]||{})){
      if(!t){parts[slot]=null;continue}
      const f=t.frames
      let i=t.loop?index%f.length:Math.min(index,f.length-1)
      while(i>0&&['counter','control120'].includes(f[i]))i--
      if(f[i]==='pause')parts[slot]=null
      else if(Number.isInteger(f[i]))parts[slot]=data.frames[f[i]]
    }
  }
  apply(4+side)
  if(pose!==1)apply((pose===2?8:12)+side)
  apply(action)
  ctx.save()
  ctx.translate(160,120)
  if(side===0)ctx.scale(-1,1)
  for(const c of parts)if(c)ctx.drawImage(sheet,c.u,c.v,c.w,c.h,c.x,c.y,c.w,c.h)
  ctx.restore()
  const cell=data.frames[current()],marker=$('selection')
  marker.hidden=!cell||!!timer
  if(cell)Object.assign(marker.style,{
    left:(160+(side===0?-cell.x-cell.w:cell.x))*100/320+'%',
    top:(120+cell.y)/2+'%',width:cell.w*100/320+'%',height:cell.h/2+'%'
  })
}
const stage=$('stage')
let drag=null
function logicalPoint(e){
  const box=stage.getBoundingClientRect()
  return [(e.clientX-box.left)*320/box.width,(e.clientY-box.top)*200/box.height]
}
stage.onpointerdown=e=>{
  if(busy||drag||e.button!==0)return
  const c=data.frames[current()]
  if(!c)return
  const [x,y]=logicalPoint(e)
  const flip=action%4===0
  const left=160+(flip?-c.x-c.w:c.x),top=120+c.y
  if(x<left||x>=left+c.w||y<top||y>=top+c.h)return
  stop()
  stage.setPointerCapture(e.pointerId)
  drag={id:e.pointerId,x,y,flip,c,oldX:c.x,oldY:c.y}
  stage.classList.add('dragging')
}
function reposition(e){
  if(e.pointerId!==drag?.id||busy||drag.c!==data.frames[current()])return
  const [x,y]=logicalPoint(e)
  const clamp=n=>Math.min(1024,Math.max(-1024,Math.round(n)))
  $('offsetX').value=drag.c.x=clamp(drag.oldX+(drag.flip?-1:1)*(x-drag.x))
  $('offsetY').value=drag.c.y=clamp(drag.oldY+y-drag.y)
  draw();update()
}
stage.onpointermove=reposition
stage.onpointerup=reposition
stage.onlostpointercapture=()=>{
  drag=null
  stage.classList.remove('dragging')
}
function thumbnail(n,title){
  const button=document.createElement('button')
  if(Number.isInteger(n)){
    const c=data.frames[n],canvas=document.createElement('canvas')
    canvas.width=canvas.height=50
    const ctx=canvas.getContext('2d')
    ctx.imageSmoothingEnabled=false
    const scale=Math.min(46/c.w,46/c.h,4)
    const w=Math.max(1,Math.round(c.w*scale)),h=Math.max(1,Math.round(c.h*scale))
    ctx.drawImage(sheet,c.u,c.v,c.w,c.h,Math.floor((50-w)/2),Math.floor((50-h)/2),w,h)
    button.dataset.frame=n
    button.append(canvas)
  }
  button.append(title)
  return button
}
function library(){
  $('cells').replaceChildren(...data.frames.map((c,n)=>{
    const b=thumbnail(n,'#'+n)
    b.title='Imagen '+n+' · '+c.w+' × '+c.h
    b.onclick=()=>{
      if(!Number.isInteger(current()))return
      stop();track().frames[index]=n;sequence()
    }
    return b
  }))
  highlight()
}
function highlight(){
  for(const b of $('cells').children){
    b.disabled=!Number.isInteger(current())
    b.setAttribute('aria-pressed',Number(b.dataset.frame)===current())
  }
}
function sequence(){
  $('timeline').replaceChildren(...track().frames.map((n,i)=>{
    const b=thumbnail(n,(i+1)+' · '+(command[n]||'#'+n))
    b.onclick=()=>{stop();index=i;show()}
    return b
  }))
  show()
}
function show(){
  const n=current(),cell=data.frames[n],frames=track().frames
  for(const [i,b] of Array.from($('timeline').children).entries())b.setAttribute('aria-pressed',i===index)
  const box=$('timeline'),active=box.children[index]
  const delta=active.getBoundingClientRect().left-box.getBoundingClientRect().left
  if(delta<0||delta+active.offsetWidth>box.clientWidth)box.scrollLeft+=delta-6
  $('step').textContent='Paso '+(index+1)+' de '+frames.length
  $('play').disabled=frames.length<2
  $('back').disabled=index===0||!cell
  $('forward').disabled=index===frames.length-1||!cell
  $('duplicate').disabled=frames.length>=512||!cell
  $('delete').disabled=!cell||frames.filter(Number.isInteger).length<2
  $('frameTitle').textContent=cell?'Imagen '+n:command[n]
  for(const axis of ['X','Y']){
    const field=$('offset'+axis)
    field.disabled=!cell
    field.value=cell?cell[axis.toLowerCase()]:''
  }
  const uses=Object.values(data.actions).filter(a=>Object.values(a).some(t=>t?.frames.includes(n))).length
  $('usage').textContent=!cell?'Este paso controla la animación y se conserva al editar.':
    uses>1?'Cambiar la posición afecta a las '+uses+' acciones que usan esta imagen.':'Esta imagen aparece en una acción.'
  highlight();draw();update()
}
function valid(){return $('offsetX').checkValidity()&&$('offsetY').checkValidity()}
function update(){
  const changed=dirty()
  $('undo').disabled=!changed
  $('save').disabled=busy||!changed||!valid()
  status(!valid()?'Introduce coordenadas enteras entre −1024 y 1024.':changed?'Cambios sin guardar.':'',!valid())
}
function move(direction){
  stop()
  const f=track().frames
  const [v]=f.splice(index,1)
  index+=direction
  f.splice(index,0,v)
  sequence()
}
$('back').onclick=()=>move(-1)
$('forward').onclick=()=>move(1)
$('duplicate').onclick=()=>{
  stop()
  track().frames.splice(index+1,0,current())
  index++;sequence()
}
$('delete').onclick=()=>{
  stop()
  track().frames.splice(index,1)
  index=Math.min(index,track().frames.length-1)
  sequence()
}
$('loop').onchange=()=>{track().loop=$('loop').checked;update()}
for(const axis of ['X','Y']){
  const field=$('offset'+axis)
  field.onfocus=stop
  field.oninput=()=>{
    if(field.checkValidity()){
      data.frames[current()][axis.toLowerCase()]=field.valueAsNumber
      draw()
    }
    update()
  }
}
$('play').onclick=()=>{
  if(timer)return stop()
  if(index===track().frames.length-1)index=0
  $('play').textContent='Pausar'
  $('play').setAttribute('aria-pressed','true')
  show()
  $('selection').hidden=true
  timer=setInterval(()=>{
    if(index+1===track().frames.length&&!track().loop)return stop()
    index=(index+1)%track().frames.length
    show()
  },1000/6)
}
$('undo').onclick=()=>reset(layer)
async function save(){
  if($('save').disabled||busy)return
  stop();lock(true)
  try{
    const response=await fetch('/save-animation',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({id,revision,action,layer,...track(),offsets:changes()})})
    const result=await response.json()
    if(!response.ok)throw Error(result.error||'No se pudo guardar la animación.')
    source=result.data;revision=result.revision
    data=structuredClone(source)
    sequence()
    status('Guardado. Recompila para ver los cambios en el juego.')
  }catch(e){status(e.message,true)}
  finally{lock(false)}
}
$('save').onclick=save
window.onbeforeunload=e=>{if(dirty()){e.preventDefault();e.returnValue=true}}
window.onkeydown=e=>{
  if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='s'){e.preventDefault();save()}
}
async function init(){
  const keys=await (await fetch('/animations')).json()
  if(!keys.length)throw Error('No se encontraron trajes.')
  $('costume').replaceChildren(...keys.map(k=>new Option(k+' · '+(labels[Number(k)]||'Traje '+Number(k)),k)))
  await load(keys[0])
}
init().catch(e=>status(e.message,true))
