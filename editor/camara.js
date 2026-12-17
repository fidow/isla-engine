'use strict'
// La luz modifica índices, no colores RGB. Cada mitad tiene su máscara ya compuesta.
function caveCamera(art,costume){
  const decode=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0))
  const unpack=p=>({pixels:decode(p.image),mask:decode(p.mask)})
  const before=unpack(art.before),after=unpack(art.after),atlas=decode(art.sprite)
  const frame=new ImageData(320,144)
  const palette=art.palette.map(hex=>parseInt(hex,16))
  const swatches=document.querySelectorAll('#lightSwatches i')
  const ember=[[12,12,6],[6,12,12],[12,6,12]],glow=[[4,4,12],[12,4,4],[4,12,4]]
  const setPixel=(i,rgb)=>{
    frame.data[i]=rgb>>16
    frame.data[i+1]=(rgb>>8)&255
    frame.data[i+2]=rgb&255
    frame.data[i+3]=255
  }
  return (step,end,pose,guide,lit,headIndex)=>{
    const [x,y,facing,scale,camera,tick,walking]=pose
    const {pixels,mask}=end?after:before
    const colors=palette.slice()
    if(lit){
      const slow=ember[Math.floor(step/2)%3],fast=glow[step%3]
      for(const [i,index] of [3,2,10].entries())colors[index]=palette[slow[i]]
      for(const [i,index] of [1,9,11].entries())colors[index]=palette[fast[i]]
    }
    for(const sample of swatches){
      const index=Number(sample.textContent)
      const hex='#'+colors[index].toString(16).padStart(6,'0')
      sample.style.backgroundColor=hex
      sample.title='Índice '+index+' · '+hex
    }
    for(let row=0;row<144;row++)for(let col=0;col<320;col++)
      setPixel((row*320+col)*4,colors[pixels[row*640+camera+col]])
    const action=guide?(walking?17:guide[1]>3?12:13+guide[1]):walking?2:3
    const flip=facing===0
    const scaled=n=>Math.trunc(n*scale/255)
    for(const c of poseCells(costume,action*4+facing,Math.floor(tick/5),walking,headIndex)){
      if(!c)continue
      const w=Math.max(1,scaled(c.w)),h=Math.max(1,scaled(c.h))
      const left=x+scaled(flip?-c.x-c.w:c.x)-camera,top=y+scaled(c.y)
      for(let j=0;j<h;j++)for(let i=0;i<w;i++){
        const sx=left+i,sy=top+j
        if(sx<0||sx>=320||sy<0||sy>=144||mask[sy*640+camera+sx])continue
        const u=c.u+Math.floor((flip?w-i-1:i)*c.w/w),v=c.v+Math.floor(j*c.h/h)
        const ink=atlas[v*art.stride+u]
        if(ink)setPixel((sy*320+sx)*4,colors[costume.palette[ink]])
      }
    }
    return frame
  }
}
