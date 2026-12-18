#pragma once
#include "game/cinematics/cartelas.hpp"
#include "engine/graphics/camera.hpp"
#include "game/rooms/isla.hpp"
#include "engine/dialogue/dialogue.hpp"

namespace lookout::dig {
// Sala 64, secuencia 200. Las pausas se expresan a 30 pasos por segundo.
struct Excavation {
    enum class Phase {Idle,Intro,Start,Dig,PanLeft,Wait,Later,PanRight,Deep,Bottom,Search,Wow,Inspect,Shirt,
                      Pause,Raise,Lower,Explain,Fill,Refill,PanAway,MuchLater,Return,Finish,PutAway};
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
    // El salto de LS 200 converge en 01BE con el cierre normal de la escena.
    void skip(audio::Effects& effects){
        if(!active()||phase>=Phase::Return)return;
        pages.clear();
        effects.stop(sounds::effect0059);
        actor.pos={392,108};
        change(Phase::Return,9);
    }
    void step(Screen& screen,audio::Effects& effects){
        using enum Phase;
        ++elapsed;actor.step();pages.step();
        // La cámara y los rótulos no reinician el ciclo de la pala.
        if(actor.pose==2&&actor.tick%6==4)effects.play(sounds::effect0059);
        if(!pages.empty())return;
        auto pan=[&](int target,int delay=0){
            int tick=elapsed-1-delay;
            return tick>=0&&isla::FollowCamera::pan(screen.camera,target,tick);
        };
        auto continueDigging=[&](Phase next){phase=next;elapsed=0;};
        switch(phase){
            case Intro:change(Start,6);break;
            case Start:if(elapsed>=7)change(Dig,2);break;
            case Dig:if(elapsed>=90)continueDigging(PanLeft);break;
            case PanLeft:if(pan(0))continueDigging(Wait);break;
            case Wait:if(elapsed>=60){
                actor.pos={395,140};continueDigging(Later);say(Cue::later);
            }break;
            case Later:continueDigging(PanRight);break;
            case PanRight:if(pan(176,2))continueDigging(Deep);break;
            case Deep:if(elapsed>=91){
                effects.stop(sounds::effect0059);
                change(Bottom);
            }break;
            case Bottom:
                if(elapsed==1)say(Cue::bottom);
                else change(Search,11);
                break;
            case Search:if(elapsed>=20){change(Wow,11);say(Cue::wow);}break;
            case Wow:change(Inspect);break;
            case Inspect:if(elapsed>=3){change(Shirt);say(Cue::shirt);say(Cue::size);}break;
            case Shirt:change(Pause);break;
            case Pause:if(elapsed>=5)change(Raise,7);break;
            case Raise:if(elapsed>=4)change(Lower,8);break;
            case Lower:if(elapsed>=4){change(Explain);say(Cue::refill);}break;
            case Explain:change(Fill,6);break;
            case Fill:if(elapsed>=7)change(Refill,2);break;
            case Refill:if(elapsed>=60)continueDigging(PanAway);break;
            case PanAway:if(pan(0))continueDigging(MuchLater);break;
            case MuchLater:
                if(elapsed==1)say(Cue::muchLater);
                else skip(effects);
                break;
            case Return:if(pan(176)){
                change(Finish,8);
                effects.play(sounds::effect0060);
            }break;
            case Finish:if(elapsed>=10)change(PutAway,7);break;
            case PutAway:if(elapsed>=7){
                effects.stop(sounds::effect0060);
                complete=true;change(Idle);
            }break;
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
        bool normal=phase==Intro||(phase>=Bottom&&phase<=Explain);
        auto pose=actor;
        // LS 200 deja siete pasos para las siete imágenes de la acción 6.
        if(!normal||phase==Raise||phase==Lower)pose.tick*=5;
        pose.render(screen,0,255,false,normal&&!pages.empty(),normal?&guybrush:nullptr);
        if(hole){
            // Sólo el borde delantero del agujero debe ocultar al actor.
            constexpr int lip=24;
            screen.tile({img728.width,img728.height-lip,img728.pixels+lip*img728.width},{360,104+lip},0);
        }
        if(!pages.empty()){
            bool caption=phase==Later||phase==MuchLater;
            if(caption)centeredCaption(screen,pages.current().text,55,10);
            else screen.speech(pages.current().text,actor.pos.x-screen.camera,actor.pos.y-54,15);
        }
    }
};
}
