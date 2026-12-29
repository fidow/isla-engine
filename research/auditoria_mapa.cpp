// Sonda para auditoria_mapa.py. Avanza la escena sin los sorteos ambientales de las aves.
#include "game/cinematics/playa.hpp"
#include <iostream>

using namespace lookout;
using namespace lookout::departure;

static void pose(const Actor& actor){
    std::cout<<actor.pos.x<<' '<<actor.pos.y<<' '<<int(actor.facing)<<' ';
}

static void walk(){
    Point origin,monkey,target;
    int room,sector,wait,count,angle;
    std::cin>>room>>sector>>origin.x>>origin.y>>monkey.x>>monkey.y>>angle>>wait>>target.x>>target.y>>count;
    Landing land;
    Actions actions;
    auto& visit=land.visit;
    auto& atlas=land.atlas;
    auto where=Location(room);
    atlas.sector=sector;
    if(angle>=0){
        atlas.monkeyRoom=where;
        visit.fed=5;
        visit.following=true;
        visit.tiny.pos=monkey;
        visit.tiny.facing=Direction(angle);
    }
    Actor hero{hiker,origin,Front,{}};
    for(int i=0;i<count;++i){
        if(i==wait)land.click(target,false,hero,actions,0,where);
        int action=land.pending;
        for(int j=0;j<3;++j)land.advanceScene(hero,where,false,land.atlas.caves.random);
        std::cout<<int(where)<<' '<<action<<' ';
        pose(hero);pose(visit.tiny);
        if(where!=Location(room))break;
    }
}

static void leave(){
    Point origin,target;
    int door,fed,delay,wait,count,draws,early;
    std::cin>>door>>fed>>origin.x>>origin.y>>delay>>wait>>target.x>>target.y>>count>>draws>>early;
    Landing land;
    Actions actions;
    auto& visit=land.visit;
    auto& random=land.atlas.caves.random;
    auto where=Location::Grove;
    for(int i=0;i<draws;++i)random(2);
    Actor hero{guybrush,{178,106},Right,{}};
    visit.entrance=origin;
    visit.fed=fed;visit.following=true;visit.earlyFollow=early;
    visit.motion=GroveVisit::Follow;
    auto cycle=[&](){for(int j=0;j<3;++j)land.advanceScene(hero,where,false,land.atlas.caves.random);};
    for(int i=0;i<delay;++i)cycle();
    land.click(door==279?Point{25,81}:Point{304,98},false,hero,actions,0,where);
    for(int i=0;i<120&&where==Location::Grove;++i){
        cycle();
        pose(hero);pose(visit.ape);
    }
    if(where!=Location::Jungle)std::exit(2);
    for(int i=0;i<count;++i){
        if(i==wait)land.click(target,false,hero,actions,0,where);
        cycle();
        if(where!=Location::Jungle)std::exit(3);
        pose(hero);pose(visit.tiny);
        std::cout<<visit.following<<' '<<random.first<<' '<<random.second<<' ';
    }
}

static void hit(){
    Point origin,monkey;
    int face,active;
    std::cin>>origin.x>>origin.y>>monkey.x>>monkey.y>>face>>active;
    Landing land;
    auto& visit=land.visit;
    visit.tiny.pos=monkey;
    visit.tiny.facing=Direction(face);
    if(!active)visit.returning.emplace().wait=-2;
    Actions actions;
    for(int y=96;y<=104;++y)for(int x=136;x<168;++x){
        Actor hero{hiker,origin,Front,{}};
        land.atlas.cancelEntry(hero);
        land.click({x,y},false,hero,actions,0,Location::Jungle);
        std::cout<<land.pending<<' ';
    }
}

int main(){
    char mode;
    while(std::cin>>mode){
        if(mode=='M')walk();
        else if(mode=='S')leave();
        else if(mode=='C')hit();
        else return 1;
        std::cout<<'\n';
    }
}
