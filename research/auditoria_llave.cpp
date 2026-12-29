// Acción Dar sobre Herman en LF 25. La posición inicial procede de la copia.
#include "game/partida.hpp"
#include "game/debug.hpp"
#include <iostream>

int main(){
    using namespace lookout;
    using namespace lookout::debug;
    int x,y,face,camera;
    while(std::cin>>x>>y>>face>>camera){
        auto g=create(destinations[HermanStart]);
        auto& hero=g->hero;
        hero.pos={x,y};hero.facing=isla::Direction(face);
        g->screen.camera=camera;
        g->draw();
        g->actions.selected=Verb::Give;
        g->landing.selectedItem=321;
        g->click({521-camera,110});
        if(g->landing.pending!=7||g->landing.order!=Verb::Give)return 1;
        auto& tribe=g->landing.atlas.tribe;
        for(int i=1;i<=1800;++i){
            g->step();
            if(i%3)continue;
            g->draw();
            bool done=tribe.key&&!tribe.busy()&&g->landing.text.empty();
            std::cout<<hero.pos.x<<' '<<hero.pos.y<<' '<<int(hero.facing)<<' '<<g->screen.camera
                     <<' '<<tribe.picker<<' '<<tribe.key<<' '<<done<<'\n';
            if(done)break;
        }
        if(!tribe.key||tribe.picker||tribe.busy())return 2;
    }
    return std::cin.eof()?0:3;
}
