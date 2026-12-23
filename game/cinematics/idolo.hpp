#pragma once
#include "game/rooms/carcel.hpp"
#include "game/rooms/mansion.hpp"
#include "game/cinematics/ruidos.hpp"

namespace lookout::estate {
struct Theft {
    enum class Beat { Approach, Pause, Return, Dive, Pan, Order, Cheer, Break, Land, Noise };
    struct Part {Beat beat;int ticks;const char* command;int camera;};
    using enum Beat;
    using Clock=isla::ScriptClock;
    static constexpr int cycle=Clock::cycles(1),pause=Clock::delay(60);
    static constexpr int flash=Clock::cycles(6);
    static constexpr int landing=Clock::cycles(21)+Clock::delay(45);
    static constexpr Part sequence[]={
        {Approach,0,"",144},{Return,0,"fileReady",144},{Dive,13*cycle,"",144},
        {Noise,pause,"",144},{Pan,0,"",160},
        {Order,0,"shred",160},{Pause,Clock::delay(30),"",160},{Order,0,"clown",160},{Cheer,0,"cheer",160},
        {Pan,0,"",208},{Order,0,"fire",208},{Pan,0,"",256},
        {Order,0,"hooves",256},{Noise,pause,"",256},{Order,0,"lock",256},
        {Order,0,"take",256},{Pan,0,"",320},{Noise,Clock::delay(120)+pause,"",320},
        {Break,landing+6*cycle,"",320},{Land,1,"",320}
    };
    OfficeWalk walk;
    OfficeOrder order;
    OfficeEffects fx;
    int index=-1,tick=0;
    bool active()const{return index>=0;}
    void start(){index=tick=0;fx={};order={};}
    // LS 211 termina en LS 215 incluso al saltar la búsqueda.
    static constexpr int windowIndex=int(std::size(sequence))-2;
    static_assert(sequence[windowIndex].beat==Break);
    void window(jail::Prison& prison,Estate& yard,Screen& screen,audio::Effects& effects){
        index=windowIndex;
        tick=0;
        fx.stop(effects,true);
        fx.pose=13;
        fx.pos={515,20};
        effects.play(sounds::effect0034);
        screen.camera=320;
        prison.idol=true;
        prison.file=false;
        yard.open=false;
        yard.showLoot=false;
    }
    void land(Actor& hero,Screen& screen,audio::Effects& effects){
        fx.stop(effects,true);
        index=-1;
        // LS 215, 0067. putActor proyecta sobre el borde de la zona 6.
        hero.pos=walkTarget(foyer::damaged,{460,120}).point;
        hero.facing=Front;
        hero.path.clear();
        screen.camera=320;
    }
    void step(jail::Prison& prison,Estate& yard,Actor& hero,Screen& screen,audio::Effects& effects){
        auto cue=sequence[index];
        ++tick;
        fx.step(screen.camera,effects);
        bool done=tick>=cue.ticks;
        switch(cue.beat){
        case Approach:
            if(tick==1){
                screen.camera=screen.camera/8*8;
                walk.put(hero.pos,hero.facing);
                walk.walk(foyer::broken,{318,135},Front);
            }
            isla::FollowCamera::pan(screen.camera,cue.camera,tick-1);
            done=walk.advance(foyer::broken);
            break;
        case Return:case Cheer:
            done=tick>=isla::TextSpeed::ticks(int(jail::lines.at(cue.command).front().size()));
            break;
        case Pan:done=fx.pan(tick,cue.camera,screen.camera,effects);break;
        case Order:done=order.step(fx,int(jail::lines.at(cue.command).size()));break;
        case Noise:
            if(cue.camera==320&&tick==cue.ticks-pause)fx.stop(effects);
            if(cue.camera==256&&done)fx.stop(effects);
            break;
        case Break:
            if(tick<flash)fx.age=tick;
            if(tick==flash)fx.hide();
            break;
        default:break;
        }
        if(!done)return;
        tick=0;
        auto next=sequence[++index];
        if(next.beat==Order){
            order={};
            order.step(fx,int(jail::lines.at(next.command).size()));
        }else if(next.beat==Noise&&next.camera!=144){
            if(next.camera==320)yard.open=false;
            fx.start();
        }else if(next.beat==Pan&&next.camera==160)fx.start();
        else if(next.beat==Break)window(prison,yard,screen,effects);
        else if(next.beat==Land)land(hero,screen,effects);
    }
    void draw(Screen& screen,const Actor&)const{
        auto cue=sequence[index];
        switch(cue.beat){
        case Approach:walk.draw(screen,foyer::broken);break;
        case Return:
            walk.draw(screen,foyer::broken,true);
            screen.actorSpeech(jail::lines.at(cue.command).front(),walk.actor.pos,15);
            break;
        case Dive:{
            Actor a{foyer::fall,{280,116},Front,{}};
            a.pose=7;a.tick=5*(tick/cycle);a.render(screen,0,255,false);
            break;
        }
        case Order:order.draw(screen,jail::lines.at(cue.command));break;
        case Cheer:screen.speech(jail::lines.at(cue.command).front(),160,50,4,Screen::TextAnchor::Top);break;
        case Break:{
            Actor a{foyer::windowJump,{547,28},Front,{}};
            a.pose=tick<landing?6:7;
            a.tick=5*((tick<landing?tick:tick-landing)/cycle);
            a.render(screen,0,255,false);
            break;
        }
        default:break;
        }
    }
};
}
