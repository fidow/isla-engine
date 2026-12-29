// Entrada de la sala 38 y conversación con el vigía. Salida binaria.
#include "game/debug.hpp"
#include <cstdlib>
#include <iostream>
#include <string_view>
#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#endif

using namespace lookout;

static void cycles(Coast& g,int n=1){
    for(int i=0;i<isla::ScriptClock::cycles(n);++i)g.step();
}
static void emit(Coast& g,int tick,int phase){
    const int saved=g.fire.tick;
    g.fire.tick=isla::ScriptClock::cycles((tick+phase)%4);
    g.draw();
    g.fire.tick=saved;
    const auto& t=g.talk;
    int voice=t.paused()||t.pages.empty()?0:t.pages.current().voice==Voice::Player?1:2;
    const int meta[]={tick,g.hero.pos.x,g.hero.pos.y,int(g.hero.facing),int(g.guard.facing),
                      voice,t.age(),int(t.options().size()),int(t.active()),
                      voice?60+3*t.pages.current().characters():0,voice?t.pages.current().initial:0};
    std::cout.write(reinterpret_cast<const char*>(meta),sizeof(meta));
    std::cout.write(reinterpret_cast<const char*>(g.screen.pixels.data()),320*200*4);
}

int main(int argc,char** argv){
#ifdef _WIN32
    _setmode(_fileno(stdout),_O_BINARY);
#endif
    if(argc!=4&&argc!=5)return 1;
    const std::string_view route=argv[1];
    const int count=std::atoi(argv[2]),phase=std::atoi(argv[3]);
    const bool guide=route=="guia";
    const bool explore=route.starts_with("muelle_")||route.starts_with("mapa_");
    if(guide!=(argc==5))return 1;
    const int move=guide?std::atoi(argv[4]):-1;
    const bool absent=route=="vacio"||route=="nadie";
    const bool trials=absent||route=="carta"||route=="pregunta"||route=="respuesta";
    const bool map=trials||route=="mapa"||route.starts_with("mapa_");
    auto game=debug::create(debug::destinations[map?debug::Map:debug::DockStart]);
    if(!game)return 2;
    auto& g=*game;
    if(trials){
        debug::trials(g);
        g.plunge.hasLetter=!absent;
    }
    if(guide){
        g.trail.start();
        while(g.trail.room()!=85)g.trail.nextLeg();
        g.trail.music=true;
    }
    g.screen.camera=0;
    g.hero.pos=map?island::approach868:Point{9,76};
    if(!map)g.dockPath={};
    g.click(map?Point{76,115}:Point{15,75});
    for(int t=0;t<180&&g.location!=Location::Lookout;++t)g.step();
    if(g.location!=Location::Lookout)return 3;
    cycles(g);
    if(explore){
        cycles(g,41);
        if(route.ends_with("_mirar")){
            g.click({111,165});
            g.click({103,83});
        }else g.click(route.ends_with("_escaleras")?Point{247,131}:Point{313,90});
        cycles(g);
    }else if(trials&&route!="vacio"&&route!="carta"){
        cycles(g,41);
        g.click({103,83},true);
        cycles(g);
        if(route=="respuesta"){
            for(int t=0;t<300&&!g.talk.active();++t)cycles(g);
            for(int t=0;t<300&&g.talk.active();++t)cycles(g);
            if(!g.talk.memory.governorAsked||g.talk.active())return 5;
            g.click({103,83},true);
            cycles(g);
        }
    }else if(!map&&route!="muelle"&&!guide){
        cycles(g,41);
        g.click({103,83},true);
        cycles(g);
        if(route!="vigia"){
            for(char key:route){
                for(int t=0;t<300&&g.talk.options().empty();++t)cycles(g);
                if(g.talk.options().empty()||key<'1'||key>'5')return 4;
                g.key(key);
            }
        }
    }
    for(int i=0;i<count;++i){
        if(guide&&(g.trail.room()!=85||g.music()!=&trailMusic))return 6;
        emit(g,i,phase);
        if(i+1==move)g.click({313,90});
        cycles(g);
    }
}
