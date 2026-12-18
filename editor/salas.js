'use strict'
const $=id=>document.getElementById(id)
const map=$('map'),ctx=map.getContext('2d')
const backgroundHint=$('backgroundHint').textContent
let id,room,revision,selected,original,photo,start,mode='target',busy=false
const inputs=['Zona X','Zona Y','Ancho','Alto','Llegada X','Llegada Y'].map((title,i)=>{
  const label=document.createElement('label'),input=document.createElement('input')
  label.textContent=title
  input.id='coord'+i
  input.type='number'
  input.oninput=refresh
  label.append(input)
  $('fields').append(label)
  return input
})
function coords(){return [...inputs.map(input=>input.valueAsNumber),$('face').selectedIndex]}
$('distance').onchange=refresh
$('exitRoom').onchange=refresh
$('objectName').oninput=refresh
$('ruleTools').oninput=refresh
const ruleHint=$('ruleHelp').textContent
const ruleName=/^[a-z][a-z0-9_]{0,23}$/
const maxExtra=7
function appendCondition({required='',expected=true}={}){
  const row=$('conditionTemplate').content.firstElementChild.cloneNode(true)
  const field=row.querySelector('.extraRequired')
  field.value=required
  row.querySelector('.extraExpected').value=String(expected)
  row.querySelector('.removeCondition').onclick=()=>{
    const neighbor=row.nextElementSibling||row.previousElementSibling
    row.remove()
    if(!$('extraConditions').childElementCount)$('ruleMode').value='all'
    refresh()
    const target=neighbor?.querySelector('.extraRequired')||($('addCondition').disabled?$('ruleRequired'):$('addCondition'))
    target.focus()
  }
  $('extraConditions').append(row)
  return field
}
$('addCondition').onclick=()=>{
  const field=appendCondition()
  refresh()
  field.focus()
}
function writeRule(rule){
  $('ruleEnabled').checked=!!rule
  $('ruleRequired').value=rule?.required??''
  $('ruleExpected').value=String(rule?.expected??true)
  $('ruleMode').value=rule?.mode??'all'
  $('extraConditions').replaceChildren()
  for(const entry of rule?.extra??[])appendCondition(entry)
  $('ruleChange').value=rule?.change??''
  $('ruleValue').value=String(rule?.value??true)
  $('ruleBlocked').value=rule?.blocked??''
  $('ruleSuccess').value=rule?.success??''
}
function readRule(){
  if($('ruleTools').hidden||!$('ruleEnabled').checked)return null
  const required=$('ruleRequired').value,change=$('ruleChange').value
  const rule={required,expected:!required||$('ruleExpected').value==='true',
    change,value:!change||$('ruleValue').value==='true',
    blocked:$('ruleBlocked').value.trim(),success:$('ruleSuccess').value.trim()}
  if($('extraConditions').childElementCount){
    rule.mode=$('ruleMode').value
    rule.extra=Array.from($('extraConditions').children,row=>({
      required:row.querySelector('.extraRequired').value,
      expected:row.querySelector('.extraExpected').value==='true'
    }))
  }
  return rule
}
function ruleError(rule){
  if(!rule)return ''
  const {required,change,blocked,success,extra=[]}=rule
  if(extra.length&&!required)return 'Escribe la primera condición o quita las condiciones adicionales.'
  if(extra.length>maxExtra)return 'Puedes combinar hasta ocho condiciones.'
  const names=[required,...extra.map(entry=>entry.required)]
  if(extra.length&&names.includes(''))return 'Escribe el nombre de cada condición adicional o quítala.'
  if([...names,change].some(name=>name&&!ruleName.test(name)))
    return 'Usa hasta 24 caracteres (a-z, 0-9 y _). Empieza por una letra minúscula.'
  if(new Set(names).size!==names.length)return 'Cada condición debe usar un nombre de estado distinto.'
  if([blocked,success].some(text=>[...text].length>72||/[@\p{C}\p{Zl}\p{Zp}]|[^\S ]/u.test(text)))
    return 'Usa hasta 72 caracteres imprimibles por mensaje, sin @.'
  if(required&&!blocked)return 'Escribe qué decir si no se cumple la condición.'
  if(!required&&blocked)return 'Añade una condición o borra el mensaje de bloqueo.'
  if(!required&&!change&&!success)return 'Indica una condición, un cambio de estado o un mensaje de éxito.'
  return ''
}
function refreshRule(){
  const rule=readRule()
  $('ruleFields').hidden=!rule
  $('ruleModeField').hidden=!rule?.extra
  $('addCondition').disabled=!rule||!ruleName.test(rule.required)||(rule.extra?.length??0)>=maxExtra
  $('ruleExpected').disabled=!rule?.required
  $('ruleValue').disabled=!rule?.change
  if(!rule?.required)$('ruleExpected').value='true'
  if(!rule?.change)$('ruleValue').value='true'
  const error=ruleError(rule)
  $('ruleHelp').textContent=error||ruleHint
  $('ruleHelp').classList.toggle('error',!!error)
  return error
}
function ruleChanged(){
  const rule=readRule(),before=original[10]
  if(!rule||!before)return !!rule!==!!before
  if(Object.keys(rule).some(key=>key!=='extra'&&rule[key]!==before[key]))return true
  const rows=rule.extra??[],saved=before.extra??[]
  return rows.length!==saved.length||rows.some(({required,expected},i)=>
    required!==saved[i].required||expected!==saved[i].expected)
}
function draft(){return room?.background&&selected>0&&!room.objects.some(o=>o.id===selected)}
function changed(){return maze.active?maze.changed():paths.active?paths.changed():original&&(draft()||ruleChanged()||$('objectName').value!==original[9]||coords().some((v,i)=>v!==original[i])||$('distance').checked!==original[7]||$('exitRoom').value!==original[8])}
function allowed(){return !busy&&(!changed()||confirm('¿Descartar los cambios sin guardar?'))}
function status(text,error=false){
  $('status').className=error?'error':''
  $('status').textContent=text
  backgroundControls()
}
function lock(value){
  busy=value
  $('workspace').inert=value
  $('save').disabled=true
  backgroundControls()
}
function backgroundControls(){
  if(!room?.background)return
  const pending=!busy&&changed()
  $('backgroundFile').disabled=busy||pending
  $('editMasks').disabled=busy||pending
  $('restoreBackground').disabled=busy||pending||!room.customBackground
  $('backgroundHint').textContent=pending?'Guarda o restablece los cambios antes de cambiar el fondo.':backgroundHint
}
function backgroundStatus(message,error=false){
  $('backgroundStatus').className=error?'error':''
  $('backgroundStatus').textContent=message
}
function readBackground(file){
  return new Promise((resolve,reject)=>{
    const reader=new FileReader()
    reader.onload=()=>resolve(reader.result.split(',')[1])
    reader.onerror=reader.onabort=()=>reject(Error('No se pudo leer el archivo.'))
    reader.readAsDataURL(file)
  })
}
async function saveBackground(file){
  if(!room?.background||busy||changed())return
  if(file&&(!file.size||file.size>4*1024*1024))return backgroundStatus('Elige un PNG no vacío de hasta 4 MiB.',true)
  if(file&&room.customMasks&&!confirm('Si el PNG es distinto, se borrarán las máscaras y las profundidades propias. ¿Continuar?'))return
  if(!file&&(!room.customBackground||!confirm(room.customMasks?
    '¿Restaurar la plantilla y borrar las máscaras y profundidades propias?':
    '¿Restaurar el fondo y las máscaras de la plantilla?')))return
  lock(true)
  backgroundStatus('Guardando fondo…')
  try{
    const png=file?await readBackground(file):null
    const response=await fetch('/room-background',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({room:id,revision,png})})
    if(!response.ok)throw Error((await response.json()).error||'No se pudo guardar el fondo.')
    lock(false)
    if(!await load())throw Error('Fondo guardado. Recarga la página para ver los cambios.')
    backgroundStatus(file?'Fondo guardado.':'Fondo de plantilla restaurado.')
  }catch(e){backgroundStatus(e.message,true)}
  finally{lock(false)}
}
$('backgroundFile').onchange=e=>{
  const file=e.target.files[0]
  e.target.value=''
  if(file)saveBackground(file)
}
$('restoreBackground').onclick=()=>saveBackground(null)
function refresh(){
  if(maze.active)return maze.draw()
  if(paths.active)return paths.draw()
  const values=coords(),[x,y,w,h,ax,ay]=values
  const destination=(ax===original[4]&&ay===original[5])||
    (ax>=0&&ax<room.width&&ay>=0&&ay<room.height)
  const missingName=!$('objectNameField').hidden&&!$('objectName').value.trim()
  const problem=refreshRule()
  const valid=!missingName&&!problem&&values.every(Number.isInteger)&&x>=0&&y>=0&&w>0&&h>0&&x+w<=room.width&&y+h<=room.height&&destination
  const dirty=changed()
  $('undo').disabled=!dirty
  $('save').disabled=busy||!dirty||!valid
  status(missingName?'Escribe el nombre del objeto.':problem?problem:!valid?'Revisa las coordenadas y el tamaño de la zona.':dirty?'Cambios sin guardar':
    ay>=room.height?'El destino original queda fuera de la imagen. Se conserva al editar la zona.':'',!valid)
  maze.paint()
  if($('walk').checked){
    ctx.strokeStyle='#71e7d6a0'
    ctx.fillStyle='#00deba20'
    for(const area of room.areas){
      if(maze.blocked(room.areas.indexOf(area)))continue
      ctx.beginPath()
      for(const [a,b] of area.corners)ctx.lineTo(a+.5,b+.5)
      ctx.closePath()
      ctx.fill()
      ctx.stroke()
    }
  }
  ctx.fillStyle='#ffbc532b'
  ctx.fillRect(x,y,w,h)
  ctx.strokeStyle='#ffcd62'
  ctx.strokeRect(x+.5,y+.5,w-1,h-1)
  if(Number.isFinite(ax)&&Number.isFinite(ay)){
    ctx.beginPath()
    ctx.arc(ax+.5,ay+.5,3,0,2*Math.PI)
    ctx.fillStyle='#55ffe2'
    ctx.fill()
    ctx.strokeStyle='#05273c'
    ctx.stroke()
  }
}
function write(values){
  inputs.forEach((field,i)=>field.value=values[i])
  $('face').selectedIndex=values[6]
  if(values.length>7)$('distance').checked=values[7]
  if(values.length>8)$('exitRoom').value=values[8]
  if(values.length>9)$('objectName').value=values[9]
  if(values.length>10)writeRule(values[10])
  refresh()
}
function choose(obj){
  selected=obj.id
  const link=room.background&&selected!==0
  $('customObjects').hidden=!room.background
  $('objectNameField').hidden=!link
  $('deleteObject').hidden=!link||draft()
  $('addObject').disabled=!!draft()
  $('exitOption').hidden=!link
  $('ruleTools').hidden=!room.background||selected<=0
  $('ruleNames').replaceChildren()
  if(!$('ruleTools').hidden){
    const choices=(room.actors??[]).flatMap(actor=>actor.dialogue?.choices??[])
    const names=new Set([...room.objects,...choices].flatMap(({rule})=>
      rule?[rule.required,rule.change,...(rule.extra??[]).map(entry=>entry.required)]:[]).filter(Boolean))
    for(const name of [...names].sort())$('ruleNames').append(new Option(name,name))
  }
  $('exitRoom').replaceChildren(new Option('Sin cambio de sala',''))
  if(link)for(const option of $('room').options){
    if(/^[1-9][0-9]{3}$/.test(option.value)&&option.value!==id)
      $('exitRoom').add(new Option(option.text,option.value))
  }
  const exit=link?room.transitions.find(t=>t.object===selected)?.destination:''
  original=[obj.x,obj.y,obj.width,obj.height,...obj.approach,obj.facing,!!obj.interactAtDistance,exit||'',link?obj.name:'',$('ruleTools').hidden?null:obj.rule??null]
  $('distanceOption').hidden=!link&&!Object.hasOwn(obj,'interactAtDistance')
  $('object').textContent=draft()?'Nuevo objeto':obj.name+' · '+selected
  for(const button of $('list').children)button.setAttribute('aria-current',Number(button.value)===selected)
  write(original)
}
async function load(){
  const next=$('room').value
  if(!allowed()){$('room').value=id;return}
  lock(true)
  try{
    const response=await fetch('/room/'+next)
    if(!response.ok)throw Error()
    const result=await response.json(),image=new Image()
    const template='/'+(result.room.background||next)+'.png'
    let missing=false
    image.src=result.room.customBackground?'/room-background/'+result.room.customBackground+'.png':template
    try{await image.decode()}catch(error){
      if(!result.room.customBackground)throw error
      missing=true
      image.src=template
      await image.decode()
    }
    await maze.load(result.maze)
    id=next;room=result.room;revision=result.revision;photo=image
    $('colors').href='/colores#'+(room.background||next)
    map.width=room.width;map.height=room.height
    $('path').textContent='game/rooms/'+id+'.json'
    $('newRoomButton').disabled=id==='0039'
    $('customHint').hidden=!room.background
    $('backgroundTools').hidden=!room.background
    $('editMasks').hidden=!room.customBackground||missing
    $('backgroundInfo').textContent=room.width+' × '+room.height+' px exactos. '+(room.customBackground?
      'Fondo propio. Edita sus máscaras para ocultar al personaje detrás de objetos.':
      'Fondo de plantilla. Al subir un fondo propio podrás dibujar sus máscaras.')
    backgroundStatus(missing?'No se pudo leer el PNG. Se muestra la plantilla. Vuelve a subir la imagen o restaura el fondo.':'',missing)
    paths.load(room)
    renderObjects()
    if(paths.active)paths.show();else choose(room.objects[0])
    return true
  }catch(e){if(id)$('room').value=id;status('No se pudo cargar la sala.',true)}
  finally{lock(false)}
}
function renderObjects(){
    $('list').replaceChildren()
    for(const obj of room.objects){
      const button=document.createElement('button')
      button.value=obj.id
      button.textContent=obj.id+' · '+obj.name
      button.onclick=()=>{if(!paths.active&&obj.id!==selected&&allowed())choose(obj)}
      $('list').append(button)
    }
}
$('addObject').onclick=()=>{
  if(!allowed())return
  const [ax,ay]=room.objects[0].approach
  choose({id:Math.max(...room.objects.map(o=>o.id))+1,name:'',
    x:Math.max(0,Math.min(ax-8,room.width-16)),y:Math.max(0,Math.min(ay-8,room.height-16)),
    width:16,height:16,approach:[ax,ay],facing:2,interactAtDistance:false})
  tool('bounds')
  $('objectName').focus()
}
$('deleteObject').onclick=()=>{
  if(!busy&&confirm('¿Eliminar este objeto y su salida de la sala?'))save(true)
}
function tool(name){
  mode=name
  for(const key of ['target','bounds'])$(key).setAttribute('aria-pressed',mode===key)
  $('mapInfo').textContent=mode==='target'?'Pulsa en el fondo para situar al personaje.':'Arrastra de una esquina a la opuesta para definir el área.'
}
function point(e){
  const box=map.getBoundingClientRect()
  return [[e.clientX-box.left,box.width,map.width],[e.clientY-box.top,box.height,map.height]]
    .map(([offset,size,n])=>Math.max(0,Math.min(n-1,Math.floor(offset*n/size))))
}
function drag(e){
  if(!start||start.pointer!==e.pointerId)return
  if(maze.active)return maze.drag(point(e))
  if(paths.active)return paths.drag(point(e))
  const [x,y]=point(e),values=coords()
  if(mode==='target')values.splice(4,2,x,y)
  else values.splice(0,4,Math.min(x,start.x),Math.min(y,start.y),Math.abs(x-start.x)+1,Math.abs(y-start.y)+1)
  write(values)
}
map.onpointerdown=e=>{
  if(!room||busy||e.button!==0||start)return
  const [x,y]=point(e)
  start={x,y,pointer:e.pointerId}
  map.setPointerCapture(e.pointerId)
  if(maze.active)maze.down(x,y);else if(paths.active)paths.down([x,y]);else if(mode==='target')drag(e)
}
map.onpointermove=drag
map.onpointerup=e=>{if(start?.pointer===e.pointerId){drag(e);start=null}}
map.onpointercancel=()=>{start=null}
async function save(remove=false){
  if((!remove&&$('save').disabled)||busy)return
  if(maze.active)return maze.save()
  if(paths.active)return paths.save()
  const values=coords()
  lock(true)
  try{
    const interactAtDistance=$('distanceOption').hidden?undefined:$('distance').checked
    const destination=$('exitOption').hidden?undefined:($('exitRoom').value||null)
    const operation=remove?'delete':draft()?'create':'update'
    const rule=remove||$('ruleTools').hidden?undefined:readRule()
    const title=operation==='create'||$('objectName').value!==original[9]?$('objectName').value.trim():undefined
    const response=await fetch('/save-room',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({room:id,revision,id:selected,coords:values,interactAtDistance,destination,operation,title,rule})})
    const result=await response.json()
    if(!response.ok)throw Error(response.status===409?'La sala cambió. Recarga antes de continuar.':result.error||'No se pudo guardar la sala.')
    revision=result.revision
    if(remove){
      room.objects=room.objects.filter(o=>o.id!==selected)
      room.transitions=room.transitions.filter(t=>t.object!==selected)
      paths.load(room)
      renderObjects()
      choose(room.objects[0])
      status('Objeto eliminado. Recompila para aplicar el cambio.')
      return
    }
    if(operation==='create')room.objects.splice(1,0,{id:selected})
    const object=room.objects.find(o=>o.id===selected)
    if(rule===null)delete object.rule
    else if(rule)object.rule=rule
    if(title!==undefined)object.name=title
    const [x,y,width,height,ax,ay,facing]=values
    Object.assign(object,{x,y,width,height,facing,approach:[ax,ay]})
    if(interactAtDistance!==undefined)object.interactAtDistance=interactAtDistance
    if(destination!==undefined){
      room.transitions=room.transitions.filter(t=>t.object!==selected)
      if(destination)room.transitions.push({object:selected,destination})
    }
    if(operation==='create')paths.load(room)
    if(title!==undefined)renderObjects()
    choose(object)
    status('Guardado. Recompila el juego para aplicar los cambios.')
  }catch(e){status(e.message,true)}
  finally{lock(false);$('save').disabled=!changed()||!!ruleError(readRule())}
}
$('target').onclick=()=>tool('target')
$('bounds').onclick=()=>tool('bounds')
$('room').onchange=load
$('undo').onclick=()=>maze.active?maze.select(maze.index):paths.active?paths.restore():draft()?choose(room.objects[0]):write(original)
$('pathsTab').onclick=()=>{if(room&&!paths.active&&allowed()){maze.close();paths.active=true;paths.load(room);paths.show()}}
$('objectsTab').onclick=()=>{if(room&&(paths.active||maze.active)&&allowed()){
  maze.close();paths.active=false;paths.load(room);choose(room.objects.find(o=>o.id===selected)||room.objects[0])
}}
$('face').onchange=$('walk').onchange=refresh
$('save').onclick=()=>save()
window.onbeforeunload=e=>{if(changed()){e.preventDefault();e.returnValue=true}}
window.onkeydown=e=>{if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='s'){e.preventDefault();save()}}
function addRoom(info){
  $('room').add(new Option(info.id+' · '+info.name,info.id))
}
$('newRoomButton').onclick=()=>{
  if(changed())return status('Guarda o restablece los cambios antes de crear otra sala.',true)
  $('templateName').textContent=$('room').selectedOptions[0].text
  $('roomTitle').value=''
  $('createError').textContent=''
  $('newRoom').showModal()
  $('roomTitle').focus()
}
$('cancelRoom').onclick=()=>$('newRoom').close()
$('createRoom').onsubmit=async e=>{
  e.preventDefault()
  $('confirmRoom').disabled=true
  try{
    const response=await fetch('/create-room',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({room:id,revision,title:$('roomTitle').value})})
    const data=await response.json()
    if(!response.ok)throw Error(data.error||'No se pudo crear la sala.')
    addRoom(data)
    $('room').value=data.id
    $('newRoom').close()
    paths.active=false
    await load()
  }catch(e){$('createError').textContent=e.message}
  finally{$('confirmRoom').disabled=false}
}
tool('target')
fetch('/custom-rooms').then(r=>r.json()).then(list=>list.forEach(addRoom))
  .catch(()=>status('No se pudieron leer las salas nuevas.',true))
load()
