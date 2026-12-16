#include "engine/navigation/path.hpp"
#include <iostream>

int main(){
    using namespace isla;
    int count;
    while(std::cin>>count){
        WalkMap map;
        map.areas.resize(count);
        for(auto& area:map.areas){
            for(auto& p:area.corners)std::cin>>p.x>>p.y;
            std::cin>>area.flags;
        }
        std::cin>>count;
        map.routes.resize(count);
        for(auto& row:map.routes){
            std::cin>>count;
            row.resize(count);
            for(auto& r:row)std::cin>>r.first>>r.last>>r.next;
        }
        std::cin>>count;
        for(int i=0;i<count;++i){
            Point a,b;
            std::cin>>a.x>>a.y>>b.x>>b.y;
            auto origin=nearest(map,a).point;
            auto path=route(map,origin,b);
            if(!path.empty()||origin==nearest(map,b).point){
                std::cout<<origin.x<<' '<<origin.y;
                for(auto p:path)std::cout<<' '<<p.x<<' '<<p.y;
            }
            std::cout<<'\n';
        }
    }
}
