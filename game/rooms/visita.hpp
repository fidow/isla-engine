#pragma once
#include "game/rooms/seguimiento.hpp"

namespace lookout::store {
// SC 121. El encuentro del tendero no cuenta como presentación de Guybrush.
struct Visit {
    enum Phase { Idle, Approach, Hide, Wait, Pause, Greetings, Conversation, Leaving };
    Phase phase=Idle;
    bool heard=false;
    int ticks=0;
    static constexpr int cycle=isla::ScriptClock::cycles(1);
    static constexpr int waitExit=isla::ScriptClock::delay(60);
    isla::RoomWalk approach;
    isla::WalkCycle departure;
    bool fixedCamera()const{return phase==Leaving&&ticks<2*waitExit;}
    Dialogue pages;
    Actor keeperAtHouse{keeper,{370,75},Right};
    bool active()const{return phase!=Idle;}
    bool blocking()const{return active()&&phase!=Leaving;}
    bool indoors()const{return (phase==Pause&&ticks>=7*cycle)||phase==Greetings||phase==Conversation;}
    void begin(Actor& hero){
        phase=Approach;ticks=0;
        keeperAtHouse.pos={370,75};keeperAtHouse.path.clear();keeperAtHouse.tick=0;
        approach.reset(hero,master::scene);
    }
    void say(const std::string& key,bool owner){
        for(auto& text:duel::carla::lines.at(key))
            pages.sayWrapped(Voice::Other,text,prologue::smallFont,Screen::fixedSpeechWidth(owner?134:184),owner?11:5);
    }
    void leave(){
        phase=Leaving;ticks=0;pages.clear();
        keeperAtHouse.pos={370,75};keeperAtHouse.path.clear();
        keeperAtHouse.facing=Right;keeperAtHouse.tick=0;
        keeperAtHouse.walkFrame=-1;departure={};
    }
    void skip(){
        if(indoors()||phase==Pause)leave();
        else if(phase==Hide)pages.clear();
    }
    void step(Actor& hero,Screen& screen,bool following){
        ++ticks;
        pages.step();
        switch(phase){
        case Approach:
            if(ticks<=cycle){
                if(ticks==cycle)approach.go(hero,master::scene,{202,137});
                break;
            }
            approach.step(hero,master::scene);
            if(ticks%cycle==0)screen.camera+=std::clamp(144-screen.camera,-8,8);
            if(!approach.moving(hero)&&screen.camera==144){
                hero.facing=Front;
                for(auto& text:duel::carla::lines.at("hide"))
                    pages.sayWrapped(Voice::Player,text,prologue::smallFont,screen.actorSpeechWidth(hero.pos));
                phase=Hide;
            }
            break;
        case Hide:
            if(pages.empty()){hero.facing=Back;phase=Wait;ticks=0;}
            break;
        case Wait:
            if(ticks%cycle==0&&!following){phase=Pause;ticks=0;}
            break;
        case Pause:
            if(ticks>=9*cycle){phase=Greetings;say("hello",true);say("goAway",false);}
            break;
        case Greetings:
            if(!pages.empty())break;
            if(heard){
                say("boy",true);say("look",false);say("love",true);
            }else{
                heard=true;
                say("business",true);say("excuse",false);say("true",true);
                say("tired",false);say("loss",true);
            }
            say("really",false);phase=Conversation;
            break;
        case Conversation:
            if(pages.empty())leave();
            break;
        case Leaving:
            // SC 121, 0373–038B. La cámara vuelve al protagonista
            // tres ciclos antes de que el tendero llegue al destino.
            if(ticks==waitExit){
                keeperAtHouse.path={{475,83}};
                departure.redirect(keeperAtHouse,-1,false);
            }else if(ticks>waitExit){
                departure.stepTo(keeperAtHouse,[]{return 255;},{8,2},[]{return 0;});
                if(!fixedCamera()&&keeperAtHouse.path.empty())phase=Idle;
            }
            break;
        case Idle:break;
        }
    }
    void interior(Screen& s)const{
        auto& room=duel::carla::scene;
        s.camera=0;s.palette=room.colors;s.mask=room.mask;s.background(room.background,0);
        Actor owner{keeper,{134,123},Right},host{duel::carla::resident,{184,123},Left};
        owner.tick=host.tick=ticks;
        bool speaking=!pages.empty(),shopkeeper=speaking&&pages.current().pose==11;
        owner.render(s,0,255,0,shopkeeper);
        host.render(s,0,255,0,speaking&&!shopkeeper);
        if(speaking)s.actorSpeech(pages.current().text,shopkeeper?owner.pos:host.pos,shopkeeper?13:10);
    }
    void exterior(Screen& s,const Actor& hero,bool following)const{
        if(!pages.empty())s.actorSpeech(pages.current().text,hero.pos,15);
        if(following)return;
        auto& actor=keeperAtHouse;
        auto& area=master::scene.map.areas.at(nearest(master::scene.map,actor.pos).area);
        actor.render(s,0,master::scene.actorScale(area,actor.pos.y),area.depth);
    }
};
}
