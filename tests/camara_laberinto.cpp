// Referencia para la cámara del editor. Usar recursos.hpp del juego sin editar.
#include "game/debug_menu.hpp"
#include <cstdio>

// El perfil indica derecha, fondo y frente en las tres posiciones.
// Comprobar los píxeles de la cabeza tras terminar el giro del traje 92.
static bool profiles(){
    using namespace lookout;
    using namespace lookout::departure;
    auto game=debug::create(debug::destinations[debug::MazeStart]);
    auto& screen=game->screen;
    auto& hero=game->hero;
    Catacombs caves;
    caves.left=1;caves.right=12;caves.side=1;caves.target=510;caves.rebuild();
    caves.equipped=true;
    CaveLighting lights;
    for(int x:{422,517,328}){
        caves.target=x==328?905:510;
        hero.pos={x,53};hero.path.clear();hero.facing=Front;
        for(int tick=0;tick<=55;++tick)caves.animateHead(Location::Maze,hero,false);
        caves.draw(screen,Location::Maze,hero,{},{},55,false,lights);
        auto reference=std::make_unique<Screen>(screen.palette,screen.mask,screen.font);
        reference->camera=320;
        const auto& area=caves.map.areas.at(nearest(caves.map,hero.pos).area);
        int scale=maze::scene.actorScale(area,hero.pos.y);
        auto matches=[&](int cell){
            reference->pixels.fill(0);
            reference->draw(navigator.atlas,navigator.cells.at(cell),hero.pos,false,scale,0,0);
            int visible=0;
            for(int i=0;i<320*144;++i)if(reference->pixels[i]){
                if(screen.pixels[i]!=reference->pixels[i])return false;
                ++visible;
            }
            return visible>0;
        };
        int expected=x==422?3:x==517?11:7;
        for(int cell:{3,7,11})if(matches(cell)!=(cell==expected))return false;
    }
    return true;
}

int main(){
    if(!profiles()){std::fputs("LS 207: perfil incorrecto\n",stderr);return 3;}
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
            else {caves.stepWalk(hero);caves.checkEdge(hero,pending);}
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
