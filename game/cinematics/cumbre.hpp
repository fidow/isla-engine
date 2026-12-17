#pragma once
#include "game/puzzles/grieta.hpp"
#include "engine/core/random.hpp"

namespace lookout::departure {
// SC 45. Dos actores con destino propio y un reloj de tres pasos por ciclo.
struct SeaBirds {
    using L=Location;
    L previous=L::Jungle;
    Actor birds[2]={{gull,{},Front,{}},{gull,{},Front,{}}};
    ScriptRandom random;
    int clock=0;
    struct Bounds {
        int left,right,top,bottom;
        bool contains(Point p)const{
            return p.x>=left&&p.x<=right&&p.y>=top&&p.y<=bottom;
        }
    };
    static std::optional<Bounds> limits(L room){
        switch(room){
            case L::Beach:return Bounds{0,500,0,32};
            case L::Summit:return Bounds{0,450,35,88};
            case L::River:return Bounds{243,334,16,53};
            case L::Fort:return Bounds{20,300,25,66};
            default:if(remoteBeach(room))return Bounds{0,320,0,32};
        }
        return {};
    }
    void leave(){
        clock=0;
        for(auto& bird:birds){
            bird.path.clear();bird.pos={};bird.tick=0;bird.facing=Front;
        }
    }
    void step(L room,const Actor& hero){
        bool reset=previous!=room;
        if(reset){leave();previous=room;}
        auto bounds=limits(room);
        if(!bounds)return;
        if(!reset&&++clock<3)return;
        clock=0;
        auto [left,right,top,bottom]=*bounds;
        int camera=std::clamp(hero.pos.x,160,findRoom(int(room))->background.width-160);
        for(auto& bird:birds){
            if(reset){
                bird.pos={left+random(1+std::min(250,right-left)),top+random(1+bottom-top)};
            }else if(!bird.path.empty()){
                bird.advance(1,1);
                if(!bird.path.empty())continue;
            }
            Point next{bird.pos.x+random(51)-25,bird.pos.y+random(7)-3};
            if(room!=L::River){
                if(bird.pos.x-camera>100)next.x-=20;
                if(bird.pos.x-camera< -100)next.x+=20;
            }
            if(next.x<left)next.x=left+10;
            if(next.x>right)next.x=right-10;
            if(next.y<top)next.y=top+5;
            if(next.y>bottom)next.y=bottom-5;
            int dx=next.x-bird.pos.x,dy=next.y-bird.pos.y;
            if(dx||dy){
                bird.facing=std::abs(dx)>=std::abs(dy)?(dx<0?Left:Right):(dy<0?Back:Front);
                bird.path.push_back(next);
            }
        }
    }
    void draw(Screen& s,L room)const{
        if(previous==room&&limits(room))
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
