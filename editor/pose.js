'use strict'
function poseFlipped(data,side){return side===0&&!data.mirrorFlag}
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
// El escalado DOS usa la misma tabla cíclica para el origen y los píxeles.
const poseThresholds=Uint8Array.from({length:256},(_,i)=>{
  if(i===0)return 255
  let value=i-128
  if(i<128){
    const k=128-i,p=1<<Math.floor(Math.log2(k))
    value=256-2*p+(k-p)
  }
  let reversed=0
  for(let n=0;n<8;n++){reversed=(reversed<<1)|(value&1);value>>=1}
  return reversed
})
function poseOffset(distance,phase,scale){
  if(scale===255)return distance
  let count=0
  for(let i=0;i<Math.abs(distance);i++)if(poseThresholds[(phase+i)&255]<scale)count++
  return Math.sign(distance)*count
}
function rasterPose(parts,x,y,flip,scale,width,height,plot){
  const direction=flip?-1:1
  for(const c of parts){
    if(!c)continue
    const phaseX=128-direction*Math.abs(c.x),phaseY=128-Math.abs(c.y)
    let sx=x+direction*poseOffset(c.x,phaseX,scale)
    const top=y+poseOffset(c.y,phaseY,scale)
    let first=0,end=c.w
    if(sx<=0||sx>=width||sx-c.w<0||sx+c.w>width){
      const span=poseOffset(c.w,phaseX,scale)
      const left=flip?sx-span:sx,right=flip?sx:sx+span
      if(left>=width||right<=0)continue
      first=Math.max(0,flip?sx-width:-sx)
      if(first)sx=flip?width-1:0
      else end-=Math.max(0,flip?-1-left:right-width)
    }
    // El recorte descarta columnas fuente y reinicia la fase de muestreo.
    for(let i=first;i<end;i++){
      const wrap=flip&&width===320&&sx===width
      if((sx>=0&&sx<width)||wrap){
        let sy=top
        for(let j=0;j<c.h&&sy<height;j++){
          if(scale!==255&&poseThresholds[(phaseY+j)&255]>=scale)continue
          if(sy>=0&&(!wrap||sy+1<height))
            plot(wrap?0:sx,wrap?sy+1:sy,c.u+i,c.v+j)
          sy++
        }
      }
      if(scale===255||poseThresholds[(phaseX+i-first)&255]<scale)sx+=direction
    }
  }
}
function renderPose(ctx,data,sheet,action,index,x,y,walking,overlayIndex=index){
  ctx.imageSmoothingEnabled=false
  const flip=poseFlipped(data,Number(action)%4),parts=poseCells(data,action,index,walking,overlayIndex)
  ctx.save()
  // Canvas refleja el borde de la celda. DOS refleja el primer píxel.
  ctx.translate(flip?x+1:x,y)
  if(flip)ctx.scale(-1,1)
  for(const c of parts)if(c)ctx.drawImage(sheet,c.u,c.v,c.w,c.h,c.x,c.y,c.w,c.h)
  ctx.restore()
  return parts
}
