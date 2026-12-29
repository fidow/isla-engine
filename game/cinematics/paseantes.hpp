#pragma once
#include "engine/core/random.hpp"
#include "engine/animation/walk.hpp"
#include "game/rooms/vestuario.hpp"

namespace lookout::pier {
// Sala 42, LS 208–210. El texto y el de Guybrush comparten WaitForMessage.
struct Passers {
    enum class Phase { Waiting, Enter, Talk, Pause, Bye, Leave, Done };
    using enum Phase;
    Phase phase=Waiting;
    bool entered=false;
    struct Walker {
        Actor actor{street::pedestrian,{},Front,{}};
        WalkCycle walk;
        int variant=0,shirt=0,trousers=0,hair=0;
        void draw(Screen& screen)const{
            // En LF 42 el primer plano contiene los postes y el canto del muelle.
            drawPasser(screen,actor,variant,shirt,trousers,hair,255,1);
        }
    };
    Walker a,b;
    int wait=ScriptClock::delay(5400),line=0,resume=0;
    Dialogue words;
    void firstStride(){
        // El ciclo que da la orden alcanza B81C antes de dibujar.
        for(int i=0;i<ScriptClock::cycles(1);++i){
            a.walk.step(a.actor);b.walk.step(b.actor);
        }
    }
    void enter(ScriptRandom& random){
        phase=Enter;
        entered=true;
        for(auto* w:{&a,&b}){
            w->variant=random(5);
            w->shirt=random(15);
            w->trousers=random(4);
            // SC 46 solo llama a SC 51 para las otras cuatro variantes.
            w->hair=w->variant?random(17):0;
        }
        a.actor.pos={-25,26};a.actor.facing=Right;a.actor.path={{170,26}};
        b.actor.pos={355,26};b.actor.facing=Left;b.actor.path={{190,26}};
        firstStride();
    }
    void say(int index){
        resume=0;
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
        firstStride();
    }
    void interrupt(){
        if(phase==Waiting){phase=Done;return;}
        if(phase!=Enter&&phase!=Talk&&phase!=Pause)return;
        words.clear();
        if(!a.actor.path.empty()){leave();return;}
        phase=Bye;
        say(10);
    }
    void playerSpoke(){
        if(phase==Talk||phase==Bye){words.clear();resume=ScriptClock::cycles(1);}
    }
    void step(ScriptRandom& random,bool playerSpeaking=false){
        if(phase==Done)return;
        if(phase==Waiting){if(!--wait)enter(random);return;}
        a.walk.step(a.actor);b.walk.step(b.actor);
        if(phase==Enter||phase==Leave){
            if(!a.actor.path.empty()||!b.actor.path.empty())return;
            if(phase==Leave){phase=Done;return;}
            if(!resume)resume=ScriptClock::cycles(1);
            else if(!--resume){phase=Talk;say(0);}
            return;
        }
        if(phase==Pause){
            if(!--wait){phase=Talk;say(9);}
            return;
        }
        if(playerSpeaking){playerSpoke();return;}
        words.step();
        if(!words.empty())return;
        // A2CC retira la frase después del turno de los guiones.
        if(!resume){resume=ScriptClock::cycles(1);return;}
        if(--resume)return;
        if(line==8){phase=Pause;wait=ScriptClock::delay(180);}
        else if(line==9)interrupt();
        else if(line==11)leave();
        else say(line+1);
    }
    int color()const{return line==9||line%2==0?13:11;}
    // LS 210 los deja en LF 42 al terminar, más allá del borde del cuadro.
    // Los dos siguen contando en el orden de dibujo si llegaron a entrar.
    bool present()const{return entered;}
    void drawText(Screen& screen)const{
        if(!words.empty())screen.fixedSpeech(words.current().text,160,8,color());
    }
};
}
