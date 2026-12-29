// Pantalla indexada para la sonda de los gestos de LS 202, 203 y 204.
#include "game/cinematics/playa.hpp"
#include <iostream>

using namespace lookout;
using namespace lookout::departure;

int main(){
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    std::array<isla::Color,256> indices{};
    for(int i=0;i<256;++i)indices[i]=i;
    Screen screen(indices.data(),{},font);
    screen.mask.height=144;
    int item,fed,side,pause;
    while(std::cin>>item>>fed>>side>>pause){
        GroveVisit visit;
        Dialogue text;
        Actor hero{guybrush,{178+side*72,106},side?Left:Right,{}};
        visit.ape.facing=side?Right:Left;
        visit.fed=fed;visit.following=fed>0;
        visit.offer=item==317?visit.Other:visit.Fruit;
        visit.offeredFruit=1;
        visit.beginApproach(hero);
        // Fijar la fase de la cola y la orden ejecutada al terminar el giro.
        visit.approachStage=visit.FaceEachOther;
        visit.ape.tick=3*(pause+1)-1;
        isla::ScriptRandom random;
        auto move=[&](){visit.step(hero,text,[&](int limit){return random(limit);});};
        move();
        for(int i=0;i<=(item==317?9:35);++i){
            screen.pixels.fill(254);
            visit.drawApe(screen,0);
            hero.render(screen,0,255,false);
            std::cout<<(visit.ape.pose?visit.ape.pose:3)<<' '<<(hero.pose?hero.pose:3)<<' ';
            for(int j=0;j<320*144;++j)if(screen.pixels[j]!=254)
                std::cout<<j<<' '<<screen.pixels[j]<<' ';
            std::cout<<'\n';
            for(int k=0;k<3;++k)move();
        }
    }
}
