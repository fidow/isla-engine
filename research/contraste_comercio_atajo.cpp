// Recoge la marcha real de HousePath para contraste_comercio_atajo.py.
#include "game/rooms/isla.hpp"
#include <iostream>

int main(){
    using namespace lookout;
    using namespace isla;
    using Path = island::HousePath;
    int direction,x,y,facing;
    const Costume costume{};
    while(std::cin>>direction>>x>>y>>facing){
        Actor hero{costume, {x,y}, Direction(facing)};
        Path path;
        path.begin(hero, Path::Phase(direction));
        for(int tick=1;path.moving();++tick){
            if(tick>900)return 2;
            path.step(hero);
            if(tick%ScriptClock::cycles(1)==0)
                std::cout<<hero.pos.x<<' '<<hero.pos.y<<' '<<hero.facing<<' '
                         <<path.path.trail.current<<' ';
        }
        std::cout<<'\n';
    }
}
