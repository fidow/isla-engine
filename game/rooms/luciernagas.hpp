#pragma once
#include "engine/animation/actor.hpp"
#include "recursos.hpp"

namespace lookout::woods {
enum class Glow { Hidden, Bright, Dim, Flash, Fade };
struct Firefly {
    Point pos,goal;
    int speed=6,ticks=0;
    Glow glow=Glow::Hidden;
    bool initial=true;
    Point start;
    int elapsed=0,duration=0;
    void light(Glow next,int steps){glow=next;ticks=steps;}
    // LS 202. La espera cerca de Guybrush no detiene el desplazamiento.
    void blink(Point hero){
        if(ticks>0&&--ticks>0)return;
        if(initial&&glow==Glow::Hidden){
            initial=false;light(Glow::Bright,6);return;
        }
        switch(glow){
        case Glow::Hidden:case Glow::Bright:
            if(std::max(std::abs(hero.x-pos.x),std::abs(hero.y-pos.y))>40)
                light(Glow::Dim,1);
            break;
        case Glow::Dim:light(Glow::Flash,5);break;
        case Glow::Flash:light(Glow::Fade,1);break;
        case Glow::Fade:light(Glow::Hidden,6);break;
        }
    }
};
class Fireflies {
    // Generador independiente de los diálogos y los encuentros.
    unsigned seed=0;
    int random(int maximum){
        seed=1664525u*seed+1013904223u;
        return int((seed>>8)%unsigned(maximum+1));
    }
    void aim(Firefly& f){
        f.start=f.pos;
        f.goal={2*random(160),60+random(60)};
        f.speed=6+random(3);
        int distance=std::max(std::abs(f.goal.x-f.pos.x),std::abs(f.goal.y-f.pos.y));
        f.duration=std::max(1,(2*distance+f.speed-1)/f.speed);
        f.elapsed=0;
    }
public:
    std::array<Firefly,2> insects{};
    void enter(int room){
        seed=unsigned(room);
        for(auto& f:insects){
            f=Firefly{};
            f.pos={2*random(160),40+random(100)};
            f.ticks=(random(60)+1)/2;
            if(!f.ticks){f.initial=false;f.light(Glow::Bright,6);}
            aim(f);
        }
    }
    void step(Point hero){
        // LS 201. Las dos rutas son libres y cambian cada diez pasos como máximo.
        for(auto& f:insects){
            if(f.elapsed>=f.duration||f.elapsed>=10)aim(f);
            ++f.elapsed;
            auto travel=[&](int origin,int end){
                return origin+int(std::round(double(end-origin)*f.elapsed/f.duration));
            };
            f.pos={travel(f.start.x,f.goal.x),travel(f.start.y,f.goal.y)};
            f.blink(hero);
        }
    }
    void draw(Screen& screen)const{
        for(auto& f:insects){
            if(f.glow==Glow::Hidden)continue;
            bool bright=f.glow==Glow::Bright||f.glow==Glow::Flash;
            std::array<Byte,16> colors;
            std::copy_n(firefly.atlas.colors,colors.size(),colors.begin());
            colors[4]=bright?14:0;colors[12]=bright?15:14;
            Actor actor{firefly,f.pos,Front,{}};
            actor.renderActions(screen,0,255,0,firefly,0,colors.data());
        }
    }
};
}
