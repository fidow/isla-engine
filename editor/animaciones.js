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
    const actions=listActions()
    setAction(actions.includes('9')?'9':actions[0])
    library()
  }catch(e){
    $('costume').value=id||''
    status(e.message,true)
  }finally{lock(false)}
}
function setAction(key,slot){
  action=key
  $('action').value=key
  const layers=Object.keys(source.actions[key]).filter(k=>editable(source.actions[key][k]))
  $('layer').replaceChildren(...layers.map(k=>new Option('Capa '+k,k)))
  reset(slot??layers[0])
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
function selectedBounds(parts){
  if(!Number.isInteger(current()))return null
  const c=parts[layer],flip=poseFlipped(data,Number(action)%4)
  return c?{left:160+(flip?1-c.x-c.w:c.x),top:120+c.y,w:c.w,h:c.h,flip}:null
}
function draw(){
  const ctx=$('stage').getContext('2d')
  ctx.clearRect(0,0,320,200)
  const parts=renderPose(ctx,data,sheet,action,index,160,120)
  const box=selectedBounds(parts),marker=$('selection')
  marker.hidden=!box||!!timer
  if(box)Object.assign(marker.style,{
    left:box.left*100/320+'%',top:box.top/2+'%',width:box.w*100/320+'%',height:box.h/2+'%'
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
  const box=selectedBounds(poseCells(data,action,index))
  if(!box)return
  const [x,y]=logicalPoint(e)
  const {left,top,w,h,flip}=box
  if(x<left||x>=left+w||y<top||y>=top+h)return
  // El arrastre modifica la celda original solo por el delta del puntero.
  const c=data.frames[current()]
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
  cast.images.set(id,{data:source,sheet})
  cast.controls()
  const changed=dirty()
  $('newTrack').disabled=changed||!Number.isInteger(current())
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
window.onbeforeunload=e=>{if(dirty()||cast.changed()){e.preventDefault();e.returnValue=true}}
window.onkeydown=e=>{
  if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='s'){
    e.preventDefault()
    if($('placements').contains(e.target))$('saveActors').click()
    else save()
  }
}
function describeAction(key){
  const pose=Math.floor(Number(key)/4)
  return (names[pose]||'Acción '+pose)+' · '+directions[key%4]+'  ('+key+')'
}
function listActions(){
  const keys=Object.keys(source.actions).filter(k=>Object.values(source.actions[k]).some(editable))
  $('action').replaceChildren(...keys.map(k=>new Option(describeAction(k),k)))
  return keys
}
function trackTarget(){
  return String(4*$('pose').valueAsNumber+Number($('facing').value))
}
function trackOptions(){
  const key=trackTarget(),layers=source.actions[key]
  const available=Array.from({length:16},(_,i)=>String(i)).filter(n=>!layers||!Object.hasOwn(layers,n))
  const valid=$('pose').checkValidity()&&available.length>0
  $('newLayer').replaceChildren(...available.map(n=>new Option(n,n)))
  $('createTrack').disabled=!valid
  $('trackInfo').className=valid?'':'error'
  $('trackInfo').textContent=!$('pose').checkValidity()?'La pose debe ser un entero de 1 a 255.':
    !available.length?'Esta acción tiene todas las capas ocupadas.':
    (layers?'Nueva capa en la acción ':'Nueva acción ')+key+' · Imagen '+current()
}
$('newTrack').onclick=()=>{
  stop()
  const next=Array.from({length:255},(_,n)=>n+1).find(n=>n>=6&&
    [0,1,2,3].every(d=>!source.actions[n*4+d]))
  $('pose').value=next??1
  $('facing').value=action%4
  trackOptions()
  $('trackDialog').showModal()
}
$('pose').oninput=$('facing').onchange=trackOptions
$('cancelTrack').onclick=()=>$('trackDialog').close()
$('trackForm').onsubmit=async e=>{
  e.preventDefault()
  const key=trackTarget(),slot=$('newLayer').value
  $('createTrack').disabled=true
  $('trackForm').inert=true
  try{
    const response=await fetch('/create-track',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({id,revision,action:key,layer:slot,frame:current()})})
    const result=await response.json()
    if(!response.ok)throw Error(result.error||'No se pudo crear la pista.')
    revision=result.revision;source=result.data
    listActions();setAction(key,slot)
    $('trackDialog').close()
    status('Pista guardada. Duplica el primer paso y elige las imágenes para animarlo.')
  }catch(error){
    $('trackInfo').className='error'
    $('trackInfo').textContent=error.message
  }finally{
    $('trackForm').inert=false
    $('createTrack').disabled=false
  }
}
$('trackDialog').oncancel=e=>{if($('trackForm').inert)e.preventDefault()}

const stateName=/^[a-z][a-z0-9_]{0,23}$/
const validStateName=name=>typeof name==='string'&&stateName.test(name)
const maxExtraConditions=7
function choiceRuleError({rule,give},costume){
  const invalidName='Usa hasta 24 caracteres (a-z, 0-9 y _) y empieza por una letra.'
  if(give!==undefined){
    if(!validStateName(give))return 'Nombre de objeto no válido. '+invalidName
    if(give===rule?.change)return 'La entrega ya desactiva «'+give+'». Elige otro estado para el cambio o quítalo.'
    const suit=cast.images.get(costume)?.data
    const hasFrame=frame=>Number.isInteger(frame)&&frame>=0&&frame<suit.frames.length
    if(![40,41].every(key=>Object.values(suit?.actions[key]??{}).some(track=>track?.frames.some(hasFrame))))
      return 'Para recibir un objeto, el traje '+costume+' necesita al menos una imagen en cada acción, 40 y 41.'
  }
  if(rule===undefined)return ''
  const valid=(name,value)=>typeof value==='boolean'&&(name===''?value:validStateName(name))
  if(!rule||(!rule.required&&!rule.change&&!rule.extra))return 'Indica una condición o un cambio.'
  if(!valid(rule.required,rule.expected)||!valid(rule.change,rule.value))return invalidName
  if(rule.extra===undefined&&rule.mode===undefined)return ''
  if(!rule.required)return 'Completa la primera condición o quita las condiciones adicionales.'
  if(!Array.isArray(rule.extra)||!rule.extra.length||rule.extra.length>maxExtraConditions)
    return 'Puedes añadir entre una y siete condiciones a la primera.'
  if(!['all','any'].includes(rule.mode))return 'Elige si deben cumplirse todas las condiciones o cualquiera de ellas.'
  const names=new Set([rule.required])
  for(const item of rule.extra){
    if(!validStateName(item?.required)||typeof item.expected!=='boolean')return 'Completa cada condición. '+invalidName
    if(names.has(item.required))return 'La condición «'+item.required+'» está repetida.'
    names.add(item.required)
  }
  return ''
}
function suggestStates(){
  const names=new Set()
  function collect({rule,give}){
    if(validStateName(give))names.add(give)
    if(!rule)return
    for(const name of [rule.required,rule.change,...(rule.extra??[]).map(item=>item.required)])
      if(validStateName(name))names.add(name)
  }
  cast.room.objects.forEach(collect)
  for(const actor of cast.actors)actor.dialogue?.choices.forEach(collect)
  $('choiceRuleNames').replaceChildren(...[...names].sort().map(name=>new Option(name,name)))
}
function showChoiceRule(row,choice){
  const enabled=row.querySelector('.ruleEnabled'),fields=row.querySelector('.choiceRuleFields')
  const required=row.querySelector('.ruleRequired'),expected=row.querySelector('.ruleExpected')
  const change=row.querySelector('.ruleChange'),value=row.querySelector('.ruleValue')
  const mode=row.querySelector('.ruleMode'),extras=row.querySelector('.extraConditions')
  const add=row.querySelector('.addCondition')
  enabled.checked=!!choice.rule
  required.value=choice.rule?.required??''
  expected.value=String(choice.rule?.expected??true)
  change.value=choice.rule?.change??''
  value.value=String(choice.rule?.value??true)
  mode.value=choice.rule?.mode??'all'
  function appendCondition(condition={required:'',expected:true}){
    const item=$('extraConditionTemplate').content.firstElementChild.cloneNode(true)
    const name=item.querySelector('.extraRequired')
    name.value=condition.required
    item.querySelector('.extraExpected').value=String(condition.expected)
    item.querySelector('.removeCondition').onclick=()=>{
      const neighbour=item.nextElementSibling||item.previousElementSibling
      item.remove()
      update()
      const focus=neighbour?.querySelector('.extraRequired')??(add.disabled?required:add)
      focus.focus()
    }
    extras.append(item)
    return name
  }
  for(const condition of choice.rule?.extra??[])appendCondition(condition)
  function sync(){
    fields.hidden=!enabled.checked
    const count=extras.childElementCount
    add.disabled=!validStateName(required.value)||count>=maxExtraConditions
    row.querySelector('.modeField').hidden=!count
    if(!count)mode.value='all'
    Array.from(extras.children).forEach((item,index)=>{
      item.querySelector('.removeCondition').setAttribute('aria-label','Quitar condición '+(index+2))
    })
    expected.disabled=!required.value
    value.disabled=!change.value
    if(expected.disabled)expected.value='true'
    if(value.disabled)value.value='true'
  }
  function update(){
    sync()
    if(enabled.checked){
      choice.rule={required:required.value,expected:expected.value==='true',
        change:change.value,value:value.value==='true'}
      if(extras.childElementCount){
        choice.rule.mode=mode.value
        choice.rule.extra=Array.from(extras.children,item=>({
          required:item.querySelector('.extraRequired').value,
          expected:item.querySelector('.extraExpected').value==='true'
        }))
      }
    }else delete choice.rule
    suggestStates()
    cast.editDialogue()
  }
  sync()
  row.querySelector('.choiceRule').oninput=update
  add.onclick=()=>{
    const field=appendCondition()
    update()
    field.focus()
  }
}
const maxChoices=24
function suggestTopics(choices){
  const names=new Set(['inicio'])
  for(const {topic,nextTopic} of choices){
    for(const name of [topic,nextTopic])if(validStateName(name)&&name!=='fin')names.add(name)
  }
  $('choiceTopics').replaceChildren(...Array.from(names,name=>new Option(name,name)))
  $('nextTopics').replaceChildren(...[...names,'fin'].map(name=>new Option(name,name)))
}
function dialogueError({dialogue,costume}){
  if(!dialogue)return ''
  // El servidor admite texto imprimible y espacios normales en una sola línea.
  const valid=(text,max)=>text.trim()&&[...text].length<=max&&!/[\p{C}\p{Z}]/u.test(text.replaceAll(' ',''))
  const {choices}=dialogue
  if(!valid(dialogue.name,30)||!valid(dialogue.greeting,240))return 'Escribe el nombre y el saludo en una sola línea cada uno.'
  if(choices.length>maxChoices)return 'Se admiten hasta '+maxChoices+' preguntas.'
  if(!choices.length)return ''
  const topics=new Map()
  for(const [i,c] of choices.entries()){
    const number='Pregunta '+(i+1)+'. '
    if(!valid(c.question,42)||!valid(c.answer,240))return number+'Escribe la pregunta y la respuesta en una sola línea cada una.'
    const problem=choiceRuleError(c,costume)
    if(problem)return number+problem
    const topic=c.topic||'inicio'
    if(topic==='fin')return number+'«fin» solo se puede usar como destino.'
    if(!validStateName(topic)||(c.nextTopic&&!validStateName(c.nextTopic)))
      return number+'Usa hasta 24 caracteres (a-z, 0-9 y _) para el tema y el destino. Empieza por una letra.'
    if(!topics.has(topic))topics.set(topic,[])
    if(c.nextTopic&&c.nextTopic!=='fin')topics.get(topic).push(c.nextTopic)
  }
  if(!topics.has('inicio'))return 'Deja al menos una pregunta en el tema «inicio».'
  for(const [i,{nextTopic}] of choices.entries()){
    if(nextTopic&&nextTopic!=='fin'&&!topics.has(nextTopic))
      return 'Pregunta '+(i+1)+'. Falta una pregunta en el tema de destino «'+nextTopic+'».'
  }
  // Las reglas pueden cambiar durante la partida. Aquí solo cuentan los enlaces.
  const reachable=new Set(['inicio'])
  for(const topic of reachable)for(const next of topics.get(topic))reachable.add(next)
  for(const topic of topics.keys()){
    if(!reachable.has(topic))return 'No se puede llegar a «'+topic+'» desde «inicio». Añade un destino que enlace con ese tema.'
  }
  return ''
}
function showDialogue(actor){
  const talk=actor?.dialogue
  $('actorDialogue').hidden=!actor
  $('actorTalk').checked=!!talk
  $('talkFields').hidden=!talk
  $('actorName').value=talk?.name??''
  $('actorGreeting').value=talk?.greeting??''
  $('actorChoices').replaceChildren()
  if(!talk)return
  suggestStates()
  suggestTopics(talk.choices)
  $('choiceCount').textContent=talk.choices.length+' de '+maxChoices
  $('addChoice').disabled=talk.choices.length>=maxChoices
  talk.choices.forEach((choice,i)=>{
    const row=$('choiceTemplate').content.firstElementChild.cloneNode(true)
    row.querySelector('.choiceNumber').textContent='Pregunta '+(i+1)
    showChoiceRule(row,choice)
    for(const key of ['question','answer']){
      const field=row.querySelector('.'+key)
      field.value=choice[key]
      field.oninput=()=>{choice[key]=field.value;cast.editDialogue()}
    }
    for(const key of ['topic','nextTopic','give']){
      const field=row.querySelector('.'+key)
      field.value=choice[key]??''
      field.oninput=()=>{
        if(!field.value||(key==='topic'&&field.value==='inicio'))delete choice[key]
        else choice[key]=field.value
        if(key==='give')suggestStates()
        else suggestTopics(talk.choices)
        cast.editDialogue()
      }
    }
    for(const [selector,delta,verb] of [['.moveUp',-1,'Subir'],['.moveDown',1,'Bajar']]){
      const button=row.querySelector(selector),to=i+delta
      button.disabled=to<0||to>=talk.choices.length
      button.setAttribute('aria-label',verb+' pregunta '+(i+1))
      button.onclick=()=>{
        talk.choices.splice(i,1)
        talk.choices.splice(to,0,choice)
        showDialogue(actor)
        cast.editDialogue()
        const moved=$('actorChoices').children[to],again=moved.querySelector(selector)
        const focus=again.disabled?moved.querySelector('.question'):again
        focus.focus()
      }
    }
    const remove=row.querySelector('.removeChoice')
    remove.setAttribute('aria-label','Quitar pregunta '+(i+1))
    remove.onclick=()=>{
      talk.choices.splice(i,1)
      showDialogue(actor)
      cast.editDialogue()
      const next=$('actorChoices').children[i]||$('actorChoices').lastElementChild
      if(next)next.querySelector('.question').focus()
      else $('addChoice').focus()
    }
    $('actorChoices').append(row)
  })
}

const cast={
  room:null,actors:[],selected:-1,loading:false,images:new Map(),pointer:null,
  changed(){return !!this.room&&JSON.stringify(this.actors)!==JSON.stringify(this.room.actors||[])},
  selectedActor(){return this.actors[this.selected]},
  message(text,error=false){
    $('sceneStatus').className=error?'error':''
    $('sceneStatus').textContent=text
  },
  async rooms(){
    const response=await fetch('/custom-rooms')
    if(!response.ok)throw Error('No se pudieron leer las salas.')
    for(const r of await response.json())$('actorRoom').add(new Option(r.name+' · '+r.id,r.id))
  },
  async read(key){
    if(key===id||this.images.has(key))return
    const img=new Image()
    img.src='/sprite/'+key+'.png'
    const [response]=await Promise.all([fetch('/animation/'+key),img.decode()])
    if(!response.ok)throw Error('Falta el traje '+key+'.')
    this.images.set(key,{data:(await response.json()).data,sheet:img})
  },
  setBusy(value){
    this.loading=value
    $('actorRoom').disabled=value
    $('composition').inert=value
    this.controls()
  },
  prepareMasks(){
    this.stencils=null;this.actorLayer=null
    if(!this.room.customBackground||!this.room.customMasks)return
    const layer=()=>{
      const canvas=document.createElement('canvas')
      canvas.width=this.room.width;canvas.height=this.room.height
      return canvas.getContext('2d')
    }
    this.actorLayer=layer()
    this.stencils=this.room.customMasks.map(ranges=>{
      const stencil=layer()
      const pixels=stencil.createImageData(this.room.width,this.room.height)
      for(const [start,end] of ranges)pixels.data.fill(255,4*start,4*end)
      stencil.putImageData(pixels,0,0)
      return stencil.canvas
    })
  },
  async open(key){
    if(this.changed()&&!confirm('¿Descartar los cambios de la sala?')){
      $('actorRoom').value=this.key
      return
    }
    if(!key){
      this.room=null;this.actors=[];this.selected=-1
      $('composition').hidden=true
      this.controls()
      return
    }
    this.setBusy(true)
    try{
      const response=await fetch('/room/'+key)
      if(!response.ok)throw Error('No se pudo abrir la sala.')
      const result=await response.json()
      const img=new Image()
      img.src=result.room.customBackground
        ? '/room-background/'+result.room.customBackground+'.png'
        : '/'+result.room.background+'.png'
      await Promise.all([img.decode(),...[...new Set((result.room.actors||[]).map(a=>a.costume))].map(k=>this.read(k))])
      this.key=key;this.room=result.room;this.revision=result.revision;this.photo=img
      this.prepareMasks()
      $('scene').width=this.room.width;$('scene').height=this.room.height
      $('actorX').max=this.room.width-1;$('actorY').max=this.room.height-1
      $('composition').hidden=false
      this.reset()
    }catch(error){
      $('actorRoom').value=this.key||''
      status(error.message,true)
    }finally{this.setBusy(false)}
  },
  reset(selected=0){
    this.actors=structuredClone(this.room.actors||[])
    this.select(this.actors.length?Math.max(0,Math.min(selected,this.actors.length-1)):-1)
    this.message('')
  },
  select(n){
    this.selected=n
    const actor=this.selectedActor()
    $('actorList').replaceChildren(...this.actors.map((a,i)=>new Option((i+1)+' · '+a.costume+' · '+describeAction(a.action),i)))
    $('actorList').selectedIndex=n
    $('actorX').value=actor?.x??''
    $('actorY').value=actor?.y??''
    $('actorDepthField').hidden=!actor||!this.stencils
    $('actorDepth').value=actor?.depth??0
    showDialogue(actor)
    this.controls();this.draw()
  },
  editDialogue(){
    this.controls()
    this.message(this.changed()?'Conversación sin guardar.':'')
  },
  controls(){
    const actor=this.selectedActor(),ready=!!this.room&&!this.loading&&!!data&&!dirty()&&Number(action)>=4
    $('addActor').disabled=!ready||this.actors.length>=32
    $('replaceActor').disabled=!ready||!actor
    for(const key of ['actorX','actorY','actorList','removeActor'])$(key).disabled=!actor
    let error=''
    for(const [i,entry] of this.actors.entries()){
      const problem=dialogueError(entry)
      if(problem){error='Personaje '+(i+1)+'. '+problem;break}
    }
    $('talkError').textContent=error
    $('saveActors').disabled=this.loading||!!error||!this.changed()||!$('actorX').checkValidity()||!$('actorY').checkValidity()
    $('resetActors').disabled=!this.changed()
  },
  place(replace){
    let n=this.selected
    if(replace)Object.assign(this.actors[n],{costume:id,action})
    else{
      n=this.actors.length
      this.actors.push({costume:id,action,x:Math.floor(this.room.width/2),y:Math.floor(this.room.height*0.75)})
    }
    this.select(n)
    this.message('Posiciones sin guardar.')
  },
  actorAt(x,y){
    // Usar el último fotograma mostrado, incluso entre dos pulsos del reloj.
    const pixel=y*this.room.width+x
    return this.actors.findLastIndex(a=>{
      const look=this.images.get(a.costume)
      if(!look)return false
      if(a.depth&&this.room.customMasks?.[a.depth-1].some(([lo,hi])=>lo<=pixel&&pixel<hi))return false
      const dx=poseFlipped(look.data,Number(a.action)%4)?a.x-x:x-a.x,dy=y-a.y
      return poseCells(look.data,a.action,this.step).some(c=>{
        if(!c||dx<c.x||dx>=c.x+c.w||dy<c.y||dy>=c.y+c.h)return false
        const {sheet}=look
        if(!look.alpha){
          const canvas=document.createElement('canvas')
          canvas.width=sheet.width;canvas.height=sheet.height
          const ctx=canvas.getContext('2d')
          ctx.drawImage(sheet,0,0)
          const rgba=ctx.getImageData(0,0,sheet.width,sheet.height).data
          look.alpha=rgba.filter((_,i)=>i%4===3)
        }
        return look.alpha[(c.v+dy-c.y)*sheet.width+c.u+dx-c.x]!==0
      })
    })
  },
  draw(){
    if(!this.room||!$('placements').open)return
    const ctx=$('scene').getContext('2d')
    ctx.clearRect(0,0,this.room.width,this.room.height)
    ctx.drawImage(this.photo,0,0)
    this.step=Math.floor(performance.now()*6/1000)
    for(const a of this.actors){
      const look=this.images.get(a.costume)
      if(!look)continue
      const mask=a.depth&&this.stencils?.[a.depth-1]
      const target=mask?this.actorLayer:ctx
      if(mask)target.clearRect(0,0,this.room.width,this.room.height)
      renderPose(target,look.data,look.sheet,a.action,this.step,a.x,a.y)
      if(mask){
        // Recortar solo este personaje, sin borrar a los que ya están en la sala.
        target.save()
        target.globalCompositeOperation='destination-out'
        target.drawImage(mask,0,0)
        target.restore()
        ctx.drawImage(target.canvas,0,0)
      }
    }
    const a=this.selectedActor()
    if(a){
      ctx.fillStyle='#061725';ctx.fillRect(a.x-4,a.y-1,9,3);ctx.fillRect(a.x-1,a.y-4,3,9)
      ctx.fillStyle='#ffcb53';ctx.fillRect(a.x-3,a.y,7,1);ctx.fillRect(a.x,a.y-3,1,7)
    }
  },
  position(){
    const a=this.selectedActor()
    if(!a)return
    const valid=$('actorX').checkValidity()&&$('actorY').checkValidity()
    if(valid){
      a.x=$('actorX').valueAsNumber;a.y=$('actorY').valueAsNumber
      this.draw()
    }
    this.controls()
    this.message(valid?'Posiciones sin guardar.':'Elige coordenadas enteras dentro de la sala.',!valid)
  },
  async save(){
    this.setBusy(true)
    try{
      const response=await fetch('/save-actors',{method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({room:this.key,revision:this.revision,actors:this.actors})})
      const result=await response.json()
      if(!response.ok)throw Error(result.error||'No se pudo guardar la sala.')
      this.revision=result.revision
      this.room.actors=result.actors
      this.reset(this.selected)
      this.message('Sala guardada. Recompila para probarla con F7.')
    }catch(e){this.message(e.message,true)}
    finally{this.setBusy(false)}
  }
}
$('actorRoom').onchange=e=>cast.open(e.target.value)
$('actorList').onchange=e=>cast.select(e.target.selectedIndex)
$('actorDepth').onchange=e=>{
  const actor=cast.selectedActor()
  if(!actor||!cast.stencils)return
  const depth=Number(e.target.value)
  if(depth)actor.depth=depth
  else delete actor.depth
  cast.draw();cast.controls()
  cast.message(cast.changed()?'Cambios sin guardar.':'')
}
$('actorTalk').onchange=e=>{
  const actor=cast.selectedActor()
  if(e.target.checked)actor.dialogue={name:'',greeting:'',choices:[]}
  else delete actor.dialogue
  showDialogue(actor)
  cast.editDialogue()
  if(actor.dialogue)$('actorName').focus()
}
for(const [id,key] of [['actorName','name'],['actorGreeting','greeting']]){
  $(id).oninput=e=>{
    cast.selectedActor().dialogue[key]=e.target.value
    cast.editDialogue()
  }
}
$('addChoice').onclick=()=>{
  const actor=cast.selectedActor()
  if(!actor?.dialogue||actor.dialogue.choices.length>=maxChoices)return
  actor.dialogue.choices.push({question:'',answer:''})
  showDialogue(actor)
  cast.editDialogue()
  $('actorChoices').lastElementChild.querySelector('.question').focus()
}
$('addActor').onclick=()=>cast.place(false)
$('replaceActor').onclick=()=>cast.place(true)
$('removeActor').onclick=()=>{
  cast.actors.splice(cast.selected,1)
  cast.select(Math.min(cast.selected,cast.actors.length-1))
  cast.message('Personaje retirado. Guarda la sala para aplicar el cambio.')
}
$('resetActors').onclick=()=>cast.reset(cast.selected)
$('saveActors').onclick=()=>cast.save()
$('actorX').oninput=$('actorY').oninput=()=>cast.position()
$('placements').ontoggle=()=>{
  clearInterval(cast.timer)
  if($('placements').open){
    cast.draw()
    cast.timer=setInterval(()=>cast.draw(),1000/6)
  }
}
const scene=$('scene')
function scenePoint(e){
  const rect=scene.getBoundingClientRect()
  return [Math.floor((e.clientX-rect.left)*scene.width/rect.width),Math.floor((e.clientY-rect.top)*scene.height/rect.height)]
}
scene.onpointerdown=e=>{
  if(e.button!==0||cast.pointer)return
  const [x,y]=scenePoint(e)
  const near=a=>Math.abs(a.x-x)<=6&&Math.abs(a.y-y)<=6
  let n=cast.selectedActor()&&near(cast.selectedActor())?cast.selected:cast.actorAt(x,y)
  if(n<0&&!cast.stencils)n=cast.actors.findLastIndex(near)
  if(n<0)return
  cast.select(n)
  const a=cast.selectedActor()
  cast.pointer={id:e.pointerId,x:x-a.x,y:y-a.y}
  scene.setPointerCapture(e.pointerId)
}
scene.onpointermove=e=>{
  if(cast.pointer?.id!==e.pointerId)return
  const [x,y]=scenePoint(e)
  $('actorX').value=Math.max(0,Math.min(scene.width-1,x-cast.pointer.x))
  $('actorY').value=Math.max(0,Math.min(scene.height-1,y-cast.pointer.y))
  cast.position()
}
scene.onpointerup=scene.onpointermove
scene.onlostpointercapture=()=>{cast.pointer=null}
cast.rooms().catch(e=>status(e.message,true))

async function init(){
  const keys=await (await fetch('/animations')).json()
  if(!keys.length)throw Error('No se encontraron trajes.')
  $('costume').replaceChildren(...keys.map(k=>new Option(k+' · '+(labels[Number(k)]||'Traje '+Number(k)),k)))
  await load(keys[0])
}
init().catch(e=>status(e.message,true))
