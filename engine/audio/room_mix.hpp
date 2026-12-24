#pragma once
#include "engine/audio/effects.hpp"
#include "engine/audio/tavern_track.hpp"

namespace isla::audio {
class TavernMix {
    // Solo hay fundido al pulsar HD. Al comenzar una pista o restaurar una
    // partida se entra directamente en la versión elegida.
    static constexpr int fade=sampleRate/20;
    int amount=-1;
public:
    void reset(){amount=-1;}
    void render(Synth& synth,Effects& effects,std::span<float> stereo,
                const TavernTrack& band,bool enabled){
        const auto count=stereo.size()/2;
        const bool bar=band.score&&synth.current()==band.score;
        if(amount<0)amount=bar&&enabled?fade:0;
        if(!bar||(!enabled&&!amount)){
            amount=0;
            effects.render(synth,stereo.first(count));
            for(size_t i=count;i-->0;){
                float value=stereo[i];
                stereo[2*i]=stereo[2*i+1]=value;
            }
            return;
        }
        // El sintetizador sigue avanzando, incluso al escuchar solo la
        // grabación. Así la vuelta a clásico recupera las voces en su sitio.
        effects.discardDuringScore();
        auto elapsed=synth.elapsed()-band.score->at(Score::lead);
        const auto frames=band.pcm.size()/2;
        size_t frame=elapsed>0?size_t(elapsed%frames):0;
        for(size_t i=0;i<count;++i,++elapsed){
            const float mono=synth.sample();
            amount=std::clamp(amount+(enabled?1:-1),0,fade);
            const float wet=float(amount)/fade;
            // Solo la primera entrada parte del silencio. Las repeticiones
            // ya llevan la cola de la última nota sobre el primer compás.
            const float attack=std::clamp(float(elapsed)/220.f,0.f,1.f);
            const float gain=wet*attack/32768.f;
            const float dry=mono*(1.f-wet);
            stereo[2*i]=dry+gain*band.pcm[2*frame];
            stereo[2*i+1]=dry+gain*band.pcm[2*frame+1];
            if(elapsed>=0&&++frame==frames)frame=0;
        }
    }
};
}
