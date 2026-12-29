// Fotogramas indexados, sin fondo ni interfaz. Complemento de auditoria_imagen_isla.py.
#include "game/cinematics/playa.hpp"
#include <iostream>

using namespace lookout;
using namespace lookout::departure;

static void output(const Screen& screen,int height){
    for(int i=0;i<320*height;++i)if(screen.pixels[i]!=254)
        std::cout<<i<<' '<<screen.pixels[i]<<' ';
    std::cout<<'\n';
}

static void scope(Screen& screen,int room,int angle){
    Telescope spyglass;
    Dialogue text;
    Actor hero{guybrush,room==11?Point{204,103}:Point{262,122},Front,{}};
    spyglass.start(Location(room),hero,text,false,false,angle,false);
    for(int i=0;i<10&&spyglass.stage==spyglass.Approach;++i)spyglass.step(hero,text);
    for(int i=0;i<80&&spyglass.busy();++i){
        if(spyglass.stage==spyglass.Observe){
            text.clear();
            spyglass.step(hero,text);
        }
        screen.pixels.fill(254);
        spyglass.draw(screen,hero);
        output(screen,144);
        for(int j=0;j<3;++j)spyglass.step(hero,text);
    }
}

static void birds(Screen& screen,int stage,int count,Point hero,int origin){
    Vultures flock;
    flock.stage=stage;
    flock.enter(hero);
    if(origin)flock.birds[0].pos.y=origin;
    for(int i=0;i<count;++i){
        screen.pixels.fill(254);
        drawVultures(screen,flock);
        for(const auto& b:flock.birds)
            std::cout<<b.visible<<' '<<b.pos.x<<' '<<b.pos.y<<' '<<b.pose<<' '<<b.scale<<' '<<b.costume<<' ';
        output(screen,200);
        for(int j=0;j<3;++j)flock.step(hero,true);
    }
}

int main(){
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    std::array<isla::Color,256> indices{};
    for(int i=0;i<256;++i)indices[i]=i;
    Screen screen(indices.data(),{},font);
    int room,caseId;
    while(std::cin>>room>>caseId){
        screen.mask.height=room==11||room==16?144:200;
        if(room==11||room==16)scope(screen,room,caseId);
        else if(room==1||room==2){
            int x,y,origin;
            if(!(std::cin>>x>>y>>origin))return 1;
            birds(screen,room,caseId,{x,y},origin);
        }
        else return 1;
    }
}
