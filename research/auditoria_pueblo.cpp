// Ejecutable local para cotejar la inmersión con auditoria_pueblo.py.
#include "game/debug.hpp"
#include <iostream>

using namespace lookout;
int main(int argc,char** argv){
    using Dive=pier::Fall;
    Dive dive;
    dive.phase=Dive::Tied;
    dive.player.pos={150,128};
    dive.player.facing=Front;
    dive.armed=true;
    Actions actions;
    tavern::Memory memory;
    isla::ScriptRandom random;
    bool original=argc==3;
    if(original){
        random.first=std::stoul(argv[1]);
        random.second=std::stoul(argv[2]);
    }
    dive.fauna.start(random);
    if(original){
        dive.enterCloseup();
        dive.leaveCloseup(random);
    }
    for(int t=0;t<=6005;++t){
        auto& water=dive.fauna;
        auto& pair=dive.passers;
        const auto& state=random;
        std::cout<<t<<" "<<state.first<<" "<<state.second;
        for(auto& f:water.fish)std::cout<<" "<<f.pos.x<<" "<<f.pos.y<<" "<<int(f.facing)<<" "<<f.pose;
        std::cout<<" "<<water.shoal.x<<" "<<water.shoal.y<<" "<<(water.speed>0);
        for(auto* w:{&pair.a,&pair.b}){
            std::cout<<" "<<w->actor.pos.x<<" "<<w->actor.pos.y<<" "<<int(w->actor.facing)
                     <<" "<<w->variant<<" "<<w->shirt<<" "<<w->trousers<<" "<<w->hair;
        }
        std::cout<<" "<<(pair.words.empty()?-1:pair.line)<<" "<<dive.player.pos.x<<" "<<dive.player.pos.y
                 <<" "<<(dive.phase==Dive::Lift)<<" "<<(dive.phase==Dive::Drowned)
                 <<" "<<(dive.pages.empty()?0:dive.pages.current().duration)
                 <<" "<<pair.words.remainingPages()<<"\n";
        if(t==6005||dive.phase==Dive::Lift)break;
        if(original)random(233);
        else if(argc>1&&t==std::stoi(argv[1])){
            if(argc==2)dive.click({127,120},true,actions);
            else{
                actions.selected=Verb(std::stoi(argv[2]));
                dive.click({std::stoi(argv[3]),std::stoi(argv[4])},false,actions);
            }
        }
        for(int i=0;i<isla::ScriptClock::cycles(1);++i)dive.step(memory,random);
    }
}
