#pragma once
#include "game/rooms/transeuntes.hpp"

namespace lookout {
// LS 200 de la sala 33. SC 47 solo tiene arranques confirmados en 34 y 35.
// El llamador aporta el resultado del sorteo y el actor vestido por SC 46.
struct DockPasser {
    enum Phase { Idle, Opening, Emerging, Walking, Entering, Closing };
    Phase phase=Idle;
    static constexpr int cycle=3;
    int remaining=0,previousCamera=0;
    bool fromBar=false;
    FootTraffic::Passer walker;
    unsigned seed=FootTraffic::initial;
    bool active()const{return phase!=Idle;}
    bool visible()const{return phase==Emerging||phase==Walking||phase==Entering;}
    void wait(Phase next,int cycles){
        phase=next;
        remaining=cycles*cycle;
    }
    void cross(const Room& room){
        walker.path.reset(walker.actor,room);
        walker.path.go(walker.actor,room,fromBar?dock::approach436:dock::approach437);
        phase=Walking;
    }
    void start(const Room& room,bool outward,bool doorOpen){
        fromBar=outward;
        auto& actor=walker.actor;
        actor.path.clear();
        actor.pos=nearest(room.map,outward?dock::approach437:dock::approach436).point;
        actor.facing=outward?Right:Left;
        actor.tick=actor.pose=0;
        if(outward&&!doorOpen)wait(Opening,1);
        else cross(room);
    }
    bool choose(){
        walker.variant=isla::drawSeeded(seed,5);
        walker.shirt=isla::drawSeeded(seed,15);
        walker.trousers=isla::drawSeeded(seed,4);
        walker.hair=walker.variant?isla::drawSeeded(seed,17):0;
        return isla::drawSeeded(seed,2)!=0;
    }
    template<class Door>
    void step(const Room& room,bool doorOpen,Door setDoor){
        if(!active())return;
        if(remaining&&--remaining)return;
        switch(phase){
            case Opening:wait(Emerging,2);break;
            case Emerging:setDoor(false);cross(room);break;
            case Walking:
                walker.path.step(walker.actor,room);
                if(walker.path.moving(walker.actor))break;
                if(fromBar||doorOpen)phase=Idle;
                else{setDoor(true);wait(Entering,2);}
                break;
            case Entering:wait(Closing,1);break;
            case Closing:setDoor(false);phase=Idle;break;
            case Idle:break;
        }
    }
    void draw(Screen& screen,const Room& room)const{
        if(!visible())return;
        auto& p=walker;
        int index=p.path.area(p.actor,room);
        if(index<0)return;
        auto& area=room.map.areas.at(index);
        drawPasser(screen,p.actor,p.variant,p.shirt,p.trousers,p.hair,
                   room.actorScale(area,p.actor.pos.y),area.depth);
    }
};
}
