// Muestreo en el bucle de juego para auditoria_final_barco.py.
#include "game/debug_menu.hpp"
#include <iostream>

using namespace lookout;
using namespace lookout::debug;

static bool run(bool key,int order,int idle){
    auto game=create(destinations[CaptainDoor]);
    if(!game)return false;
    auto& landing=game->landing;
    auto& magnet=landing.atlas.magnet;
    auto& glow=landing.atlas.ghosts.shimmer;
    auto& hero=game->hero;
    magnet.key=key;
    game->draw();
    game->key('o');
    game->click({70,80});
    for(int t=0;t<500&&!landing.atlas.ghosts.open;++t)game->step();
    if(!landing.atlas.ghosts.open)return false;
    game->draw();
    game->click({70,80});
    for(int t=0;t<500&&game->location!=Location::CaptainRoom;++t)game->step();
    if(game->location!=Location::CaptainRoom)return false;
    for(int t=0;t<=150;++t){
        if(t==idle){
            game->draw();
            if(order==11)game->key('p');
            if(order==8||order==80){
                game->key('u');
                if(order==8){game->click({166,165});game->click({149,63});}
                else {game->click({149,63});game->click({166,165});}
            }else game->click(order==10?Point{280,80}:Point{149,63});
        }
        if(!(t%3)){
            game->draw();
            std::cout<<int(game->location)<<' '<<hero.pos.x<<' '<<hero.pos.y<<' '
                     <<int(hero.facing)<<' '<<int(!hero.path.empty())<<' '
                     <<game->screen.camera<<' '<<int(magnet.busy())<<' '<<glow.pose<<'\n';
        }
        if(game->location==Location::GhostDeck||magnet.phase==magnet.Alarm||
           ((order==8||order==80)&&magnet.key))return true;
        game->step();
    }
    return false;
}

int main(){
    int key,order,idle;
    while(std::cin>>key>>order>>idle){
        if(!run(key,order,idle))return 1;
        std::cout<<"-\n";
    }
    return 0;
}
