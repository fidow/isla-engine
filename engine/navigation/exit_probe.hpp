#pragma once
#include "engine/animation/walk.hpp"
#include "engine/navigation/crossing.hpp"

namespace isla {
// Sonda sin dibujo de LS 208. Un paso de esta rutina equivale a un ciclo DOS.
struct ExitProbe {
    Point pos;
    Direction facing;
    int area;
    int phase=0;
    template<class Emit>
    void run(const WalkMap& map,const Room& room,Projection finish,int arrival,Emit emit){
        if(arrival<0||arrival>3||finish.area<0||area<0)return;
        // BD0C termina en BE3E cuando el destino ya coincide con el
        // origen. Sólo se ejecuta el giro pendiente, sin fase de llegada.
        if(pos==finish.point){
            while(facing!=arrival){
                facing=WalkCycle::turnToward(facing,Direction(arrival));
                phase=4;emit(*this);
            }
            phase=0;emit(*this);
            return;
        }
        AreaPath trail;
        trail.current=area;
        auto path=trail.plan(map,pos,finish);
        Direction heading=Left;
        while(!path.empty()){
            Point goal=path.front();
            if(pos!=goal){
                Stride leg;
                leg.begin(pos,goal,{255,255});
                heading=WalkCycle::heading(leg.velocity);
                do{
                    trail.advance(map,pos,path.size());
                    area=trail.current;
                    facing=WalkCycle::turnToward(facing,heading);
                    const int scale=room.actorScale(map.areas.at(area),pos.y);
                    if(scale<=0)return;
                    pos=leg.advance(pos,scale);
                    if(pos!=goal){phase=2;emit(*this);}
                }while(pos!=goal);
            }
            else{trail.advance(map,pos,path.size());area=trail.current;}
            path.pop_front();
        }
        phase=8;emit(*this);
        if(heading!=arrival){
            phase=4;emit(*this);
            while(facing!=arrival){
                facing=WalkCycle::turnToward(facing,Direction(arrival));
                emit(*this);
            }
        }
        phase=0;emit(*this);
    }
};
}
