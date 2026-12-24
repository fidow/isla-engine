#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <cstddef>
#include <span>

namespace isla::audio {
struct Operator {int characteristics,level,attackDecay,sustainRelease,wave;};
struct Instrument {int feedback; Operator modulator,carrier;};
constexpr int sampleRate=44100;
struct Note {
    int start,duration,channel,key,slot;
    // Registros A0 y B0 del controlador AdLib. El tono mínimo es 31.
    constexpr int pitch()const{
        constexpr int tones[]={512,542,575,609,645,683,724,768,814,862,912,967};
        const int n=std::max(0,key-31);
        return tones[n%12]|(((n/12)&7)<<10);
    }
};
struct Score {
    int tempo,period;
    bool loop;
    std::span<const Instrument> patches;
    std::span<const Note> notes;
    static constexpr int rate=sampleRate,lead=40;
    // Se redondea una vez por evento absoluto. El bucle no reinicia ni el
    // divisor de la interrupción ni la fase fraccionaria del tempo.
    constexpr long long at(long long pulse)const{
        auto irq=(pulse*256+tempo-1)/tempo;
        return (irq*2521*rate+1193181)/1193182;
    }
    constexpr long long pulses(long long samples)const{
        auto irq=samples*1193182/(2521*rate);
        return irq*tempo/256;
    }
    int length=int(at(lead+period));
};
constexpr double tau=6.283185307179586;
inline double multiple(int code){
    constexpr double factors[]={.5,1,2,3,4,5,6,7,8,9,10,10,12,12,15,15};
    return factors[code&15];
}
struct Oscillator {
    double phase=0,delta=0;
    float level=0;
    int wave=0;
    Oscillator()=default;
    Oscillator(Operator op,double frequency):
        delta(tau*frequency*multiple(op.characteristics)/sampleRate),
        level(float(std::exp2(-(op.level&63)/8.0))),wave(op.wave&3){}
    float next(double pm=0){
        phase+=delta;
        if(phase>=tau)phase=std::fmod(phase,tau);
        float s=float(std::sin(phase+pm));
        switch(wave){
        case 1:return std::max(0.f,s)*level;
        case 2:return (std::abs(s)-.63662f)*level;
        case 3:return s>0?(s-.63662f)*level:0;
        default:return s*level;
        }
    }
};
// Síntesis propia de dos operadores. Los tiempos de envolvente son aproximados.
struct Voice {
    Oscillator mod,carrier;
    int channel=0;
    int age=0,releaseAt=0,attack=0,tail=0;
    float gain=0,sustain=0,decay=0,envelope=0;
    bool additive=false;
    void play(Note n,const Instrument& patch,int samples){
        channel=n.channel;
        const int pitch=n.pitch();
        double hz=std::ldexp((pitch&1023)*49716.,(pitch>>10)-20);
        mod=Oscillator(patch.modulator,hz);
        carrier=Oscillator(patch.carrier,hz);
        age=0;
        // El controlador AD escribe los niveles del instrumento tal cual,
        // sin aplicar el byte de velocidad de la exportación MIDI.
        gain=.20f;
        attack=int(sampleRate*(.002+.001*std::exp2((15-(patch.carrier.attackDecay>>4))*.65)));
        releaseAt=samples;
        tail=sampleRate*(18+12*(15-(patch.carrier.sustainRelease&15)))/1000;
        sustain=(patch.carrier.characteristics&32)?float(std::exp2(-(patch.carrier.sustainRelease>>4)/2.)):0;
        decay=float(std::exp(-std::exp2((patch.carrier.attackDecay&15)*.64)/sampleRate));
        additive=patch.feedback&1;
        envelope=1;
    }
    bool active()const{return age<releaseAt+tail;}
    float sample(){
        if(!active())return 0;
        if(age>=attack)envelope*=decay;
        const int pressed=std::min(age,releaseAt);
        float amp=pressed<attack?float(pressed)/attack:sustain+(1-sustain)*envelope;
        if(age>=releaseAt)amp*=float(releaseAt+tail-age)/tail;
        ++age;
        float m=mod.next();
        float s=additive?.5f*(m+carrier.next()):carrier.next(m*4.5f);
        return gain*amp*s;
    }
};
class Synth {
    const Score* score=nullptr;
    long long position=0,base=Score::lead,next=0;
    size_t cursor=0;
    std::array<Voice,9> voices{};
    void schedule(){
        next=score->at(base+(cursor<score->notes.size()?score->notes[cursor].start:score->period));
    }
    void event(){
        if(cursor==score->notes.size()){
            if(!score->loop){score=nullptr;return;}
            base+=score->period;
            cursor=0;
        }else{
            auto n=score->notes[cursor++];
            const auto off=score->at(base+n.start+n.duration);
            voices[n.slot].play(n,score->patches[n.channel],int(off-next));
        }
        schedule();
    }
public:
    bool playing()const{return score!=nullptr;}
    // Reconstruye las voces activas en una posición de la partitura sin
    // sintetizar cada muestra anterior al cargar una partida.
    void start(const Score* music,long long offset=0){
        score=music;
        position=cursor=0;
        voices={};
        if(!score)return;
        base=Score::lead;
        if(score->loop&&offset>sampleRate){
            // Incluye el final de la vuelta anterior si todavía puede sonar
            // alguna cola. Ninguna envolvente alcanza un segundo de caída.
            auto pulse=score->pulses(offset-sampleRate);
            if(pulse>base)base+=(pulse-base)/score->period*score->period;
        }
        schedule();
        if(offset<=0)return;
        auto advance=[&](int count){
            for(auto& v:voices)if(v.active()){
                int steps=std::min(count,v.releaseAt+v.tail-v.age);
                int decaySteps=std::clamp(v.age+steps-v.attack,0,steps);
                if(decaySteps)v.envelope*=float(std::pow(double(v.decay),decaySteps));
                for(auto* op:{&v.mod,&v.carrier})op->phase=std::fmod(op->phase+op->delta*steps,tau);
                v.age+=steps;
            }
        };
        long long from=next;
        while(score&&next<offset){
            advance(int(next-from));
            from=next;
            event();
        }
        if(offset>from)advance(int(std::min<long long>(offset-from,music->length+sampleRate)));
        position=offset;
    }
    // Separar las pistas al mezclarlas no vuelve a ejecutar los eventos ni
    // toca su reloj. La suma original sirve también durante el fundido.
    float sample(std::span<float> tracks={}){
        while(score&&next<=position)event();
        ++position;
        float mix=0;
        for(auto& voice:voices)if(voice.active()){
            float value=voice.sample();
            mix+=value;
            if(size_t(voice.channel)<tracks.size())tracks[voice.channel]+=value;
        }
        return mix/(1.f+std::abs(mix));
    }
    void render(std::span<float> out){for(float& v:out)v=sample();}
};
}
