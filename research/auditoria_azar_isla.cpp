// Sonda para auditoria_azar_isla.py. Arranca antes de un sorteo de LS 200.
#include "game/partida.hpp"
#include "game/debug.hpp"
#include <iostream>

using namespace lookout;
using namespace departure;
using namespace debug;

int main(){
    int room,sector,late,x,y,face,mx,my,mf,dest,count;
    isla::ScriptRandom seed;
    while(std::cin>>room>>sector>>late>>x>>y>>face>>mx>>my>>mf>>dest>>seed.first>>seed.second>>count){
        auto game=create(destinations[JungleStart]);
        auto& visit=game->landing.visit;
        auto& atlas=game->landing.atlas;
        game->location=Location(room);
        game->hero.pos={x,y};game->hero.facing=Direction(face);
        auto& gap=game->landing.gap;
        gap.equipped=gap.rowing=sector>=Atlas::Sea;
        if(gap.equipped){
            gap.held=0;gap.first=1;gap.second=2;gap.oars=false;
        }
        atlas.sector=sector;
        atlas.lateCaption=late;
        visit.tiny.pos={mx,my};
        visit.tiny.facing=Direction(mf);
        visit.tiny.path.clear();
        visit.tinyElapsed=-1;visit.pause=0;
        visit.tinyWalk.trail.destination=dest;
        auto& rng=game->training.record.scriptRandom;
        rng=seed;
        game->scriptPhase=0;
        for(int i=1;i<=count;++i){
            for(int j=0;j<3;++j)game->step();
            const auto& a=visit.tiny;
            std::cout<<i<<' '<<a.pos.x<<' '<<a.pos.y<<' '<<int(a.facing)<<' '
                     <<rng.first<<' '<<rng.second<<' '<<visit.pause<<'\n';
        }
    }
    return std::cin.eof()?0:1;
}
