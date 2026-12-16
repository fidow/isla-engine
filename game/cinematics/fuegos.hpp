#pragma once
#include "engine/graphics/screen.hpp"

namespace lookout::departure {
// SC 134, 159 y 160. Los primeros cuatro gestos son fijos.
// Después, cada estallido dura once pasos, incluso fuera de plano.
struct SkyShow {
    enum Mode { Quiet, Opening, Visible, Offscreen };
    Mode mode=Quiet;
    unsigned seed=113159;
    int age=0,wait=0,pose=0,sound=0;
    bool green=false,left=false;
    Point at{};
    int random(int maximum){
        seed=seed*1664525u+1013904223u;
        return int((seed>>8)%unsigned(maximum+1));
    }
    void launch(Point origin,int animation,bool tint,bool flip,int effect){
        at=origin;pose=animation;green=tint;left=flip;age=0;sound=effect;
    }
    void update(Mode next,int tick){
        sound=0;
        if(next!=mode){mode=next;pose=wait=age=0;}
        if(mode==Quiet)return;
        if(mode==Opening){
            switch(tick){
            case 15:launch({190,50},6,false,false,0);break;
            case 22:launch({190,50},7,false,false,20);break;
            case 32:launch({200,45},9,true,false,17);break;
            case 40:launch({180,60},8,false,false,19);break;
            case 51:pose=0;break;
            default:if(pose)++age;
            }
            return;
        }
        if(pose){
            if(++age<11)return;
            pose=0;wait=(31+random(30))/2;
            return;
        }
        if(wait&&--wait)return;
        int x=random(160);x+=random(160);
        int y=random(50),animation=7+random(2);
        bool flip=random(1)==0,tint=random(2)==0;
        launch({x,y},animation,tint,flip,17+random(3));
    }
    void play(audio::Effects& effects){
        switch(sound){
        case 17:effects.play(sounds::effect0017);break;
        case 18:effects.play(sounds::effect0018);break;
        case 19:effects.play(sounds::effect0019);break;
        case 20:effects.play(sounds::effect0020);break;
        }
        sound=0;
    }
    void draw(Screen& screen)const{
        if(!pose||mode==Offscreen)return;
        auto atlas=spark.atlas;
        std::array<Byte,16> colors{};
        if(green){
            std::copy_n(atlas.colors,16,colors.begin());
            colors[9]=2;colors[11]=10;atlas.colors=colors.data();
        }
        // El traje 113 tiene una capa. Los controles de contador y sonido
        // no son imágenes. La última imagen persiste hasta retirar el actor.
        int frame=-1,elapsed=0;
        for(int cell:spark.actions.at(4*pose+(left?0:1)).front().frames){
            if(cell<0)continue;
            frame=cell;
            if(elapsed++==age)break;
        }
        if(frame>=0)screen.draw(atlas,spark.cells.at(frame),at,left,255,0,0);
    }
};
}
