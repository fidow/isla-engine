#pragma once
#include "engine/animation/actor.hpp"
#include "recursos.hpp"

namespace lookout::departure {
// LS 250, LS 251 y SC 104 de cubierta. El reloj de la escena corre a 30 Hz.
struct CannonTiming {
    static constexpr int cycle=isla::ScriptClock::cycles(1);
    static constexpr int spark=24*cycle,timeout=spark+isla::ScriptClock::delay(120);
    static constexpr int smoke=7*cycle,helmet=8*cycle;
    // DC95 avanza la marca de sonido al terminar la celda 23. BC60 la
    // atiende en ese mismo ciclo, antes del siguiente dibujo (celda 24).
    static constexpr int report=helmet+25*cycle,afterSound=report+cycle,flight=helmet+31*cycle;
};
inline void drawCannon(Screen& s,int fuseFrame,int blast,int launch,int fuseTick=0){
    using T=CannonTiming;
    auto draw=[&](const Costume& suit,Point at,int pose,int elapsed){
        // Una cesión por cuadro. Actor selecciona el cuadro mediante tick / 5.
        Actor{suit,at,Front,{},5*(elapsed/T::cycle),pose}.render(s,0,255,0);
    };
    if(fuseFrame==0)draw(cannonFuse,{252,82},1,0);
    if(fuseFrame==1)draw(cannonFuse,{252,82},6,std::clamp(fuseTick,0,T::spark-1));
    if(fuseFrame==2)draw(cannonFuse,{252,82},7,std::max(0,fuseTick-T::spark));
    // El traje 82 termina con una marca de contador tras siete cuadros visibles.
    if(blast>=1&&blast<=T::smoke)draw(cannonSmoke,{313,60},6,blast-1);
    // SC 104 espera ocho ciclos con casco y otros 31 para la entrada y el vuelo.
    if(launch>=1&&launch<=T::helmet)draw(cannonPassenger,{301,108},6,launch-1);
    if(launch>T::helmet&&launch<=T::flight){
        // control120 dispara el sonido 29 y se continúa con la siguiente celda.
        int elapsed=launch-1-T::helmet;
        if(launch>T::afterSound)elapsed+=T::cycle;
        draw(cannonPassenger,{301,108},7,elapsed);
    }
}
}
