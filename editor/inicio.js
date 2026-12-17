'use strict'
// Cartelas de SC 149 y pantalla histórica de SC 151 y 152.
const openingPreview=(()=>{
  let resources
  const tinted=new Map()
  async function picture(url){
    const image=new Image()
    image.src=url
    await image.decode()
    return image
  }
  async function read(url){
    const response=await fetch(url)
    if(!response.ok)throw Error('No se pudo leer '+url)
    return response.json()
  }
  async function load(){
    if(resources)return
    const [small,large,smallImage,largeImage,sea,screen,title,upper,lower]=await Promise.all([
      read('/fonts/2.json'),read('/fonts/4.json'),picture('/fonts/2.png'),picture('/fonts/4.png'),
      read('/palettes/0010.json'),read('/palettes/0090.json'),picture('/0010-0113.png'),
      picture('/0090-0985.png'),picture('/0090-0976.png')
    ])
    resources={fonts:{2:small,4:large},atlases:{2:smallImage,4:largeImage},sea,screen,title,upper,lower}
  }
  function atlasFor(number,hex){
    const id=number+'-'+hex
    if(tinted.has(id))return tinted.get(id)
    const sheet=document.createElement('canvas'),image=resources.atlases[number]
    sheet.width=image.width
    sheet.height=image.height
    const paint=sheet.getContext('2d')
    paint.drawImage(image,0,0)
    const pixels=paint.getImageData(0,0,sheet.width,sheet.height)
    const rgb=hex.match(/../g).map(pair=>parseInt(pair,16))
    // En ambos PNG el blanco es la tinta 1 y el gris es la sombra 2.
    for(let i=0;i<pixels.data.length;i+=4){
      if(!pixels.data[i+3])continue
      if(pixels.data[i]===255)pixels.data.set(rgb,i)
      else pixels.data.fill(0,i,i+3)
    }
    paint.putImageData(pixels,0,0)
    tinted.set(id,sheet)
    return sheet
  }
  function rows(text,face,limit){
    const lines=[]
    while(text){
      let width=0,space=-1,end=0
      for(;end<text.length&&text[end]!=='\n';end++){
        if(text[end]===' ')space=end
        const w=face.glyphs[text[end]]?.w||0
        if(width+w>limit){
          end=space>=0?space:Math.max(1,end)
          break
        }
        width+=w
      }
      lines.push(text.slice(0,end))
      text=text.slice(end).replace(/^\n? */,'')
    }
    return lines
  }
  function textAt(ctx,text,font,ink,y,center=true,limit=314){
    const face=resources.fonts[font],sheet=atlasFor(font,ink)
    for(const row of rows(text,face,limit)){
      const width=Array.from(row).reduce((w,ch)=>w+(face.glyphs[ch]?.w||0),0)
      let x=center?Math.max(0,160-Math.floor(width/2)):0
      ctx.save()
      ctx.beginPath()
      ctx.rect(x,0,320-x,200)
      ctx.clip()
      for(const ch of row){
        const g=face.glyphs[ch]
        if(!g)continue
        ctx.drawImage(sheet,g.u,g.v,g.w,g.h,x+g.x,y+g.y,g.w,g.h)
        x+=g.w
      }
      ctx.restore()
      y+=face.height
    }
  }
  function info(){
    $('introTools').hidden=!isOpening()
    if(!isOpening())return
    const meta=source.prologue?.[key]
    $('spacingLabel').hidden=key!=='reply'
    if(meta){
      $('introInfo').textContent='Fuente '+meta.font+' · Tinta '+meta.ink+' · Altura '+meta.y+
        ' · '+meta.ticks+' fotogramas'+(meta.music?' · Marca musical '+meta.music:'')+
        (meta.until?' · Hasta la marca '+meta.until:'')
    }else{
      $('introInfo').textContent=({
        greetings:'Saludo inicial · Las frases se muestran en orden.',
        enter:'Aviso antes de introducir las cifras.',
        prompt:'Conserva XXXX al final. La muestra usa 1234.',
        variants:'Variantes de la cadena 38. El juego sortea una, pero no la muestra en pantalla.',
        reply:'Conserva {spaces}. El juego elige una de siete separaciones.'
      })[key]
      $('spacing').replaceChildren(...source.spacings.map((n,i)=>new Option((i+1)+' · '+n,n)))
      $('spacing').onchange=preview
    }
  }
  function error(){
    const meta=source.prologue?.[key]
    const face=resources.fonts[meta?.font||4]
    const text=pages.join('').replaceAll('{spaces}','')
    const missing=[...new Set(Array.from(text).filter(ch=>ch!=='\n'&&!face.glyphs[ch]))]
    if(missing.length)return 'La fuente no contiene estos caracteres · '+missing.join(' ')
    if(meta){
      if(pages.some(p=>meta.y+rows(p,face,314).length*face.height>200))
        return 'El texto supera la altura disponible en esta cartela.'
    }else{
      if(pages.some(p=>p.includes('\n')))return 'Escribe cada frase sin saltos de línea.'
      if(key==='prompt'){
        if(!text.endsWith('XXXX')||text.indexOf('XXXX')!==text.length-4)
          return 'Conserva XXXX una sola vez al final.'
        const width=Array.from(text.slice(0,-4)).reduce((sum,c)=>sum+face.glyphs[c].w,0)
        const widest=Math.max(...Array.from('0123456789',c=>face.glyphs[c].w))
        if(width+4*widest>320)return 'El aviso no cabe con las cuatro cifras.'
      }else if(key==='reply'){
        const longest=pages[0].replace('{spaces}',' '.repeat(10))
        if(5+face.height*rows(longest,face,320).length>140)
          return 'La respuesta invade la línea de cifras.'
      }else if(pages.some(p=>92+face.height*rows(p,face,314).length>200)){
        return 'La frase no cabe en la pantalla de inicio.'
      }
    }
    return ''
  }
  function draw(){
    canvas.height=200
    const {sea,screen,title,upper,lower}=resources
    const meta=source.prologue?.[key]
    if(meta){
      ctx.drawImage(back,0,0)
      if(Object.keys(source.prologue).indexOf(key)>=2)ctx.drawImage(title,48,24)
      textAt(ctx,pages[active],meta.font,sea[meta.ink],meta.y)
      return
    }
    if(['greetings','enter','variants'].includes(key)){
      ctx.fillStyle='#'+screen[0]
      ctx.fillRect(0,0,320,200)
      textAt(ctx,pages[active],4,screen[11],92)
      return
    }
    ctx.drawImage(back,0,0)
    ctx.drawImage(upper,136,56)
    ctx.drawImage(lower,136,88)
    const line=id=>id===key?pages[0]:source.lines[id][0]
    textAt(ctx,line('reply').replace('{spaces}',' '.repeat(Number($('spacing').value))),4,screen[3],5,false,320)
    ctx.fillStyle='#'+screen[1]
    ctx.fillRect(0,140,320,21)
    textAt(ctx,line('prompt').replace(/XXXX$/,'1234'),4,screen[3],140,true,320)
  }
  return {load,info,error,draw}
})()
