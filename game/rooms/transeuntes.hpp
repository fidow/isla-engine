#pragma once
#include "engine/core/random.hpp"
#include "game/rooms/vestuario.hpp"
#include "game/rooms/accesos_calle.hpp"
#include "engine/graphics/actor_order.hpp"
#include <istream>
#include <ostream>
#include <string>

namespace lookout {
// SC 47 alterna los mismos cinco actores entre las rutas de cada calle.
struct FootTraffic {
    struct Passer {
        enum Phase { Idle, Opening, Emerging, EnterArch, EnterSteps, Crossing,
                     Leaving, Closing, ExitArch, ExitSteps, AwaitExit };
        Phase phase=Idle;
        Actor actor{street::pedestrian,{},Front};
        Direction entry=Front;
        Direction initialFacing()const{return active()?entry:actor.facing;}
        int source=0,target=0,variant=0,shirt=0,trousers=0,hair=0;
        int scale=255,depth=0,tick=0,age=0;
        StreetAccess access;
        isla::RoomWalk path;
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
        void slope(Phase next,StreetAccess::Route way){
            access.begin(way,actor);
            scale=access.scale;
            depth=0;
            enter(next);
        }
        void begin(){
            actor.tick=actor.pose=depth=age=0;
            actor.path.clear();
            actor.walkFrame=-1;
            // LS 208 reutiliza la orientación del actor al ponerlo en la calle.
            entry=upper?Front:actor.facing;
            actor.facing=entry;
            if(upper){
                actor.pos=walkTarget(high::walkmap,stops[source]).point;
                ground();
                if(doorAt(source))enter(Opening);
                else cross();
            }else if(source<=456){
                actor.pos=nearest(street::walkmap,arrival(source)).point;
                ground();enter(Opening);
            }else if(source==458)slope(EnterArch,StreetAccess::EnterArch);
            else slope(EnterSteps,StreetAccess::EnterSteps);
        }
        void cross(){
            const auto& room=upper?high::scene:street::scene;
            path.reset(actor,room);
            path.speed=upper?Point{12,4}:Point{8,2}; // SC 46
            path.go(actor,room,upper?stops[target]:arrival(target));
            ground();enter(Crossing);
        }
        void withdraw(){
            if(doorAt(target))enter(Leaving);
            else if(upper)clear();
            else if(target==458)slope(ExitArch,StreetAccess::ExitArch);
            else slope(ExitSteps,StreetAccess::ExitSteps);
        }
        void step(){
            if(!active())return;
            ++age;
            ++tick;
            constexpr int cycle=isla::ScriptClock::cycles(1);
            switch(phase){
                case Opening:if(tick>=(upper?2:1)*cycle)enter(Emerging);break;
                case Emerging:
                    if(tick>=2*cycle){
                        cross();
                        // LS 208 cierra la puerta y empieza a caminar en el mismo ciclo.
                        if(!upper){
                            for(int i=0;i<cycle;++i)path.step(actor,street::scene);
                            ground();
                        }
                    }
                    break;
                case EnterArch:case EnterSteps:
                    if(access.step(actor))cross();else scale=access.scale;
                    break;
                case Crossing:{
                    const auto& room=upper?high::scene:street::scene;
                    path.step(actor,room);
                    const auto& area=room.map.areas.at(path.area(actor,room));
                    scale=room.actorScale(area,actor.pos.y);
                    depth=area.depth;
                    if(!path.moving(actor)){
                        if(!upper&&doorAt(source))enter(AwaitExit);
                        else withdraw();
                    }
                    break;
                }
                // LS 208 continúa en el ciclo posterior a la llegada.
                case AwaitExit:if(tick>=cycle)withdraw();break;
                case Leaving:if(tick>=(upper?2:1)*cycle)enter(Closing);break;
                case Closing:if(tick>=2*cycle)clear();break;
                case ExitArch:case ExitSteps:
                    if(access.step(actor))clear();else scale=access.scale;
                    break;
                case Idle:break;
            }
        }
    };
    std::array<Passer,5> walkers{};
    static constexpr unsigned initial=168;
    // El tráfico conserva sus propios registros para no depender de otras
    // conversaciones. Las partidas anteriores guardaban una semilla y edad.
    enum RandomMode { Original,Seeded,ParkMiller };
    RandomMode mode=Original;
    isla::ScriptRandom rolls;
    bool highStreet=false,avoidAlley=false,interrupted=false;
    unsigned seed=initial;
    int next=0,delay=0;
    bool started()const{return delay!=0||interrupted;}
    void reset(){
        for(auto& walker:walkers){walker.clear();walker.actor.facing=Front;}
        highStreet=avoidAlley=interrupted=false;
        seed=initial;rolls={};mode=Original;
        next=delay=0;
    }
    int random(int n){
        if(mode==Original)return rolls(n);
        if(mode==Seeded)return isla::drawSeeded(seed,n);
        seed=unsigned((uint64_t(seed)*48271)%2147483647);
        return int(seed%unsigned(n));
    }
    int interval(){
        int seconds=highStreet?6+random(4):10+random(7);
        return mode==Original?isla::ScriptClock::delay(60*seconds):30*seconds;
    }
    void spawn(Passer& p){
        p.variant=random(5);p.shirt=random(15);p.trousers=random(4);
        p.hair=p.variant||mode!=Original?random(17):0;
        p.upper=highStreet;
        if(highStreet){
            // LS 200 cede en las puertas. SC 47 sortea la espera antes
            // del destino si el actor todavía debe salir de una de ellas.
            do p.source=random(6);while(avoidAlley&&p.source==1);
            if(mode==Original&&p.doorAt(p.source))delay=interval();
            do p.target=random(6);while(p.target==p.source||(avoidAlley&&p.target==1));
        }else{
            p.source=453+random(6);
            do p.target=452+random(7);while(p.source==p.target);
            if(p.source>456)++p.source;
            if(p.target>456)++p.target;
        }
        p.begin();
    }
    void step(bool enabled,bool talking=false){advance(enabled,false,false,talking);}
    void stepHigh(bool enabled,bool occupied){advance(enabled,true,occupied);}
    void advance(bool enabled,bool upper,bool occupied,bool talking=false){
        if(!enabled){if(started())reset();return;}
        if(upper!=highStreet)reset();
        highStreet=upper;avoidAlley=occupied;
        for(auto& p:walkers)p.step();
        // LS 216 y 218 detienen el generador SC 47, pero no los LS 208
        // ya lanzados. Al terminar vuelven a empezar por el actor 4.
        if(talking){
            interrupted=true;
            delay=next=0;
            return;
        }
        interrupted=false;
        if(!delay){delay=interval();return;}
        if(--delay)return;
        auto& p=walkers[next];
        if(!p.active())spawn(p);
        next=(next+1)%5;
        if(!delay)delay=interval();
    }
    void write(std::ostream& out)const{
        // La edad de cada trayecto permite reconstruir la marcha aun cuando
        // el contador de nuevas apariciones se haya detenido en un diálogo.
        out<<" R "<<int(mode)<<' '<<seed<<' '<<rolls.first<<' '<<rolls.second
           <<' '<<next<<' '<<delay<<' '<<int(interrupted);
        if(!highStreet&&std::any_of(walkers.begin(),walkers.end(),
                [](const Passer& p){return p.initialFacing()!=Front;})){
            out<<" H";
            for(const auto& p:walkers)out<<' '<<int(p.initialFacing());
        }
        for(const auto& p:walkers){
            if(!p.active()){out<<" -1";continue;}
            out<<' '<<p.age<<' '<<p.source<<' '<<p.target<<' '<<p.variant
               <<' '<<p.shirt<<' '<<p.trousers<<' '<<p.hair;
        }
    }
    bool read(std::istream& in,bool upper=false,bool occupied=false){
        reset();
        highStreet=upper;avoidAlley=occupied;
        in>>std::ws;
        if(in.peek()=='R'){
            std::string tag;
            int style;
            std::int64_t start,a,b;
            if(!(in>>tag>>style>>start>>a>>b>>next>>delay>>interrupted)||tag!="R"
                ||style<0||style>2||start<0||start>4294967295LL
                ||a<0||a>4294967295LL||b<0||b>4294967295LL
                ||next<0||next>=int(walkers.size())||delay<0||delay>(upper?273:483)
                ||interrupted!=(delay==0)||(interrupted&&(upper||next!=0)))return false;
            mode=RandomMode(style);seed=unsigned(start);rolls={unsigned(a),unsigned(b)};
            if((mode==Original&&(!a||!b))||(mode==ParkMiller&&(!seed||seed>=2147483647u)))return false;
            in>>std::ws;
            if(!upper&&in.peek()=='H'){
                in.get();
                for(auto& p:walkers){
                    int facing;
                    if(!(in>>facing)||facing<0||facing>3)return false;
                    p.actor.facing=Direction(facing);
                }
            }
            for(auto& p:walkers){
                int age;
                if(!(in>>age)||age< -1||age>=1536)return false;
                if(age<0)continue;
                if(!(in>>p.source>>p.target>>p.variant>>p.shirt>>p.trousers>>p.hair)
                    ||p.source==p.target||p.variant<0||p.variant>4||p.shirt<0||p.shirt>14
                    ||p.trousers<0||p.trousers>3||p.hair<0||p.hair>16)return false;
                if(upper){
                    if(p.source<0||p.source>5||p.target<0||p.target>5)return false;
                }else if(p.source<453||p.source>459||p.source==457
                         ||p.target<452||p.target>459||p.target==457)return false;
                p.upper=upper;
                p.begin();
                while(age-->0)p.step();
                if(!p.active())return false;
            }
            return true;
        }
        mode=in.peek()=='S'?Seeded:ParkMiller;
        if(mode==Seeded){
            std::string tag;
            if(!(in>>tag)||tag!="S")return false;
        }
        std::int64_t start;
        int ticks;
        if(!(in>>start>>ticks)||start<0||start>4294967295LL||ticks<0||ticks>=(upper?2700:4800))return false;
        if(mode==ParkMiller&&(!start||start>=2147483647))return false;
        seed=unsigned(start);
        int turns=0;
        for(int i=0;i<=ticks;++i){
            if(delay==1&&++turns>=10)return false;
            advance(true,upper,occupied);
        }
        return true;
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
