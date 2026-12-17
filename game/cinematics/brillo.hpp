#pragma once
#include "game/cinematics/aldea.hpp"

namespace lookout::departure {
// SC 69, 73 y 74. El brillo del traje 51 tiene reloj propio, independiente de la marcha.
struct GhostShimmer {
    Location room=Location::Cliff;
    int pose=0,frame=0,remaining=0;
    unsigned seed=770073;
    void step(Location where,bool enabled,bool moving){
        if(where!=room||!enabled||!aboardGhost(where)){
            room=where;
            pose=frame=remaining=0;
            if(!enabled||!aboardGhost(where))return;
        }
        if(pose){
            if(++frame<(pose==7?6:19))return;
            pose=frame=0;
            seed=1664525u*seed+1013904223u;
            // Mismo factor de tiempo que los delay de SC 75 al subir a cubierta.
            remaining=(int((seed>>16)%101u)+2)/3;
        }
        if(remaining){--remaining;return;}
        pose=moving?7:6;
    }
    void draw(Screen& s,const Actor& hero,bool speaking)const{
        hero.render(s,0,255,true,speaking,&specter);
        if(!pose)return;
        // Sólo la capa de destellos. El cuadro de los pies sigue el reloj del actor.
        Actor glow{specter,hero.pos,hero.facing,{},frame*5,pose};
        glow.renderActions(s,0,255,1,specter,0,nullptr,false,0,0,{},false);
    }
};
}
