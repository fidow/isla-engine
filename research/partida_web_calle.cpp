// Calle baja. Las fases de los tres trajes y las ventanas proceden de la
// primera lectura de la partida. El motor calcula la marcha y la cámara.
#include "game/debug.hpp"
#include <iostream>
#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#endif
using namespace lookout;

static void emit(Coast& g,int t,int walker){
    g.draw();
    const auto& h=g.hero;
    const auto& pages=g.talk.pages;
    const auto& p=g.town.traffic.walkers.at(walker);
    const int info[]={t,g.screen.camera,h.pos.x,h.pos.y,int(h.facing),h.walkFrame,
                      pages.empty()?0:1,pages.empty()?0:pages.current().characters(),
                      g.town.citizen.tick,g.town.gang.tick,g.town.rodent.tick,
                      p.source,p.target,p.variant,p.shirt,p.trousers,p.hair,
                      int(p.visible()),p.actor.pos.x,p.actor.pos.y,int(p.actor.facing),p.actor.walkFrame,
                      int(p.door(453)),int(p.door(452))};
    std::cout.write(reinterpret_cast<const char*>(info),sizeof(info));
    std::cout.write(reinterpret_cast<const char*>(g.screen.pixels.data()),320*200*4);
}

int main(){
#ifdef _WIN32
    _setmode(_fileno(stdout),_O_BINARY);
#endif
    int id,age,before,frames,seller,gang,rat,windows,x,camera,wait,walker,facing;
    isla::ScriptRandom seed;
    if(!(std::cin>>id>>age>>before>>frames>>seller>>gang>>rat>>windows>>x>>camera
                 >>wait>>walker>>seed.first>>seed.second>>facing))return 1;
    if(walker<4||walker>8||facing<0||facing>3)return 1;
    auto game=debug::create(debug::destinations[debug::StreetStart]);
    if(!game)return 2;
    auto& g=*game;
    g.hero.pos={x,130};g.hero.facing=Right;
    g.town.path.reset(g.hero,street::scene);
    g.screen.camera=camera;
    g.shop.blade.held=g.shop.blade.paid=true;
    g.shop.spade.held=g.shop.spade.paid=true;
    g.townList=true;
    for(const auto& item:g.inventorySlots()){
        if(item.id!=id)continue;
        g.click({111,165});
        g.click(item.origin);
        break;
    }
    if(g.talk.pages.empty()||g.talk.pages.blocksInput()||g.talk.pages.current().cue!=id)return 3;
    auto phase=[&](int n,int length){return ScriptClock::cycles((n+length-age)%length);};
    g.town.citizen.tick=phase(seller,13);
    g.town.rodent.tick=phase(rat,23*11);
    g.town.gang.tick=phase(gang,16);
    for(int i=0;i<10;++i)g.town.lights[i]=(windows>>i)&1;
    int active;
    if(!(std::cin>>active)||active<0||active>5)return 4;
    int tracked=walker-4;
    for(int t=-age;t<frames;++t){
        if(t==0){
            auto& traffic=g.town.traffic;
            traffic.next=walker-4;
            traffic.walkers[walker-4].actor.facing=Direction(facing);
            traffic.delay=isla::ScriptClock::delay(wait);
            traffic.rolls=seed;
            // Una nueva espera de SC 47 puede solaparse con recorridos
            // anteriores. Se vuelve al sorteo de cada LS 208 que sigue activo.
            for(int j=0;j<active;++j){
                int n,cycles,initial;
                FootTraffic start;
                if(!(std::cin>>n>>cycles>>initial>>start.rolls.first>>start.rolls.second)
                   ||n<4||n>8||cycles<0||cycles>512||initial<0||initial>3)return 5;
                if(!j)tracked=n-4;
                auto& p=traffic.walkers[n-4];
                p.actor.facing=Direction(initial);
                start.rolls(233);
                start.spawn(p);
                for(int i=0;i<isla::ScriptClock::cycles(cycles);++i)p.step();
                if(!p.active())return 6;
            }
            // Durante la espera, SC 156 hace un sorteo antes del SC 47.
            for(int i=0;i<traffic.delay;i+=isla::ScriptClock::cycles(1))traffic.rolls(233);
        }
        if(t>=0)emit(g,t,tracked);
        if(t==before-1)g.click({319,131});
        for(int i=0;i<ScriptClock::cycles(1);++i)g.step();
    }
}
