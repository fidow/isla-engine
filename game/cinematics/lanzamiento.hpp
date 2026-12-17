#pragma once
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
    unsigned seed=11203;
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
    bool step(Actor& hero,Dialogue& text,bool& sunk,bool fruitAlready){
        sound=0;
        if(!busy())return false;
        ++tick;
        switch(phase){
        case Drop:
            if(tick==15)sound=44;
            if(tick==30)enter(Bounce);
            break;
        case Bounce:
            if(tick==22){sound=44;enter(Launch);}
            break;
        case Launch:
            if(tick==15){sound=45;enter(Rise);}
            break;
        case Rise:
            // LS 201 activa el bit 163 un paso antes de salir. El segundo
            // tramo toma el mismo actor en el vértice, con escala propia.
            if(startX()+8*(tick+1)>apexX())enter(Fall);
            break;
        case Fall:
            if(apexX()+tick>endX())impact(text,sunk,fruitAlready);
            break;
        case Shake:
            if(tick==3){
                CrackPuzzle::say(text,"shotTree");
                enter(Comment);
                return true;
            }
            break;
        case Sink:
            if(tick==31){CrackPuzzle::say(text,"shotShip");enter(Comment);}
            break;
        case Splash:
            if(tick==8)enter(Idle);
            break;
        // LS 203. El montón no se agota y el comentario solo se oye una vez.
        case Lift:
            ++hero.tick;
            if(tick==6){
                hero.walk(summit::scene.map,summit::approach126);
                enter(Carry);
            }
            break;
        case Carry:
            hero.step(8,2);
            if(!hero.path.empty())break;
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
            if(tick==3){
                hero.pose=hero.tick=0;
                seed=1664525u*seed+1013904223u;
                rock=123+int((seed>>8)%3);
                enter(Idle);
            }
            break;
        case Comment:if(text.empty())enter(Idle);break;
        case Idle:break;
        }
        return false;
    }
    void draw(Screen& s,bool sunk)const{
        auto layer=[&](int id){
            const auto& [pixels,at]=summit::layers.at(id);
            s.tile(pixels,at,0);
        };
        if(used)layer(rock?rock:126);
        if(sunk)layer(952);
        if(phase==Bounce){
            // LS 202. Diez ascensos, dos esperas y diez descensos.
            int n=tick<10?9-tick:std::max(0,tick-11);
            int y=95+n*(n+1)/2;
            Actor{damDebris,{210,y},Front,{},0,2}.render(s,0,255,false);
        }else if(phase==Rise||phase==Fall){
            bool up=phase==Rise;
            int x=up?startX()+8*tick:apexX()+tick;
            int delta=x-apexX();
            int divisor=up?5+2*aim:(12-aim)/2;
            int y=4+4*aim+delta*delta/2/divisor;
            int scale=std::max(16,up?255-37*tick:70-5*tick);
            Actor{damDebris,{x,y},Front}.render(s,0,scale,false);
        }else if(phase==Sink||phase==Splash){
            Actor{phase==Sink?sinkingShip:splashStan,{244,43},Front,{},tick*5,phase==Sink?2:6}.render(s,0,255,false);
        }else if(phase==Shake){
            auto first=s.pixels.begin(),last=first+144*Screen::width;
            int shift=2*Screen::width;
            if(tick==1)std::copy(first+shift,last,first);
            else std::copy_backward(first,last-shift,last);
        }
    }
};
}
