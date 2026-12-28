// Fotogramas VGA del peaje para contraste_comercio_puente.py.
#include "game/partida.hpp"
#include <iostream>

int main(){
    using namespace lookout;
    using Stage=bridge::Toll::Stage;
    std::array<Color,256> indices{};
    for(int i=0;i<256;++i)indices[i]=i;
    Screen screen(indices.data(),bridge::scene.mask,font,prologue::smallFont,prologue::smallHeight);
    auto frame=[&](int action,int clock){
        std::cout<<action<<' '<<clock;
        for(int p=0;p<320*144;++p)if(screen.pixels[p]!=127)
            std::cout<<' '<<p<<' '<<screen.pixels[p];
        std::cout<<'\n';
    };
    bridge::Toll toll;
    toll.enter(0);
    for(int t=0;t<500&&!toll.shout;++t)toll.warningStep([]{return 0;});
    if(!toll.shout)return 1;
    screen.pixels.fill(127);
    toll.speech(screen,bridge::lines.at(bridge::Cue::none).front(),2);
    frame(0,toll.shout);
    Actor hero{guybrush,{91,125},Right,{}};
    Kitchen kitchen;
    kitchen.place[Kitchen::Fish]=Kitchen::Bag;
    toll.give(Kitchen::Fish,kitchen);
    toll.pages.clear();
    for(int tick=0;tick<550&&toll.active();++tick){
        if(tick%3==0&&(toll.stage==Stage::HandOver||
           (toll.stage==Stage::Walk&&toll.animation==30)||toll.stage==Stage::Reaction)){
            screen.pixels.fill(127);
            toll.drawGuard(screen);
            frame(toll.guard.pose,tick);
        }
        toll.step(hero);
    }
    return toll.active()?2:0;
}
