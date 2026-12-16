#pragma once
#include "game/rooms/isla.hpp"
#include "engine/dialogue/dialogue.hpp"

namespace lookout::dig {
// Sala 64, secuencia 200. Las pausas se expresan a 30 pasos por segundo.
struct Excavation {
    enum class Phase {Idle,Intro,Start,Dig,PanLeft,Wait,Later,PanRight,Deep,Find,Fill,Refill,PanAway,MuchLater,Return,Finish};
    Phase phase=Phase::Idle;
    bool complete=false;
    int elapsed=0;
    Dialogue pages;
    Actor actor{digger,{392,108},Front,{}};
    bool active()const{return phase!=Phase::Idle;}
    void say(Cue cue){
        for(const auto& page:lines.at(cue))pages.say(Voice::Player,page);
    }
    void change(Phase next,int pose=0){
        phase=next;elapsed=actor.tick=0;actor.pose=pose;
    }
    void begin(){
        if(complete||active())return;
        actor.pos={392,108};
        change(Phase::Intro);say(Cue::quick);
    }
    void finish(Screen& screen){
        pages.clear();
        complete=true;
        screen.camera=176;
        change(Phase::Idle);
    }
    void step(Screen& screen){
        using enum Phase;
        ++elapsed;actor.step();pages.step();
        if(!pages.empty())return;
        auto pan=[&](int target){
            screen.camera+=std::clamp(target-screen.camera,-4,4);
            return screen.camera==target;
        };
        switch(phase){
            case Intro:change(Start,6);break;
            case Start:if(elapsed>=7)change(Dig,2);break;
            case Dig:if(elapsed>=90)change(PanLeft,2);break;
            case PanLeft:if(pan(0))change(Wait,2);break;
            case Wait:if(elapsed>=60){actor.pos={395,140};change(Later,2);say(Cue::later);}break;
            case Later:change(PanRight,2);break;
            case PanRight:if(pan(176))change(Deep,2);break;
            case Deep:if(elapsed>=90){
                change(Find);
                for(auto cue:{Cue::bottom,Cue::wow,Cue::shirt,Cue::size,Cue::refill})say(cue);
            }break;
            case Find:change(Fill,6);break;
            case Fill:if(elapsed>=7)change(Refill,2);break;
            case Refill:if(elapsed>=60)change(PanAway,2);break;
            case PanAway:if(pan(0)){change(MuchLater);say(Cue::muchLater);}break;
            case MuchLater:actor.pos={392,108};change(Return,9);break;
            case Return:if(pan(176))change(Finish,8);break;
            case Finish:if(elapsed==6)actor.pose=7;else if(elapsed>=12)finish(screen);break;
            case Idle:break;
        }
    }
    void draw(Screen& screen)const{
        using enum Phase;
        screen.palette=treasure::palette;
        screen.mask=treasure::foreground;
        screen.background(treasure::background,0);
        bool hole=phase>=Later&&phase<=MuchLater;
        if(hole)screen.tile(img730,{352,88},0);
        bool normal=phase==Intro||phase==Find;
        actor.render(screen,0,255,false,normal,normal?&guybrush:nullptr);
        if(hole){
            // Sólo el borde delantero del agujero debe ocultar al actor.
            constexpr int lip=24;
            screen.tile({img728.width,img728.height-lip,img728.pixels+lip*img728.width},{360,104+lip},0);
        }
        if(!pages.empty()){
            bool caption=phase==Later||phase==MuchLater;
            screen.speech(pages.current().text,caption?160:actor.pos.x-screen.camera,caption?65:actor.pos.y-54,caption?10:15);
        }
    }
};
}
