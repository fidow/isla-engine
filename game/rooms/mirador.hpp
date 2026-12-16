#pragma once
#include "engine/animation/actor.hpp"
#include "engine/core/sequence.hpp"
#include "recursos.hpp"
namespace lookout {
class Mirador {
    static constexpr int top=16;
    Sequence introduction(){
        co_yield 30;
        openingStarted=true;
        hero.walk(walkmap,{257,92});
        while(!hero.path.empty())co_yield 1;
        hero.facing=Front;
        co_yield 15;
        for(int action:{7,8}){
            hero.pose=action;
            hero.tick=0;
            co_yield 15;
        }
        // LS 203, 0034–0038. La orden de caminar sustituye la pose sin espera.
        hero.walk(walkmap,approach498);
        while(!hero.path.empty())co_yield 1;
        hero.facing=Left;
        for(int i=0;i<12;++i){
            if(i==1)guard.facing=Front;
            if(i==3){guard.facing=Right;co_yield 2;}
            if(i==9){
                hero.walk(walkmap,{244,106});
                guard.facing=Left;
                while(!hero.path.empty())co_yield 1;
                co_yield 30;
                hero.facing=Left;
            }
            constexpr bool heroSpeaks[]={true,false,true,false,true,false,false,true,false,true,false,true};
            speaker=heroSpeaks[i]?&hero:&guard;
            for(const auto& page:opening.at(i)){
                line=page;
                remaining=30+int(page.size())*2;
                while(remaining>0){
                    co_yield 1;
                    --remaining;
                }
            }
            speaker=nullptr;
            line.clear();
        }
        hero.walk(walkmap,approach494);
        while(!hero.path.empty())co_yield 1;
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
    Mirador()=default;
    Mirador(const Mirador&)=delete;
    void exploreLookout(){
        freeWalk=true;
        speaker=nullptr;
        line.clear();
        remaining=0;
        guard.facing=Left;
        hero.path.clear();
        hero.pose=0;
        hero.pos=nearest(walkmap,hero.pos).point;
    }
    void click(Point p){
        if(!freeWalk&&!openingScene.done()){
            if(speaker)remaining=0;
            return;
        }
        if(p.y>=top&&p.y<top+background.height){
            hero.walk(walkmap,{p.x,p.y-top});
            stairsReached=false;
        }
    }
    void step(){
        hero.step();guard.step();fire.step();
        if(!freeWalk)openingScene.advance();
    }
    void draw(){
        screen.background(background,top);
        auto area=walkmap.areas.at(nearest(walkmap,hero.pos).area);
        int scale=scene.actorScale(area,hero.pos.y);
        fire.render(screen,top,128,false);
        guard.render(screen,top,239,true,speaker==&guard);
        hero.render(screen,top,std::clamp(scale,1,255),area.depth,speaker==&hero);
        if(speaker)screen.speech(line,speaker->pos.x,speaker->pos.y+top-51,speaker==&hero?15:7);
    }
};
}
