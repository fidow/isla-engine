// Ciclos de SC 97 y 98 para reloj_duelo.py, sin pasar por la interfaz.
#include "game/rooms/camino.hpp"
#include "game/rooms/gimnasio.hpp"
#include <iostream>

using namespace isla;
using namespace lookout;

static int strike(audio::Effects& effects){
    const audio::Effect* hits[]={
        &sounds::effect0038,&sounds::effect0039,&sounds::effect0040,&sounds::effect0041
    };
    for(int i=0;i<4;++i)if(effects.playing(*hits[i]))return i+38;
    return 0;
}

// SC 57. Conservar el generador de la clase entera desde 10AC hasta 14BC.
// Se omiten las páginas sin ataques, igual que en el ensayo del planificador.
static int lesson(){
    gym::Training coach;
    auto& seed=coach.record.scriptRandom;
    if(!(std::cin>>seed.first>>seed.second))return 1;
    while(TextSpeed::level()!=6)TextSpeed::change(6-TextSpeed::level());
    coach.lesson();
    while(!coach.pages.empty()){
        if(!coach.striking()){coach.pages.advance();continue;}
        audio::Effects effects{};
        coach.animateLesson(effects);
        if(int sound=strike(effects)){
            auto m=coach.move;
            std::cout<<m.feet<<' '<<m.blade<<' '<<m.opponent<<' '<<m.parry<<' '<<sound<<'\n';
        }
        coach.pages.step();
    }
    std::cout<<seed.first<<' '<<seed.second<<'\n';
    return 0;
}

int main(int argc,char** argv){
    if(argc==2&&std::string_view(argv[1])=="--clase")return lesson();
    int rival,practice,won,last;
    unsigned first,second;
    while(std::cin>>rival>>practice>>won>>last>>first>>second){
        duel::Record history;
        history.practice=practice;
        history.scriptRandom={first,second};
        duel::Encounter bout;
        bout.fight.master=rival==5;
        bout.playerPoint=won!=0;
        if(last)(won?bout.fight.player:bout.fight.rival)=bout.fight.target();
        bout.fence(history);
        std::cout<<bout.animation<<' '<<history.practice<<' '
                 <<history.scriptRandom.first<<' '<<history.scriptRandom.second;
        for(int t=0;bout.animation;++t){
            auto a=bout.speaker(Voice::Player),b=bout.speaker(Voice::Other);
            auto& p=bout.passes.at(std::min(bout.elapsed()/bout.passTicks,bout.passCount-1));
            audio::Effects effects{};
            bout.step(history,effects);
            int sound=strike(effects);
            if(effects.active()!=(sound!=0))return 2;
            if(t%5==0)
                std::cout<<' '<<a.x<<' '<<a.y<<' '<<b.x<<' '<<b.y<<' '
                         <<p.feet<<' '<<p.blade<<' '<<p.opponent<<' '<<p.parry<<' '<<sound;
            else if(sound)return 3;
        }
        std::cout<<'\n';
    }
}
