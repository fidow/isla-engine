#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <cstddef>
#include <span>

namespace isla::audio {
struct Operator {int characteristics,level,attackDecay,sustainRelease,wave;};
struct Instrument {int feedback; Operator modulator,carrier;};
struct Note {int start,duration,channel,key,velocity;};
struct Score {
    int rate,length;
    bool loop;
    std::span<const Instrument> patches;
    std::span<const Note> notes;
};
constexpr int sampleRate=44100;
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
    int age=0,releaseAt=0,attack=0,tail=0;
    float gain=0,sustain=0,decay=0,envelope=0;
    bool additive=false;
    void play(Note n,const Instrument& patch,int rate){
        double hz=440*std::exp2((n.key-69)/12.);
        mod=Oscillator(patch.modulator,hz);
        carrier=Oscillator(patch.carrier,hz);
        age=0;
        gain=.20f*std::sqrt(n.velocity/127.f);
        attack=int(sampleRate*(.002+.001*std::exp2((15-(patch.carrier.attackDecay>>4))*.65)));
        releaseAt=std::max(attack,n.duration*sampleRate/rate);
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
        float amp=age<attack?float(age)/attack:sustain+(1-sustain)*envelope;
        if(age>=releaseAt)amp*=float(releaseAt+tail-age)/tail;
        ++age;
        float m=mod.next();
        float s=additive?.5f*(m+carrier.next()):carrier.next(m*4.5f);
        return gain*amp*s;
    }
};
class Synth {
    const Score* score=nullptr;
    unsigned long long position=0;
    size_t cursor=0;
    std::array<Voice,24> voices{};
    void playNote(Note n){
        auto voice=std::min_element(voices.begin(),voices.end(),[](auto& a,auto& b){
            return a.releaseAt+a.tail-a.age<b.releaseAt+b.tail-b.age;
        });
        voice->play(n,score->patches[n.channel],score->rate);
    }
public:
    bool playing()const{return score!=nullptr;}
    // Reconstruye las voces activas en una posición de la partitura sin
    // sintetizar cada muestra anterior al cargar una partida.
    void start(const Score* music,int offset=0){
        score=music;
        position=cursor=0;
        voices={};
        if(!score||offset<=0)return;
        auto advance=[&](int count){
            for(auto& v:voices)if(v.active()){
                int steps=std::min(count,v.releaseAt+v.tail-v.age);
                int decaySteps=std::clamp(v.age+steps-v.attack,0,steps);
                if(decaySteps)v.envelope*=float(std::pow(double(v.decay),decaySteps));
                for(auto* op:{&v.mod,&v.carrier})op->phase=std::fmod(op->phase+op->delta*steps,tau);
                v.age+=steps;
            }
        };
        int from=0;
        while(cursor<score->notes.size()){
            auto n=score->notes[cursor];
            int when=int((1LL*n.start*sampleRate+score->rate-1)/score->rate);
            if(when>=offset)break;
            advance(when-from);
            from=when;
            playNote(n);
            ++cursor;
        }
        advance(offset-from);
        position=offset;
    }
    float sample(){
        if(score){
            auto tick=position*score->rate/sampleRate;
            if(tick>=unsigned(score->length)){
                if(score->loop){position=cursor=tick=0;}
                else score=nullptr;
            }
            while(score&&cursor<score->notes.size()&&unsigned(score->notes[cursor].start)<=tick){
                playNote(score->notes[cursor++]);
            }
            ++position;
        }
        float mix=0;
        for(auto& voice:voices)if(voice.active())mix+=voice.sample();
        return mix/(1.f+std::abs(mix));
    }
    void render(std::span<float> out){for(float& v:out)v=sample();}
};
}
