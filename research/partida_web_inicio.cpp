// Volcado local de la secuencia automática. Salida binaria por fotograma.
#include "game/partida.hpp"
#include "game/cinematics/prologo.hpp"
#include <iostream>
#include <memory>
#include <string_view>
#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#endif

using namespace lookout;
static void emit(Coast& g,int room,int tick,int card) {
    auto& h=g.hero;
    int voice=g.speaker==&h ? 1 : g.speaker==&g.guard ? 2 : 0;
    int info[]={room,tick,card,g.screen.camera,h.pos.x,h.pos.y,int(h.facing),h.pose,
                h.walkFrame,g.guard.tick,int(g.guard.facing),g.fire.tick,voice,g.remaining,h.tick};
    std::cout.write(reinterpret_cast<const char*>(info),sizeof(info));
    std::cout.write(reinterpret_cast<const char*>(g.screen.pixels.data()),320*200*4);
}

int main(int argc,char** argv){
#ifdef _WIN32
    _setmode(_fileno(stdout),_O_BINARY);
#endif
    const auto flag=argc>1 ? std::string_view(argv[1]) : "";
    if(flag=="--portada"){
        auto view=std::make_unique<Coast>();
        prologue::Opening intro;
        intro.start();
        while(intro.active()){
            if(intro.tick%3==0){
                intro.draw(view->screen,false);
                emit(*view,10,intro.tick,intro.current());
            }
            intro.step();
        }
        return 0;
    }
    auto game=std::make_unique<Coast>();
    auto& g=*game;
    const bool phase=flag=="--fase";
    int requested=0, frame=0;
    if(phase && !(std::cin>>requested>>frame)) return 3;
    int page=0;
    std::u32string prior;
    for(int tick=0;tick<3200;++tick){
        if(!g.line.empty()&&g.line!=prior)++page;
        prior=g.line;
        if(phase?tick==requested:tick%3==0){
            const int fire=g.fire.tick;
            if(phase)g.fire.tick=frame*isla::ScriptClock::cycles(1);
            g.draw();
            g.fire.tick=fire;
            emit(g,int(g.location),tick,g.line.empty()?0:page);
            if(phase && !(std::cin>>requested>>frame))return 0;
        }
        if(g.location==Location::Dock&&g.hero.pos.x==346&&g.screen.camera==184)return 0;
        g.step();
    }
    return 1;
}
