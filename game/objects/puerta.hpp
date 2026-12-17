#pragma once
#include <optional>
#include "engine/animation/actor.hpp"
#include "engine/inventory/actions.hpp"

namespace lookout {
// SC 31. Los guiones de cada objeto deciden si se admite la orden.
constexpr isla::Verb doorAction(bool open){
    return open?isla::Verb::Close:isla::Verb::Open;
}

class InteriorDoor {
    enum class Door { Idle, Opening, Closing };
    Door door=Door::Idle;
    int doorTick=0;
public:
    bool active()const{return door!=Door::Idle;}
    void begin(isla::Actor& hero,bool open){
        door=open?Door::Opening:Door::Closing;
        doorTick=hero.tick=0;
        if(open)hero.facing=isla::Back;
        hero.pose=open?0:10;
    }
    // OC 381 y 401. SC 25 y SC 26 cambian el objeto y disparan el efecto en el mismo paso.
    std::optional<bool> step(isla::Actor& hero){
        ++doorTick;
        ++hero.tick;
        if(door==Door::Opening){
            if(doorTick==3){hero.pose=10;hero.tick=0;}
            if(doorTick==9)return true;
            if(doorTick<12)return {};
            hero.facing=isla::Left;
        }else if(doorTick<6)return {};
        bool closing=door==Door::Closing;
        door=Door::Idle;
        hero.pose=hero.tick=doorTick=0;
        if(closing)return false;
        return {};
    }
};
}
