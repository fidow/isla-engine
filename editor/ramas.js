'use strict';
const el=id=>document.getElementById(id);
const actors={0:'Guybrush',5:'Portavoz',4:'Segundo caníbal',3:'Tercer caníbal'};
let source,graph,topic='Inicio',index=0,dirty=false,playing,bits,transcript,version=0;
const current=()=>graph[topic][index];
const emptyRow=()=>({label:'',next:'Fin',require:0,exclude:0,mark:0,reply:[[5,'']]});
function node(tag,text){const n=document.createElement(tag);n.textContent=text;return n}
function button(text,action){const b=node('button',text);b.onclick=action;return b}
function select(box,choices,value,change){
    box.replaceChildren();
    for(const [id,title] of Object.entries(choices))box.add(new Option(title,id));
    box.value=value;box.onchange=()=>change(box.value);
}
function pages(text){
    if(!text.startsWith('@'))return [text];
    const [key,n]=text.slice(1).split(':');
    const all=source.book[key]||['Referencia desconocida'];
    return n===undefined?all:[all[n]??'Página desconocida'];
}
function feedback(text,error=false){
    el('feedback').textContent=text;el('feedback').className=error?'error':'';
}
function changed(){
    dirty=true;version++;el('save').disabled=el('undo').disabled=false;
    feedback('Cambios sin guardar');list();preview();
}
function list(){
    el('options').replaceChildren();
    graph[topic].forEach((r,i)=>{
        const b=button(pages(r.label)[0]||'Nueva opción',()=>{index=i;edit()});
        b.append(node('small','→ '+r.next));
        if(i===index)b.className='active';
        el('options').append(b);
    });
}
function edit(){
    const names=Object.fromEntries(Object.keys(graph).map(k=>[k,k]));
    select(el('topic'),names,topic,name=>{topic=name;index=0;edit()});
    el('removeTopic').hidden=source.topics.includes(topic);
    list();
    const row=current();
    el('edit').hidden=!row;
    if(!row)return;
    el('up').disabled=index===0;
    el('down').disabled=index+1===graph[topic].length;
    el('label').value=pages(row.label)[0];
    el('label').oninput=e=>{row.label=e.target.value;changed()};
    select(el('next'),{...names,Fin:'Fin de la conversación'},row.next,name=>{row.next=name;changed()});
    const area=el('conditions');
    area.replaceChildren(node('b','Hecho'),node('b','Mostrar si'),node('b','Al elegir'));
    for(const [key,name] of Object.entries(source.flags)){
        const mask=Number(key),filter=node('select','');
        filter.setAttribute('aria-label','Condición de '+name);
        select(filter,{any:'Siempre',require:'Se cumple',exclude:'No se cumple'},
            row.require&mask?'require':row.exclude&mask?'exclude':'any',mode=>{
                row.require&=~mask;row.exclude&=~mask;
                if(mode!=='any')row[mode]|=mask;
                changed();
            });
        const label=node('label','');
        if(mask<256){
            const mark=node('input','');mark.type='checkbox';mark.checked=!!(row.mark&mask);
            mark.setAttribute('aria-label','Recordar '+name);
            mark.onchange=()=>{row.mark^=mask;changed()};
            label.append(mark,'Recordar');
        }
        area.append(node('span',name),filter,label);
    }
    const replies=el('replies');
    replies.replaceChildren();
    // Una edición local desvincula sólo la intervención modificada del libro compartido.
    row.reply.forEach(([actor,text],i)=>{
        const line=node('div',''),speaker=node('select','');
        line.className='member';
        speaker.setAttribute('aria-label','Personaje '+(i+1));
        select(speaker,actors,actor,v=>{row.reply[i][0]=Number(v);changed()});
        line.append(speaker,button('Quitar',()=>{row.reply.splice(i,1);changed();edit()}));
        replies.append(line);
        const texts=pages(text);
        let detached=false;
        texts.forEach((value,j)=>{
            const box=node('textarea','');box.rows=2;box.value=value;box.maxLength=320;
            box.setAttribute('aria-label','Respuesta '+(i+1)+' página '+(j+1));
            box.oninput=()=>{
                if(texts.length>1&&!detached){
                    row.reply.splice(i,1,...texts.map(t=>[row.reply[i][0],t]));
                    detached=true;
                    row.reply[i+j][1]=box.value;changed();edit();
                    const next=replies.querySelector('[aria-label="Respuesta '+(i+j+1)+' página 1"]');
                    next?.focus();next?.setSelectionRange(box.selectionStart,box.selectionStart);
                }else{row.reply[i][1]=box.value;changed()}
            };
            replies.append(box);
        });
    });
}
function reset(){
    playing='Inicio';bits=el('lost').checked?256:0;
    transcript=[[5,source.book.villageFavor[0]]];preview();
}
function preview(){
    el('playing').textContent=playing==='Fin'?'Fin de la conversación':'Menú en prueba · '+playing;
    const choices=el('choices'),history=el('history');
    choices.replaceChildren();history.replaceChildren();
    const known=Object.entries(source.flags).filter(([bit])=>bits&bit).map(([,name])=>name);
    el('memory').textContent=known.length?'En memoria · '+known.join(', '):'Sin hechos recordados';
    el('speech').textContent=transcript.at(-1)[1];
    for(const [actor,value] of transcript.slice().reverse()){
        const p=node('p','');p.append(node('b',actors[actor]+'  '),value);history.append(p);
    }
    if(playing==='Fin'){
        if(bits&32)choices.append(node('p','Has prometido recuperar la raíz.'));
        else choices.append(button('Volver a hablar',()=>{
            playing='Inicio';transcript.push([5,source.book.villageFavor[0]]);preview();
        }));
        return;
    }
    const visible=(graph[playing]||[]).filter(r=>(bits&r.require)===r.require&&!(bits&r.exclude));
    if(!visible.length)choices.append(node('p','No hay opciones visibles.'));
    visible.forEach((r,i)=>choices.append(button((i+1)+'. '+pages(r.label)[0],()=>{
        transcript.push([0,pages(r.label)[0]]);
        for(const [actor,value] of r.reply)for(const page of pages(value))transcript.push([actor,page]);
        bits|=r.mark;playing=r.next;preview();
    })));
}
function restore(){
    graph=structuredClone(source.graph);topic='Inicio';index=0;dirty=false;version++;
    el('save').disabled=el('undo').disabled=true;
    edit();reset();feedback('Elige una opción para editar su respuesta.');
}
async function submit(save){
    const stamp=version,copy=structuredClone(graph);
    try{
        const res=await fetch(save?'/save-graph':'/check-graph',{method:'POST',headers:{'Content-Type':'application/json'},
             body:JSON.stringify({graph:copy,revision:source.revision,bookRevision:source.bookRevision})});
        const data=await res.json();
        if(!res.ok)return feedback(data.error||'No se pudo comprobar el diálogo.',true);
        if(save){
            source.graph=copy;source.revision=data.revision;
            dirty=stamp!==version;el('save').disabled=el('undo').disabled=!dirty;
        }
        if(stamp===version)feedback((save?'Guardado. Recompila para jugar. ':'')+data.branches+' ramas y '+data.states+' estados de menú comprobados.');
    }catch{feedback('No se pudo conectar con el editor local.',true)}
}
async function start(){
    source=await (await fetch('/graph')).json();
    el('restart').onclick=el('lost').onchange=reset;
    for(const [id,delta] of [['up',-1],['down',1]]){
        el(id).onclick=()=>{
            const rows=graph[topic];
            rows.splice(index+delta,0,rows.splice(index,1)[0]);
            index+=delta;changed();edit();
        };
    }
    el('add').onclick=()=>{index=graph[topic].push(emptyRow())-1;changed();edit();el('label').focus()};
    el('delete').onclick=()=>{graph[topic].splice(index,1);index=Math.max(0,index-1);changed();edit()};
    el('append').onclick=()=>{current().reply.push([5,'']);changed();edit();el('replies').lastChild.focus()};
    el('create').onclick=()=>{
        const name=el('name').value.trim();
        if(!/^[\p{L}\p{N} -]+$/u.test(name)||name in graph||name==='Fin')return feedback('Usa un nombre nuevo con letras, números, espacios o guiones.',true);
        graph[name]=[emptyRow()];topic=name;index=0;el('name').value='';changed();edit();el('label').focus();
    };
    el('removeTopic').onclick=()=>{
        if(source.topics.includes(topic))return;
        if(Object.values(graph).flat().some(r=>r.next===topic))return feedback('Cambia primero las opciones que llevan a este menú.',true);
        delete graph[topic];topic='Inicio';index=0;changed();edit();reset();
    };
    el('undo').onclick=restore;el('save').onclick=()=>submit(true);el('check').onclick=()=>submit(false);
    window.onbeforeunload=e=>{if(dirty){e.preventDefault();e.returnValue=''}};
    window.onkeydown=e=>{if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='s'){e.preventDefault();if(dirty)submit(true)}};
    restore();
}
start().catch(()=>feedback('No se pudo cargar el favor del poblado.',true));
