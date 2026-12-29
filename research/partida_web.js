// Observador del emulador local. El puente de memoria solo realiza lecturas.
(() => {
    "use strict";
    const canvas = document.getElementById("game");
    const realTime = performance.now.bind(performance);
    const start = Date.now();
    let options, api, em, ram, ds = 0, pending, pulses = 0;
    let ms = 0, frame = 0, polls = 0, mouseX = 0, mouseY = 0;
    let lastCycle = -1, lastRoom = -1, lastEffect = "", failure = null;
    let settled = null, lastTimer = -1;
    const records = [];
    const b = p => ram[ds+p];
    const w = p => b(p) | (b(p+1) << 8);
    const s = p => w(p) << 16 >> 16;
    const d = p => (w(p) | (w(p+2) << 16)) >>> 0;

    // Tras cargar la imagen relocalizada debe haber un PSP y una sola firma.
    function locate() {
        const {sig,pc} = options;
        let pos = -1, base = 0;
        while ((pos = ram.indexOf(sig[0], pos+1)) >= 0) {
            const candidate = pos-pc;
            if (ram[candidate-256] !== 0xcd || ram[candidate-255] !== 0x20) continue;
            if (!sig.every((v,i) => ram[pos+i] === v)) continue;
            if (base) throw new Error("Imagen ambigua");
            base = candidate;
        }
        if (base) ds = base + options.ds;
    }

    function state() {
        if (!ds) return {ms,frame};
        const room = b(0x4f78);
        const actors = [];
        for (let i=1; i<=12; ++i) {
            if (b(0x5be7+i) !== room && i !== 1) continue;
            actors.push([i, b(0x5be7+i), s(0x3d1a+2*i), s(0x3d8e+2*i), b(0x4e24+i),
                         b(0x7672+i), b(0x4f54+i), b(0x4dce+i), w(0x38c2+2*i),
                         b(0x3d34+i), w(0x4fc0+2*i), w(0x4ffc+2*i)]);
        }
        const slots = [];
        for (let i=1; i<20; ++i) {
            if (b(0x6052+i)) slots.push([i, w(0x60ca+2*i), b(0x6052+i),
                                       w(0x6002+4*i), b(0x60b6+i)]);
        }
        const vars = {};
        for (const index of options.vars) vars[index] = w(0x7730+2*index);
        return {
            ms, frame, room, tick:w(0x7746), timer:w(0x2ed0), vars, actors, slots,
            cam:8*w(0x394a), goal:s(0x3950)-160, tracking:b(0x728c),
            cursor:[w(0x3d74),w(0x3eaa)], buttons:w(0x21da),
            control:[b(0x622e),b(0x3235),b(0x4e06)], userput:b(0x4fde)<<24>>24,
            color:[b(0x157e),b(0x1579)], palette:Array.from(ram.subarray(ds+0x2f79,ds+0x2f89)),
            voice:w(0x7762), msg:w(0x5978), ink:b(0x6f58),
            rect:[s(0x4ec2),s(0x226a),s(0x4df4),s(0x72a0)],
            rng:[d(0x544c),d(0x5564)], effect:b(0x4f73), drawing:b(0x4faf),
            door:b(0x456a+437), current:b(0x6000)
        };
    }

    function sample() {
        if (!ds) {
            if (ms>=500 && ms%250===0) locate();
            if (!ds) return;
        }
        const tick=w(0x7746), room=b(0x4f78);
        if (lastCycle !== tick || room !== lastRoom) {
            // Se toma también la última instantánea anterior al nuevo ciclo.
            // La marca inicial puede caer entre dos escrituras consecutivas.
            if (settled) records.push(settled);
            settled=null;
            lastTimer=-1;
            lastCycle = tick;
            lastRoom = room;
            records.push({type:"cycle",...state()});
        }
        const timer=w(0x2ed0);
        if (timer !== lastTimer && timer > 0) {
            lastTimer=timer;
            settled={type:"late",...state()};
        }
        if (b(0x4faf) && b(0x4f73)===128) {
            const key=w(0x3456)+65536*w(0x3456+78);
            if (key !== lastEffect) {
                lastEffect = key;
                records.push({type:"blocks",ms,frame,room,tick,timer:w(0x2ed0),
                              strip:w(0x73c6),first:w(0x3456),last:w(0x3456+78)});
            }
        } else if (lastEffect !== "") {
            records.push({type:"end",ms,frame,room,tick,timer:w(0x2ed0)});
            lastEffect = "";
        }
    }

    // El emulador cede en sync_sleep. Se reanuda por turnos desde Playwright.
    // Los sondeos de reloj dentro del mismo turno también deben poder avanzar.
    function controlClock() {
        Object.defineProperty(em, "sync_sleep", {
            configurable:true,
            get() { return fn => { pending=fn; }; },
            set() {}
        });
        Date.now = () => {
            if (!pending && ++polls === 8) {
                polls=0;
                ++ms;
                sample();
            }
            return start + ms;
        };
        Object.defineProperty(performance, "now", {value:()=>Date.now()-start, configurable:true});
    }

    const put = CanvasRenderingContext2D.prototype.putImageData;
    CanvasRenderingContext2D.prototype.putImageData = function(image,...args) {
        const result = put.call(this,image,...args);
        if (this.canvas !== canvas || image.width !== 320 || image.height !== 200 || !ds) return result;
        ++frame;
        const pixels = new Uint32Array(image.data.buffer,image.data.byteOffset,320*200);
        let id = 2166136261;
        for (const pixel of pixels) id=Math.imul(id^pixel,16777619);
        const item = {type:"frame",...state(),image:id>>>0};
        if (options.frames && item.room !== 90) item.png=canvas.toDataURL("image/png").split(",")[1];
        records.push(item);
        return result;
    };

    function begin(config) {
        options=config;
        const dos=Dos(canvas,{
            wdosboxUrl:"vendor/wdosbox.js", cycles:config.cycles, autolock:false,
            onprogress(){}, onerror(e){failure=String(e);}
        });
        dos.ready(async (disk,main)=>{
            try {
                em=disk.em;
                ram=em.HEAPU8;
                await disk.extract("disk.zip");
                controlClock();
                api=await main(["-c",config.exe]);
                canvas.focus();
            } catch (e) {failure=String(e);}
        });
    }

    function advance(until) {
        if (failure) throw new Error(failure);
        const now=realTime();
        while (pending && ms < until && records.length < 190 && realTime()-now < 750) {
            const fn=pending;
            pending=null;
            const prev=ms;
            ++pulses;
            fn();
            if (ms===prev) {
                ++ms;
                sample();
            }
        }
        return {state:state(),ready:!!pending,pulses,records:records.splice(0)};
    }

    function event(input) {
        if (input.key !== undefined) {
            api.simulateKeyEvent(input.key,input.down);
            return;
        }
        const r=canvas.getBoundingClientRect();
        const moving=input.x !== undefined;
        const kind=moving ? "mousemove" : input.down ? "mousedown" : "mouseup";
        const dx=moving?2*(input.x-w(0x3d74)):0, dy=moving?2*(input.y-w(0x3eaa)):0;
        mouseX+=dx;
        mouseY+=dy;
        canvas.dispatchEvent(new MouseEvent(kind,{
            view:window,bubbles:true,cancelable:true,
            clientX:r.x+mouseX*r.width/canvas.width, clientY:r.y+mouseY*r.height/canvas.height,
            movementX:dx,movementY:dy,button:input.button||0,
            buttons:input.down ? (input.button===2?2:1) : 0
        }));
    }

    window.session = {begin,advance,event,state};
})();
