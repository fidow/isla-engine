#pragma once
#include "game/rooms/isla.hpp"

namespace lookout::departure {
// SC 35 y 36. Los actores 8 a 11 dejan marcas inmóviles con su propio reloj.
struct BoatWake {
    struct Mark {
        Point pos{};
        Direction facing=Front;
        int age=-1;
    };
    std::array<Mark,4> marks{};
    Location region=Location::Beach;
    int elapsed=0;
    void step(Location room,bool rowing,const Actor& hero){
        if(!rowing||!mapRegion(room)||room!=region){
            marks={};
            region=room;elapsed=0;
            if(!rowing||!mapRegion(room))return;
        }
        for(auto& mark:marks)if(mark.age>=0&&++mark.age==8)mark.age=-1;
        if(++elapsed<3)return;
        elapsed=0;
        if(hero.path.empty())return;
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
        for(int age=7;age>=0;--age)for(const auto& mark:marks)if(mark.age==age){
            Actor trail{rowboat,mark.pos,mark.facing,{},age*5,7};
            trail.renderActions(screen,0,255,0,rowboat,0,colors.data(),false,0,0,{},false);
        }
    }
};
}
