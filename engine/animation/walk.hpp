#pragma once
#include "engine/animation/actor.hpp"
#include "engine/navigation/stride.hpp"

namespace isla {
// Interpolación de tramos a escala fija. La ruta ya contiene los pasos entre zonas.
struct WalkCycle {
    Stride leg;
    int phase=0;

    static Direction turn(Direction facing,Point velocity){
        Direction target=velocity.x>0?Right:Left;
        if(3*std::abs(velocity.y)>std::abs(velocity.x))
            target=velocity.y>0?Front:Back;
        // La media vuelta horizontal pasa por el frente. La vertical es asimétrica.
        if((facing==Left&&target==Right)||(facing==Right&&target==Left))return Front;
        if(facing==Front&&target==Back)return Right;
        if(facing==Back&&target==Front)return Left;
        return target;
    }

    void step(Actor& actor,int scale=255){
        ++actor.tick;
        if(actor.path.empty()){phase=0;return;}
        if(!phase)leg.begin(actor.pos,actor.path.front());
        if(++phase%3)return;
        for(;;){
            actor.facing=turn(actor.facing,leg.velocity);
            actor.pos=leg.advance(actor.pos,scale);
            if(actor.pos!=leg.to)return;
            actor.path.pop_front();
            if(actor.path.empty()){phase=0;return;}
            // Al alcanzar una frontera se da el primer paso del tramo siguiente
            // en el mismo ciclo, con ambos restos reiniciados.
            leg.begin(actor.pos,actor.path.front());
        }
    }
};
}
