#pragma once
#include "engine/core/script_clock.hpp"
#include <array>
#include <string>
#include <istream>
#include <ostream>

namespace lookout::grog {
// The five mugs share one running timer (scripts 65 and 66).
enum class State { Bar, Empty, Full, Melting, NearlyGone, Scrap };
enum class Result { Ignore, Taken, Filled, Transferred, EmptyPair, CannotPour,
                    CannotReceive, AlreadyFull, EmptyMug, Ruined, FreedOtis, FreedRat };
enum class Change { None, Melting, NearlyGone, Scrap, Removed };
class Mugs {
    static constexpr int first=373, last=377;
    static constexpr int delay=isla::ScriptClock::delay(300);
    static constexpr int cycle=isla::ScriptClock::cycles(1);
    static constexpr int strength=500;
    std::array<State,5> containers{};
    int current=0,remaining=0;
    // SC 65, 0049–007C. Se mide el desgaste de la sala al iniciar el ciclo
    // y solo se comprueba si la jarra sigue entera al reanudar el guion.
    int wearTicks=0,wearLoss=0;
    void startWear(int room){wearTicks=cycle;wearLoss=wear(room);}
    void begin(int id){
        current=id;remaining=delay;containers[id-first]=State::Full;
    }
    void discard(){
        containers[current-first]=State::Bar;current=remaining=wearTicks=wearLoss=0;
    }
public:
    bool warned=false,otisFree=false,ratFree=false;
    static bool isMug(int id){return id>=first&&id<=last;}
    State state(int id)const{return containers.at(id-first);}
    void leaveBehind(){containers.fill(State::Bar);current=remaining=wearTicks=wearLoss=0;}
    int active()const{return current;}
    int left()const{return remaining-wearLoss;}
    bool available(int id,bool trialsDone)const{
        return trialsDone&&isMug(id)&&state(id)==State::Bar;
    }
    Result take(int id,bool trialsDone){
        if(!available(id,trialsDone))return Result::Ignore;
        containers[id-first]=State::Empty;
        return Result::Taken;
    }
    Result fill(int id){
        if(!isMug(id)||state(id)==State::Bar)return Result::Ignore;
        if(current)return Result::AlreadyFull;
        begin(id);warned=true;
        return Result::Filled;
    }
    Result transfer(int from,int to){
        if(!isMug(from)||!isMug(to)||from==to||state(from)==State::Bar||state(to)==State::Bar)
            return Result::Ignore;
        if(state(from)==State::Empty){
            if(state(to)==State::Empty)return Result::EmptyPair;
            return transfer(to,from);
        }
        if(state(from)==State::Scrap)return Result::CannotPour;
        if(state(to)!=State::Empty)return Result::CannotReceive;
        discard();begin(to);
        return Result::Transferred;
    }
    static int wear(int room){
        switch(room){
        case 33:return 2;
        case 35:return 3;
        case 34:return 5;
        default:return 1;
        }
    }
    Change step(int room){
        if(!current)return Change::None;
        auto& stage=containers[current-first];
        if(stage==State::Melting){
            if(!wearTicks)startWear(room); // Partida anterior sin fase guardada.
            if(--wearTicks)return Change::None;
            remaining-=wearLoss;
            wearLoss=0;
            if(remaining>0){startWear(room);return Change::None;}
        }else if(--remaining>0)return Change::None;
        remaining=delay;
        switch(stage){
        case State::Full:stage=State::Melting;remaining=strength;startWear(room);return Change::Melting;
        case State::Melting:stage=State::NearlyGone;return Change::NearlyGone;
        case State::NearlyGone:stage=State::Scrap;return Change::Scrap;
        case State::Scrap:discard();return Change::Removed;
        default:return Change::None;
        }
    }
    Result beginUnlock(int mug,int target){
        bool otis=target==414||target==416||target==418;
        bool rat=target==415||target==417;
        if(!isMug(mug)||state(mug)==State::Bar||(!otis&&!rat)||(otis&&otisFree)||(rat&&ratFree))
            return Result::Ignore;
        if(state(mug)==State::Scrap)return Result::Ruined;
        if(state(mug)==State::Empty)return Result::EmptyMug;
        if(otis){otisFree=true;return Result::FreedOtis;}
        ratFree=true;return Result::FreedRat;
    }
    // SC 65 continúa durante el acercamiento. SC 67 consume la jarra en la pose 7.
    void finishPour(){if(current)discard();}
    void write(std::ostream& out)const{
        for(auto stage:containers)out<<' '<<int(stage);
        out<<' '<<remaining<<' '<<warned<<' '<<otisFree<<' '<<ratFree;
        if(wearTicks)out<<" @WEAR65 "<<wearTicks<<' '<<wearLoss;
    }
    bool read(std::istream& in){
        Mugs restored;
        for(int id=first;id<=last;++id){
            int stage;
            if(!(in>>stage)||stage<0||stage>int(State::Scrap))return false;
            restored.containers[id-first]=State(stage);
            if(stage>=int(State::Full)){
                if(restored.current)return false;
                restored.current=id;
            }
        }
        if(!(in>>restored.remaining>>restored.warned>>restored.otisFree>>restored.ratFree))return false;
        int maximum=!restored.current?0:restored.state(restored.current)==State::Melting?strength:delay;
        if(restored.remaining>maximum||restored.remaining<(restored.current?1:0))return false;
        if(restored.current&&restored.state(restored.current)==State::Melting&&!in.eof()){
            in>>std::ws;
            if(!in.eof()&&in.peek()=='@'){
                std::string tag;
                if(!(in>>tag>>restored.wearTicks>>restored.wearLoss)||tag!="@WEAR65"
                   ||restored.wearTicks<1||restored.wearTicks>cycle)return false;
                int loss=restored.wearLoss;
                if(loss!=1&&loss!=2&&loss!=3&&loss!=5)return false;
            }
        }
        *this=restored;
        return true;
    }
};
}
