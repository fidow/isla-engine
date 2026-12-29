#pragma once
#include "engine/core/random.hpp"
#include "engine/navigation/stride.hpp"
#include "engine/animation/actor.hpp"
#include "engine/animation/walk.hpp"
#include "recursos.hpp"
#include <istream>
#include <ostream>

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
    // LS 202 vuelve a asignar el traje en 0x18, 0x3c y 0x18 tras 0x56.
    // Ese cambio cancela la marcha, aunque el traje siga siendo el 114.
    bool stopped()const{
        return (glow==Glow::Bright&&ticks==6)||glow==Glow::Dim
            ||(!initial&&glow==Glow::Hidden&&ticks==6);
    }
    bool finished()const{return stopped()||elapsed>=10||(elapsed!=1&&pos==goal);}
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
    int phase=0;
    bool tracked=false;
    template<class Draw>
    static void aim(Firefly& f,Draw& draw){
        f.speed=6+draw(4);
        f.goal={2*draw(161),60+draw(61)};
        f.leg.begin(f.pos,f.goal,{f.speed,f.speed});
        f.elapsed=0;
    }
    template<class Draw>
    void begin(Draw& draw,bool move){
        phase=0;tracked=move;
        for(auto& f:insects){
            f=Firefly{};
            f.pos={2*draw(161),40+draw(101)};
            // LS 201 arranca LS 202 antes de elegir velocidad y destino.
            int units=draw(61);
            // Durante la transición el primer descuento es de 15 unidades.
            // Las restauraciones antiguas usaban exclusivamente ciclos de seis.
            f.ticks=ScriptClock::delay(units)/ScriptClock::cycles(1);
            if(move)f.ticks=units<15?1:1+ScriptClock::delay(units-15)/ScriptClock::cycles(1);
            aim(f,draw);
            if(move){
                // Primer avance al terminar EN, antes de reanudar SC 156.
                f.pos=f.leg.advance(f.pos);
                ++f.elapsed;
            }
        }
    }
public:
    std::array<Firefly,2> insects{};
    void enter(isla::ScriptRandom& draw){begin(draw,true);}
    void legacy(int room){
        // Sin @FLIES el formato anterior reconstruía la sala con su número.
        // No adelantar el estado común al restaurar esas partidas.
        unsigned seed=unsigned(room);
        auto draw=[&](int count){return isla::drawSeeded(seed,count);};
        begin(draw,false);
    }
    void step(Point hero,isla::ScriptRandom& draw){
        tracked=true;
        // LS 201 y 202 comparten el ciclo de guion. El destello toma la
        // distancia antes de la marcha, incluso mientras espera cerca del héroe.
        if(++phase<ScriptClock::cycles(1))return;
        phase=0;
        for(auto& f:insects){
            if(f.finished())aim(f,draw);
            f.blink(hero);
            if(!f.stopped())f.pos=f.leg.advance(f.pos);
            ++f.elapsed;
        }
    }
    void write(std::ostream& out)const{
        if(!tracked)return;
        out<<" @FLIES "<<phase;
        for(auto& f:insects){
            out<<' '<<f.leg.from.x<<' '<<f.leg.from.y<<' '<<f.goal.x<<' '<<f.goal.y<<' '<<f.speed
               <<' '<<f.elapsed<<' '<<int(f.glow)<<' '<<f.ticks<<' '<<int(f.initial);
        }
    }
    bool read(std::istream& in){
        if(!(in>>phase)||phase<0||phase>=ScriptClock::cycles(1))return false;
        for(auto& f:insects){
            int glow,initial;
            Point from;
            if(!(in>>from.x>>from.y>>f.goal.x>>f.goal.y>>f.speed>>f.elapsed>>glow>>f.ticks>>initial)
               ||from.x<0||from.x>320||from.y<40||from.y>140
               ||f.goal.x<0||f.goal.x>320||(f.goal.x&1)||f.goal.y<60||f.goal.y>120
               ||f.speed<6||f.speed>9||f.elapsed<0||f.elapsed>10
               ||glow<0||glow>int(Glow::Fade)||(initial!=0&&initial!=1))return false;
            f.glow=Glow(glow);
            f.initial=initial!=0;
            if(f.ticks<0||f.ticks>(f.initial?11:6)||(f.initial&&f.glow!=Glow::Hidden)
               // Al agotarse la espera, LS 202 conserva ambas fases cerca del héroe.
               ||(!f.ticks&&f.glow!=Glow::Bright&&f.glow!=Glow::Hidden)
               ||((f.glow==Glow::Dim||f.glow==Glow::Fade)&&f.ticks!=1)
               ||(f.glow==Glow::Flash&&f.ticks>5))return false;
            // Diez avances como máximo restauran también los restos de la marcha.
            f.pos=from;
            f.leg.begin(from,f.goal,{f.speed,f.speed});
            for(int i=0;i<f.elapsed-int(f.stopped());++i)f.pos=f.leg.advance(f.pos);
        }
        tracked=true;
        return true;
    }
    // Si ninguna luz compartía una franja con el protagonista inmóvil,
    // la primera celda que cruza se pinta sobre la silueta ya presentada.
    // La marcha anterior se reproduce con el mismo tramo que usa el guardado.
    bool redrawsHero(const Actor& hero,int scale)const{
        int left=(hero.pos.x-Screen::scaledOffset(hero.facing==Front?14:10,138,scale))/8;
        int right=(hero.pos.x+Screen::scaledOffset(10,138,scale))/8;
        for(const auto& f:insects){
            if(!f.elapsed||f.glow==Glow::Dim||(f.glow==Glow::Bright&&f.ticks==6))continue;
            if(f.glow==Glow::Hidden&&(f.initial||f.ticks!=6))continue;
            auto segment=f.leg;
            segment.remainder={};
            auto previous=segment.from;
            for(int i=1;i<f.elapsed;++i)previous=segment.advance(previous);
            // E4C6. Los cinco puntos de luz se ven iguales al girar, pero
            // el rectángulo de actualización del traje 114 se refleja.
            const bool mirror=segment.velocity.x<0&&isla::WalkCycle::heading(segment.velocity)==Left;
            const int start=previous.x-(mirror?3:1);
            if((start+4)/8>=left&&start/8<=right)return true;
        }
        return false;
    }
    void draw(Screen& screen)const{
        for(int i=0;i<2;++i)if(insects[i].glow!=Glow::Hidden)draw(screen,i);
    }
    void draw(Screen& screen,int index)const{
        const auto& f=insects[index];
        bool bright=f.glow==Glow::Bright||f.glow==Glow::Flash;
        std::array<Byte,16> colors;
        std::copy_n(firefly.atlas.colors,colors.size(),colors.begin());
        colors[4]=bright?14:0;colors[12]=bright?15:14;
        Actor actor{firefly,f.pos,Front,{}};
        // LS 201 deja el plano 1 activo al ignorar los límites de marcha.
        actor.renderActions(screen,0,255,1,firefly,0,colors.data());
    }
};
}
