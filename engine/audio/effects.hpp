#pragma once
#include "engine/audio/music.hpp"
#include <numbers>

namespace isla::audio {
struct Ramp { int time,value; };
struct Modulation {
    bool enabled,randomHold,repeat,retrigger;
    int target,limit;
    Ramp first,second;
    int hold,release;
};
struct Change { Modulation controls[2]; };
struct Segment {
    int low,high;
    Instrument patch;
    std::span<const Change> changes;
};
struct Line { bool loop; std::span<const Segment> segments; };
struct Effect { int priority,group; std::span<const Line> lines; };

namespace fx {
constexpr int times[]={1,4,6,8,10,14,18,24,36,64,100,160,240,340,600,1200};
constexpr int maxima[]={255,7,63,15,63,15,0};
struct Envelope {
    int phase=0,elapsed=0,duration=1,from=0,to=0,age=0,initial=0;
    bool hasInitial=false;
    void enter(const Modulation& m,int start,unsigned& random){
        elapsed=0;from=to=start;
        if(phase<2){
            auto ramp=phase==0?m.first:m.second;
            duration=times[ramp.time];
            // El controlador conserva la mitad alta del producto de 16 bits.
            to=(maxima[m.target]*ramp.value*0x1111)>>16;
        }else if(phase==2){
            duration=times[m.hold];
            if(m.randomHold){
                random=(random>>1)^((random&1)?0xb8u:0u);
                duration=1+int(random*unsigned(duration)/256);
            }
        }else{duration=times[m.release];to=0;}
    }
    bool advance(const Modulation& m,int& value,unsigned& random,bool& trigger){
        if(!m.enabled)return false;
        ++age;
        ++elapsed;
        if(phase!=2)value=from+(to-from)*elapsed/duration;
        if(elapsed==duration){
            if(++phase==4){
                if(!m.repeat)return true;
                phase=0;
                trigger|=m.retrigger;
            }
            enter(m,phase==0&&hasInitial?initial:value,random);
        }
        return m.limit&&age>=m.limit;
    }
};
struct Channel {
    const Line* line=nullptr;
    size_t segment=0,change=0;
    Envelope envelope[2];
    int values[7]{};
    Oscillator mod,carrier;
    float amp=0,decay=1,sustain=0,last=0,previous=0;
    int age=0,attack=1,delay=0;
    bool pending=true,started=false;
    const Segment& patch()const{return line->segments[segment];}
    void tune(bool trigger){
        auto& p=patch();
        int fnum=(p.high&3)*256+values[0];
        double hz=std::ldexp(fnum*49716.,((p.high>>2)&7)-20);
        auto adjust=[&](Oscillator& oscillator,Operator op,int volume,int factor){
            double phase=oscillator.phase;
            op.level=63-values[volume];op.characteristics=values[factor];
            oscillator=Oscillator(op,hz);
            if(!trigger)oscillator.phase=phase;
        };
        adjust(carrier,p.patch.carrier,2,3);
        adjust(mod,p.patch.modulator,4,5);
        if(trigger){
            auto& op=p.patch.carrier;
            age=0;previous=last=0;amp=1;
            int ar=op.attackDecay>>4,dr=op.attackDecay&15;
            attack=ar==15?0:int(sampleRate*(.001+.001*std::exp2((15-ar)*.65)));
            // Caída media del operador. Cada 32 niveles se divide por dos
            // la amplitud. El bloque y KSR ajustan la velocidad de caída.
            int block=(p.high>>2)&7;
            int ksr=(2*block+(fnum>>9))>>((op.characteristics&16)?0:2);
            constexpr double unit=49716.*std::numbers::ln2/32/8192;
            double slope=dr?std::ldexp(unit,std::min(15,dr+(ksr>>2)))*(1+.25*(ksr&3)):0.;
            decay=float(std::exp(-slope/sampleRate));
            sustain=(op.characteristics&32)?float(std::exp2(-(op.sustainRelease>>4)/2.)):0;
        }
    }
    void begin(unsigned& random){
        auto& p=patch();
        if(!change){
            values[0]=p.low;values[1]=(p.patch.feedback>>1)&7;
            values[2]=63-(p.patch.carrier.level&63);values[3]=p.patch.carrier.characteristics&15;
            values[4]=63-(p.patch.modulator.level&63);values[5]=p.patch.modulator.characteristics&15;
            values[6]=0;
        }
        for(int i=0;i<2;++i){
            auto& m=p.changes[change].controls[i];
            envelope[i]={};
            if(!m.enabled)continue;
            int base[]={p.low,p.patch.feedback,p.patch.carrier.level,p.patch.carrier.characteristics,
                        p.patch.modulator.level,p.patch.modulator.characteristics,0};
            auto& e=envelope[i];
            int raw=base[m.target];
            e.hasInitial=raw!=0;
            if(raw){
                if(m.target==2||m.target==4)e.initial=63-(raw&63);
                else if(m.target==1)e.initial=(raw>>1)&7;
                else e.initial=raw&maxima[m.target];
            }
            e.enter(m,raw?e.initial:values[m.target],random);
        }
        tune(true);
    }
    void tick(unsigned& random){
        // Una actualización de efectos separa la lectura de órdenes del último
        // paso de modulación. El fin de voz también se procesa en esa lectura.
        if(pending){
            if(started&&++change==patch().changes.size()){
                change=0;
                if(++segment==line->segments.size()){
                    if(!line->loop){line=nullptr;return;}
                    segment=0;
                }
            }
            pending=false;started=true;
            begin(random);
            return;
        }
        bool trigger=false;
        for(int i=0;i<2;++i){
            auto& m=patch().changes[change].controls[i];
            if(m.enabled)pending|=envelope[i].advance(m,values[m.target],random,trigger);
        }
        tune(trigger);
    }
    float sample(){
        if(delay){--delay;return 0;}
        float gain=age<attack?float(age)/attack:sustain+(1-sustain)*amp;
        if(age>=attack)amp*=decay;
        if(age<sampleRate*10)++age;
        // 4.096 unidades de modulación sobre las 1.024 fases de un ciclo.
        // La realimentación combina las dos muestras anteriores.
        constexpr double phaseScale=4*tau;
        float current=mod.next(values[1]?(last+previous)*std::ldexp(phaseScale,values[1]-9):0.);
        previous=last;
        last=current;
        float s=(patch().patch.feedback&1)?.5f*(last+carrier.next()):carrier.next(last*phaseScale);
        // En las tres señales de la cocina el pico RMS quedaba entre 2,5
        // y 3 dB por encima de la salida de referencia. Reducir a la mitad
        // la potencia de los efectos sin cambiar la mezcla de la música.
        constexpr float channelGain=.25f/std::numbers::sqrt2_v<float>;
        return channelGain*gain*s;
    }
};
struct Group {
    const Effect* effect=nullptr;
    Channel channels[3];
    void start(const Effect& e){
        effect=&e;
        for(size_t i=0;i<3;++i){
            auto& c=channels[i];c={};
            if(i<e.lines.size()){
                c.line=&e.lines[i];
                // AD 10 muestra dos ataques separados 192 muestras a 48 kHz
                // en ambos sentidos del cable. La orden del grupo es única.
                c.delay=int(i)*((sampleRate*4+500)/1000);
            }
        }
    }
    void tick(unsigned& random){
        bool any=false;
        for(auto& c:channels)if(c.line){c.tick(random);any|=c.line!=nullptr;}
        if(!any)effect=nullptr;
    }
    float sample(){
        if(!effect)return 0;
        float sum=0;
        for(auto& c:channels)if(c.line&&c.started)sum+=c.sample();
        return sum;
    }
};
}
class Effects {
    std::array<fx::Group,3> groups{};
    // El generador de las pausas aleatorias se comparte entre las voces.
    unsigned random=1;
    unsigned clock=0;
public:
    bool play(const Effect& e){
        auto& g=groups.at(e.group);
        if(g.effect&&g.effect->priority>e.priority)return false;
        g.start(e);return true;
    }
    void stop(const Effect& e){
        auto& g=groups.at(e.group);
        if(g.effect==&e)g.effect=nullptr;
    }
    bool playing(const Effect& e)const{return groups.at(e.group).effect==&e;}
    bool active()const{
        for(auto& g:groups)if(g.effect)return true;
        return false;
    }
    float sample(){
        float mix=0;
        for(auto& g:groups)mix+=g.sample();
        // El divisor de cuatro interrupciones pertenece al controlador.
        // Sustituir un efecto no reinicia la fase de los demás canales.
        clock+=1193182;
        constexpr unsigned period=sampleRate*2521u*4u;
        if(clock>=period){
            clock-=period;
            for(auto& g:groups)if(g.effect)g.tick(random);
        }
        return mix;
    }
    void render(Synth& music,std::span<float> block){
        // Una partitura AD ocupa el controlador. Descartar las órdenes de
        // efecto durante la música evita reproducirlas tarde al terminar.
        if(music.playing()){
            for(auto& g:groups)g.effect=nullptr;
            music.render(block);
            return;
        }
        for(auto& value:block)value=std::clamp(music.sample()+sample(),-1.f,1.f);
    }
};
}
