#pragma once
#include "engine/core/random.hpp"
#include "engine/core/script_clock.hpp"
#include "game/rooms/isla.hpp"
#include "engine/audio/effects.hpp"

namespace lookout::departure {
// LS 201/202 del calabozo y LS 200/202/205 de la bodega.
struct ShipSounds {
    Location room=Location::Cliff;
    using Clock=isla::ScriptClock;
    static constexpr int cycle=Clock::cycles(1),initial=Clock::delay(30);
    isla::ScriptRandom roll;
    int wait=initial,snores=0,peak=0,elapsed=0;
    enum Breath {Waiting,Inhale,Hold,Exhale};
    Breath breath=Waiting;
    std::array<bool,3> birds{};
    int hit=0,word=0,ink=9;
    Point offset{};
    const audio::Effect* tool=nullptr;
    // LS 201 y 203 se ejecutan mientras LS 202 se suspende por las herramientas.
    int animal(int row)const{
        constexpr int sequence[]={0,1,2,1};
        int frame=elapsed/cycle-row;
        return frame<0?0:785+3*row+sequence[(frame/2)%4];
    }
    int pigPoseAge()const{
        constexpr int start=Clock::delay(60);
        return (elapsed%(start+Clock::cycles(16))-start);
    }
    void guard(bool speech,audio::Effects& effects){
        if(wait){--wait;return;}
        switch(breath){
        case Waiting:
            if(speech){wait=cycle-1;return;}
            peak=3+roll(7);
            effects.stop(sounds::effect0052);
            effects.play(sounds::effect0051);
            breath=Inhale;
            [[fallthrough]];
        case Inhale:
            if(snores<peak){++snores;wait=cycle-1;return;}
            effects.stop(sounds::effect0051);
            breath=Hold;wait=initial-1;return;
        case Hold:
            effects.play(sounds::effect0052);
            breath=Exhale;
            [[fallthrough]];
        case Exhale:
            wait=cycle-1;
            if(--snores==0){breath=Waiting;wait+=Clock::delay(120);}
        }
    }
    void hammer(audio::Effects& effects){
        // El sorteo de LS 205 alcanza 1..3. La rama 4 (57) queda fuera del rango.
        constexpr const audio::Effect* tools[]={&sounds::effect0054,&sounds::effect0055,&sounds::effect0056};
        constexpr int colors[]={9,3,11,15};
        if(tool&&++hit%cycle)return;
        auto choose=[&](){
            tool=tools[roll(3)];
            effects.play(*tool);
        };
        // Al iniciar LS 205, la primera orden se ejecuta dentro de LS 200.
        // Después, el planificador reanuda el rótulo antes del nuevo golpe.
        if(!tool)choose();
        offset={roll(41)-20,roll(21)-10};
        ink=colors[roll(4)];word=roll(5);
        if(hit==2*cycle){
            hit=0;
            effects.stop(*tool);
            choose();
        }
    }
    void step(Location where,bool speech,bool working,audio::Effects& effects,bool suspended=false){
        if(where!=room){
            if(room==Location::Brig){
                effects.stop(sounds::effect0051);
                effects.stop(sounds::effect0052);
            }
            if(room==Location::Hull)effects.stop(sounds::effect0058);
            room=where;wait=initial;snores=peak=elapsed=0;breath=Waiting;birds.fill(false);
        }else if(where==Location::Hull)++elapsed;
        if(tool&&(where!=Location::Hull||!working)){
            effects.stop(*tool);tool=nullptr;hit=0;wait=initial;
        }
        if(where==Location::Brig)guard(speech,effects);
        if(where!=Location::Hull)return;
        if(working||suspended){
            birds.fill(false);wait=initial;
            effects.stop(sounds::effect0058);
            if(working)hammer(effects);
            return;
        }
        if(wait){--wait;return;}
        wait=cycle-1;
        int bird=roll(3);
        bool raised=roll(2)!=0;
        if(raised&&!birds[bird]&&bird!=0)effects.play(sounds::effect0058);
        birds[bird]=raised;
    }
};
}
