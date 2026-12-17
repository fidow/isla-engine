#pragma once
#include "engine/animation/actor.hpp"

namespace lookout {
// SC 10. Dos cesiones de seis unidades y tres esperas de quince a 60 Hz.
// Redondear el tiempo acumulado evita sumar medio fotograma en cada espera.
struct Handover {
    static constexpr int turn=6,transfer=14,release=21,end=29;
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
