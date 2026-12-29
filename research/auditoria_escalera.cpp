#include "game/partida.hpp"
#include "game/debug.hpp"
#include <iostream>
#include <fstream>
#include <string_view>

int main(int argc,char** argv){
    if(argc!=2&&argc!=3)return 3;
    std::string_view mode=argv[1];
    bool mouse=mode=="left"||mode=="right"||mode=="still"||mode=="lateRight";
    bool check=mouse||mode=="early"||mode=="late"||mode=="none";
    std::ofstream out;
    if(check!=(argc==3))return 3;
    if(!check)out.open(argv[1],std::ios::binary);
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
    if(check){
        for(int i=0;i<120&&g->location==Location::ReturnStreet;++i)g->step();
        if(g->location!=Location::ReturnHigh||actor.pos!=isla::Point{762,129})return 5;
        std::string_view x=argv[2];
        bool loading=x=="loading";
        if(loading)x="762";
        else g->draw();
        if(x=="757")for(int i=0;i<3;++i)g->step();
        else if(x!="762")return 6;
        if(actor.pos.x!=(x=="757"?757:762))return 7;
        if(!loading)g->draw();
        if(mode=="late"||mode=="lateRight"){
            for(int i=0;i<19;++i)g->step();
            g->draw();
        }
        if(mouse){
            if(mode!="still")g->click({64,95},mode!="left");
            g->draw();
        }else{
            if(mode!="none")g->key('o');
            for(int i=0;i<18;++i)g->step();
            g->draw();
            g->click({544-g->screen.camera,95});
        }
        for(int i=0;i<308;++i)g->step();
        std::cout<<int(g->location)<<' '<<actor.pos.x<<' '<<actor.pos.y<<' '
                 <<int(actor.facing)<<' '<<w.door<<'\n';
        return 0;
    }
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
