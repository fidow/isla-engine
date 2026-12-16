#pragma once
#include "game/rooms/isla.hpp"

namespace lookout {
// RoomScroll usa centros de cámara. El motor dibuja desde el borde izquierdo.
struct HighArch {
    static constexpr int village=528-160;
    bool west=false,moving=false;
    Actor attendant{jail::otis,{395,110},Right};
    int camera(int x)const{
        return west?0:std::clamp(x-160,village,high::background.width-320);
    }
    void enter(int x,Screen& s){
        west=x<320;
        moving=false;
        s.camera=camera(x);
    }
    void cross(Actor& hero,bool toGarden){
        west=toGarden;
        moving=true;
        hero.walk(high::walkmap,west?Point{229,98}:Point{397,108});
    }
    void step(Actor& hero,Screen& s){
        hero.step(8,4);
        int target=west?0:village;
        s.camera+=std::clamp(target-s.camera,-8,8);
        if(hero.path.empty()&&s.camera==target)moving=false;
    }
    void draw(Screen& s,bool speaking)const{
        std::array<Byte,16> colors;
        std::copy_n(attendant.costume.atlas.colors,colors.size(),colors.begin());
        colors[6]=11;colors[8]=3;
        attendant.renderActions(s,0,255,0,attendant.costume,0,colors.data(),speaking);
    }
};
}
