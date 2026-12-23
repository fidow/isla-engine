#pragma once
#include "engine/core/random.hpp"
#include "engine/navigation/stride.hpp"
#include "engine/animation/actor.hpp"
#include "recursos.hpp"

namespace lookout::woods {
enum class Glow { Hidden, Bright, Dim, Flash, Fade };
struct Firefly {
    Point pos,goal;
    int speed=6,ticks=0;
    Glow glow=Glow::Hidden;
    bool initial=true;
    isla::Stride leg;
    int elapsed=0;
    // Si la primera zancada basta, getActorMoving sigue activo un ciclo.
    bool finished()const{return elapsed>=10||(elapsed!=1&&pos==goal);}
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
    int phase=0;
    int random(int maximum){
        return isla::drawSeeded(seed,maximum+1);
    }
    void aim(Firefly& f){
        f.speed=6+random(3);
        f.goal={2*random(160),60+random(60)};
        f.leg.begin(f.pos,f.goal,{f.speed,f.speed});
        f.elapsed=0;
    }
public:
    std::array<Firefly,2> insects{};
    void enter(int room){
        seed=unsigned(room);phase=0;
        for(auto& f:insects){
            f=Firefly{};
            f.pos={2*random(160),40+random(100)};
            // LS 202 se reanuda al bajar de cero, incluso para delayVariable(0).
            f.ticks=ScriptClock::delay(random(60))/ScriptClock::cycles(1);
            aim(f);
        }
    }
    void step(Point hero){
        // LS 201 y 202 comparten el ciclo de guion. El destello toma la
        // distancia antes de la marcha, incluso mientras espera cerca del héroe.
        if(++phase<ScriptClock::cycles(1))return;
        phase=0;
        for(auto& f:insects){
            if(f.finished())aim(f);
            f.blink(hero);
            f.pos=f.leg.advance(f.pos);
            ++f.elapsed;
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
