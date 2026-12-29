// Desde el comienzo de SC 104 en LF 87 hasta recuperar el control en LF 20.
// Una fila por ciclo de tres pasos. Las posturas 6 a 8 son gestos explícitos.
#include "game/debug.hpp"
#include <iostream>

using namespace lookout;
using namespace lookout::departure;

int main(){
    auto game=debug::create(debug::destinations[debug::PartThree]);
    if(!game)return 1;
    auto& land=game->landing;
    for(int cycle=0;cycle<1100;++cycle){
        game->draw();
        auto phase=land.stage;
        int room=phase==Landing::Flight?87:phase==Landing::Title?98:20;
        int who=0,x=0,y=0,facing=0,gesture=0,scale=0;
        std::u32string voice;
        if(phase==Landing::Flight){
            who=1;x=164;y=land.flight.y;facing=isla::Front;scale=land.flight.scale;
        }else if(phase==Landing::Title){
            if(game->music()!=&landingMusic)return 2;
        }else if(phase!=Landing::Buried){
            if(game->music()||game->hero.pos!=Point{344,105})return 3;
            who=phase<=Landing::Retreat?2:7;
            auto& actor=who==2?land.animal:land.guest;
            x=actor.pos.x;y=actor.pos.y;facing=actor.facing;gesture=actor.pose?actor.pose:actor.path.empty()?3:2;
            if(phase==Landing::Calls)voice=lines.at("beachVisit0").at(land.tick/Landing::callTime);
            else if(!land.text.empty())voice=land.text.current().text;
        }
        std::cout<<room<<" "<<game->screen.camera<<" "<<who<<" "<<x<<" "<<y<<" "<<facing
                 <<" "<<gesture<<" "<<scale;
        for(auto c:voice)std::cout<<" "<<int(c);
        std::cout<<"\n";
        if(phase==Landing::Buried)return 0;
        for(int i=0;i<isla::ScriptClock::cycles(1);++i)game->step();
    }
    return 4;
}
