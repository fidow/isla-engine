// Recorre LF 12 desde el mapa este. Cada orden indica su duración en ciclos de guion.
// Solo se inyectan clics de pantalla y la tecla para Tirar, nunca posiciones ni cámaras.
#include "game/partida.hpp"
#include "game/debug.hpp"
#include <iostream>

int main(int argc,char** argv){
    using namespace lookout;
    using namespace lookout::debug;
    if(argc==2&&std::string_view(argv[1])=="--objetos"){
        departure::PlazaGate gate;
        departure::VillageVisit tribe;
        int stage,x,y;
        while(std::cin>>stage>>x>>y){
            gate.held=stage==1;
            gate.latched=stage>=2;
            tribe.key=stage==3;
            auto hit=gate.hit(Location::Plaza,{x,y},tribe);
            std::cout<<(hit?hit->id:0)<<'\n';
        }
        return std::cin.eof()?0:1;
    }
    auto game=create(destinations[EastStart]);
    const auto& g=*game;
    const auto& gate=g.landing.atlas.gate;
    auto sample=[&]{
        game->draw();
        std::cout<<int(g.location)<<' '<<g.hero.pos.x<<' '<<g.hero.pos.y<<' '
                 <<int(g.hero.facing)<<' '<<g.screen.camera<<' '<<gate.held<<' '<<gate.latched<<'\n';
    };
    game->draw();
    game->click({231,96});
    for(int i=0;i<600&&g.location==Location::East;++i)game->step();
    if(g.location!=Location::Plaza)return 2;
    if(argc==2&&std::string_view(argv[1])=="--entrada"){
        for(int i=0;i<7;++i){
            sample();
            for(int j=0;j<isla::ScriptClock::cycles(1);++j)game->step();
        }
        return 0;
    }
    for(int i=0;i<120;++i)game->step();
    sample();
    int x,y,cycles,pull;
    while(std::cin>>x>>y>>cycles>>pull){
        if(x<0||x>=320||y<0||y>=200||cycles<1||cycles>1000)return 3;
        if(pull)game->key('y');
        game->click({x,y});
        for(int i=0;i<cycles;++i){
            for(int j=0;j<isla::ScriptClock::cycles(1);++j)game->step();
            sample();
        }
    }
    return std::cin.eof()?0:1;
}
