#pragma once
#include "engine/audio/effects.hpp"
#include <SDL3/SDL.h>
namespace isla::audio {
class Output {
    SDL_AudioStream* stream=nullptr;
    const Score* current=nullptr;
    Synth synth;
    Effects* session=nullptr;
    bool running=false,silent=false;
public:
    // Mantener la posición de las notas del juego mientras suena la presentación.
    struct Playback {
        Synth synth;
        const Score* track=nullptr;
        Effects* session=nullptr;
    };
    void exchange(Playback& saved){
        if(stream)SDL_ClearAudioStream(stream);
        std::swap(current,saved.track);
        std::swap(session,saved.session);
        std::swap(synth,saved.synth);
    }
    bool available()const{return stream!=nullptr;}
    bool playing()const{return running&&synth.playing();}
    bool open(){
        if(!SDL_InitSubSystem(SDL_INIT_AUDIO))return false;
        SDL_AudioSpec spec{SDL_AUDIO_F32,1,sampleRate};
        stream=SDL_OpenAudioDeviceStream(SDL_AUDIO_DEVICE_DEFAULT_PLAYBACK,&spec,nullptr,nullptr);
        return stream!=nullptr;
    }
    ~Output(){if(stream)SDL_DestroyAudioStream(stream);}
    void update(const Score* track,Effects& effects,bool pause,bool muted,long long offset=-1){
        if(!stream)return;
        if(session!=&effects||current!=track||(silent&&!muted&&offset>=0)){
            bool transition=session==&effects&&current&&current!=track&&running&&!silent&&!muted&&!pause;
            int queued=transition?SDL_GetAudioStreamQueued(stream):0;
            SDL_ClearAudioStream(stream);
            if(transition)synth.transition(track,offset,queued/int(sizeof(float)));
            else synth.start(track,offset);
            session=&effects;
            current=track;
        }
        if(muted!=silent){
            silent=muted;
            SDL_ClearAudioStream(stream);
            if(muted&&!track)synth.start(nullptr);
        }
        if(muted&&!pause){
            // Descartar avisos puntuales sin reanudarlos al quitar el silencio.
            effects={};
        }
        auto idle=[&](){return !track&&!effects.active()&&!synth.hasVoices();};
        if(pause||muted||(idle()&&SDL_GetAudioStreamQueued(stream)==0)){
            if(running)SDL_PauseAudioStreamDevice(stream);
            running=false;
            return;
        }
        std::array<float,512> block;
        int available=SDL_GetAudioStreamQueued(stream);
        for(int i=0;i<8&&available>=0&&available<sampleRate*int(sizeof(float))/12;++i){
            if(idle())break;
            effects.render(synth,block);
            if(!SDL_PutAudioStreamData(stream,block.data(),sizeof(block)))break;
            available+=sizeof(block);
        }
        if(!running)running=SDL_ResumeAudioStreamDevice(stream);
    }
};
}
