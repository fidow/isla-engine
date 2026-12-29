#pragma once
#include "engine/core/random.hpp"
#include "engine/core/script_clock.hpp"
#include "engine/graphics/screen.hpp"

namespace lookout::departure {
// SC 134, 159 y 160. Los primeros cuatro gestos son fijos.
// Después, cada estallido dura once ciclos, incluso fuera de plano.
struct SkyShow {
    enum Mode { Quiet, Opening, Visible, Offscreen, Hidden };
    Mode mode=Quiet;
    using Clock=isla::ScriptClock;
    static constexpr int cycle=Clock::cycles(1);
    static constexpr int caption=Clock::delay(30),captionLoop=caption+cycle;
    static constexpr int boom=cycle+4*captionLoop,burstAt=boom+Clock::delay(60);
    static constexpr int mapEnd=burstAt+Clock::cycles(13)+Clock::delay(60);
    static constexpr int rise=Clock::delay(30),blue=rise+Clock::cycles(7);
    static constexpr int emerald=blue+Clock::cycles(10),last=emerald+Clock::cycles(8);
    static constexpr int duration=Clock::cycles(11),hide=last+duration;
    static constexpr int variable=hide+Clock::delay(30),finish=variable+Clock::delay(300);
    isla::ScriptRandom drawRandom;
    int age=0,wait=0,pause=0,pose=0,sound=0;
    bool green=false,left=false,delayPending=false;
    Point at{};
    void launch(Point origin,int animation,bool tint,bool flip,int effect){
        at=origin;pose=animation;green=tint;left=flip;age=0;sound=effect;
    }
    void update(Mode next,int tick){update(next,tick,drawRandom);}
    void update(Mode next,int tick,isla::ScriptRandom& draw,int elapsed=Clock::normal){
        auto random=[&](int maximum){return draw(maximum+1);};
        sound=0;
        if(next!=mode){
            if(next!=Hidden){pose=wait=pause=age=0;delayPending=false;}
            mode=next;
        }
        if(mode==Quiet)return;
        if(mode==Opening){
            switch(tick){
            case rise:launch({190,50},6,false,false,0);break;
            case blue:launch({190,50},7,false,false,20);break;
            case emerald:launch({200,45},9,true,false,17);break;
            case last:launch({180,60},8,false,false,19);break;
            case hide:pose=0;break;
            default:if(pose)++age;
            }
            return;
        }
        if(pose){
            if(++age<duration)return;
            // SC 160 consulta antes de que SC 159 termine en la ranura siguiente.
            pose=0;wait=cycle;delayPending=true;
            return;
        }
        if(wait){
            if(--wait)return;
            if(delayPending){
                delayPending=false;pause=30+random(30);wait=cycle;return;
            }
            if((pause-=elapsed)>=0){wait=cycle;return;}
        }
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
    int cell()const{
        if(!pose||mode==Offscreen||mode==Hidden)return -1;
        // La primera y última cesión corresponden a la capa vacía. El
        // control de sonido se ejecuta al terminar el primer ciclo de dibujo.
        int elapsed=age/cycle-1;
        if(elapsed<0)return -1;
        for(int frame:spark.actions.at(4*pose+(left?0:1)).front().frames)
            if(frame>=0&&!elapsed--)return frame;
        return -1;
    }
    void draw(Screen& screen)const{
        int frame=cell();
        if(frame<0)return;
        auto atlas=spark.atlas;
        std::array<Byte,16> colors{};
        if(green){
            std::copy_n(atlas.colors,16,colors.begin());
            colors[9]=2;colors[11]=10;atlas.colors=colors.data();
        }
        screen.draw(atlas,spark.cells.at(frame),at,left,255,0,0);
    }
};
}
