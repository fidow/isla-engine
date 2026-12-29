#pragma once
#include "game/puzzles/grieta.hpp"
#include "engine/core/random.hpp"
#include "engine/animation/walk.hpp"

namespace lookout::departure {
// SC 45. Dos actores con destino propio y un reloj de tres pasos por ciclo.
struct SeaBirds {
    using L=Location;
    L previous=L::Jungle;
    Actor birds[2]={{gull,{},Front,{}},{gull,{},Front,{}}};
    ScriptRandom random;
    struct Flight {
        isla::Stride leg;
        int elapsed=0;
        void begin(Point p,Point goal){
            leg.begin(p,goal,{1,1});
            elapsed=0;
        }
        void step(Actor& bird){
            // En un tramo de un solo paso WaitForActor retiene la pose
            // hasta el siguiente ciclo, aunque ya se vea en la meta.
            if(elapsed==1&&bird.pos==leg.to){bird.path.clear();return;}
            bird.facing=isla::WalkCycle::turn(bird.facing,leg.velocity);
            bird.pos=leg.advance(bird.pos);
            ++elapsed;
            if(elapsed>1&&bird.pos==leg.to)bird.path.clear();
        }
        bool restore(const Actor& bird,Point from,int cycles){
            if(cycles<0||cycles>47||bird.path.size()!=1||bird.path.front()==from)return false;
            auto to=bird.path.front();
            if(std::abs(from.x-to.x)>45||std::abs(from.y-to.y)>5)return false;
            begin(from,to);
            for(;elapsed<cycles;++elapsed){
                from=leg.advance(from);
                if(from==to&&!(elapsed==0&&cycles==1))return false;
            }
            return from==bird.pos;
        }
    };
    Flight flight[2];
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
    void step(L room,const Actor& hero,ScriptRandom& shared){
        if(limits(room))random=shared;
        step(room,hero);
        if(limits(room))shared=random;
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
        for(int i=0;i<2;++i){
            auto& bird=birds[i];
            if(reset){
                bird.pos={left+random(1+std::min(250,right-left)),top+random(1+bottom-top)};
            }else if(!bird.path.empty()){
                flight[i].step(bird);
                if(!bird.path.empty())continue;
            }
            // Un destino idéntico no bloquea WaitForActor en 01AC.
            Point next;
            do{
                next={bird.pos.x+random(51)-25,bird.pos.y+random(7)-3};
                if(room!=L::River){
                    if(bird.pos.x-camera>100)next.x-=20;
                    if(bird.pos.x-camera< -100)next.x+=20;
                }
                if(next.x<left)next.x=left+10;
                if(next.x>right)next.x=right-10;
                if(next.y<top)next.y=top+5;
                if(next.y>bottom)next.y=bottom-5;
            }while(next==bird.pos);
            flight[i].begin(bird.pos,next);
            bird.path.push_back(next);
        }
    }
    void draw(Screen& s,L room)const{
        if(previous==room&&limits(room))
            for(auto& bird:birds)bird.render(s,0,255,room==L::Beach||remoteBeach(room),false,
                                              nullptr,bird.path.empty()?28:27);
    }
};

struct SummitScene {
    // LF 11 LS 205. El primer dibujo de 128 corresponde al paso 1.
    static constexpr int cycle=isla::ScriptClock::cycles(1),stairDuration=3*cycle;
    static constexpr int fallAt=1+4*cycle+isla::ScriptClock::delay(30)+isla::ScriptClock::delay(60);
    static constexpr int windowAt=fallAt+15*cycle,buttonsAt=windowAt+isla::ScriptClock::delay(30);
    static constexpr int bounceAt=buttonsAt+5*cycle+isla::ScriptClock::delay(180);
    static constexpr int closeAt=bounceAt+(8+15+15)*cycle+isla::ScriptClock::delay(60);
    static constexpr int speakerAt=closeAt+2*cycle;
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
        }else if(++frame>=speakerAt)finish(hero,text);
        return true;
    }
    Point position(Point base)const{
        if(frame<fallAt)return base;
        auto sum=[](int n){return n*(n+1)/2;};
        if(frame<windowAt)return {343,121+sum(1+(frame-fallAt)/cycle)};
        if(frame<bounceAt)return {343,241};
        int step=(frame-bounceAt)/cycle;
        if(step<8)return {343,241-15*(step+1)};
        if(step<23){
            int remaining=23-step;
            return {328+remaining,1+sum(remaining-1)};
        }
        int n=std::min(15,step-22);
        return {328-n,1+sum(n)};
    }
    void draw(Screen& s,const Actor& hero,bool talking)const{
        auto paint=[&](int id){
            auto& [pixels,at]=summit::layers.at(id);
            s.tile(pixels,at,0);
        };
        if(broken||frame>0)paint(broken?131:std::min(131,128+(frame-1)/cycle));
        if(!frame)hero.render(s,0,140,false,talking);
        else{
            Actor falling=hero;
            falling.pos=position(hero.pos);
            falling.render(s,0,140,false);
            if(frame>=windowAt&&frame<closeAt){
                paint(132);
                if(frame>=buttonsAt)paint(std::min(137,133+(frame-buttonsAt)/cycle));
            }
        }
    }
};
}
