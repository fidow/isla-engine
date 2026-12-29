#include "game/partida.hpp"
#include "game/debug.hpp"
#include <iostream>
#include <fstream>

int main(int argc,char** argv){
    if(argc!=2)return 3;
    std::ofstream out(argv[1],std::ios::binary);
    using namespace lookout;
    using namespace lookout::debug;
    using W=departure::Wedding;
    auto g=create(destinations[WeddingArch]);
    auto& w=g->landing.atlas.wedding;
    auto& actor=g->hero;
    g->draw();
    g->click({160-g->screen.camera,76});
    for(int t=0;t<600&&w.phase!=W::Arch;++t)g->step();
    if(w.phase!=W::Arch)return 1;
    for(int i=0;i<40;++i){
        g->draw();
        out.write(reinterpret_cast<const char*>(g->screen.pixels.data()),320*144*4);
        if(!out)return 4;
        bool low=g->location==Location::ReturnStreet;
        auto& room=high::scene;
        int scale=low?w.stairs.scale:room.actorScale(room.map.areas.at(nearest(room.map,actor.pos).area),actor.pos.y);
        std::cout<<(low?35:34)<<' '<<actor.pos.x<<' '<<actor.pos.y<<' '<<int(actor.facing)<<' '
                 <<scale<<' '<<g->screen.camera<<' '<<(w.phase==W::Free)<<'\n';
        if(!low&&actor.path.empty())return 0;
        for(int j=0;j<3;++j)g->step();
    }
    return 2;
}
