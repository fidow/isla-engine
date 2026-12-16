// Auditoría independiente. Compilar con las mismas cabeceras que tests/debug.cpp.
#include "game/cinematics/playa.hpp"
#include <cstdio>

int main(){
    using namespace lookout;
    using namespace lookout::departure;
    int passed=0;
    for(auto e:Atlas::edges){
        for(int room=2;room<=6;++room)for(auto& o:findRoom(room)->objects){
            if(o.id!=e.id)continue;
            Landing landing;
            Location l=Location(room);
            landing.atlas.sector=e.from;
            landing.gap.rowing=e.from>=Atlas::Sea;
            auto& m=Atlas::mask(l,e.from);
            Actor a{hiker,nearest(m,{160,100}).point,Front,{}};
            Point goal{o.origin.x+o.size.x/2,o.origin.y+o.size.y/2};
            // La charca 69 tiene prioridad en el centro del área 63.
            if(o.id==63){
                auto pond=landing.atlas.hit(l,goal,landing.gap);
                if(!pond||pond->id!=69)return 2;
                goal={35,185};
            }
            auto chosen=landing.atlas.hit(l,goal,landing.gap);
            if(!chosen||chosen->id!=o.id){
                std::printf("Objeto %d tapado por %d\\n",o.id,chosen?chosen->id:0);
                continue;
            }
            Actions actions;
            landing.click(goal,false,a,actions,0,l);
            for(int t=0;t<1000&&l==Location(room);++t)landing.step(a,l);
            if(l==e.to&&landing.atlas.sector==e.next&&nearest(Atlas::mask(l,e.next),a.pos).distance==0)++passed;
            else std::printf("Salida %d desde %d -> %d en (%d,%d)\n",o.id,room,int(l),a.pos.x,a.pos.y);
        }
    }
    std::printf("%d/29\n",passed);
    return passed==29?0:1;
}
