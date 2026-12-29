#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <limits>
#include <numbers>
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
        case 2:return std::abs(s)*level;
        case 3:{
            // OPL: en cada semiciclo suena el primer cuarto rectificado.
            // Aplicar la selección de cuadrante también a la modulación.
            double angle=std::fmod(phase+pm,tau/2);
            if(angle<0)angle+=tau/2;
            return angle<tau/4?std::abs(s)*level:0;
        }
        default:return s*level;
        }
    }
};
// Envolvente del operador. Cada 32 niveles se reduce la amplitud a la mitad.
struct OperatorEnvelope {
    int attack=0,hold=0;
    float decay=0,release=0,sustain=0;
    bool fixed=false;
    void play(Operator op,int pitch){
        int ar=op.attackDecay>>4,sl=op.sustainRelease>>4;
        int ksr=(pitch>>9)>>((op.characteristics&16)?0:2);
        auto rate=[&](int nibble){
            constexpr double unit=49716.*std::numbers::ln2/32/8192;
            if(!nibble)return 0.f;
            return float(std::ldexp(unit,std::min(15,nibble+(ksr>>2)))*(1+.25*(ksr&3))/sampleRate);
        };
        attack=ar==15?0:int(sampleRate*(.002+.001*std::exp2((15-ar)*.65)));
        decay=rate(op.attackDecay&15);
        release=rate(op.sustainRelease&15);
        fixed=(op.characteristics&32)!=0;
        sustain=float(std::exp2(-(sl==15?31:sl)/2.));
        hold=std::numeric_limits<int>::max();
        if(!sl)hold=0;
        else if(decay>0)hold=int(std::ceil(-std::log(sustain)/decay));
    }
    float at(int age,int off)const{
        int pressed=std::min(age,off);
        float value;
        if(pressed<attack)value=float(pressed)/attack;
        else if(pressed-attack<hold)value=std::exp(-decay*(pressed-attack));
        else if(fixed)value=sustain;
        else value=sustain*std::exp(-release*(pressed-attack-hold));
        return age>off?value*std::exp(-release*(age-off)):value;
    }
};

struct Voice {
    Oscillator mod,carrier;
    OperatorEnvelope modulation,volume;
    int age=0,releaseAt=0,tail=0;
    static constexpr int maxTail=4*sampleRate;
    bool additive=false;
    int feedback=0;
    float previous=0,last=0;
    void play(Note n,const Instrument& patch,int samples){
        const int pitch=n.pitch();
        double hz=std::ldexp((pitch&1023)*49716.,(pitch>>10)-20);
        mod=Oscillator(patch.modulator,hz);
        carrier=Oscillator(patch.carrier,hz);
        // Atenuación por registro de frecuencia y bloque, en pasos de 3/16 dB.
        constexpr int rates[]={0,2,1,4};
        constexpr int curve[]={0,24,32,37,40,43,45,47,48,50,51,52,53,54,55,56};
        int ksl=std::max(0,curve[(pitch>>6)&15]-8*(7-(pitch>>10)));
        auto adjust=[&](Oscillator& tone,Operator op){
            tone.level*=float(std::exp2(-ksl*rates[(op.level>>6)&3]/32.));
        };
        adjust(mod,patch.modulator);
        adjust(carrier,patch.carrier);
        modulation.play(patch.modulator,pitch);
        volume.play(patch.carrier,pitch);
        age=0;
        releaseAt=samples;
        additive=patch.feedback&1;
        feedback=(patch.feedback>>1)&7;
        previous=last=0;
        // Liberar al caer más de 80 dB. El límite cubre la caída más
        // lenta del banco y acota la búsqueda al restaurar una partida.
        auto rate=additive?std::min(modulation.release,volume.release):volume.release;
        tail=rate>0?int(std::min(double(maxTail),std::ceil(9.25/rate))):maxTail;
    }
    bool active()const{return age<releaseAt+tail;}
    float sample(){
        if(!active())return 0;
        double bias=feedback?(last+previous)*std::ldexp(4*tau,feedback-9):0.;
        float m=mod.next(bias)*modulation.at(age,releaseAt);
        previous=last;
        last=m;
        float s=carrier.next(additive?0:m*4*tau)*volume.at(age,releaseAt);
        ++age;
        constexpr float gain=.25f/std::numbers::sqrt2_v<float>;
        return gain*(additive?m+s:s);
    }
};
class Synth {
    const Score* source=nullptr;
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
        source=score=music;
        position=cursor=0;
        voices={};
        if(!score)return;
        base=Score::lead;
        if(score->loop&&offset>Voice::maxTail){
            // Incluye las voces que todavía pueden sonar de la vuelta anterior.
            auto pulse=score->pulses(offset-Voice::maxTail);
            if(pulse>base)base+=(pulse-base)/score->period*score->period;
        }
        schedule();
        if(offset<=0)return;
        // Solo la última pulsación de cada ranura puede seguir sonando.
        // Avanzar sus operadores reproduce también el historial de realimentación.
        std::array<long long,9> pressed{};
        while(score&&next<offset){
            if(cursor<score->notes.size())pressed[score->notes[cursor].slot]=next;
            event();
        }
        for(size_t i=0;i<voices.size();++i){
            auto& v=voices[i];
            auto elapsed=offset-pressed[i];
            if(elapsed>=v.releaseAt+v.tail)v={};
            else while(v.age<elapsed)v.sample();
        }
        position=offset;
    }
    bool hasVoices()const{
        for(auto& voice:voices)if(voice.active())return true;
        return false;
    }
    void transition(const Score* music,long long offset=0,int queued=0){
        // Al cambiar de sala se elimina la cola de SDL. Las voces se sueltan
        // desde la última muestra consumida, no desde el final de ese búfer.
        if(queued>0&&source)start(source,std::max(0LL,position-queued));
        auto old=voices;
        start(music,offset);
        for(size_t i=0;i<voices.size();++i)if(!voices[i].active()&&old[i].active()){
            voices[i]=old[i];
            voices[i].releaseAt=std::min(voices[i].age,voices[i].releaseAt);
        }
    }
    float sample(){
        while(score&&next<=position)event();
        ++position;
        float mix=0;
        for(auto& voice:voices)if(voice.active())mix+=voice.sample();
        return std::clamp(mix,-1.f,1.f);
    }
    void render(std::span<float> out){for(float& v:out)v=sample();}
};
}
