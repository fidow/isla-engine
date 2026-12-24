#pragma once
#include "engine/core/random.hpp"
#include "game/puzzles/grieta.hpp"
#include "game/dialogues/respuestas.hpp"

namespace lookout::departure {
// Sala 11. OC 123 conserva el punto de interacción para las tres rocas.
struct BoulderShot {
    bool used=false,placed=false; // Bits 135 y 136.
    int rock=123,sound=0;
    enum Phase { Idle, Drop, Bounce, Launch, Rise, Fall, Shake, Sink, Splash,
                 Lift, Carry, Announce, Place, Comment };
    Phase phase=Idle;
    int tick=0,aim=2;
    static constexpr int cycle=isla::ScriptClock::cycles(1);
    static constexpr int pause=isla::ScriptClock::delay(30);
    isla::RoomWalk carry;
    bool busy()const{return phase!=Idle;}
    void enter(Phase next){phase=next;tick=0;}
    void act(int id,Verb order,Actor& hero,Dialogue& text,int angle){
        if(busy()||!text.empty()||(id!=123&&id!=127)||(id==123&&!rock))return;
        sound=0;
        hero.facing=id==123?Back:Right;
        if(id==123&&order==Verb::Push){
            hero.path.clear();
            aim=std::clamp(angle,1,7);
            used=true;rock=0;
            enter(Drop);
        }else if(id==123&&order==Verb::Look){
            CrackPuzzle::say(text,used?"shotLook":"summitRock");
        }else if(id==123&&order==Verb::Take){
            CrackPuzzle::say(text,used?"shotLeave":"shotRefuse");
        }else if(id==127&&order==Verb::Take){
            if(rock){CrackPuzzle::say(text,used?"shotOccupied":"shotWhy");return;}
            hero.path.clear();hero.pose=11;hero.tick=0;
            enter(Lift);
        }else refusal(text,order);
    }

    int startX()const{return 180+5*aim;}
    int apexX()const{return 218+6*aim;}
    int endX()const{return 230+7*aim;}
    void impact(Dialogue& text,bool& sunk,bool fruitAlready){
        if(aim==2){
            if(sunk){sound=46;enter(Splash);}
            else{sunk=true;sound=43;enter(Sink);}
        }else if(aim==4){
            if(fruitAlready){CrackPuzzle::say(text,"shotAgain");enter(Comment);}
            else{sound=43;enter(Shake);}
        }else enter(Idle);
    }
    // LS 200. El motor avanza el diálogo por separado. Solo el primer
    // impacto en el platanero comunica la caída del racimo a la playa.
    bool step(Actor& hero,Dialogue& text,bool& sunk,bool fruitAlready,isla::ScriptRandom* random=nullptr){
        sound=0;
        if(!busy())return false;
        ++tick;
        switch(phase){
        case Drop:
            if(tick==pause)sound=44;
            if(tick==2*pause)enter(Bounce);
            break;
        case Bounce:
            // LS 200 comprueba el fin del guion hijo un ciclo después.
            if(tick==23*cycle){sound=44;enter(Launch);}
            break;
        case Launch:
            if(tick==pause){sound=45;enter(Rise);}
            break;
        case Rise:
            // LS 200 ve el bit 163 al ciclo siguiente. El vértice puede
            // repetirse si la subida termina exactamente allí.
            if(startX()+8*(tick/cycle)>apexX())enter(Fall);
            break;
        case Fall:
            if(apexX()+tick/cycle>endX()+1)impact(text,sunk,fruitAlready);
            break;
        case Shake:
            if(tick==3*cycle){
                CrackPuzzle::say(text,"shotTree");
                enter(Comment);
                return true;
            }
            break;
        case Sink:
            if(tick==isla::ScriptClock::cycles(31)){CrackPuzzle::say(text,"shotShip");enter(Comment);}
            break;
        case Splash:
            if(tick==isla::ScriptClock::cycles(8))enter(Idle);
            break;
        // LS 203. El montón no se agota y el comentario solo se oye una vez.
        case Lift:
            ++hero.tick;
            if(tick==6*cycle){
                carry.reset(hero,summit::scene);
                carry.go(hero,summit::scene,summit::approach126,Right);
                enter(Carry);
            }
            break;
        case Carry:
            carry.step(hero,summit::scene);
            if(carry.moving(hero))break;
            hero.facing=Right;
            if(!placed){
                placed=true;
                CrackPuzzle::say(text,"shotPlace");
                enter(Announce);
                break;
            }
            [[fallthrough]];
        case Announce:
            if(text.empty()){hero.pose=11;hero.tick=0;enter(Place);}
            break;
        case Place:
            ++hero.tick;
            if(tick==3*cycle){
                hero.pose=hero.tick=0;
                rock=123+(random?(*random)(3):0);
                enter(Idle);
            }
            break;
        case Comment:if(text.empty())enter(Idle);break;
        case Idle:break;
        }
        return false;
    }
    struct FlightFrame {Point pos;int scale;};
    FlightFrame trajectory()const{
        int step=tick/cycle;
        if(phase==Bounce){
            int n=step<10?9-step:std::clamp(step-11,0,10);
            return {{210,95+n*(n+1)/2},255};
        }
        bool up=phase==Rise;
        int x=up?startX()+8*step:apexX()+step;
        if(x>endX())return {{},0};
        int delta=x-apexX();
        int divisor=up?5+2*aim:(12-aim)/2;
        return {{x,4+4*aim+delta*delta/2/divisor},std::max(16,up?255-37*step:70-5*step)};
    }
    Actor impactActor()const{
        int age=5*(tick/isla::ScriptClock::cycles(1));
        return {phase==Sink?sinkingShip:splashStan,{244,43},Front,{},age,phase==Sink?2:6};
    }
    void draw(Screen& s,bool sunk)const{
        auto layer=[&](int id){
            const auto& [pixels,at]=summit::layers.at(id);
            s.tile(pixels,at,0);
        };
        if(used)layer(rock?rock:126);
        if(sunk)layer(952);
        if(phase==Bounce||phase==Rise||phase==Fall){
            auto [position,scale]=trajectory();
            if(scale)Actor{damDebris,position,Front,{},0,phase==Bounce?2:0}.render(s,0,scale,false);
        }else if(phase==Sink||phase==Splash){
            impactActor().render(s,0,255,false);
        }
    }
    void shakeScreen(Screen& s,int clock)const{
        if(phase!=Shake)return;
        // VGA. El registro 0D desplaza la pantalla entera una vez por paso.
        // La fase del contador sigue avanzando fuera de la sacudida.
        static constexpr int rows[]={0,1,2,1,0,2,3,1};
        int shift=rows[clock&7]*Screen::width;
        if(!shift)return;
        auto first=s.pixels.begin(),last=s.pixels.end();
        std::copy(first+shift,last,first);
        std::fill(last-shift,last,s.inkColor(0));
    }
};
}
