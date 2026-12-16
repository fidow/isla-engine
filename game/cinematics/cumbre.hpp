#pragma once
#include "game/puzzles/grieta.hpp"

namespace lookout::departure {
// SC 45. Dos actores con destino y tiempos propios, sin afectar a la semilla del mono.
struct SeaBirds {
    using L=Location;
    L previous=L::Jungle;
    Actor birds[2]={{gull,{},Right,{}},{gull,{},Left,{}}};
    unsigned seed=851;
    int random(int n){
        seed=1664525u*seed+1013904223u;
        return int((seed>>8)%unsigned(n+1));
    }
    void step(L room,const Actor& hero){
        bool reset=previous!=room;
        previous=room;
        int left=0,right=320,top=0,bottom=32;
        switch(room){
            case L::Beach:right=500;break;
            case L::Summit:right=450;top=35;bottom=88;break;
            case L::River:left=243;right=334;top=16;bottom=53;break;
            case L::Fort:left=20;right=300;top=25;bottom=66;break;
            default:return;
        }
        int camera=std::clamp(hero.pos.x,160,findRoom(int(room))->background.width-160);
        for(auto& bird:birds){
            if(reset){
                bird.pos={left+random(std::min(250,right-left)),top+random(bottom-top)};
                bird.path.clear();
            }
            if(bird.path.empty()){
                Point next{bird.pos.x+random(50)-25,bird.pos.y+random(6)-3};
                if(room!=L::River){
                    if(bird.pos.x-camera>100)next.x-=20;
                    if(bird.pos.x-camera< -100)next.x+=20;
                }
                if(next.x<left)next.x=left+10;
                if(next.x>right)next.x=right-10;
                if(next.y<top)next.y=top+5;
                if(next.y>bottom)next.y=bottom-5;
                bird.path.push_back(next);
            }
            bird.step(1,1);
        }
    }
    void draw(Screen& s,L room)const{
        if(previous==room&&(room==L::Summit||room==L::Beach||room==L::River||room==L::Fort))
            for(auto& bird:birds)bird.render(s,0,255,false,false,nullptr,bird.path.empty()?28:27);
    }
};

struct SummitScene {
    bool broken=false;
    int frame=0,stairTicks=0;
    bool busy()const{return frame||stairTicks;}
    void finish(Actor& hero,Dialogue& text){
        hero.pos={313,121};hero.facing=Front;hero.path.clear();
        frame=0;broken=true;
        CrackPuzzle::say(text,"rubberTree");
    }
    // LS 204 y 205. La altura es acumulativa. El rebote incluye dos arcos de 15 pasos.
    bool step(Actor& hero,Dialogue& text){
        if(!frame){
            if(broken||nearest(summit::scene.map,hero.pos).area!=7)return false;
            hero.path.clear();hero.walk(summit::scene.map,{343,121});frame=-1;
        }
        if(frame<0){
            hero.step(8,2);
            if(hero.path.empty()){frame=1;hero.facing=Front;}
        }else if(++frame>=245)finish(hero,text);
        return true;
    }
    Point position(Point base)const{
        if(frame<50)return base;
        auto sum=[](int n){return n*(n+1)/2;};
        if(frame<=64)return {343,121+sum(frame-49)};
        if(frame<=174)return {343,241};
        if(frame<=182)return {343,241-15*(frame-174)};
        if(frame<=197){
            int remaining=198-frame;
            return {328+remaining,1+sum(remaining-1)};
        }
        int n=std::min(15,frame-197);
        return {328-n,1+sum(n)};
    }
    void draw(Screen& s,const Actor& hero,bool talking)const{
        auto paint=[&](int id){
            auto& [pixels,at]=summit::layers.at(id);
            s.tile(pixels,at,0);
        };
        if(broken||frame>0)paint(broken?131:std::min(131,127+frame));
        if(!frame)hero.render(s,0,140,false,talking);
        else{
            Actor falling=hero;
            falling.pos=position(hero.pos);
            falling.render(s,0,140,false);
            if(frame>=65&&frame<243){
                paint(132);
                if(frame>=80)paint(std::min(137,133+frame-80));
            }
        }
    }
};
}
