// Se introduce el par de registros al congelarse SC 156, antes del primer
// sorteo de LS 201. El avance y las dos elecciones las hace el motor.
#include "game/debug.hpp"
#include <iostream>

using namespace lookout;
using namespace lookout::departure;

int main(){
    int index,pick;
    isla::ScriptRandom seed;
    while(std::cin>>index>>pick>>seed.first>>seed.second){
        auto session=debug::create(debug::destinations[debug::CaptainStart]);
        if(!session)return 1;
        auto& game=*session;
        auto& actor=game.hero;
        auto& land=game.landing;
        auto& puzzle=land.atlas.magnet;
        auto& captain=puzzle.captain;
        auto& rng=land.atlas.caves.random;
        rng=seed;
        actor.facing=isla::Front;
        game.draw();
        if(pick)game.key('p');
        game.click(pick?isla::Point{149,63}:isla::Point{147,125});
        bool first=false,second=false,free=false;
        for(int cycle=0;cycle<115;++cycle){
            if(cycle)for(int j=0;j<3;++j)game.step();
            if(cycle==9){
                game.key('l');
                if(game.actions.selected!=isla::Verb::Walk)return 6;
            }
            if(puzzle.phase==puzzle.Search&&!first){
                game.click({175,115},bool(pick));
                first=true;
            }
            if(puzzle.phase==puzzle.Return&&!second){
                game.key('l');
                if(game.actions.selected!=isla::Verb::Walk)return 2;
                second=true;
            }
            if(second&&!puzzle.busy()&&!free){
                game.key('l');
                if(game.actions.selected!=isla::Verb::Look||land.text.empty())return 3;
                free=true;
            }
            std::cout<<index<<" "<<cycle<<" "<<actor.pos.x<<" "<<actor.pos.y<<" "<<actor.facing
                     <<" "<<captain.pos.x<<" "<<captain.pos.y<<" "<<captain.facing
                     <<" "<<int(!land.controlsBusy())<<" "<<rng.first<<" "<<rng.second;
            if(!land.text.empty())for(auto c:land.text.current().text)std::cout<<" "<<int(c);
            std::cout<<"\n";
            if(free&&land.text.empty())break;
        }
        if(!first||!second||!free)return 4;
    }
    return std::cin.eof()?0:5;
}
