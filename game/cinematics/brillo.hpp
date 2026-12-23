#pragma once
#include "engine/core/random.hpp"
#include "engine/core/script_clock.hpp"
#include "game/cinematics/aldea.hpp"

namespace lookout::departure {
// SC 69, 73 y 74. El brillo del traje 51 tiene reloj propio, independiente de la marcha.
struct GhostShimmer {
    Location room=Location::Cliff;
    int pose=0,frame=0,remaining=0;
    using Clock=isla::ScriptClock;
    isla::ScriptRandom random;
    void step(Location where,bool enabled,bool moving){
        if(where!=room||!enabled||!aboardGhost(where)){
            room=where;
            pose=frame=remaining=0;
            if(!enabled||!aboardGhost(where))return;
        }
        if(pose){
            if(++frame<Clock::cycles(pose==7?6:19))return;
            pose=frame=0;
            // SC 73, 0032. También el valor cero cede un ciclo.
            remaining=Clock::delay(random(101));
        }
        if(remaining){--remaining;return;}
        pose=moving?7:6;
    }
    void draw(Screen& s,const Actor& hero,bool speaking)const{
        hero.render(s,0,255,true,speaking,&specter);
        if(!pose)return;
        // Sólo la capa de destellos. El cuadro de los pies sigue el reloj del actor.
        Actor glow{specter,hero.pos,hero.facing,{},frame/Clock::cycles(1)*5,pose};
        glow.renderActions(s,0,255,1,specter,0,nullptr,false,0,0,{},false);
    }
};
}
