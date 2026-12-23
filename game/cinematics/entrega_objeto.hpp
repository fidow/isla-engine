#pragma once
#include "engine/animation/actor.hpp"
#include "engine/core/script_clock.hpp"

namespace lookout {
// SC 10. Cada delay(15) se reanuda en el tercer ciclo de seis unidades.
struct Handover {
    static constexpr int turn=isla::ScriptClock::cycles(2);
    static constexpr int pause=isla::ScriptClock::delay(15);
    static constexpr int transfer=turn+pause,release=transfer+pause,end=release+pause;
    int tick=0,gesture=10;
    Direction giver=Right,receiver=Left;
    void start(Point from,Point to,int pose=0){
        tick=0;
        gesture=pose?pose:10;
        giver=from.x<to.x?Right:Left;
        receiver=giver==Right?Left:Right;
    }
    int giverPose()const{return tick>=turn&&tick<release?gesture:3;}
    int receiverPose()const{return tick>=transfer&&tick<end?gesture:3;}
    int giverAge()const{return tick-(tick>=release?release:tick>=turn?turn:0);}
    int receiverAge()const{return tick-(tick>=transfer?transfer:0);}
    bool step(){
        if(tick>=end)return false;
        return ++tick==transfer;
    }
};
}
