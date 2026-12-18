#pragma once
#include "engine/animation/walk.hpp"
#include "engine/navigation/crossing.hpp"
#include "engine/core/sequence.hpp"
#include "engine/core/script_clock.hpp"
#include "recursos.hpp"
namespace lookout {
class Mirador {
    static constexpr int top=16;
    isla::WalkCycle approach;
    isla::AreaPath trail;
protected:
    bool lookoutMoving()const{return !hero.path.empty()||approach.turnTicks;}
    void walkToObject(int id){
        for(const auto& object:scene.objects)if(object.id==id){
            walkTo(object.approach,object.facing);
            return;
        }
    }
    void walkTo(Point goal,int facing=-1){
        auto finish=walkTarget(walkmap,goal,trail.destination);
        // BDD6–BE22. No se pierde el avance fraccionario al repetir
        // el destino ni al señalar la posición actual durante la marcha.
        if(finish.area<0)return;
        if(!hero.path.empty()&&finish.point==hero.path.back()&&facing==approach.arrival)return;
        if(finish.point==hero.pos){
            if(facing<0||hero.facing==facing)return;
            hero.path.clear();
            trail.legs.clear();
            approach={};approach.arrival=facing;approach.turnTicks=3;
            hero.walkFrame=-1;
            return;
        }
        approach={};approach.arrival=facing;hero.walkFrame=-1;
        hero.path=trail.plan(walkmap,hero.pos,finish);
        hero.tick=hero.pose=0;
    }
    void moveLookout(){
        auto before=hero.pos;
        approach.stepTo(hero,[this]{return heroScale();});
        if(before!=hero.pos||hero.path.empty())trail.advance(walkmap,before,hero.path.size());
    }
private:
    int heroScale()const{
        auto& area=walkmap.areas.at(nearest(walkmap,hero.pos).area);
        return scene.actorScale(area,hero.pos.y);
    }
    // 0A353 y 0A43F. El texto centrado queda limitado por el borde más cercano.
    int speechCenter()const{return std::clamp(speaker->pos.x,80,240);}
    int speechWidth()const{
        const int center=speechCenter();
        return std::min(314,2*std::min(center,318-center)-1);
    }
    Sequence introduction(){
        co_yield isla::ScriptClock::delay(60);
        openingStarted=true;
        walkTo({257,92});
        while(!hero.path.empty())co_yield 1;
        hero.facing=Front;
        co_yield isla::ScriptClock::delay(30);
        for(int action:{7,8}){
            hero.pose=action;
            hero.tick=0;
            co_yield isla::ScriptClock::delay(30);
        }
        // LS 203, 0034–0038. La orden de caminar sustituye la pose sin espera.
        walkToObject(498);
        while(lookoutMoving())co_yield 1;
        for(int i=0;i<12;++i){
            if(i==1)guard.facing=Front;
            if(i==3){guard.facing=Right;co_yield isla::ScriptClock::cycles(2);}
            if(i==9){
                walkTo({244,106});
                guard.facing=Left;
                while(!hero.path.empty())co_yield 1;
                co_yield isla::ScriptClock::delay(60);
                hero.facing=Left;
            }
            constexpr bool heroSpeaks[]={true,false,true,false,true,false,false,true,false,true,false,true};
            speaker=heroSpeaks[i]?&hero:&guard;
            for(const auto& page:opening.at(i)){
                line=page;
                int characters=0;
                for(const auto& row:openingLines())characters+=int(row.size());
                remaining=isla::TextSpeed::ticks(characters);
                while(remaining>0){
                    co_yield 1;
                    --remaining;
                }
            }
            speaker=nullptr;
            line.clear();
        }
        walkToObject(494);
        while(lookoutMoving())co_yield 1;
        stairsReached=true;
    }
public:
    Screen screen{palette,foreground,font};
    Actor hero{guybrush,{320,72},Front};
    Actor guard{watchman,{107,106},Left};
    Actor fire{bonfire,{134,97},Right};
    Actor* speaker=nullptr;
    std::u32string line;
    int remaining=0;
    bool freeWalk=false,stairsReached=false,openingStarted=false;
    Sequence openingScene=introduction();
    // LS 203 inicia la primera pausa al entrar en la sala.
    Mirador(){openingScene.advance();}
    Mirador(const Mirador&)=delete;
    std::vector<std::u32string> openingLines()const{
        return screen.speechLines(line,speaker?speechWidth():290);
    }
    void exploreLookout(){
        freeWalk=true;
        speaker=nullptr;
        line.clear();
        remaining=0;
        guard.facing=Left;
        approach={};hero.walkFrame=-1;
        hero.path.clear();
        hero.pose=0;
        hero.pos=nearest(walkmap,hero.pos).point;
        resetLookoutPath();
    }
    void resetLookoutPath(){
        hero.path.clear();
        approach={};hero.walkFrame=-1;
        trail={};
        trail.current=trail.destination=nearest(walkmap,hero.pos).area;
    }
    void click(Point p){
        if(!freeWalk&&!openingScene.done()){
            if(speaker)remaining=0;
            return;
        }
        if(p.y>=top&&p.y<top+background.height){
            walkTo({p.x,p.y-top});
            stairsReached=false;
        }
    }
    void step(){
        moveLookout();
        guard.step();fire.step();
        if(!freeWalk)openingScene.advance();
    }
    void draw(){
        screen.background(background,top);
        auto area=walkmap.areas.at(nearest(walkmap,hero.pos).area);
        int scale=scene.actorScale(area,hero.pos.y);
        fire.render(screen,top,128,false);
        guard.render(screen,top,239,true,speaker==&guard);
        hero.render(screen,top,scale,area.depth,speaker==&hero);
        if(speaker)screen.speech(line,speechCenter(),speaker->pos.y+top-51,speaker==&hero?15:7,
                                 Screen::TextAnchor::Bottom,speechWidth());
    }
};
}
