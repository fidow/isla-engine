#pragma once
#include "engine/animation/actor.hpp"
#include "recursos.hpp"

namespace lookout::departure {
// LS 250, LS 251 y SC 104 de cubierta. El reloj de la escena corre a 30 Hz.
inline void drawCannon(Screen& s,int fuseFrame,int blast,int launch,int fuseTick=0){
    auto draw=[&](const Costume& suit,Point at,int pose,int elapsed){
        // Dos pasos por cuadro. Actor selecciona el cuadro mediante tick / 5.
        Actor{suit,at,Front,{},5*(elapsed/2),pose}.render(s,0,255,0);
    };
    if(fuseFrame==0)draw(cannonFuse,{252,82},1,0);
    if(fuseFrame==1)draw(cannonFuse,{252,82},6,std::clamp(fuseTick,0,47));
    if(fuseFrame==2)draw(cannonFuse,{252,82},7,std::max(0,fuseTick-48));
    // El traje 82 termina con una marca de contador tras siete cuadros visibles.
    if(blast>=1&&blast<=14)draw(cannonSmoke,{313,60},6,blast-1);
    // SC 104 espera ocho ciclos con casco y otros 31 para la entrada y el vuelo.
    if(launch>=1&&launch<=16)draw(cannonPassenger,{301,108},6,launch-1);
    if(launch>=17&&launch<=78){
        // control120 dispara el sonido 29 y se continúa con la siguiente celda.
        int elapsed=launch-17;
        if(elapsed>=52)elapsed+=2;
        draw(cannonPassenger,{301,108},7,elapsed);
    }
}
}
