#pragma once
#include "game/rooms/isla.hpp"
#include "engine/audio/effects.hpp"

namespace lookout::departure {
// LS 201/202 del calabozo y LS 200/202/205 de la bodega.
struct ShipSounds {
    Location room=Location::Cliff;
    unsigned seed=750205;
    int wait=10,snores=0,peak=0;
    enum Breath {Waiting,Inhale,Hold,Exhale};
    Breath breath=Waiting;
    std::array<bool,3> birds{};
    int hit=0,word=0,ink=9;
    Point offset{};
    const audio::Effect* tool=nullptr;
    int roll(int count){
        seed=1664525u*seed+1013904223u;
        return int((seed>>8)%unsigned(count));
    }
    void guard(bool speech,audio::Effects& effects){
        if(wait){--wait;return;}
        switch(breath){
        case Waiting:
            if(speech)return;
            peak=3+roll(7);
            effects.stop(sounds::effect0052);
            effects.play(sounds::effect0051);
            breath=Inhale;
            [[fallthrough]];
        case Inhale:
            if(snores<peak){++snores;return;}
            effects.stop(sounds::effect0051);
            breath=Hold;wait=9;return;
        case Hold:
            effects.play(sounds::effect0052);
            breath=Exhale;
            [[fallthrough]];
        case Exhale:
            if(--snores==0){breath=Waiting;wait=40;}
        }
    }
    void hammer(audio::Effects& effects){
        // El sorteo de LS 205 alcanza 1..3. La rama 4 (57) queda fuera del rango.
        constexpr const audio::Effect* tools[]={&sounds::effect0054,&sounds::effect0055,&sounds::effect0056};
        constexpr int colors[]={9,3,11,15};
        if(!hit){
            if(tool)effects.stop(*tool);
            tool=tools[roll(3)];
            effects.play(*tool);
        }
        hit=1-hit;
        offset={roll(41)-20,roll(21)-10};
        ink=colors[roll(4)];word=roll(5);
    }
    void step(Location where,bool speech,bool working,audio::Effects& effects,bool suspended=false){
        if(where!=room){
            if(room==Location::Brig){
                effects.stop(sounds::effect0051);
                effects.stop(sounds::effect0052);
            }
            if(room==Location::Hull)effects.stop(sounds::effect0058);
            room=where;wait=10;snores=peak=0;breath=Waiting;birds.fill(false);
        }
        if(tool&&(where!=Location::Hull||!working)){
            effects.stop(*tool);tool=nullptr;hit=0;wait=10;
        }
        if(where==Location::Brig)guard(speech,effects);
        if(where!=Location::Hull)return;
        if(working||suspended){
            birds.fill(false);wait=10;
            effects.stop(sounds::effect0058);
            if(working)hammer(effects);
            return;
        }
        if(wait){--wait;return;}
        int bird=roll(3);
        bool raised=roll(2)!=0;
        if(raised&&!birds[bird]&&bird!=0)effects.play(sounds::effect0058);
        birds[bird]=raised;
    }
};
}
