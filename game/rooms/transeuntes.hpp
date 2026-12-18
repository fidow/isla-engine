#pragma once
#include "engine/core/random.hpp"
#include "game/rooms/vestuario.hpp"
#include "engine/graphics/actor_order.hpp"
#include <istream>
#include <ostream>
#include <string>

namespace lookout {
// SC 47 alterna los mismos cinco actores entre las rutas de cada calle.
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
        bool upper=false;
        static constexpr Point stops[]={{376,110},{584,74},{771,130},{463,79},{544,101},{671,120}};
        int doorAt(int stop)const{
            if(upper)return stop==4?447:stop==5?446:0;
            return stop<=456?stop:0;
        }
        bool door(int id)const{
            return ((phase==Opening||phase==Emerging)&&doorAt(source)==id)
                ||((phase==Leaving||phase==Closing)&&doorAt(target)==id);
        }
        static Point arrival(int id){
            for(const auto& o:street::scene.objects)if(o.id==id)return o.approach;
            return {};
        }
        void ground(){
            const auto& room=upper?high::scene:street::scene;
            auto area=nearest(room.map,actor.pos).area;
            if(area<0)return;
            const auto& a=room.map.areas.at(area);
            scale=room.actorScale(a,actor.pos.y);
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
            if(upper){
                actor.pos=stops[source];
                ground();
                if(doorAt(source))enter(Opening);
                else cross();
            }else if(source<=456){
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
            if(upper){
                actor.walk(high::walkmap,stops[target]);
                // El acceso del callejón queda más allá de la última zona transitable.
                if(target==1)actor.path.push_back(stops[target]);
            }else actor.walk(street::walkmap,arrival(target));
            ground();enter(Crossing);
        }
        void step(){
            if(!active())return;
            ++tick;
            if(phase!=Crossing)++actor.tick;
            switch(phase){
                case Opening:if(tick>=(upper?4:2))enter(Emerging);break;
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
                    if(upper)actor.step(6,2);else actor.step(4,1);
                    ground();
                    if(actor.path.empty()){
                        if(doorAt(target))enter(Leaving);
                        else if(upper)clear();
                        else if(target==458){
                            actor.pos={437,108};actor.facing=Right;actor.pose=2;
                            scale=110;depth=0;enter(ExitArch);
                        }else{
                            actor.pos={160,88};actor.facing=Back;actor.pose=2;
                            scale=85;depth=0;enter(ExitSteps);
                        }
                    }
                    break;
                case Leaving:if(tick>=(upper?4:2))enter(Closing);break;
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
    bool highStreet=false,avoidAlley=false,legacy=false;
    unsigned seed=initial,anchor=initial,cycle=initial;
    int next=0,delay=0,elapsed=0,cycleTicks=0;
    bool started()const{return delay!=0;}
    void reset(){
        for(auto& walker:walkers)walker.clear();
        highStreet=avoidAlley=legacy=false;
        seed=anchor=cycle=initial;
        next=delay=elapsed=cycleTicks=0;
    }
    int random(int n){
        if(!legacy)return isla::drawSeeded(seed,n);
        // Las partidas anteriores reconstruyen los paseantes con Park-Miller hasta salir de la calle.
        seed=unsigned((uint64_t(seed)*48271)%2147483647);
        return int(seed%unsigned(n));
    }
    void spawn(Passer& p){
        p.variant=random(5);p.shirt=random(15);p.trousers=random(4);p.hair=random(17);
        p.upper=highStreet;
        if(highStreet){
            // LS 200 evita la entrada del callejón mientras se oye la llamada.
            do p.source=random(6);while(avoidAlley&&p.source==1);
            do p.target=random(6);while(p.target==p.source||(avoidAlley&&p.target==1));
        }else{
            p.source=453+random(6);
            do p.target=452+random(7);while(p.source==p.target);
            if(p.source>456)++p.source;
            if(p.target>456)++p.target;
        }
        p.begin();
    }
    int interval(){return highStreet?180+30*random(4):300+30*random(7);}
    void step(bool enabled){advance(enabled,false,false);}
    void stepHigh(bool enabled,bool occupied){advance(enabled,true,occupied);}
    void advance(bool enabled,bool upper,bool occupied){
        if(!enabled){if(started())reset();return;}
        if(upper!=highStreet||occupied!=avoidAlley)reset();
        highStreet=upper;avoidAlley=occupied;
        for(auto& p:walkers)p.step();
        if(!started()){delay=interval();return;}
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
        delay=interval();
    }
    void write(std::ostream& out)const{
        if(!legacy)out<<" S";
        out<<' '<<anchor<<' '<<elapsed;
    }
    bool read(std::istream& in,bool upper=false,bool occupied=false){
        in>>std::ws;
        const bool old=in.peek()!='S';
        if(!old){
            std::string tag;
            if(!(in>>tag)||tag!="S")return false;
        }
        std::int64_t start;
        int ticks;
        if(!(in>>start>>ticks)||start<0||start>4294967295LL||ticks<0||ticks>=(upper?2700:4800))return false;
        if(old&&(!start||start>=2147483647))return false;
        reset();legacy=old;seed=anchor=cycle=unsigned(start);
        highStreet=upper;avoidAlley=occupied;
        for(int i=0;i<=ticks;++i)advance(true,upper,occupied);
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
    // SC 47 asigna los actores 4 a 8 por turnos.
    static constexpr int firstActor=4;
    void collect(isla::ActorOrder& order)const{
        for(int i=0;i<int(walkers.size());++i)
            if(walkers[i].visible())order.add(firstActor+i,walkers[i].actor.pos.y);
    }
    void drawActor(Screen& s,int id)const{
        const auto& p=walkers.at(id-firstActor);
        drawPasser(s,p.actor,p.variant,p.shirt,p.trousers,p.hair,p.scale,p.depth);
    }
    void draw(Screen& s)const{
        isla::ActorOrder order;
        collect(order);
        order.each([&](int id){drawActor(s,id);});
    }
};
}
