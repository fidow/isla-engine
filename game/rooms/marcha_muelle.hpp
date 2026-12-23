#pragma once
#include "engine/animation/room_walk.hpp"

namespace lookout {
// LS 202 consulta la zona antes de que la marcha avance en el ciclo.
struct DockWalk : isla::RoomWalk {
    void setSpeed(const isla::Actor& hero,const isla::Room& room){
        speed=area(hero,room)<=5?isla::Point{12,4}:isla::Point{8,2};
    }
    void go(isla::Actor& hero,const isla::Room& room,isla::Point goal,int facing=-1){
        setSpeed(hero,room);
        RoomWalk::go(hero,room,goal,facing);
    }
    void step(isla::Actor& hero,const isla::Room& room){
        setSpeed(hero,room);
        RoomWalk::step(hero,room);
    }
};
}
