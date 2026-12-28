#pragma once
#include "engine/animation/room_walk.hpp"
#include <istream>
#include <ostream>

namespace lookout::departure {
// SC 43 vuelve a medir cada dos ciclos. Conservar solo la posición pierde
// la marcha que sigue activa entre los umbrales de arranque y parada.
inline void writeFollower(std::ostream& out,const isla::Actor& actor,const isla::RoomWalk& walk,int clock){
    if(clock<0)return;
    const auto& turn=walk.approach;
    const auto& trail=walk.trail;
    out<<" SC43 "<<clock<<' '<<int(actor.facing)<<' '<<actor.tick
       <<' '<<trail.current<<' '<<trail.destination<<' '<<turn.turnTicks<<' '<<turn.arrival<<' '<<actor.path.size();
    if(actor.path.empty())return;
    const auto& leg=turn.leg;
    out<<' '<<actor.walkFrame<<' '<<turn.phase<<' '<<turn.keepFrame<<' '<<leg.from.x<<' '<<leg.from.y
       <<' '<<leg.velocity.x<<' '<<leg.velocity.y<<' '<<leg.remainder.x<<' '<<leg.remainder.y;
    for(std::size_t i=0;i<actor.path.size();++i)
        out<<' '<<actor.path[i].x<<' '<<actor.path[i].y<<' '<<trail.legs.at(i).area;
}

inline bool readFollower(std::istream& in,isla::Actor& actor,isla::RoomWalk& walk,int& clock,
                         const isla::Room& room,bool large){
    auto& turn=walk.approach;
    auto& trail=walk.trail;
    int count,facing;
    int areas=int(room.map.areas.size());
    auto validArea=[&](int a){return a>=0&&a<areas;};
    auto readPoint=[&](isla::Point& p){
        return (in>>p.x>>p.y)&&p.x>=0&&p.x<room.background.width&&p.y>=0&&p.y<room.background.height;
    };
    if(!(in>>clock>>facing>>actor.tick>>trail.current>>trail.destination>>turn.turnTicks>>turn.arrival>>count)
       ||clock<0||clock>=isla::ScriptClock::cycles(2)||facing<0||facing>3||actor.tick<0||actor.tick>0x3fffffff
       ||!validArea(trail.current)||!validArea(trail.destination)||count<0||count>areas+1
       ||turn.turnTicks<0||turn.turnTicks>3||turn.arrival< -1||turn.arrival>3
       ||(turn.turnTicks&&(turn.arrival<0||count)))return false;
    actor.facing=isla::Direction(facing);
    if(!count)return true;
    auto& leg=turn.leg;
    if(!(in>>actor.walkFrame>>turn.phase>>turn.keepFrame)||actor.walkFrame<0||actor.walkFrame>65535
       ||turn.phase< -3||turn.phase==0||turn.phase>65535||(turn.phase+3)%3!=clock%3
       ||!readPoint(leg.from)||!(in>>leg.velocity.x>>leg.velocity.y>>leg.remainder.x>>leg.remainder.y)
       ||leg.remainder.x<0||leg.remainder.x>=leg.unit||leg.remainder.y<0||leg.remainder.y>=leg.unit)return false;
    for(int i=0;i<count;++i){
        isla::Point p;
        int area;
        if(!readPoint(p)||!(in>>area)||!validArea(area))return false;
        actor.path.push_back(p);
        trail.legs.push_back({area,i+1<count});
    }
    if(trail.legs.back().area!=trail.destination)return false;
    // SC 114 y SC 115 cambian el límite del próximo tramo. El actual
    // conserva el vector con el que empezó, incluidos sus restos 16.16.
    leg.to=actor.path.front();
    auto matches=[&](isla::Point speed){
        isla::Stride expected;
        expected.begin(leg.from,leg.to,speed);
        return leg.velocity==expected.velocity;
    };
    return large?matches({8,2}):matches({1,1})||matches({4,4});
}
}
