// R47. La sala y el puntero provienen de la copia. Dibujar mediante Coast.
#include "game/partida.hpp"
#include <iostream>

int main(int argc,char** argv){
    using namespace lookout;
    const bool boxes=argc==2&&std::string_view(argv[1])=="--cajas";
    std::string name;
    int room, camera, x, y, mx, my, open;
    char key;
    while(std::cin>>name>>room>>camera>>x>>y>>mx>>my>>key>>open){
        Coast g;
        g.key('v');
        g.location=Location(room);
        g.hero.pos={x,y};
        g.hero.path.clear();
        g.shop.open=open;
        g.screen.camera=camera;
        g.screen.palette=findRoom(room)->colors;
        g.actions.cursor={mx,my};
        const bool bird=g.location==Location::House;
        if(bird)g.house.phase=hook::House::Phase::Bird;
        if(g.location==Location::HellHall)g.landing.stage=departure::Landing::Free;
        if(key!='-')g.key(key);
        if(boxes){
            int hit=Actions::hit({mx,my},bird?g.house.birdWidths:Actions::verbWidths);
            g.click({mx,my});
            std::cout<<name<<' '<<hit<<' '<<(bird?g.house.birdVerb:int(g.actions.selected))<<'\n';
            continue;
        }
        if(name.starts_with("orden_"))g.click({mx,my});
        g.draw();
        std::cout<<name;
        for(int p=144*320;p<189*320;++p){
            if(p>=152*320&&p%320>=150)continue;
            if(g.screen.pixels[p]&0xffffff)
                std::cout<<' '<<p<<' '<<(g.screen.pixels[p]&0xffffff);
        }
        std::cout<<'\n';
    }
}
