#pragma once
#include "engine/core/random.hpp"
#include "engine/animation/walk.hpp"
#include "game/rooms/vestuario.hpp"

namespace lookout::pier {
// Sala 42, LS 208–210. La conversación no ocupa el diálogo del jugador.
struct Passers {
    enum class Phase { Waiting, Enter, Talk, Pause, Bye, Leave, Done };
    using enum Phase;
    Phase phase=Waiting;
    struct Walker {
        Actor actor{street::pedestrian,{},Front,{}};
        WalkCycle walk;
        int variant=0,shirt=0,trousers=0,hair=0;
        void draw(Screen& screen)const{
            drawPasser(screen,actor,variant,shirt,trousers,hair,255,0);
        }
    };
    Walker a,b;
    unsigned seed=42;
    int wait=ScriptClock::delay(5400),line=0;
    Dialogue words;
    int random(int n){
        return isla::drawSeeded(seed,n);
    }
    void enter(){
        phase=Enter;
        for(auto* w:{&a,&b}){
            w->variant=random(5);
            w->shirt=random(15);
            w->trousers=random(4);
            w->hair=random(17);
        }
        a.actor.pos={-25,26};a.actor.facing=Right;a.actor.path={{170,26}};
        b.actor.pos={355,26};b.actor.facing=Left;b.actor.path={{190,26}};
    }
    void say(int index){
        line=index;
        std::string key=index<10?"pierTalk"+std::to_string(index):"pierBye"+std::to_string(index-10);
        for(const auto& text:lines.at(key))
            words.sayWrapped(Voice::Other,text,prologue::smallFont,Screen::fixedSpeechWidth(160));
    }
    void leave(){
        phase=Leave;
        bool crossed=a.actor.pos.x>30;
        a.actor.path={{crossed?355:-25,26}};
        b.actor.path={{crossed?-25:355,26}};
        for(auto* w:{&a,&b})w->walk.redirect(w->actor,-1,false);
    }
    void interrupt(){
        if(phase==Waiting){phase=Done;return;}
        if(phase!=Enter&&phase!=Talk&&phase!=Pause)return;
        words.clear();
        if(!a.actor.path.empty()){leave();return;}
        phase=Bye;
        say(10);
    }
    void step(){
        if(phase==Done)return;
        if(phase==Waiting){if(!--wait)enter();return;}
        a.walk.step(a.actor);b.walk.step(b.actor);
        if(phase==Enter||phase==Leave){
            if(!a.actor.path.empty()||!b.actor.path.empty())return;
            if(phase==Leave){phase=Done;return;}
            phase=Talk;say(0);return;
        }
        if(phase==Pause){
            if(!--wait){phase=Talk;say(9);}
            return;
        }
        words.step();
        if(!words.empty())return;
        if(line==8){phase=Pause;wait=ScriptClock::delay(180);}
        else if(line==9)interrupt();
        else if(line==11)leave();
        else say(line+1);
    }
    int color()const{return line==9||line%2==0?13:11;}
    bool present()const{return phase!=Waiting&&phase!=Done;}
    void drawText(Screen& screen)const{
        if(!words.empty())screen.fixedSpeech(words.current().text,160,8,color());
    }
};
}
