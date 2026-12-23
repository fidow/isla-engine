#pragma once
#include "game/puzzles/grieta.hpp"

namespace lookout::departure {
struct RiverState {
    bool flowing=false,identified=false;
    bool noticedSun=false;
    int talks=0;
    // LS 200 y SC 44. El reloj de la vista general pasa a 12/60 s por cuadro.
    bool primed=false;
    enum Phase { Idle, Strike, Focus, Blast, Torrent, Flood } phase=Idle;
    int elapsed=0;
    // LS 200 de la presa. Dos cesiones antes del foco y trece con el traje 63.
    static constexpr int cycle=isla::ScriptClock::cycles(1);
    static constexpr int focusStart=2*cycle,focusEnd=focusStart+13*cycle;
    bool onDam=false;
    bool busy()const{return phase!=Idle;}
    bool wideShot()const{return phase==Flood;}
    bool exploding()const{return phase==Blast&&!elapsed;}
    bool nearDam(Point pos)const{
        auto at=river::approach191;
        return !flowing&&std::max(std::abs(pos.x-at.x),std::abs(pos.y-at.y))<=5;
    }
    // OC 163, 0156–023B. La identificación solo cambia la pista al fallar.
    void strike(Actor& hero,Location room,int other,bool closedScope,Dialogue& text){
        if(other!=846&&other!=800&&other!=844&&other!=892&&!(other==843&&closedScope)){
            if(identified&&other!=843)CrackPuzzle::say(text,"flintMetal");
            else refusal(text,Verb::Use);
            return;
        }
        hero.path.clear();hero.facing=Left;hero.tick=hero.pose=0;
        onDam=room==Location::River&&nearDam(hero.pos);
        phase=Strike;elapsed=0;
    }
    void focus(Actor& hero){
        noticedSun=true;
        hero.path.clear();hero.facing=Left;hero.pose=10;hero.tick=0;
        onDam=nearDam(hero.pos);
        phase=Focus;elapsed=0;
    }
    bool step(Actor& hero,Dialogue& text){
        ++elapsed;++hero.tick;
        switch(phase){
        case Strike:
            if(elapsed==2*cycle)hero.pose=10;
            if(elapsed==3*cycle)hero.pose=13;
            if(elapsed<5*cycle)break;
            hero.pose=hero.tick=0;
            phase=onDam&&primed?Blast:Idle;
            elapsed=0;
            break;
        case Focus:
            if(elapsed==focusStart&&!onDam&&hero.pos.x<80){
                CrackPuzzle::say(text,"focusShade");
            }else if(elapsed<focusEnd)break;
            hero.pose=0;hero.tick=0;
            phase=onDam&&primed?Blast:Idle;
            elapsed=0;
            break;
        case Blast:
            if(elapsed==cycle)hero.pose=11;
            if(elapsed==7*cycle)hero.pose=0;
            if(elapsed==10*cycle){
                hero.walk(river::scene.map,river::approach190);
                phase=Torrent;elapsed=0;
            }
            break;
        case Torrent:
            if(elapsed%cycle==0)hero.step(8,2);
            if(elapsed==6*cycle){hero.path.clear();phase=Flood;elapsed=0;}
            break;
        case Flood:
            if(elapsed==36*6){
                primed=false;flowing=true;phase=Idle;elapsed=0;
                return true;
            }
            break;
        case Idle:break;
        }
        return false;
    }
    void drawFlood(Screen& s,const Actor& hero)const{
        auto& room=center::scene;
        s.camera=0;s.palette=room.colors;s.mask=room.mask;s.background(room.background,0);
        int frame=elapsed/6;
        Actor{riverWave,{112,132},Front,{},(frame<31?frame:frame-31)*5,frame<31?3:4}.renderMode4(s,{{3,15}},0,255,false);
        if(frame>=16)Actor{hiker,{148,151},hero.facing}.renderMode4(s,{{0,15}},0,255,false);
    }
    void drawFocus(Screen& s,const Actor& hero)const{
        hero.render(s,0,255,false);
        if(phase==Focus&&elapsed>=focusStart){
            Point at=onDam?Point{232,115}:Point{hero.pos.x-20,hero.pos.y};
            Actor{sunFocus,at,Front,{},((elapsed-focusStart)/3)*5,6}.render(s,0,255,false);
        }else if(phase==Blast){
            const int age=elapsed/cycle;
            Actor{damExplosion,{224,136},Front,{},age*5,2}.render(s,0,255,false);
            Actor{damDebris,{224+25*(age+1),136-10*(age+1)},Front,{},age*5,2}.render(s,0,255,false);
        }else if(phase==Torrent)Actor{damWave,{224,126},Front,{},(elapsed/cycle)*5,2}.render(s,0,255,false);
    }

    void examine(Dialogue& text){
        CrackPuzzle::say(text,identified?"rockAgain":"rockFirst");
        identified=true;
    }
    // SC 165 comparte el contador de saludos entre las salas de Isla Mono.
    void greet(Dialogue& text,int choice){
        CrackPuzzle::say(text,"pondHello");
        // Var[355] se compara con signo y el incremento conserva 16 bits.
        if(talks>=8&&talks<0x8000)CrackPuzzle::say(text,"pondHurry");
        else CrackPuzzle::say(text,("pondTalk"+std::to_string(choice)).c_str());
        talks=(talks+1)&0xffff;
    }
    void body(Verb order,Dialogue& text,int choice){
        if(order==Verb::Talk)greet(text,choice);
        else if(order==Verb::Look)CrackPuzzle::say(text,"pondBody");
        else if(order!=Verb::Walk)CrackPuzzle::say(text,flowing?"pondDisgust":"crackReach");
    }
    void draw(Screen& screen,Location room,int tick,bool taken,bool paper)const{
        auto paint=[&](auto& layers,int id){
            auto& [pixels,at]=layers.at(id);
            screen.tile(pixels,at,0);
        };
        int frame=(tick/cycle)%3;
        if(room==Location::River){
            if(paper){paint(river::layers,163);paint(river::layers,295);}
            if(primed)paint(river::layers,phase==Blast||phase==Torrent?189:193);
            if(flowing){paint(river::layers,187);paint(river::layers,188);}
            // LS 201 y 202 actualizan simultáneamente tres grupos y una franja variable.
            for(int start:{195,198,201})paint(river::layers,start+frame);
            for(int i=flowing?2:0;i<=(flowing?13:5);++i)paint(river::layers,204+14*frame+i);
        }else if(flowing){
            if(room==Location::Pond){
                for(int i=567;i<=574;++i)paint(pond::layers,i);
                paint(pond::layers,576+frame);
                paint(pond::layers,579+frame);
                paint(pond::layers,584);
                if(taken)paint(pond::layers,582);
            }else if(room==Location::Center)paint(center::layers,59);
            else if(room==Location::East){paint(east::layers,68);paint(east::layers,69);}
        }
    }
};
}
