#pragma once
#include "game/rooms/isla.hpp"
#include "engine/audio/effects.hpp"

namespace lookout::estate {
// Sala 53. Los ruidos (LS 208) continúan aunque LS 210 o LS 219 oculten al actor 12.
struct OfficeEffects {
    bool running=false,noisy=false,special=false;
    int pose=0,ticks=0,sound=0;
    Point pos{};
    int gap=0,age=0,soundTicks=0;
    int panWait=0;
    // LS 220 se comparte entre los dos robos. El reloj avanza a 60 Hz.
    bool pan(int elapsed,int target,int& camera,audio::Effects& effects){
        if(elapsed==1)panWait=0;
        if(elapsed<=60)return false;
        if(elapsed==61)start();
        if(camera!=target){
            camera+=std::clamp(target-camera,-3,3);
            return false;
        }
        if(++panWait==60)stop(effects);
        return panWait>=120;
    }
    bool resume=false;
    unsigned seed=53207;
    struct Noise {int id;const audio::Effect* effect;};
    static constexpr Noise noises[]={
        {24,&sounds::effect0024},{25,&sounds::effect0025},{13,&sounds::effect0013},
        {8,&sounds::effect0008},{33,&sounds::effect0033},{34,&sounds::effect0034},
        {11,&sounds::effect0011},{26,&sounds::effect0026},{27,&sounds::effect0027}
    };
    const audio::Effect* playing=nullptr;
    int random(int limit){
        seed=seed*1664525u+1013904223u;
        return int((seed>>8)%unsigned(limit+1));
    }
    void hide(){
        running=special=resume=false;
        pose=ticks=age=gap=0;
    }
    void start(){
        hide();
        running=noisy=true;
    }
    void stop(audio::Effects& effects,bool skip=false){
        hide();
        noisy=false;
        sound=soundTicks=0;
        playing=nullptr;
        if(skip){
            for(auto noise:noises)effects.stop(*noise.effect);
            return;
        }
        effects.stop(sounds::effect0027);
        effects.stop(sounds::effect0011);
        effects.stop(sounds::effect0026);
    }
    void burst(int action,int camera){
        resume=running||resume;
        running=false;
        special=true;
        pose=action;
        age=0;
        ticks=20+random(20);
        gap=60;
        pos={camera+120+random(80),201-(101+random(40))};
    }
    void play(Noise noise,audio::Effects& effects){
        sound=noise.id;
        playing=noise.effect;
        effects.play(*playing);
    }
    void stepSound(audio::Effects& effects){
        if(soundTicks>0&&--soundTicks)return;
        if(sound==11){
            // LS 208: tras el silbido transcurren 30 pasos antes del golpe.
            play(noises[5],effects);
            return;
        }
        if(playing){
            if(sound==26||sound==27)effects.stop(*playing);
            else if(effects.playing(*playing))return;
            playing=nullptr;
            sound=0;
            soundTicks=random(20);
            if(soundTicks)return;
        }
        play(noises[random(8)],effects);
        if(sound==11)soundTicks=30;
        else if(sound==26||sound==27)soundTicks=30+random(30);
    }
    void step(int camera,audio::Effects& effects){
        if(noisy)stepSound(effects);
        if(!running&&!special)return;
        if(ticks>0&&--ticks){++age;return;}
        if(pose){
            pose=0;
            ticks=gap;
            return;
        }
        if(special){
            special=false;
            if(!resume)return;
            start();
        }
        // LS 207. La posición Y original es 201 menos la elevación del traje.
        pose=6+random(8);
        age=0;
        ticks=20+random(20);
        gap=30+random(30);
        pos={std::max(160,camera+80+random(160)),201-(111+random(80))};
    }
    void draw(Screen& screen)const{
        if(!pose)return;
        Actor mark{foyer::burst,pos,Front,{},age*5/3,pose};
        // LS 207 y 219 comparten el traje 89 del actor 12.
        mark.renderMode4(screen,{{1,3},{9,3},{4,5},{12,5}},0,255,0);
    }
};
}
