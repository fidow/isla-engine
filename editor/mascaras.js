'use strict'

// Las dos máscaras usan índices lineales. Un tramo puede continuar en la fila siguiente.
function maskRanges(pixels){
  const ranges=[]
  for(let i=0;i<pixels.length;){
    if(!pixels[i]){i++;continue}
    const start=i
    while(i<pixels.length&&pixels[i])i++
    ranges.push([start,i])
  }
  return ranges
}

function setupMaskEditor(){
  const dialog=$('maskDialog'),canvas=$('maskCanvas'),paint=canvas.getContext('2d')
  const plane=()=>Number($('maskPlane').value)-1
  const area=()=>Number($('maskArea').value)
  let planes,initial,depths,history,stroke,dirty=false,saving=false,erase=false

  function message(text,error=false){
    $('maskStatus').className=error?'error':''
    $('maskStatus').textContent=text
  }
  function controls(){
    dirty=depths.some((d,i)=>d!==(room.areas[i].customDepth??room.areas[i].depth))||
      planes.some((pixels,k)=>pixels.some((v,i)=>v!==initial[k][i]))
    $('maskUndo').disabled=!history.length
    $('maskSave').disabled=!dirty||saving
    $('maskClear').disabled=!planes[plane()].includes(1)
    if(depths.length)$('maskDepth').value=depths[area()]
    message(dirty?'Cambios sin guardar':'Arrastra para dibujar o borrar.')
  }
  function draw(){
    paint.drawImage(photo,0,0)
    const colors=['#14ecd1','#ff639e']
    for(const k of [1-plane(),plane()]){
      paint.fillStyle=colors[k]+(k===plane()?'aa':'44')
      const pixels=planes[k]
      for(let y=0;y<canvas.height;y++){
        const row=y*canvas.width
        for(let x=0;x<canvas.width;){
          if(!pixels[row+x]){x++;continue}
          const first=x
          while(x<canvas.width&&pixels[row+x])x++
          paint.fillRect(first,y,x-first,1)
        }
      }
    }
    if(!depths.length)return
    paint.beginPath()
    for(const [x,y] of room.areas[area()].corners)paint.lineTo(x+.5,y+.5)
    paint.closePath()
    paint.strokeStyle='#ffdc59'
    paint.stroke()
  }
  function zoom(){
    canvas.style.width=canvas.width*Number($('maskZoom').value)+'px'
  }
  function tool(rubber){
    erase=rubber
    $('maskBrush').setAttribute('aria-pressed',!erase)
    $('maskErase').setAttribute('aria-pressed',erase)
  }
  $('editMasks').onclick=()=>{
    if(busy||changed()||!room.customBackground||$('editMasks').hidden)return
    canvas.width=room.width;canvas.height=room.height
    planes=[0,1].map(k=>{
      const pixels=new Uint8Array(room.width*room.height)
      for(const [start,end] of room.customMasks?.[k]??[])pixels.fill(1,start,end)
      return pixels
    })
    initial=planes.map(p=>p.slice())
    depths=room.areas.map(a=>a.customDepth??a.depth)
    history=[];stroke=null
    $('maskArea').replaceChildren(...depths.map((_,i)=>new Option('Zona '+(i+1),i)))
    $('maskArea').disabled=$('maskDepth').disabled=!depths.length
    $('maskPlane').value='1';$('maskZoom').value='2';$('maskSize').value='1'
    tool(false);zoom();draw();controls()
    dialog.showModal()
    $('maskViewport').scrollTo(0,0)
  }
  $('maskBrush').onclick=()=>tool(false)
  $('maskErase').onclick=()=>tool(true)
  $('maskZoom').onchange=zoom
  $('maskArea').onchange=$('maskPlane').onchange=()=>{controls();draw()}

  function record(entry){
    history.push(entry)
    if(history.length>40)history.shift()
    controls();draw()
  }
  $('maskDepth').onchange=()=>{
    const i=area(),before=depths[i]
    depths[i]=Number($('maskDepth').value)
    if(before!==depths[i])record({i,before})
  }
  $('maskClear').onclick=()=>{
    const k=plane(),pixels=planes[k]
    planes[k]=new Uint8Array(pixels.length)
    record({k,pixels})
  }
  $('maskUndo').onclick=()=>{
    if(stroke||saving||!history.length)return
    const last=history.pop()
    if(last.pixels){
      planes[last.k]=last.pixels
      $('maskPlane').value=last.k+1
    }else{
      depths[last.i]=last.before
      $('maskArea').value=last.i
    }
    controls();draw()
  }

  function drag(e){
    if(stroke?.pointer!==e.pointerId)return
    const box=canvas.getBoundingClientRect(),w=canvas.width,h=canvas.height
    const x=Math.max(0,Math.min(w-1,Math.floor((e.clientX-box.left)*w/box.width)))
    const y=Math.max(0,Math.min(h-1,Math.floor((e.clientY-box.top)*h/box.height)))
    const {size,k,value}=stroke,offset=Math.floor(size/2)
    // Interpolar entre eventos para que los trazos rápidos no dejen huecos.
    const dx=x-(stroke.x??x),dy=y-(stroke.y??y),steps=Math.max(1,Math.abs(dx),Math.abs(dy))
    for(let i=0;i<steps;i++){
      const left=x-Math.round(i*dx/steps)-offset,top=y-Math.round(i*dy/steps)-offset
      for(let row=Math.max(0,top);row<Math.min(h,top+size);row++)
        planes[k].fill(value,row*w+Math.max(0,left),row*w+Math.min(w,left+size))
    }
    stroke.x=x;stroke.y=y
    draw()
  }
  canvas.onpointerdown=e=>{
    if(e.button!==0||stroke||saving||!$('maskSize').reportValidity())return
    const k=plane()
    stroke={pointer:e.pointerId,k,pixels:planes[k].slice(),size:$('maskSize').valueAsNumber,value:erase?0:1}
    canvas.setPointerCapture(e.pointerId)
    drag(e)
  }
  canvas.onpointermove=drag
  canvas.onpointerup=canvas.onpointercancel=canvas.onlostpointercapture=e=>{
    if(stroke?.pointer!==e.pointerId)return
    if(e.type==='pointerup')drag(e)
    const {k,pixels}=stroke
    stroke=null
    if(pixels.some((v,i)=>planes[k][i]!==v))record({k,pixels})
  }

  function cancel(){
    if(saving||stroke)return
    if(!dirty||confirm('¿Descartar los cambios de máscaras y profundidad?'))dialog.close()
  }
  $('maskCancel').onclick=cancel
  dialog.oncancel=e=>{e.preventDefault();cancel()}
  dialog.onkeydown=e=>{
    if(!(e.ctrlKey||e.metaKey))return
    const key=e.key.toLowerCase()
    if(key!=='s'&&key!=='z')return
    e.preventDefault();e.stopPropagation()
    $(key==='s'?'maskSave':'maskUndo').click()
  }
  window.addEventListener('beforeunload',e=>{
    if(dialog.open&&(stroke||dirty)){e.preventDefault();e.returnValue=true}
  })
  $('maskSave').onclick=async()=>{
    if(!dirty||saving||stroke)return
    saving=true;dialog.inert=true
    message('Guardando máscaras…')
    try{
      const response=await fetch('/room-masks',{method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({room:id,revision,masks:planes.map(maskRanges),depths})})
      if(!response.ok)throw Error((await response.json()).error||'No se pudieron guardar las máscaras.')
      const loaded=await load()
      dialog.close()
      backgroundStatus(loaded?'Máscaras guardadas.':'Máscaras guardadas. Recarga la página para ver los cambios.',!loaded)
    }catch(error){message(error.message,true)}
    finally{saving=false;dialog.inert=false}
  }
}
setupMaskEditor()
