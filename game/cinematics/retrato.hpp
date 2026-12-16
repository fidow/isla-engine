#pragma once
#include "engine/dialogue/dialogue.hpp"

namespace lookout::departure {
// Sala 89. LS 200–202 modifican tres entradas que usa el traje 113.
struct PortraitLights {
    unsigned seed=89202;
    int age=0,hold=0,period=0,base=2;
    bool white=false;
    mutable std::array<Color,256> palette{};
    int random(int n){
        seed=seed*1664525u+1013904223u;
        return int((seed>>8)%unsigned(n+1));
    }
    void step(bool visible){
        if(!visible){age=period=0;return;}
        if(++age>=period){
            age=0;base=2+random(1);white=random(1)!=0;
            hold=2+(1+random(20))/2;
            period=hold+(31+random(30))/2;
        }
    }
    const Color* colors(const Color* original)const{
        std::copy_n(original,256,palette.begin());
        if(age<hold){
            int index=age==0?base:age==1||!white?base+8:15;
            palette[10]=palette[3]=palette[11]=original[index];
        }else{
            palette[10]=original[6];palette[3]=original[12];palette[11]=original[7];
        }
        return palette.data();
    }
    static int blink(int first,int step){
        if(step<0||step>=12)return 0;
        return first+(step>0&&step<11);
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
