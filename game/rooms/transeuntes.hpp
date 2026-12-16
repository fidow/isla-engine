#pragma once
#include "game/rooms/vestuario.hpp"
#include <istream>
#include <ostream>

namespace lookout {
// LS 208 usa cinco actores independientes de la ruta del jugador.
struct FootTraffic {
    struct Passer {
        enum Phase { Idle, Opening, Emerging, EnterArch, EnterSteps, Crossing,
                     Leaving, Closing, ExitArch, ExitSteps };
        Phase phase=Idle;
        Actor actor{street::pedestrian,{},Front};
        int source=0,target=0,variant=0,shirt=0,trousers=0,hair=0;
        int scale=255,depth=0,tick=0;
        bool active()const{return phase!=Idle;}
        bool visible()const{return active()&&phase!=Opening&&phase!=Closing;}
        bool door(int id)const{
            return ((phase==Opening||phase==Emerging)&&source==id)
                ||((phase==Leaving||phase==Closing)&&target==id);
        }
        static Point arrival(int id){
            for(const auto& o:street::scene.objects)if(o.id==id)return o.approach;
            return {};
        }
        void ground(){
            auto area=nearest(street::walkmap,actor.pos).area;
            if(area<0)return;
            const auto& a=street::walkmap.areas.at(area);
            scale=street::scene.actorScale(a,actor.pos.y);
            depth=a.depth;
        }
        void enter(Phase p){phase=p;tick=0;}
        void clear(){
            enter(Idle);actor.path.clear();actor.tick=actor.pose=0;
            source=target=0;
        }
        void begin(){
            actor.tick=actor.pose=depth=0;
            actor.path.clear();
            actor.facing=Front;
            if(source<=456){
                actor.pos=nearest(street::walkmap,arrival(source)).point;
                ground();enter(Opening);
            }else if(source==458){
                actor.pos={460,108};actor.facing=Left;actor.pose=2;
                scale=18;enter(EnterArch);
            }else{
                actor.pos={155,72};scale=18;enter(EnterSteps);
            }
        }
        void cross(){
            actor.walk(street::walkmap,arrival(target));
            ground();enter(Crossing);
        }
        void step(){
            if(!active())return;
            ++tick;
            if(phase!=Crossing)++actor.tick;
            switch(phase){
                case Opening:if(tick>=2)enter(Emerging);break;
                case Emerging:if(tick>=4)cross();break;
                // LS 202 y 203. Dos pasos de 30 Hz por cada cesión del guion.
                case EnterArch:
                    if(tick>=52){cross();break;}
                    actor.pos.x=460-std::max(0,tick-4)/2;
                    scale=18+4*(460-actor.pos.x);
                    break;
                case EnterSteps:
                    if(tick>=49){cross();break;}
                    if(tick>=10){
                        actor.pose=2;
                        actor.facing=tick<15?Right:Front;
                        actor.pos={std::min(160,155+tick-10),72+std::max(0,tick-15)/2};
                        scale=tick<15?18:21+4*(actor.pos.y-72);
                    }
                    break;
                case Crossing:
                    actor.step(4,1);
                    ground();
                    if(actor.path.empty()){
                        if(target<=456)enter(Leaving);
                        else if(target==458){
                            actor.pos={437,108};actor.facing=Right;actor.pose=2;
                            scale=110;depth=0;enter(ExitArch);
                        }else{
                            actor.pos={160,88};actor.facing=Back;actor.pose=2;
                            scale=85;depth=0;enter(ExitSteps);
                        }
                    }
                    break;
                case Leaving:if(tick>=2)enter(Closing);break;
                case Closing:if(tick>=4)clear();break;
                // LS 204 y 205 invierten la perspectiva al abandonar la calle.
                case ExitArch:
                    if(tick>=48){clear();break;}
                    actor.pos.x=437+tick/2;
                    scale=110-4*(tick/2);
                    break;
                case ExitSteps:
                    if(tick>=44){clear();break;}
                    actor.pos.y=88-std::min(16,tick/2);
                    scale=tick<36?85-4*(88-actor.pos.y):18;
                    if(tick>=38){actor.facing=Left;actor.pos.x=160-(tick-38);}
                    break;
                case Idle:break;
            }
        }
    };
    std::array<Passer,5> walkers{};
    static constexpr unsigned initial=168;
    unsigned seed=initial,anchor=initial,cycle=initial;
    int next=0,delay=0,elapsed=0,cycleTicks=0;
    bool started()const{return delay!=0;}
    void reset(){
        for(auto& walker:walkers)walker.clear();
        seed=anchor=cycle=initial;
        next=delay=elapsed=cycleTicks=0;
    }
    int random(int n){
        seed=unsigned((uint64_t(seed)*48271)%2147483647);
        return int(seed%unsigned(n));
    }
    void spawn(Passer& p){
        p.variant=random(5);p.shirt=random(15);p.trousers=random(4);p.hair=random(17);
        p.source=453+random(6);
        do p.target=452+random(7);while(p.source==p.target);
        if(p.source>456)++p.source;
        if(p.target>456)++p.target;
        p.begin();
    }
    void step(bool enabled){
        if(!enabled){if(started())reset();return;}
        for(auto& p:walkers)p.step();
        if(!started()){delay=300+30*random(7);return;}
        ++elapsed;++cycleTicks;
        if(--delay)return;
        auto& p=walkers[next];
        if(!p.active())spawn(p);
        next=(next+1)%5;
        if(!next){
            // Conservar también el ciclo anterior para los actores aún en tránsito.
            anchor=cycle;elapsed=cycleTicks;
            cycle=seed;cycleTicks=0;
        }
        delay=300+30*random(7);
    }
    void write(std::ostream& out)const{out<<' '<<anchor<<' '<<elapsed;}
    bool read(std::istream& in){
        unsigned start;
        int ticks;
        if(!(in>>start>>ticks)||!start||start>=2147483647||ticks<0||ticks>=4800)return false;
        reset();seed=anchor=cycle=start;
        step(true);
        for(int i=0;i<ticks;++i)step(true);
        return anchor==start&&elapsed==ticks;
    }
    bool visible()const{
        for(const auto& p:walkers)if(p.visible())return true;
        return false;
    }
    bool door(int id)const{
        for(const auto& p:walkers)if(p.door(id))return true;
        return false;
    }
    void draw(Screen& s)const{
        for(const auto& p:walkers)if(p.visible())
            drawPasser(s,p.actor,p.variant,p.shirt,p.trousers,p.hair,p.scale,p.depth);
    }
};
}
