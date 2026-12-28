// Seguimiento del actor 2. Usar con contraste_isla_seguir.py.
#include "game/cinematics/playa.hpp"
#include "game/seguimiento_mono.hpp"
#include <iostream>
#include <sstream>
#include <string_view>
using namespace lookout;
using namespace lookout::departure;

static void borders(){
    for(auto e:Atlas::edges)if(e.from<Atlas::Sea){
        for(int room=2;room<=6;++room)for(auto& o:findRoom(room)->objects)if(o.id==e.id){
            Landing land;
            auto& atlas=land.atlas;
            auto& visit=land.visit;
            auto where=Location(room);
            atlas.sector=e.from;
            atlas.monkeyRoom=where;
            const auto& map=atlas.terrain(where);
            Point goal{o.origin.x+o.size.x/2,o.origin.y+o.size.y/2};
            Actor hero{hiker,nearest(map,goal).point,Front,{}};
            Point from=nearest(map,{hero.pos.x+5,hero.pos.y-3}).point;
            visit.fed=5;
            visit.following=true;
            visit.tiny.pos=from;
            atlas.finish(hero,where,e.id,Verb::Walk,land.gap,visit,land.text);
            std::cout<<room<<' '<<e.id<<' '<<from.x<<' '<<from.y<<' '
                     <<int(atlas.monkeyRoom)<<' '<<visit.tiny.pos.x<<' '<<visit.tiny.pos.y<<'\n';
        }
    }
}

// Se reutilizan la posición de MONO o COMPANION y el traje propio de la
// sala. La partida completa se comprueba por separado en tests/mapa_mono.hpp.
static bool reload(int room,Actor& actor,isla::RoomWalk& motion,int& clock){
    std::ostringstream data;
    writeFollower(data,actor,motion,clock);
    std::istringstream input(data.str());
    std::string tag;
    Actor restored{actor.costume,actor.pos,Front,{}};
    isla::RoomWalk walk;
    if(!(input>>tag)||tag!="SC43"||
       !readFollower(input,restored,walk,clock,*findRoom(room),room==12))return false;
    std::ostringstream check;
    writeFollower(check,restored,walk,clock);
    if(check.str()!=data.str())return false;
    actor.facing=restored.facing;
    actor.tick=restored.tick;
    actor.walkFrame=restored.walkFrame;
    actor.path=std::move(restored.path);
    motion=std::move(walk);
    return true;
}

int main(int argc,char** argv){
    if(argc==2&&std::string_view(argv[1])=="--bordes"){borders();return 0;}
    bool restore=argc==2&&std::string_view(argv[1])=="--recarga";
    if(!restore&&argc!=1)return 2;
    int n,room,angle,speed;
    Point origin;
    while(std::cin>>room>>origin.x>>origin.y>>angle>>speed>>n){
        GroveVisit visit;
        PlazaGate gate;
        auto& actor=room==12?gate.ape:visit.tiny;
        actor.pos=origin;
        actor.facing=Direction(angle);
        Actor hero{hiker,{},Front,{}};
        int pending=0;
        visit.fed=5;
        visit.following=true;
        const auto& map=Atlas::mask(Location(room),Atlas::Foot);
        for(int i=0;i<n;++i){
            if(!(std::cin>>hero.pos.x>>hero.pos.y))return 2;
            for(int j=0;j<3;++j){
                if(room==12)gate.step(hero,pending,true,map);
                else visit.mapStep(hero,speed,[](int){return 0;},*findRoom(room),map);
                if(restore&&!reload(room,actor,room==12?gate.apeWalk:visit.tinyWalk,
                                    room==12?gate.followTick:visit.followTick))return 3;
                std::cout<<actor.pos.x<<' '<<actor.pos.y<<' '<<int(actor.facing)<<' ';
            }
        }
        std::cout<<'\n';
    }
}
