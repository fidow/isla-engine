#pragma once
#include "game/rooms/tienda.hpp"

namespace lookout::store {
// SC 64. Cada tramo espera a Guybrush antes de poner al tendero en marcha.
struct Trail {
    struct Leg { int room; Point start; int exit; };
    static constexpr Leg legs[]={
        {34,{744,125},442},{35,{242,136},458},{33,{774,134},435},
        {85,{66,106},866},{218,{154,93},0},{215,{255,85},666},
        {203,{284,110},668},{202,{265,110},668},{205,{46,120},669},
        {217,{154,84},0},{209,{111,125},662},{61,{160,135},720}
    };
    int index=-1,wait=0,steps=0;
    // SC 64, 032E–0342. Cuatro cesiones, una por imagen.
    static constexpr int departureTicks=isla::ScriptClock::cycles(4);
    // Las partidas anteriores guardaron pasos de Actor::step. Reconstruir
    // solo el tramo en curso con aquel reloj para no cambiar su posición.
    bool legacy=false,oldRavine=false;
    isla::RoomWalk movement;
    bool direct()const{return woods::contains(room())&&room()!=209;}
    bool moving()const{return legacy?!guide.path.empty():movement.moving(guide);}
    int departing=0;
    bool music=false,crossing=false;
    Actor guide{keeper,{},Right};
    int room()const{return index<0?0:legs[index].room;}
    int limit()const{return room()==33||room()==85?1800:900;}
    void stop(){index=-1;legacy=oldRavine=music=crossing=false;wait=steps=departing=0;guide.path.clear();}
    void start(){stop();index=0;}
    void resumeAtHouse(){
        if(!room())return;
        start();index=int(std::size(legs))-1;
    }
    void order(int object,Verb action){
        if(object!=442)music=false;
        else if(action==Verb::Walk&&room())music=true;
    }
    void begin(const Room& scene){
        auto leg=legs[index];
        guide.pos=crossing?guide.pos:leg.start;
        static constexpr Direction facing[]={Right,Right,Left,Front,Back,Back,Right,Right,Left,Back,Right,Right};
        guide.facing=legacy?Right:facing[index];
        Point goal{154,74};
        int exit=crossing?668:leg.exit,arrival=-1;
        for(auto& obj:scene.objects)if(obj.id==exit){
            goal=obj.approach;arrival=obj.facing;break;
        }
        if(legacy){guide.walk(scene.map,goal);return;}
        movement={};guide.tick=guide.pose=0;guide.walkFrame=-1;
        if(direct()){
            // Clases 150 y 149. El destino puede quedar fuera del decorado.
            guide.path={goal};
            movement.approach.redirect(guide,arrival,false);
        }else{
            // Al pasar de 217 a 209 se ajustan los pies antes de EN 58.
            // El área 30 del cartel todavía no admite la posición (111,125).
            bool loading=room()==209&&!crossing&&!oldRavine;
            auto origin=isla::walkTarget(loading?findRoom(217)->map:scene.map,guide.pos);
            guide.pos=origin.point;guide.path.clear();
            movement.trail.current=movement.trail.destination=origin.area;
            if(room()==85)movement.speed={2,2};
            movement.go(guide,scene,isla::walkTarget(scene.map,goal).point,arrival);
        }
    }
    void walk(const Room& scene){
        ++steps;
        if(legacy)guide.step(room()==85?2:8,2);
        else if(direct())movement.approach.stepTo(guide,[]{return 255;},{8,2},[]{return 0;});
        else movement.step(guide,scene);
    }
    bool atBackExit(int here)const{
        // Bit 539 solo existe mientras Guybrush está en el bosque (EN y EX 58).
        return woods::contains(here)&&woods::contains(room())&&room()!=209&&guide.facing==Back;
    }
    void nextLeg(){
        if(room()==61)stop();
        else {++index;wait=steps=departing=0;legacy=oldRavine=crossing=false;}
    }
    // Devuelve true al accionar el cartel por primera vez.
    bool step(int here,const woods::State& forest){
        if(!room())return false;
        if(departing){
            if(++departing>(legacy?8:departureTicks))nextLeg();
            return false;
        }
        if(!steps&&here!=room()){
            if(++wait>=limit()+isla::ScriptClock::cycles(1))stop();
            return false;
        }
        auto& scene=*findRoom(room(),forest);
        if(!steps)begin(scene);
        walk(scene);
        if(moving())return false;
        if(room()==209&&!crossing){
            crossing=true;steps=0;
            return !forest.ravineOpen&&here==209;
        }
        if(atBackExit(here))departing=1;
        else nextLeg();
        return false;
    }
    void draw(Screen& screen,const Room& scene,int here)const{
        if(!room()||room()!=here)return;
        if(!steps&&!crossing)return;
        if(here==85){
            std::array<Byte,16> colors{};
            std::copy_n(island::traveller.atlas.colors,16,colors.begin());
            colors[4]=8;
            guide.renderActions(screen,0,255,0,island::traveller,0,colors.data(),false,0,0);
        }else{
            auto& area=scene.map.areas.at(legacy?nearest(scene.map,guide.pos).area:movement.area(guide,scene));
            int scale=direct()&&!legacy?255:scene.actorScale(area,guide.pos.y);
            // La clase 150 permite caminar fuera del mapa, pero el actor 11
            // sigue detrás del primer plano de los objetos de LF 58.
            int depth=direct()&&!legacy?1:area.depth;
            if(departing){
                // Acción 2 de marcha y capa 6 del traje 28, fotogramas 101–104.
                Actor leaving=guide;
                leaving.pose=2;
                leaving.tick=((departing-1)/(legacy?2:3))*5;
                leaving.render(screen,0,scale,depth,false,nullptr,6);
            }else if(crossing&&!legacy&&steps>0&&steps<isla::ScriptClock::cycles(1)){
                // Al abrir 502, SC 64 espera la primera zancada para dejar
                // la pose 3. La nueva ruta existe mientras aún mira al cartel.
                Actor waiting=guide;
                waiting.path.clear();
                waiting.render(screen,0,scale,depth);
            }else guide.render(screen,0,scale,depth);
        }
    }
    void write(std::ostream& out)const{
        if(!room())return;
        if(music)out<<" @THEME";
        if(!legacy&&(steps||crossing))out<<" @PACE";
        if(!legacy&&!oldRavine&&room()==209&&steps&&!crossing)out<<" @LOAD217";
        if(departing)out<<" @BACK "<<departing;
        if(crossing)out<<" @CROSS";
        out<<" @TRAIL "<<room()<<' '<<wait<<' '<<steps;
    }
    bool read(std::istream& in,const woods::State& forest){
        int id,ticks;
        std::string tag;
        if(!(in>>tag))return false;
        if(tag=="@THEME"){music=true;in>>tag;}
        bool paced=tag=="@PACE";
        if(paced)in>>tag;
        bool projected=tag=="@LOAD217";
        if(projected)in>>tag;
        if(tag=="@BACK"){
            if(!(in>>departing>>tag)||departing<1||departing>(paced?departureTicks:8)||tag!="@TRAIL")return false;
        }
        if(tag=="@CROSS"){crossing=true;in>>tag;}
        if(tag!="@TRAIL"||!(in>>id>>wait>>ticks))return false;
        for(int i=0;i<int(std::size(legs));++i)if(legs[i].room==id)index=i;
        if(index<0||wait<0||wait>=limit()+isla::ScriptClock::cycles(1)||ticks<0||ticks>1000)return false;
        if(paced&&!ticks&&!crossing)return false;
        if(projected&&(!paced||id!=209||crossing))return false;
        // Las partidas anteriores guardaron el primer trayecto a partir de Y=125.
        oldRavine=paced&&id==209&&!crossing&&!projected;
        legacy=!paced&&(ticks||crossing);
        auto& scene=*findRoom(id,forest);
        if(crossing){
            if(id!=209||!forest.ravineOpen)return false;
            crossing=false;
            begin(scene);
            while(moving()&&steps<1000)walk(scene);
            if(moving())return false;
            crossing=true;steps=0;
        }
        if(ticks)begin(scene);
        for(int i=0;i<ticks;++i){
            walk(scene);
            if(!moving()&&(!departing||i+1!=ticks))return false;
        }
        return !departing||(ticks&&!moving()&&atBackExit(id));
    }
};
}
