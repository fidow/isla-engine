#include "engine/animation/room_walk.hpp"
#include <iostream>

int main(){
    using namespace isla;
    WalkMap map;
    Room room{{},{},nullptr,map};
    Costume costume{};
    int n,m;
    if(!(std::cin>>n>>m))return 1;
    map.areas.resize(n);
    map.routes.resize(n);
    room.scaling.resize(m);
    for(auto& row:room.scaling)for(int& x:row)std::cin>>x;
    for(int i=0;i<n;++i){
        auto& a=map.areas[i];
        int count;
        std::cin>>a.scale>>a.flags>>count;
        for(auto& p:a.corners)std::cin>>p.x>>p.y;
        map.routes[i].resize(count);
        for(auto& r:map.routes[i])std::cin>>r.first>>r.last>>r.next;
    }
    Point start,end;
    int area,face;
    while(std::cin>>start.x>>start.y>>area>>face>>end.x>>end.y){
        Actor actor{costume,start,Direction(face)};
        RoomWalk movement;
        movement.trail.current=movement.trail.destination=area;
        movement.go(actor,room,end);
        int ticks=0;
        do{
            if(++ticks>512)return 2;
            for(int j=0;j<3;++j)movement.step(actor,room);
            std::cout<<actor.pos.x<<' '<<actor.pos.y<<' '<<int(actor.facing)<<' '<<!actor.path.empty()<<' ';
        }while(!actor.path.empty());
        std::cout<<'\n';
    }
}
