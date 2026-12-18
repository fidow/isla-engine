#include "engine/animation/room_walk.hpp"
#include <recursos.hpp>
#include <iostream>

int main(){
    using namespace isla;
    const auto& room=lookout::dock::scene;
    const auto& costume=lookout::guybrush;
    Point start,end;
    int area,face,interrupt;
    while(std::cin>>start.x>>start.y>>area>>face>>end.x>>end.y>>interrupt){
        Actor actor{costume,start,Direction(face)};
        RoomWalk movement;
        movement.trail.current=movement.trail.destination=area;
        movement.go(actor,room,end);
        if(interrupt){
            for(int i=0;i<interrupt;++i)movement.step(actor,room);
            if(!movement.moving(actor)||!(std::cin>>end.x>>end.y))return 3;
            movement.go(actor,room,end);
        }
        int ticks=0;
        do{
            if(++ticks>512)return 2;
            for(int j=interrupt%3;j<3;++j)movement.step(actor,room);
            interrupt=0;
            std::cout<<actor.pos.x<<' '<<actor.pos.y<<' '<<int(actor.facing)<<' '<<!actor.path.empty()<<' ';
            auto cells=actor.sampleLayers(costume);
            for(int i=0;i<16;++i)if(cells[i]>=0)std::cout<<i<<' '<<cells[i]<<' ';
            std::cout<<-1<<' ';
        }while(!actor.path.empty());
        std::cout<<'\n';
    }
}
