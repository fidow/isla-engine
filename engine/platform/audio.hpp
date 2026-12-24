#pragma once
#include "engine/audio/effects.hpp"
#ifdef ISLA_HD
#include "engine/audio/room_mix.hpp"
#endif
#include <SDL3/SDL.h>
namespace isla::audio {
class Output {
    SDL_AudioStream* stream=nullptr;
    const Score* current=nullptr;
    Synth synth;
    Effects* session=nullptr;
    bool running=false,silent=false;
#ifdef ISLA_HD
    static constexpr int channels=2;
    TavernMix tavern;
    TavernTrack band;
    bool acoustic=false;
#else
    static constexpr int channels=1;
#endif
public:
#ifdef ISLA_HD
    void loadTavern(TavernTrack track){band=std::move(track);}
    void setTavernMix(bool enabled){acoustic=enabled;}
#endif
    // Mantener la posición de las notas del juego mientras suena la presentación.
    struct Playback {
        Synth synth;
        const Score* track=nullptr;
        Effects* session=nullptr;
#ifdef ISLA_HD
        TavernMix tavern;
#endif
    };
    void exchange(Playback& saved){
        if(stream)SDL_ClearAudioStream(stream);
        std::swap(current,saved.track);
        std::swap(session,saved.session);
        std::swap(synth,saved.synth);
#ifdef ISLA_HD
        std::swap(tavern,saved.tavern);
#endif
    }
    bool available()const{return stream!=nullptr;}
    bool playing()const{return running&&synth.playing();}
    bool open(){
        if(!SDL_InitSubSystem(SDL_INIT_AUDIO))return false;
        SDL_AudioSpec spec{SDL_AUDIO_F32,channels,sampleRate};
        stream=SDL_OpenAudioDeviceStream(SDL_AUDIO_DEVICE_DEFAULT_PLAYBACK,&spec,nullptr,nullptr);
        return stream!=nullptr;
    }
    ~Output(){if(stream)SDL_DestroyAudioStream(stream);}
    void update(const Score* track,Effects& effects,bool pause,bool muted,long long offset=-1){
        if(!stream)return;
        if(session!=&effects||current!=track||(silent&&!muted&&offset>=0)){
            session=&effects;
            SDL_ClearAudioStream(stream);
            synth.start(track,offset);
            current=track;
#ifdef ISLA_HD
            tavern.reset();
#endif
        }
        if(muted!=silent){silent=muted;SDL_ClearAudioStream(stream);}
        if(muted&&!pause){
            // Descartar avisos puntuales sin reanudarlos al quitar el silencio.
            effects={};
        }
        if(pause||muted||(!track&&!effects.active()&&SDL_GetAudioStreamQueued(stream)==0)){
            if(running)SDL_PauseAudioStreamDevice(stream);
            running=false;
            return;
        }
        std::array<float,512*channels> block;
        int available=SDL_GetAudioStreamQueued(stream);
        for(int i=0;i<8&&available>=0&&available<sampleRate*channels*int(sizeof(float))/12;++i){
            if(!track&&!effects.active())break;
#ifdef ISLA_HD
            tavern.render(synth,effects,block,band,acoustic);
#else
            effects.render(synth,block);
#endif
            if(!SDL_PutAudioStreamData(stream,block.data(),sizeof(block)))break;
            available+=sizeof(block);
        }
        if(!running)running=SDL_ResumeAudioStreamDevice(stream);
    }
};
}
