'use strict'
const $=id=>document.getElementById(id)
const canvas=document.querySelector('canvas'),ctx=canvas.getContext('2d')
const atlas=new Image(),back=new Image(),portrait=new Image(),notice=new Image(),hole=new Image(),smile=new Image()
const sheet=document.createElement('canvas'),paint=sheet.getContext('2d')
let book,key,source,pages,active=0,glyphs,writing=false
let card,drag
const changed=()=>pages&&(JSON.stringify(pages)!==JSON.stringify(source.lines[key])||
  (card&&JSON.stringify(card)!==JSON.stringify(source.cards[Number(key)-1])))
function selectLine(i){
  active=i
  if(isOpening())document.querySelectorAll('#pages .page').forEach((el,j)=>el.classList.toggle('selectedLine',j===i))
  if(!card)return
  $('creditLine').value=String(i)
  const [y,color]=card.layout[i]
  $('creditY').value=y
  $('creditInk').value=String(color)
  $('swatch').style.backgroundColor='#'+source.palette[color]
  document.querySelectorAll('#pages .page').forEach((el,j)=>el.classList.toggle('selectedLine',j===i))
}
function cardControls(){
  drag=null
  $('cardTools').hidden=!card
  canvas.classList.toggle('movable',!!card)
  if(!card)return
  $('ticks').value=card.ticks
  $('creditLine').replaceChildren(...pages.map((_,i)=>new Option(i+1,i)))
  $('creditInk').replaceChildren(...source.palette.map((hex,i)=>{
    const option=new Option(i+' · #'+hex,i)
    option.style.backgroundColor='#'+hex
    const rgb=parseInt(hex,16)
    option.style.color=((rgb>>16)*299+((rgb>>8)&255)*587+(rgb&255)*114)>135000?'black':'white'
    return option
  }))
  selectLine(0)
}
$('creditLine').onchange=()=>selectLine(Number($('creditLine').value))
$('creditInk').onchange=()=>{
  card.layout[active][1]=Number($('creditInk').value)
  selectLine(active)
  refresh()
}
$('ticks').oninput=()=>{card.ticks=$('ticks').valueAsNumber;refresh()}
$('creditY').oninput=()=>{card.layout[active][0]=$('creditY').valueAsNumber;refresh()}
function canvasY(e){
  const r=canvas.getBoundingClientRect()
  return Math.floor((e.clientY-r.top)*canvas.height/r.height)
}
canvas.onpointerdown=e=>{
  if(!card||writing||e.button!==0||drag)return
  const y=canvasY(e)
  let best=-1,distance=11
  card.layout.forEach(([at],i)=>{
    const delta=Math.abs(at+4-y)
    if(delta<distance){distance=delta;best=i}
  })
  if(best<0)return
  selectLine(best)
  drag={id:e.pointerId,offset:y-card.layout[best][0]}
  canvas.setPointerCapture(e.pointerId)
}
canvas.onpointermove=e=>{
  if(!drag||drag.id!==e.pointerId||writing)return
  const y=Math.min(199,Math.max(0,canvasY(e)-drag.offset))
  card.layout[active][0]=y
  $('creditY').value=y
  refresh()
}
canvas.onlostpointercapture=canvas.onpointercancel=()=>{drag=null}
const canLeave=()=>!writing&&(!changed()||confirm('¿Descartar los cambios de esta frase?'))
function status(text,error=false){
  $('status').textContent=text
  $('status').className=error?'error':''
}
const fold=t=>t.toLowerCase().normalize('NFD').replace(/\p{M}/gu,'')
function list(){
  let count=0
  $('list').replaceChildren()
  const query=fold($('query').value)
  for(const [id,lines] of Object.entries(source.lines)){
    if(!fold([id,...lines].join(' ')).includes(query))continue
    count++
    const b=document.createElement('button'),small=document.createElement('span')
    small.className='key'
    small.textContent=id
    b.append(small,book==='herman'&&lines[0]===' '?'Borrar texto':lines[0])
    b.title=lines.join(' / ')
    b.setAttribute('aria-current',id===key)
    b.onclick=()=>{if(id!==key&&canLeave())openLine(id)}
    $('list').append(b)
  }
  $('count').textContent=count?count+' de '+Object.keys(source.lines).length+' intervenciones':'No hay coincidencias'
}
const isOpening=()=>book==='prologo'||book==='sala90'
const fixedPages=()=>isOpening()||(book==='playa'&&key==='mazeReactions')||
  (book==='respuestas'&&['coinsOne','coinsMany','streetSquawk'].includes(key))||
  ['callejon','boda','desenlace','creditos','herman'].includes(book)
const clearsText=i=>book==='herman'&&source.lines[key][i]===' '
const isRecipe=()=>book==='camarote'&&key==='recipe'
function preview(){
  if(!pages||!glyphs||!back.naturalWidth||!back.complete)return
  if(isOpening()){openingPreview.draw();return}
  const office=(book==='despacho'||book==='carcel')&&$('scene').value==='0053'
  const views={shred:160,clown:160,fire:210,hooves:260,lock:book==='carcel'?260:280,take:260,hypnotize:10,button:80,yak:130,push:130,pull:130,takeTool:130,useTool:130,
    walkBooks:130,takeBook:200,lips:150,repellent:200,first:200,second:200,group:200,man:200,
    idol:280,chair:280,sheriff:280}
  const command=office&&Object.hasOwn(views,key)
  const meeting=book==='gobernadora'&&$('scene').value==='0053'
  const camera=book==='callejon'&&$('scene').value==='0034'?480:meeting?200:office?(views[key]??({exit:320,escape:320,cheer:160,fileReady:150,need:200,mad:150,description:130,stuck:130,
    moo:200,nuts:200,beautiful:280,closed:280,oops:280,red:80,file:150}[key]??10)):
    $('scene').value==='0039'?320:$('scene').value==='0065'?140:$('scene').value==='0012'?(key==='plazaSign'?144:key==='plazaHead'?640:490):$('scene').value==='0069'?55:$('scene').value==='0025'&&/^village(Intro|Reply|Choices|Wait|Arrest|Escape|Herman|Exchange)/.test(key)?305:$('scene').value==='0011'&&key==='rubberTree'?153:$('scene').value==='0020'?(key.startsWith('beachVisit')?184:0):$('scene').value==='0064'?176:$('scene').value==='0061'?144:0
  canvas.height=['0084','0089','0085'].includes($('scene').value)?200:144
  ctx.drawImage(back,-camera,0)
  if(meeting&&hole.naturalWidth)ctx.drawImage(hole,248-camera,32)
  if(book==='gobernadora'&&$('scene').value==='0023'&&smile.naturalWidth&&
     ['sweet','blfft','grlpyt','hmlggd','rldft'].includes(key))ctx.drawImage(smile,56,40)
  if(office&&hole.naturalWidth&&!['hypnotize','button','yak','push','pull','takeTool','useTool',
      'fester','returnVase','description','stuck','red'].includes(key))ctx.drawImage(hole,248-camera,32)
  if($('scene').value==='0062'&&book==='esgrima'&&['denied','again'].includes(key)&&portrait.naturalWidth)
    ctx.drawImage(portrait,184,40)
  const panelKeys=['notice','dogs','alive','sleepingWord','period','animals','production','game']
  const panel=book==='mansion'&&$('scene').value==='0036'&&panelKeys.includes(key)
  if(panel&&notice.naturalWidth)ctx.drawImage(notice,56,8)
  function tint(color){
    paint.globalCompositeOperation='copy'
    paint.drawImage(atlas,0,0)
    paint.globalCompositeOperation='source-in'
    paint.fillStyle=color
    paint.fillRect(0,0,sheet.width,sheet.height)
  }
  function width(text){return Array.from(text).reduce((w,c)=>w+(glyphs[c]?.w||0),0)}
  function write(text,x,y){
    for(const c of text){
      const g=glyphs[c]
      if(!g)continue
      ctx.drawImage(sheet,g.u,g.v,g.w,g.h,x+g.x,y+g.y,g.w,g.h)
      x+=g.w
    }
  }
  if(book==='creditos'){
    ctx.fillStyle='#000'
    ctx.fillRect(0,0,320,200)
    card.layout.forEach(([y,ink],i)=>{
      if(!Number.isInteger(y)||y<0||y>=200)return
      tint('#'+source.palette[ink])
      const text=pages[i]
      if(width(text)<=312){write(text,Math.floor((320-width(text))/2),y);return}
      let rest=text
      const rows=[]
      while(rest){
        let n=rest.length
        while(n>1&&width(rest.slice(0,n))>290){
          const space=rest.lastIndexOf(' ',n-1)
          n=space<1?n-1:space
        }
        rows.push(rest.slice(0,n))
        rest=rest.slice(n).trimStart()
      }
      const top=Math.max(2,y+14-10*rows.length)
      rows.forEach((row,j)=>write(row,160-Math.floor(width(row)/2),top+10*j))
    })
    return
  }
  if(isRecipe()&&$('scene').value==='0084'){
    tint('#000000')
    pages.forEach((text,i)=>write(text,i>=4&&i<=16?74:Math.floor((320-width(text))/2),25+8*i))
    return
  }
  if(panel){
    panelKeys.forEach((name,i)=>{
      const text=name===key?pages[active]:source.lines[name][0]
      const {x,y,ink}=source.notice[i]
      tint('#'+source.palette[ink])
      write(text,x===154?x-Math.floor(width(text)/2):x,y)
    })
    return
  }
  let rest=(command?pages.slice(0,active+1).join(' '):pages[active]).replaceAll('{apellido}','Threepwood').replaceAll('{pago}','478').replaceAll('{saldo}','203').replaceAll('{victorias}','2').replaceAll('{graznido}','aa'),rows=[]
  while(rest){
    let n=rest.indexOf('\n')
    if(n===-1)n=rest.length
    while(n>1&&width(rest.slice(0,n))>290){
      const prev=rest.lastIndexOf(' ',n-1)
      n=prev>0?prev:n-1
    }
    rows.push(rest.slice(0,n))
    rest=rest.slice(n).trimStart()
  }
  const center=({'0079':80,'0081':240,'0082':184,'0062':240})[$('scene').value]||160
  for(const color of ['#000000',$('ink').value]){
    tint(color)
    rows.forEach((row,i)=>{
      const w=width(row),x=Math.max(3,Math.min(317-w,center-Math.floor(w/2))),y=(command?144-10*rows.length:7)+10*i
      if(color==='#000000')for(const [dx,dy] of [[1,0],[-1,0],[0,1],[0,-1]])write(row,x+dx,y+dy)
      else write(row,x,y)
    })
  }
}
function refresh(){
  const dirty=changed()
  const badTiming=card&&(!Number.isInteger(card.ticks)||card.ticks<1||card.ticks>2147483632)
  const badPosition=card&&card.layout.some(([y])=>!Number.isInteger(y)||y<0||y>=200)
  if(card)$('seconds').textContent=badTiming?'—':(card.ticks/30).toLocaleString('es-ES',{maximumFractionDigits:2})+' s'
  const introError=isOpening()?openingPreview.error():''
  const badMarker=['{spaces}','{apellido}','{pago}','{saldo}','{victorias}','{graznido}'].find(marker=>
    source.lines[key].join('').split(marker).length!==pages.join('').split(marker).length)
  const invalid=introError||badTiming||badPosition||badMarker||(book==='creditos'&&pages.some(p=>p.includes('\n')))||pages.some((p,i)=>
    clearsText(i)?p!==' ':isRecipe()?([1,4,16].includes(i)?p!==' ':!p.trim()||p.includes('\n')):book==='prologo'?(!p.trim()||p.split('\n').some(line=>!line.trim()&&line!==' ')):p.split('\n').some(line=>!line.trim()))
  $('save').disabled=!dirty||invalid||writing
  $('undo').disabled=!dirty||writing
  $('add').disabled=fixedPages()||isRecipe()||(book==='playa'&&key==='beachVisit0')||book==='carcel'||book==='despacho'||book==='duelos'||(book==='mansion'&&!['vase','books','dogPainting','hatPainting'].includes(key))||pages.length>=100||writing
  const unsupported=isOpening()?[]:[...new Set(Array.from(pages.join('')).filter(c=>c!=='\n'&&!glyphs[c]))]
  if(introError){status(introError,true);preview();return}
  if(badMarker){status('Conserva el marcador '+badMarker+' en el texto.',true);preview();return}
  status(badTiming?'Usa un número entero positivo de fotogramas.':badPosition?'La altura debe ser un entero entre 0 y 199.':invalid?(book==='creditos'?'Escribe un texto sin saltos por línea.':'No dejes líneas ni páginas vacías.'):unsupported.length?
    'La fuente no contiene estos caracteres · '+unsupported.join(' '):dirty?'Cambios sin guardar':'',invalid||unsupported.length>0)
  preview()
}
function inputs(){
  $('pages').replaceChildren()
  pages.forEach((page,i)=>{
    const section=document.createElement('div')
    section.className='page'
    section.innerHTML='<div class="row"><label for="p'+i+'">Página '+(i+1)+'</label><button>Quitar</button></div><textarea rows="2" maxlength="600" id="p'+i+'"></textarea>'
    const field=section.querySelector('textarea'),remove=section.querySelector('button')
    if(isRecipe()&&[1,4,16].includes(i))return
    if(clearsText(i)){
      section.querySelector('label').textContent='Borrar texto · Espacio protegido'
      field.readOnly=true
    }
    if(isRecipe()||book==='creditos')section.querySelector('label').textContent='Línea '+(i+1)
    if(book==='playa'&&key==='mazeReactions')section.querySelector('label').textContent=i===25?'A partir del cambio 26':'Respuesta '+(i+1)
    if(book==='prologo'||(book==='sala90'&&key==='variants'))
      section.querySelector('label').textContent='Variante '+(i+1)
    if(isOpening())field.rows=Math.min(8,Math.max(2,page.split('\n').length))
    field.value=page
    field.onfocus=()=>{selectLine(i);preview()}
    field.oninput=()=>{pages[i]=field.value;refresh()}
    remove.disabled=fixedPages()||isRecipe()||(book==='playa'&&key==='beachVisit0')||book==='carcel'||book==='despacho'||pages.length===1
    remove.onclick=()=>{pages.splice(i,1);active=Math.min(i,pages.length-1);inputs()}
    $('pages').append(section)
  })
  refresh()
}
let forestData
const rendered=new Map()
async function background(){
  const id=$('scene').value
  if(!id.startsWith('forest-')){
    const url='/'+id+'.png'
    if(back.getAttribute('src')===url&&back.naturalWidth)preview()
    else back.src=url
    return
  }
  if(!rendered.has(id)){
    const scene=document.createElement('canvas')
    scene.width=320
    scene.height=144
    const context=scene.getContext('2d')
    const layers=(await forestData)[id.slice(7)].layers.filter(t=>t.object<666)
    const images=await Promise.all(layers.map(async t=>{
      const img=new Image()
      img.src='/0058-'+String(t.object).padStart(4,'0')+'.png'
      await img.decode()
      return img
    }))
    layers.forEach((t,i)=>context.drawImage(images[i],t.x,t.y))
    if(id==='forest-215'){
      const image=context.getImageData(0,0,320,144)
      const palette=await fetch('/bosque-palette.json').then(r=>r.json())
      const replace=new Map([196,197].map(i=>[parseInt(palette[i],16),parseInt(palette[i-20],16)]))
      const pixels=image.data
      for(let i=0;i<pixels.length;i+=4){
        const color=replace.get((pixels[i]<<16)|(pixels[i+1]<<8)|pixels[i+2])
        if(color!==undefined){
          pixels[i]=color>>16
          pixels[i+1]=(color>>8)&255
          pixels[i+2]=color&255
        }
      }
      context.putImageData(image,0,0)
    }
    rendered.set(id,scene.toDataURL())
  }
  if($('scene').value===id)back.src=rendered.get(id)
}
forestData=fetch('/bosque.json').then(r=>r.json())
for(let n=201;n<=220;++n)$('scene').add(new Option('Bosque · '+n,'forest-'+n))
function islandBackground(key){
  if(key.startsWith('rescue')||key.startsWith('returnGhost')||key==='returnWalk')return '0070'
  if(key.startsWith('returnRoot')||key==='returnRow')return '0025'
  if(key==='brig803')return '0077'
  if(key==='brig200'||key==='brig783')return '0075'
  if(key.startsWith('brig'))return '0071'
  if(key.startsWith('captainRoom'))return '0072'
  if(key.startsWith('ratCellar'))return '0074'
  if(key.startsWith('crew'))return '0073'
  if(key.startsWith('hull'))return '0075'
  if(key.startsWith('nav'))return '0086'
  if(key.startsWith('neck')||key==='ghostShip'||key==='ghostWear')return '0070'
  if(key.startsWith('ghost'))return '0077'
  if(key.startsWith('maze'))return '0039'
  if(key==='hallMushrooms')return '0065'
  if(key.startsWith('plaza'))return '0012'
  if(key.startsWith('sanctuary')||key==='villageIdol')return '0069'
  if(key.startsWith('hut'))return '0027'
  if(key.startsWith('village'))return '0025'
  if(key==='crack842')return '0080'
  if(key==='crack582'||key.startsWith('pond'))return '0040'
  if(key==='rubberTree'||key.startsWith('summit'))return '0011'
  if(key==='memo0'||key.startsWith('terrace'))return '0016'
  if(key.startsWith('rock'))return '0015'
  if(key.startsWith('memo')||key.startsWith('bottle'))return '0001'
  if(key.startsWith('monkey'))return '0021'
  if(key.startsWith('crack'))return '0018'
  return '0020'
}
function hermanBackground(id){
  const offset=id.slice(6)
  if(['00D7','0113','03EB','042F','0845','09DC'].includes(offset))return '0040'
  if(['0155','0184','05E8','0638','0898'].includes(offset))return '0012'
  if(['01C4','021F'].includes(offset))return '0025'
  if(['025B','0286','02A0','02D5','0673','06BE','0935','0977'].includes(offset))return '0020'
  if(['0486','04EF','052F','0592','08F6','0A10'].includes(offset))return '0080'
  // El menú común se puede abrir en cualquiera de los encuentros.
  return book==='herman'&&$('scene').value&&id>='herman0727'&&
    ['0011','0040','0012','0025','0020','0080'].includes($('scene').value)?$('scene').value:'0011'
}
function finalBackground(id){
  if(book==='boda'){
    if(/^(pier|left)/.test(id))return '0083'
    if(/^(away|wrong)/.test(id))return '0034'
    if(id.startsWith('church'))return '0078'
    return id.startsWith('altar')?'0045':'0035'
  }
  if(id.startsWith('duel'))return '0045'
  if(id.startsWith('air'))return '0085'
  if(id.startsWith('end'))return '0089'
  if(id.startsWith('hermit'))return ['hermit0057','hermit00C0','hermit0128'].includes(id)?'0027':'0020'
  return '0059'
}
function openLine(id){
  key=id
  pages=source.lines[key].slice()
  active=0
  card=book==='creditos'?structuredClone(source.cards[Number(key)-1]):undefined
  openingPreview.info()
  $('ink').disabled=isOpening()||book==='creditos'
  $('scene').disabled=isOpening()||book==='creditos'
  $('key').textContent=book==='creditos'?'Tarjeta '+key+' de '+source.cards.length:key
  const keys=Object.keys(source.lines),i=keys.indexOf(id)
  $('scene').value=book==='prologo'?'0010':book==='sala90'?'0090':book==='taberna'?(i>=keys.indexOf('yes')?'0082':i>=keys.indexOf('staring')?'0081':i>=keys.indexOf('stranger')?'0079':'0028'):
    book==='vudu'?(key.startsWith('streetClock')?'0035':key==='bothWays'||key.startsWith('shore')?'0048':'0029'):
    book==='camarote'?(isRecipe()?'0084':i<keys.indexOf('lost')||key==='tied'?'0019':
      ['balloon','flag'].includes(key)?'0017':['sick','shut'].includes(key)?'0009':
      ['saucepan','wearPan'].includes(key)||(i>=keys.indexOf('cereal')&&i<keys.indexOf('heavy'))?'0014':
      (i>=keys.indexOf('wine')&&i<keys.indexOf('sick'))?'0008':'0007'):
    book==='creditos'?'0089':
    book==='respuestas'?(key.startsWith('bar')?'0028':key.startsWith('kitchen')?'0041':
      key.startsWith('street')?'0035':key==='lookoutSleep'?'0038':key==='dark'?'0033':
      key==='parrot'?'0037':key==='reach'?'0020':'0034'):
    book==='callejon'?(key.startsWith('call')?'0034':'0032'):
    book==='astillero'?'0059':
    book==='boda'||book==='desenlace'?finalBackground(key):
    book==='playa'?islandBackground(key):
    book==='herman'?hermanBackground(key):
    book==='sopa'?(i<keys.indexOf('dirty')?'0008':i>=keys.indexOf('land')?'0019':
      ['faint','courseSoup','days'].includes(key)?'0087':'0014'):
    book==='zarpar'?(['sailing','plan'].includes(key)?'0087':'0083'):
    book==='stan'?'0059':
    book==='meathook'?'0037':
    book==='grog'?(i<keys.indexOf('barrel')?'0028':i<keys.indexOf('ruined')?'0041':'0031'):
    book==='muelle'?(i<keys.indexOf('end')?'0053':(i>=keys.indexOf('replace')&&i<keys.indexOf('easy'))||/^look\d+$/.test(keys[i])?'0042':'0083'):
    book==='gobernadora'?(i>=keys.indexOf('governor')&&i<keys.indexOf('bgglw')?'0023':'0053'):
    book==='carcel'?(['shred','clown','fire','hooves','lock','take','idol','pretty','escape','fileReady','cheer','glass','sheriff'].includes(key)?'0053':'0031'):
    book==='despacho'?'0053':
    book==='mansion'?(['vase','books','dogPainting','hatPainting'].includes(key)?'0053':'0036'):
    book==='carla'?(['meditating','badIdea','lesson'].includes(key)||(i>=keys.indexOf('hide')&&i<keys.indexOf('show'))?'0061':'0044'):
    book==='duelos'?(key.endsWith('Maestra')||key==='unresolvedMaster'?'0044':'0049'):
    book==='esgrima'?(i<keys.indexOf('dare')?'0049':['dare','denied','return','again'].includes(key)?'0062':'0044'):
    book==='puente'?'0057':book==='gimnasio'?(i>=keys.indexOf('louse')&&key!=='feeling'?'0060':'0043'):
    book==='tienda'?'0030':book==='tesoro'?'0064':
    book==='bosque'?(['legend','reminder','plaque','cross','shovel','twice'].includes(key)?'0064':
      'forest-'+({camp:220,bones:219,plant:211,danger:209,roots:213,red:202}[key]||(i>=keys.indexOf('root')&&i<=keys.indexOf('ordinary')?204:215))):
    book==='circo'?'0051':book==='vendedor'?(key.startsWith('dance')?'0063':'0035'):(book==='barco'||book==='escondrijo')?(i<=1?'0070':'0072'):'0038'
  background()
  list()
  inputs()
  if(isOpening())selectLine(0)
  cardControls()
  $('list').querySelector('[aria-current=true]')?.scrollIntoView({block:'center'})
}
async function load(){
  const next=$('book').value
  if(!canLeave()){$('book').value=book;return}
  $('workspace').inert=true
  $('save').disabled=true
  try{
    const response=await fetch('/book/'+next)
    if(!response.ok)throw Error('No se pudo leer el guion.')
    if(next==='prologo'||next==='sala90')await openingPreview.load()
    source=await response.json()
    book=next
    $('path').textContent=book==='creditos'?'game/creditos.json · Cada tarjeta guarda el texto, la altura, el color y la duración. Recompila para ver los cambios.':book==='duelos'?'game/duelos.json · Cada pareja de insultos comparte una respuesta. Recompila para ver los cambios en el camino.':
      'game/dialogues/'+book+'.json · '+(book==='despacho'?'Conserva el orden de los fragmentos de cada acción. Recompila para ver los cambios.':book==='carla'?'Recompila para ver los cambios. La visita del tendero y el reclutamiento siguen pendientes.':'Recompila el juego para aplicar los cambios.')
    $('query').value=''
    openLine(book==='taberna'?'stranger':book==='herman'?'herman0050':Object.keys(source.lines)[0])
  }catch(e){$('book').value=book;status(e.message,true)}
  finally{$('workspace').inert=false}
}
async function save(){
  if($('save').disabled||writing)return
  writing=true
  $('workspace').inert=true
  $('save').disabled=true
  try{
    const response=await fetch('/save',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({book,key,pages,card,revision:source.revision})})
    const data=await response.json()
    if(!response.ok)throw Error(data.error||'No se pudo guardar.')
    source.revision=data.revision
    source.lines[key]=pages.slice()
    if(card)source.cards[Number(key)-1]=structuredClone(card)
    list()
    $('undo').disabled=true
    status('Guardado. Copia anterior en build/copias-dialogos.')
  }catch(e){status(e.message,true);$('save').disabled=false}
  finally{writing=false;$('workspace').inert=false}
}
$('save').onclick=save
$('book').onchange=load
$('scene').onchange=background
$('ink').onchange=preview
$('query').oninput=list
$('undo').onclick=()=>openLine(key)
$('add').onclick=()=>{active=pages.length;pages.push('');inputs();$('p'+active).focus()}
window.onbeforeunload=e=>{if(changed()){e.preventDefault();e.returnValue=true}}
window.onkeydown=e=>{if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='s'){e.preventDefault();save()}}
back.onload=preview
async function start(){
  $('workspace').inert=true
  smile.onload=preview
  smile.src='/0023-0943.png'
  hole.onload=preview
  hole.src='/0053-0885.png'
  notice.onload=preview
  notice.src='/0036-0476.png'
  portrait.onload=preview
  portrait.src='/0062-0723.png'
  atlas.src='/font.png'
  await atlas.decode()
  sheet.width=atlas.width
  sheet.height=atlas.height
  glyphs=(await (await fetch('/font.json')).json()).glyphs
  await load()
}
start().catch(e=>status(e.message,true))
