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
// actorFromPos (4924) combina la franja horizontal de ocho píxeles
// y los extremos verticales inclusivos. El color del píxel no interviene.
// Solo los trajes a escala 255 del mapa utilizan esta geometría.
inline bool overMapActor(Point cursor,const Actor& actor,const isla::Costume& costume){
    if(cursor.x<0||cursor.x>=320||cursor.y<0||cursor.y>=200)return false;
    bool column=false;
    int top=200,bottom=-1;
    Point offset{};
    for(int id:actor.sampleLayers(costume))if(id>=0){
        auto cell=costume.cells.at(id).positioned(offset);
        int x=actor.pos.x+(actor.facing==Left&&!costume.keepOrientation?-cell.x-cell.w:cell.x);
        int y=actor.pos.y+cell.y;
        column|=cursor.x/8>=x/8&&cursor.x/8<=(x+cell.w)/8;
        top=std::min(top,y);
        bottom=std::max(bottom,y+cell.h);
    }
    return column&&cursor.y>=top&&cursor.y<=bottom;
}
// SC 37 asigna nombre y escala completa al pasar a la pose 27.
// La posición del puntero se expresa en coordenadas del mapa.
inline bool overVulture(const Vultures& flock,Point p){
    for(const auto& bird:flock.birds){
        if(!bird.visible||bird.pose!=27)continue;
        const auto& suit=bird.costume==17?gull:vulture;
        if(overMapActor(p,Actor{suit,bird.pos,Front,{},0,27},suit))return true;
    }
    return false;
}
}
