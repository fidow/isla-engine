#pragma once
#include "engine/audio/effects.hpp"

namespace isla::audio {
// Mezcla de los ocho canales de AD 101. No genera notas ni modifica la
// partitura. Consume una sola muestra del sintetizador por par de salida.
class TavernMix {
    struct Filter {
        float dc=0;
        float highPass(float x){
            dc+=.0023f*(x-dc); // 16 Hz a 44100 muestras/s.
            return x-dc;
        }
    };
    Filter left,right;
    float treble=0,reflection=0;
    std::array<float,4096> history{};
    size_t cursor=0;
    int amount=0;
    static constexpr int fade=sampleRate/25;
    float tap(size_t delay)const{return history[(cursor-delay)&(history.size()-1)];}
    static float limit(float value){return value/(1.f+std::abs(value));}
public:
    bool fading()const{return amount!=0;}
    void reset(){*this={};}
    void render(Synth& synth,Effects& effects,std::span<float> stereo,bool enabled){
        // El resto de salas suenan como en la salida mono. Expandir desde el
        // final permite usar el mismo búfer sin pisar las muestras siguientes.
        const auto count=stereo.size()/2;
        if(!synth.playing()||(!enabled&&!amount)){
            effects.render(synth,stereo.first(count));
            for(size_t i=count;i-->0;){
                float value=stereo[i];
                stereo[2*i]=stereo[2*i+1]=value;
            }
            return;
        }
        effects.discardDuringScore();
        constexpr float gain[]={1.06f,.94f,.94f,1.10f,1.25f,.96f,.86f,1.03f};
        constexpr float pan[]={.03f,0.f,-.29f,.33f,-.21f,0.f,.18f,.24f};
        for(size_t i=0;i<count;++i){
            std::array<float,8> channels{};
            float original=synth.sample(channels);
            // Atenuar solo el extremo agudo del canal de percusión.
            treble+=.60f*(channels[6]-treble);
            channels[6]=treble;
            float mid=0,side=0;
            for(size_t c=0;c<channels.size();++c){
                float signal=gain[c]*channels[c];
                mid+=signal;
                side+=signal*pan[c];
            }
            // Reflexiones cortas y amortiguadas de la propia mezcla, sin
            // realimentación. El bajo y el pulso se mantienen centrados.
            reflection+=.31f*(mid-reflection);
            history[cursor]=reflection;
            float l=left.highPass(mid-side+.095f*tap(569)+.059f*tap(1471)+.031f*tap(2677));
            float r=right.highPass(mid+side+.095f*tap(797)+.059f*tap(1297)+.031f*tap(3067));
            cursor=(cursor+1)&(history.size()-1);
            amount=std::clamp(amount+(enabled?1:-1),0,fade);
            float wet=float(amount)/fade;
            stereo[2*i]=original+wet*(limit(l)-original);
            stereo[2*i+1]=original+wet*(limit(r)-original);
        }
    }
};
}
