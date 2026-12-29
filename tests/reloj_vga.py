"""Muestrear la versión web por ciclos de tres pasos de SDL a 30 Hz."""


def instalar_reloj(page):
    page.add_init_script("""
        const realNow=performance.now.bind(performance);
        const origin=Date.now()-realNow();
        let held=null,offset=0;
        performance.now=()=>held??realNow()+offset;
        Date.now=()=>Math.floor(origin+performance.now());
        const frame=()=>new Promise(resolve=>requestAnimationFrame(resolve));
        window.holdClock=async()=>{
            held=Math.ceil(performance.now())+0.125;
            await frame();
            await frame();
        };
        window.releaseClock=()=>{
            offset=held-realNow();
            held=null;
        };
        window.gameCycles=async(count,sample=null,interval=100)=>{
            if(held===null||interval<=0||100%interval)throw Error('Reloj VGA');
            // Dejar que SDL procese la entrada sin avanzar la simulación.
            await frame();
            await frame();
            for(let ms=0;ms<count*100;ms+=interval){
                held+=interval;
                await frame();
                if(sample){
                    await frame();
                    sample(ms+interval);
                }
            }
            await frame();
        };
    """)


def comprobar_recarga(page, estado):
    """Comprobar hasta la fase de SC 156, antes del primer paso tras cargar."""
    page.reload()
    page.wait_for_function("!document.querySelector('#load').disabled")
    page.evaluate("holdClock()")
    page.click("#load")
    page.evaluate("gameCycles(0)")
    # Obligar al guardado a escribir el estado que acaba de restaurar.
    page.evaluate("localStorage.removeItem('isla.coast.save')")
    page.click("#save")
    valor = page.evaluate("localStorage.getItem('isla.coast.save')")
    page.evaluate("releaseClock()")
    assert valor and valor.split() == estado, (valor, estado)
