#pragma once
#include "engine/animation/room_walk.hpp"
#include "engine/core/sequence.hpp"
#include "engine/core/script_clock.hpp"
#include "recursos.hpp"
namespace lookout {
class Mirador {
    static constexpr int top=0;
    isla::RoomWalk lookoutPath;
public:
    bool lookoutMoving()const{return lookoutPath.moving(hero);}
protected:
    void walkToObject(int id){
        for(const auto& object:scene.objects)if(object.id==id){
            walkTo(object.approach,object.facing);
            return;
        }
    }
    void walkTo(Point goal,int facing=-1){lookoutPath.go(hero,scene,goal,facing);}
    void moveLookout(){lookoutPath.step(hero,scene);}
private:
    Sequence introduction(){
        co_yield isla::ScriptClock::delay(60);
        openingStarted=true;
        walkTo({257,92});
        while(!hero.path.empty())co_yield 1;
        // LS 203 observa el fin de la marcha en el ciclo siguiente.
        co_yield isla::ScriptClock::cycles(1);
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
                // Al invertir la mirada se ve un ciclo de frente.
                co_yield isla::ScriptClock::cycles(1);
                guard.facing=Front;
                co_yield isla::ScriptClock::cycles(1);
                guard.facing=Left;
                while(!hero.path.empty())co_yield 1;
                co_yield isla::ScriptClock::cycles(1);
                co_yield isla::ScriptClock::delay(60);
                hero.facing=Front;
                walkTo(hero.pos,Left);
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
            // waitForMessage deja un ciclo sin voz antes de la siguiente
            // réplica. Las dos salidas a pie ya tienen esa espera al andar.
            if(i!=8&&i!=11)co_yield isla::ScriptClock::cycles(1);
        }
        walkToObject(494);
        while(lookoutMoving())co_yield 1;
        co_yield isla::ScriptClock::cycles(1);
        stairsReached=true;
    }
public:
    Screen screen{palette,foreground,font,prologue::smallFont,prologue::smallHeight};
    // La entrada del mirador ya proyectó el extremo del camino en la zona 4.
    Actor hero{guybrush,{312,73},Front};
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
        return screen.speechLines(line,speaker?screen.actorSpeechWidth(speaker->pos):290);
    }
    void exploreLookout(){
        freeWalk=true;
        speaker=nullptr;
        line.clear();
        remaining=0;
        guard.facing=Left;
        hero.pose=0;
        hero.pos=nearest(walkmap,hero.pos).point;
        resetLookoutPath();
    }
    void resetLookoutPath(){lookoutPath.reset(hero,scene);}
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
        if(speaker)screen.actorSpeech(line,speaker->pos,speaker==&hero?15:7,top);
    }
};
}
