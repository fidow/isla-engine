#pragma once
#include "game/rooms/isla.hpp"

namespace lookout::departure {
// SC 35 y 36. Los actores 8 a 11 dejan marcas inmóviles con su propio reloj.
struct BoatWake {
    static constexpr int cycle=isla::ScriptClock::cycles(1);
    static constexpr int interval=3*cycle,lifetime=8*cycle;
    struct Mark {
        Point pos{};
        Direction facing=Front;
        int age=-1;
    };
    std::array<Mark,4> marks{};
    Location region=Location::Beach;
    int elapsed=0;
    void step(Location room,bool rowing,const Actor& hero,bool underway=true){
        if(!rowing||!mapRegion(room)||room!=region){
            marks={};
            region=room;elapsed=0;
            if(!rowing||!mapRegion(room))return;
        }
        for(auto& mark:marks)if(mark.age>=0&&++mark.age==lifetime)mark.age=-1;
        if(++elapsed<interval)return;
        elapsed=0;
        if(!underway||hero.path.empty())return;
        for(auto& mark:marks)if(mark.age<0){
            mark={hero.pos,hero.facing,0};
            break;
        }
    }
    void draw(Screen& screen)const{
        std::array<Byte,16> colors;
        std::copy_n(rowboat.atlas.colors,colors.size(),colors.begin());
        colors[15]=11;colors[11]=9;
        // De la más antigua a la más reciente. La barca se dibuja encima.
        for(int age=lifetime-1;age>=0;--age)for(const auto& mark:marks)if(mark.age==age){
            Actor trail{rowboat,mark.pos,mark.facing,{},(age/cycle)*5,7};
            trail.renderActions(screen,0,255,0,rowboat,0,colors.data(),false,0,0,{},false);
        }
    }
};
}
