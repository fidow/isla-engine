const $=id=>document.getElementById(id)
const canvas=$('preview'), ctx=canvas.getContext('2d')
let room,pixels,colors,pairs,target=0,mode=true,busy=false,ega=false
const egaColors='000000 0000aa 00aa00 00aaaa aa0000 aa00aa aa5500 aaaaaa 555555 5555ff 55ff55 55ffff ff5555 ff55ff ffff55 ffffff'
  .split(' ').map(c=>[...c.match(/../g).map(x=>parseInt(x,16)),255])
const dirty=()=>room && JSON.stringify(room.pairs)!==JSON.stringify(pairs)
const lookup=(list,i)=>list.find(p=>p[1]===i)?.[0]
const ink=i=>lookup(pairs,i)??lookup(room.inherited,i)??i

async function request(path,data){
  const res=await fetch(path,data?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)}:{})
  const result=await res.json()
  if(!res.ok)throw Error(result.error)
  return result
}
function lock(value){
  busy=value
  document.querySelector('fieldset').disabled=value||!room||ega
  $('room').disabled=value
  $('save').disabled=value||!dirty()
}
function readout(index){
  if(ega){
    const pair=room.ega.slice(index*2,index*2+2)
    const [a,b]=[...pair].map(n=>parseInt(n,16))
    $('sample').textContent='Índice '+index+' · Fila par '+a+' / '+b+' · Fila impar '+b+' / '+a
    return
  }
  const source=mode?ink(index):index
  const rgb=colors[source].slice(0,3)
  const dac=rgb.map(v=>v>>2)
  $('sample').textContent='Índice '+index+' · Tinta '+source+' · RGB #'+room.palette[source]+
    ' · DAC '+dac.join(', ')+($('dac').checked?' · RGB aproximado '+display[source].slice(0,3).join(', '):'')
}
let display,sampleIndex
function draw(){
  const width=room.width*(ega?2:1)
  if(canvas.width!==width)canvas.width=width
  canvas.style.aspectRatio=room.width+' / '+room.height
  const image=ctx.createImageData(width,room.height)
  const normalize=v=>Math.round((v>>2)*255/63)
  display=$('dac').checked?colors.map(([r,g,b])=>[normalize(r),normalize(g),normalize(b),255]):colors
  if(ega){
    const dots=[...room.ega].map(n=>egaColors[parseInt(n,16)])
    for(let i=0;i<pixels.length;i++){
      const pair=pixels.charCodeAt(i)*2,odd=Math.floor(i/room.width)%2
      image.data.set(dots[pair+odd],8*i)
      image.data.set(dots[pair+1-odd],8*i+4)
    }
  }else{
    const table=display.map((c,i)=>mode?display[ink(i)]:c)
    for(let i=0;i<pixels.length;i++)image.data.set(table[pixels.charCodeAt(i)],4*i)
  }
  ctx.putImageData(image,0,0)
  readout(sampleIndex??target)
  $('mode4').setAttribute('aria-pressed',mode)
  $('vga').setAttribute('aria-pressed',!mode&&!ega)
  $('ega').setAttribute('aria-pressed',ega)
  $('ega').disabled=!room.ega
  $('dacOption').hidden=ega
  $('egaInfo').hidden=!ega
  $('editHint').hidden=$('gameHint').hidden=ega
  document.querySelector('fieldset').disabled=ega||busy
}
function update(message='',sample){
  sampleIndex=sample
  draw()
  const own=lookup(pairs,target), inherited=lookup(room.inherited,target)
  for(const name of ['targets','sources']){
    const first=name==='targets'
    for(const b of $(name).children){
      const i=Number(b.dataset.index)
      b.style.backgroundColor='rgb('+display[i].slice(0,3).join(',')+')'
      b.setAttribute('aria-pressed',i===(first?target:ink(target)))
      b.title=first?'Índice '+i+' → '+ink(i):'Color '+i+' · #'+room.palette[i]
      b.classList.toggle('changed',first&&lookup(pairs,i)!==undefined)
    }
  }
  $('count').textContent='Índice '+target+' · '+(pixels.split(String.fromCharCode(target)).length-1)+' píxeles'
  $('mapping').textContent='Índice '+target+' → '+ink(target)+(own!==undefined?' · local':inherited!==undefined?' · heredado de 0058':' · original')
  $('remove').disabled=own===undefined
  $('reset').disabled=!dirty()
  $('save').disabled=busy||!dirty()
  $('status').textContent=message||(dirty()?'Cambios sin guardar':'')
}
for(const name of ['targets','sources']){
  for(let i=0;i<16;i++){
    const b=document.createElement('button')
    b.dataset.index=i
    b.textContent=i
    b.onclick=()=>{
      if(name==='targets')target=i
      else{
        const pair=pairs.find(p=>p[1]===target)
        if(pair)pair[0]=i
        else pairs.push([i,target])
        mode=true
      }
      update()
    }
    $(name).append(b)
  }
}
async function load(id){
  lock(true)
  try{
    const next=await request('/colors/'+id)
    pixels=atob(next.pixels)
    room=next
    if(!room.ega)ega=false
    colors=room.palette.map(c=>[...c.match(/../g).map(x=>parseInt(x,16)),255])
    canvas.width=room.width
    canvas.height=room.height
    pairs=structuredClone(room.pairs)
    target=pairs[0]?.[1]??0
    $('info').textContent=room.width+' × '+room.height+' px'+(id==='0215'?' · Hereda los cambios de 0058':'')
    history.replaceState(null,'','#'+id)
    update()
  }catch(e){$('status').textContent=e.message}
  finally{
    if(room)$('room').value=room.id
    lock(false)
  }
}
$('room').onchange=()=>{
  if(dirty()&&!confirm('¿Descartar los cambios de este fondo?'))$('room').value=room.id
  else load($('room').value)
}
canvas.onclick=e=>{
  if(!room||busy)return
  const x=Math.floor(e.offsetX*room.width/canvas.clientWidth)
  const y=Math.floor(e.offsetY*canvas.height/canvas.clientHeight)
  const i=pixels.charCodeAt(y*room.width+x)
  if(!Number.isInteger(i))return
  if(ega){sampleIndex=i;readout(i);return}
  if(i<16){target=i;update()}
  else{
    sampleIndex=i
    readout(i)
    $('status').textContent='El índice '+i+' queda fuera del modo 4.'
  }
}
$('remove').onclick=()=>{pairs=pairs.filter(p=>p[1]!==target);update()}
$('reset').onclick=()=>{pairs=structuredClone(room.pairs);update()}
$('dac').onchange=()=>{
  if(!room)return
  update($('status').textContent,sampleIndex)
}
for(const id of ['vga','ega','mode4'])$(id).onclick=()=>{
  if(!room||busy)return
  mode=id==='mode4'
  ega=id==='ega'
  draw()
}
$('save').onclick=async()=>{
  lock(true)
  try{
    const result=await request('/save-colors',{id:room.id,revision:room.revision,pairs})
    room.revision=result.revision
    room.pairs=structuredClone(pairs)
    update('Cambios guardados')
  }catch(e){$('status').textContent=e.message}
  finally{lock(false)}
}
window.onbeforeunload=e=>{if(dirty()){e.preventDefault();e.returnValue=''}}
request('/colors').then(({rooms})=>{
  for(const {id,name} of rooms)$('room').add(new Option(id===name?id:id+' · '+name,id))
  const id=location.hash.slice(1)
  load(rooms.some(r=>r.id===id)?id:rooms[0].id)
}).catch(e=>{$('status').textContent=e.message})
