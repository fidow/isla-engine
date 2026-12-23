// Protocolo de research/marcha_pueblo.py, sin dependencias de DOS.
#include "game/rooms/marcha_muelle.hpp"
#include "game/rooms/arco.hpp"
#include <iostream>

using namespace isla;

template<class Path>
bool travel(Path& movement,Actor& actor,const Room& room,int area,Point end){
    movement.trail.current=movement.trail.destination=area;
    movement.go(actor,room,end);
    int cycles=0;
    do{
        if(++cycles>512)return false;
        for(int tick=0;tick<ScriptClock::cycles(1);++tick)movement.step(actor,room);
        std::cout<<actor.pos.x<<' '<<actor.pos.y<<' '<<int(actor.facing)<<' '
                 <<movement.area(actor,room)<<' '<<movement.moving(actor)<<' '
                 <<movement.speed.x<<' '<<movement.speed.y<<' ';
    }while(movement.moving(actor));
    std::cout<<'\n';
    return true;
}

int main(){
    Point start,end;
    int number,area,face;
    std::cin.tie(nullptr);
    while(std::cin>>number>>start.x>>start.y>>area>>face>>end.x>>end.y){
        Actor actor{lookout::guybrush,start,Direction(face)};
        if(number==33){
            lookout::DockWalk movement;
            if(!travel(movement,actor,lookout::dock::scene,area,end))return 1;
        }else if(number==34){
            lookout::HighArch arch;
            Screen screen(lookout::high::scene.colors,lookout::high::scene.mask,lookout::font);
            arch.enter(start.x,screen);
            if(!travel(arch.path,actor,lookout::high::scene,area,end))return 2;
        }else return 3;
    }
}
