// Trajes de la sala 29 con los relojes de la consulta real de Isla.
#include "game/debug.hpp"
#include <iostream>

using namespace lookout;

static void line(int tick,const Actor& actor,int number,std::initializer_list<int> commands,
                 int overlay=0,int age=0){
    std::cout<<tick<<" "<<number;
    for(int cmd:commands)if(cmd)std::cout<<" "<<cmd;
    std::cout<<" -1";
    auto layers=actor.sampleLayers(actor.costume,0,false,overlay,0,{},true,
                                   Actor::OverlayTime::script(age));
    for(auto cell:layers)std::cout<<" "<<cell;
    std::cout<<"\n";
}

int main(){
    auto game=std::make_unique<Coast>();
    auto& shop=game->voodoo;
    auto& draw=game->training.record.scriptRandom;
    shop.enter(false,draw);
    shop.inside=shop.trials=true;
    shop.predict(true);
    int voices=0;
    for(int cycle=0;cycle<2000&&shop.active();++cycle){
        auto& lips=shop.lady.gesture;
        if(lips.action==4&&lips.steps<3)++voices;
        line(cycle,shop.lady,15,{shop.poseAge%shop.poseTime<3?shop.lady.pose:0,
              shop.armAge<3?shop.arms:0,lips.steps<3?lips.action:0},shop.arms,shop.armAge);
        line(cycle,shop.water,30,{shop.waterAge<3?shop.water.pose:0});
        if(shop.lightAge>=0)line(cycle,shop.light,76,{shop.lightAge<3?shop.light.pose:0});
        for(int t=0;t<3;++t)shop.step(game->screen,game->hero,true,false,true,draw);
    }
    return shop.active()||voices<10;
}
