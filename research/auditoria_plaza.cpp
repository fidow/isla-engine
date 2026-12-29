// LS 204, 203, 205 y 202. Compara los pasos y el traje real utilizado en la escena.
#include "game/cinematics/playa.hpp"
#include <iostream>

using namespace lookout;
using namespace lookout::departure;

int main(){
    Point ape,goal;
    int af,wait;
    while(std::cin>>ape.x>>ape.y>>af>>goal.x>>goal.y>>wait){
        Landing land;
        auto& gate=land.atlas.gate;
        auto where=Location::Plaza;
        auto& map=land.atlas.terrain(where);
        land.atlas.visitor.plazaSeen=true;
        land.visit.fed=5;
        Actor hero{guybrush,walkTarget(map,plaza::approach149).point,Front,{}};
        gate.ape.pos=walkTarget(map,ape).point;
        gate.ape.facing=Direction(af);
        gate.interact(149,Verb::Pull,hero,land.text,land.atlas.tribe);
        auto facing=[](const Actor& a){std::cout<<a.pos.x<<' '<<a.pos.y<<' '<<int(a.facing)<<' ';};
        int after=0;
        for(int i=0;i<200;++i){
            if(i==wait)land.atlas.walkOnFoot(hero,where,goal);
            bool climb=gate.phase==gate.ClimbNose;
            bool open=gate.held||gate.latched;
            int tiles=open?147:gate.phase==gate.Opening&&gate.frame>=gate.cycle?
                144+gate.frame/gate.cycle:gate.phase==gate.Closing&&gate.frame<2*gate.cycle?
                146-gate.frame/gate.cycle:climb&&gate.frame>=gate.pull?145+(gate.frame-gate.pull)/gate.cycle:0;
            int nose=open||(gate.phase==gate.Opening&&gate.frame>=gate.cycle)||
                (climb&&gate.frame>=gate.noseUp)?148:149;
            int cell=-1,pose=0;
            facing(hero);
            if(climb||gate.latched){
                auto actor=gate.climber();
                facing(actor);
                cell=actor.sampleLayers(climbing)[0];
                pose=actor.pose;
            }else{
                facing(gate.ape);
                if(i<wait)cell=hero.sampleLayers(guybrush)[0];
            }
            std::cout<<pose<<' '<<tiles<<' '<<nose<<' '<<gate.latched<<' '<<cell<<' ';
            if(gate.latched&&after++==14)break;
            for(int j=0;j<3;++j)land.advanceScene(hero,where,false,land.atlas.caves.random,624);
        }
        std::cout<<'\n';
    }
}
