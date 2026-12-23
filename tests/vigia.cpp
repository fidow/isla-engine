// Sonda para research/vigia.py. Sin dependencia de los discos de la copia.
#include "game/debug.hpp"
#include <iostream>

using namespace isla;
using namespace lookout;
int main(){
    Mirador start;
    int tick=0;
    while(start.hero.path.empty()&&tick<90){start.step();++tick;}
    if(start.hero.path.empty())return 2;
    std::cout<<tick<<' '<<start.hero.path.front().x<<' '<<start.hero.path.front().y<<'\n';

    auto g=debug::create(debug::destinations[debug::LookoutStart]);
    if(!g)return 3;
    for(int count=0;count<=3;++count){
        for(int i=0;i<3;++i)g->barTalk.memory.trials[i]=i<count?tavern::Progress::Acquired:tavern::Progress::Unknown;
        for(bool hasLetter:{false,true}){
            g->plunge.hasLetter=hasLetter;
            for(int y=0;y<144;y+=8)for(int x=0;x<320;x+=8){
                g->actions.cursor={x,y};
                std::cout<<(g->commandTitle().find(U"vigía")!=std::u32string::npos);
            }
            std::cout<<'\n';
        }
    }
    for(int steps=0;steps<=180;++steps){
        ScriptRandom draw;
        ReplyWait wait;
        wait.open(draw);
        for(int i=0;i<steps;++i)wait.step(draw);
        std::cout<<draw.first<<' '<<draw.second<<'\n';
    }
    for(int n=0;n<128;++n)for(auto delta:{Point{0,1},Point{0,0},Point{2,2},Point{3,2}}){
        Purse purse;
        purse.balance=5;
        for(int i=0;i<7;++i)purse.spentFlags[i]=(n&1<<i)!=0;
        purse.change(delta.x,delta.y);
        int flags=0;
        for(int i=0;i<7;++i)if(purse.spentFlags[i])flags|=1<<i;
        shipyard::Yard yard;
        yard.seen=7;
        std::cout<<purse.balance<<' '<<flags<<' '<<yard.cashMask(purse)<<'\n';
    }
}
