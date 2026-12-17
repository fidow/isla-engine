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
  return parts
}
function renderPose(ctx,data,sheet,action,index,x,y,walking,overlayIndex=index){
  ctx.imageSmoothingEnabled=false
  const side=Number(action)%4,parts=poseCells(data,action,index,walking,overlayIndex)
  ctx.save()
  ctx.translate(x,y)
  if(side===0)ctx.scale(-1,1)
  for(const c of parts)if(c)ctx.drawImage(sheet,c.u,c.v,c.w,c.h,c.x,c.y,c.w,c.h)
  ctx.restore()
}
