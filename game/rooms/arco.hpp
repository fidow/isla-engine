#pragma once
#include "game/rooms/isla.hpp"
#include "engine/animation/room_walk.hpp"
#include "engine/graphics/camera.hpp"

namespace lookout {
// RoomScroll usa centros de cámara. El motor dibuja desde el borde izquierdo.
struct HighArch {
    static constexpr int village=528-160;
    bool west=false,moving=false,resume=false;
    isla::RoomWalk path;
    Actor attendant{jail::otis,{395,110},Right};
    int camera(int x)const{
        return west?0:std::max(village,isla::FollowCamera::initial(x,high::background.width));
    }
    void enter(int x,Screen& s){
        west=x<320;
        moving=resume=false;
        path={};
        path.speed={16,8}; // EN 0027, con la escala del suelo.
        s.camera=camera(x);
    }
    void cross(Actor& hero,bool toGarden){
        west=toGarden;
        moving=true;
        resume=false;
        path.go(hero,high::scene,west?Point{229,98}:Point{397,108});
    }
    void step(Actor& hero){
        path.step(hero,high::scene);
        // OC 444/445 esperan al actor. El barrido puede continuar con control.
        moving=path.moving(hero);
        resume=!moving;
    }
    void follow(isla::FollowCamera& camera,int& left,int x){
        // 865E–86E7. Al recuperar el seguimiento se centra de inmediato
        // si el actor acabó fuera de las columnas 10 a 30.
        if(resume&&!camera.wait){
            int column=x/isla::FollowCamera::strip-left/isla::FollowCamera::strip;
            if(column<10||column>30)left=this->camera(x);
            resume=false;
        }
        camera.stepWithin(left,x,west?0:village,west?0:high::background.width-320);
    }
    void draw(Screen& s,bool speaking)const{
        std::array<Byte,16> colors;
        std::copy_n(attendant.costume.atlas.colors,colors.size(),colors.begin());
        colors[6]=11;colors[8]=3;
        attendant.renderActions(s,0,255,0,attendant.costume,0,colors.data(),speaking);
    }
};
}
