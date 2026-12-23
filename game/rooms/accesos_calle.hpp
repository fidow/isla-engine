#pragma once
#include "engine/animation/room_walk.hpp"
#include "game/rooms/isla.hpp"

namespace lookout {
// LS 202 a 205 de la calle baja. En la pendiente no se aplica la escala
// del suelo. El guion sitúa al actor y cambia su talla una vez por ciclo.
struct StreetAccess {
    enum Route { None,EnterArch,EnterSteps,ExitArch,ExitSteps };
    Route route=None;
    int tick=0,scale=0;
    static constexpr int cycle=isla::ScriptClock::cycles(1);
    void begin(Route direction,Actor& actor){
        route=direction;
        tick=0;
        actor.path.clear();
        actor.walkFrame=-1;
        actor.tick=0;
        actor.pose=route==EnterSteps?0:2;
        switch(route){
        case EnterArch:actor.pos={460,108};actor.facing=Left;scale=18;break;
        case EnterSteps:actor.pos={155,72};actor.facing=Front;scale=18;break;
        case ExitArch:actor.pos={437,108};actor.facing=Right;scale=110;break;
        case ExitSteps:actor.pos={160,88};actor.facing=Back;scale=85;break;
        case None:break;
        }
    }
    bool step(Actor& actor){
        ++actor.tick;
        if(++tick%cycle)return false;
        int n=tick/cycle;
        switch(route){
        case EnterArch:
            actor.pos.x=460-std::min(23,std::max(0,n-2));
            scale=18+4*(460-actor.pos.x);
            if(n<26)return false;
            break;
        case ExitArch:
            if(n>=24)break;
            actor.pos.x=437+n;
            scale=110-4*n;
            return false;
        case EnterSteps:
            if(n<5)return false;
            actor.pose=2;
            if(n<14){
                actor.facing=Right;
                actor.pos.x=155+8*18*(n-4)/256;
                return false;
            }
            if(n>=31)break;
            actor.facing=Front;
            actor.pos={160,72+n-14};
            scale=21+4*(n-14);
            return false;
        case ExitSteps:
            if(n>=27)break;
            actor.pos.y=88-std::min(16,n);
            scale=n<18?85-4*(88-actor.pos.y):18;
            if(n>=19){
                actor.facing=Left;
                actor.pos.x=160-(8*18*(n-18)+255)/256;
            }
            return false;
        case None:return false;
        }
        actor.pose=0;
        route=None;
        return true;
    }
};
}
