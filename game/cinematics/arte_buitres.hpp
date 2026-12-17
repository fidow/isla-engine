#pragma once
#include "engine/animation/actor.hpp"
#include "recursos.hpp"
#include "game/cinematics/buitres.hpp"

namespace lookout::departure {
// SC 37–39. La elevación ya está aplicada a pos. La orden 250 mantiene
// la vista frontal incluso al girar, pues cada orientación tiene su propia pose.
inline void drawVultures(Screen& s,const Vultures& flock){
    for(const auto& bird:flock.birds){
        if(!bird.visible)continue;
        const auto& suit=bird.costume==17?gull:vulture;
        // Solo la pasada inicial tiene un aleteo. Actor selecciona tick / 5.
        int tick=bird.pose==6?5*bird.age:0;
        Actor{suit,bird.pos,Front,{},tick,bird.pose}.render(s,0,bird.scale,0);
    }
}
// SC 37 asigna nombre y escala completa al pasar a la pose 27.
// La posición del puntero se expresa en coordenadas del mapa.
inline bool overVulture(const Vultures& flock,Point p){
    for(const auto& bird:flock.birds){
        if(!bird.visible||bird.pose!=27)continue;
        const auto& suit=bird.costume==17?gull:vulture;
        int frame=suit.actions.at(27*4+Front).front().frames.front();
        const auto& cell=suit.cells.at(frame);
        int x=p.x-bird.pos.x-cell.x,y=p.y-bird.pos.y-cell.y;
        if(x>=0&&x<cell.w&&y>=0&&y<cell.h&&
           suit.atlas.pixels[(cell.v+y)*suit.atlas.width+cell.u+x])return true;
    }
    return false;
}
}
