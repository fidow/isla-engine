'use strict'
// La misma prioridad de capas que Actor::renderActions. Los controles no son imágenes.
function poseCells(data,action,index,walking,overlayIndex=index){
  const side=Number(action)%4,pose=Math.floor(Number(action)/4),parts=Array(16).fill(null)
  const apply=(k,at=index)=>{
    for(const [slot,t] of Object.entries(data.actions[k]||{})){
      if(!t){parts[slot]=null;continue}
      const f=t.frames
      let i=t.loop?at%f.length:Math.min(at,f.length-1)
      while(i>0&&['counter','control120'].includes(f[i]))i--
      if(f[i]==='pause')parts[slot]=null
      else if(Number.isInteger(f[i]))parts[slot]=data.frames[f[i]]
    }
  }
  apply(4+side)
  if(pose!==1)apply(((walking??(pose===2))?8:12)+side)
  apply(action,overlayIndex)
  // Solo las capas visibles de la pose final desplazan a las siguientes.
  // Las coordenadas del atlas original siguen siendo las de edición.
  let dx=0,dy=0
  for(let slot=0;slot<parts.length;slot++){
    const cell=parts[slot]
    if(!cell)continue
    if(dx||dy)parts[slot]={...cell,x:cell.x+dx,y:cell.y+dy}
    dx+=cell.dx??0
    dy-=cell.dy??0
  }
  return parts
}
// Screen::draw usa división entera hacia cero para los desplazamientos
// negativos y conserva al menos un píxel por eje en cada celda.
function rasterPose(parts,x,y,flip,scale,width,height,plot){
  const scaled=n=>Math.trunc(n*scale/255)
  for(const c of parts){
    if(!c)continue
    const w=Math.max(1,scaled(c.w)),h=Math.max(1,scaled(c.h))
    const left=x+scaled(flip?-c.x-c.w:c.x),top=y+scaled(c.y)
    for(let j=0;j<h;j++)for(let i=0;i<w;i++){
      const sx=left+i,sy=top+j
      if(sx<0||sx>=width||sy<0||sy>=height)continue
      const u=c.u+Math.floor((flip?w-i-1:i)*c.w/w),v=c.v+Math.floor(j*c.h/h)
      plot(sx,sy,u,v)
    }
  }
}
function renderPose(ctx,data,sheet,action,index,x,y,walking,overlayIndex=index){
  ctx.imageSmoothingEnabled=false
  const side=Number(action)%4,parts=poseCells(data,action,index,walking,overlayIndex)
  ctx.save()
  ctx.translate(x,y)
  if(side===0)ctx.scale(-1,1)
  for(const c of parts)if(c)ctx.drawImage(sheet,c.u,c.v,c.w,c.h,c.x,c.y,c.w,c.h)
  ctx.restore()
  return parts
}
