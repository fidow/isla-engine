#pragma once
#include "engine/core/random.hpp"
#include "engine/core/script_clock.hpp"
#include "engine/dialogue/dialogue.hpp"

namespace lookout::departure {
// Sala 89. LS 200–202 modifican tres entradas que usa el traje 113.
struct PortraitLights {
    using Clock=isla::ScriptClock;
    static constexpr int cycle=Clock::cycles(1);
    static constexpr int eyelids=2*cycle+Clock::delay(20);
    isla::ScriptRandom roll;
    int age=0,hold=0,period=0,base=2;
    bool white=false;
    mutable std::array<Color,256> palette{};
    int random(int n){
        return roll(n+1);
    }
    void step(bool visible){
        if(!visible){age=period=0;return;}
        if(++age>=period){
            age=0;base=2+random(1);white=random(1)!=0;
            // LS 202 espera la salida de LS 200 antes del retardo variable.
            hold=Clock::cycles(3)+Clock::delay(random(20));
            period=hold+Clock::delay(30+random(30));
        }
    }
    const Color* colors(const Color* original)const{
        std::copy_n(original,256,palette.begin());
        if(age<hold){
            int index=age<cycle?base:age<2*cycle||!white?base+8:15;
            palette[10]=palette[3]=palette[11]=original[index];
        }else{
            palette[10]=original[6];palette[3]=original[12];palette[11]=original[7];
        }
        return palette.data();
    }
    static int blink(int first,int step){
        if(step<0||step>=eyelids)return 0;
        return first+(step>=cycle&&step<eyelids-cycle);
    }
    // SC 146 cuenta bandas de diez píxeles desde Var[292].
    static int answer(bool lesson,int y){
        int top=lesson?161:171;
        if(y<top||y>=200)return -1;
        int row=(y-top)/10;
        if(lesson)return row==0?0:row-1;
        return row<2?row:-1;
    }
    static void menu(Screen& s,bool lesson,int cursor,const std::vector<std::u32string>& choices){
        auto rows=layoutChoices(s,choices);
        for(auto& c:rows){
            int y=lesson?(c.index?171+10*c.index:161):171+10*c.index;
            int ink=c.index==answer(lesson,cursor)?14:2;
            for(auto& row:c.rows){s.label(row,{0,y},ink);y+=10;}
        }
    }
};
}
