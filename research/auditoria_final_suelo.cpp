// Sonda para auditoria_final_suelo.py. Lee la geometría de cada sala de Isla.
#include "engine/navigation/path.hpp"
#include <iostream>

int main(){
    int count,samples;
    while(std::cin>>count>>samples){
        isla::WalkMap map;
        map.areas.resize(count);
        for(auto& area:map.areas){
            std::cin>>area.flags;
            for(auto& p:area.corners)std::cin>>p.x>>p.y;
        }
        for(int n=0;n<samples;++n){
            isla::Point p;
            if(!(std::cin>>p.x>>p.y))return 1;
            auto floor=isla::scriptFloor(map,p);
            std::cout<<floor.point.x<<' '<<floor.point.y<<' '<<floor.area<<'\n';
        }
    }
    return 0;
}
