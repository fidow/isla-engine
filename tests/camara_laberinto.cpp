// Referencia para la cámara del editor. Usar recursos.hpp del juego sin editar.
#include "game/debug_menu.hpp"
#include <cstdio>

int main(){
    using namespace lookout;
    for(bool guided:{false,true})for(int east:{0,1}){
        auto game=debug::create(debug::destinations[debug::MazeStart]);
        auto& hero=game->hero;
        auto& screen=game->screen;
        departure::Catacombs caves;
        caves.left=3;caves.right=11;caves.side=east;caves.rebuild();
        caves.equipped=guided;
        hero.pos=isla::nearest(caves.map,east?isla::Point{600,110}:isla::Point{43,114}).point;
        if(guided)caves.guide(hero.pos);
        isla::Actions actions;
        isla::Verb order=isla::Verb::Walk;
        int pending=0;
        caves.click({east?0:319,117},Location::Maze,hero,pending,order,actions);
        if(!caves.crossing(pending))return 1;
        departure::CaveLighting lights;
        lights.step(Location::Maze,160);
        int i=0;
        while(caves.pan||!hero.path.empty()){
            bool wasMoving=!hero.path.empty();
            if(caves.pan)caves.advanceCamera(hero);
            else {hero.step(8,2);caves.checkEdge(hero,pending);}
            caves.animateHead(Location::Maze,hero,wasMoving);
            lights.step(Location::Maze,160);
            caves.draw(screen,Location::Maze,hero,actions,{},++i,false,lights);
            unsigned hash=2166136261u;
            for(int p=0;p<320*144;++p)hash=(hash^screen.pixels[p])*16777619u;
            std::printf("%d %d %d %u\n",int(guided),east,i,hash);
        }
        if(caves.side==east)return 2;
    }
}
