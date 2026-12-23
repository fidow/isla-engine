#pragma once
#include "engine/animation/walk.hpp"
#include "engine/navigation/crossing.hpp"

namespace isla {
struct RoomWalk {
    WalkCycle approach;
    AreaPath trail;
    // ActorOps cambia los límites. El tramo ya iniciado conserva su vector.
    Point speed{8,2};
    bool moving(const Actor& hero)const{return !hero.path.empty()||approach.turnTicks;}
    int area(const Actor& hero,const Room& room)const{
        return trail.current>=0?trail.current:nearest(room.map,hero.pos).area;
    }
    void reset(Actor& hero,const Room& room){
        hero.path.clear();
        approach={};hero.walkFrame=-1;
        trail={};
        trail.current=trail.destination=nearest(room.map,hero.pos).area;
    }
    void go(Actor& hero,const Room& room,Point goal,int facing=-1){
        go(hero,room.map,goal,facing);
    }
    void go(Actor& hero,const WalkMap& map,Point goal,int facing=-1){
        auto finish=walkTarget(map,goal,trail.destination);
        // BDD6–BE22. No se pierde el avance fraccionario al repetir
        // el destino ni al señalar la posición actual durante la marcha.
        if(finish.area<0)return;
        if(!hero.path.empty()&&finish.point==hero.path.back()&&facing==approach.arrival)return;
        if(finish.point==hero.pos){
            if(facing<0||hero.facing==facing)return;
            hero.path.clear();
            trail.legs.clear();
            approach.redirect(hero,facing,true);
            return;
        }
        hero.path=trail.plan(map,hero.pos,finish);
        approach.redirect(hero,facing,false,speed);
        hero.tick=hero.pose=0;
    }
    void step(Actor& hero,const Room& room){
        step(hero,room,room.map);
    }
    // Las salas que sustituyen piezas conservan la tabla de escala
    // de la sala y recalculan las zonas y rutas en un mapa propio.
    void step(Actor& hero,const Room& room,const WalkMap& map){
        auto before=hero.pos;
        bool settling=approach.phase<0;
        approach.stepTo(hero,[&]{
            // Un ciclo puede agotar un tramo e iniciar otro. Al cruzar un
            // borde compartido, la nueva zona determina la escala del paso.
            trail.advance(map,hero.pos,hero.path.size());
            if(trail.current<0)trail.current=nearest(map,hero.pos).area;
            return room.actorScale(map.areas.at(trail.current),hero.pos.y);
        },speed,[&]{return trail.current<0?0:map.areas.at(trail.current).flags;});
        // Un tramo corto ya llegó en el ciclo anterior. Pasar a reposo
        // no constituye otro paso dentro de la zona de destino.
        if(settling&&hero.path.empty())trail.legs.clear();
        else if(before!=hero.pos||hero.path.empty())trail.advance(map,before,hero.path.size());
    }
};
}
