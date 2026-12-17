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
    // SC 64, 032E–0342. Las cuatro cesiones ocupan ocho pasos.
    static constexpr int departureTicks=8;
    int departing=0;
    bool music=false,crossing=false;
    Actor guide{keeper,{},Right};
    int room()const{return index<0?0:legs[index].room;}
    int limit()const{return room()==33||room()==85?1800:900;}
    void stop(){index=-1;music=crossing=false;wait=steps=departing=0;guide.path.clear();}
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
        guide.facing=Right;
        Point goal{154,74};
        int exit=crossing?668:leg.exit;
        for(auto& obj:scene.objects)if(obj.id==exit){goal=obj.approach;break;}
        guide.walk(scene.map,goal);
    }
    void walk(){
        ++steps;
        guide.step(room()==85?2:8,2);
    }
    bool atBackExit(int here)const{
        // Bit 539 solo existe mientras Guybrush está en el bosque (EN y EX 58).
        return woods::contains(here)&&woods::contains(room())&&room()!=209&&guide.facing==Back;
    }
    void nextLeg(){
        if(room()==61)stop();
        else {++index;wait=steps=departing=0;crossing=false;}
    }
    // Devuelve true al accionar el cartel por primera vez.
    bool step(int here,const woods::State& forest){
        if(!room())return false;
        if(departing){
            if(++departing>departureTicks)nextLeg();
            return false;
        }
        if(!steps&&here!=room()){
            if(++wait>limit())stop();
            return false;
        }
        if(!steps)begin(*findRoom(room(),forest));
        walk();
        if(!guide.path.empty())return false;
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
            auto& area=scene.map.areas.at(nearest(scene.map,guide.pos).area);
            int scale=scene.actorScale(area,guide.pos.y);
            if(departing){
                // Acción 2 de marcha y capa 6 del traje 28, fotogramas 101–104.
                Actor leaving=guide;
                leaving.pose=2;
                leaving.tick=((departing-1)/2)*5;
                leaving.render(screen,0,scale,area.depth,false,nullptr,6);
            }else guide.render(screen,0,scale,area.depth);
        }
    }
    void write(std::ostream& out)const{
        if(!room())return;
        if(music)out<<" @THEME";
        if(departing)out<<" @BACK "<<departing;
        if(crossing)out<<" @CROSS";
        out<<" @TRAIL "<<room()<<' '<<wait<<' '<<steps;
    }
    bool read(std::istream& in,const woods::State& forest){
        int id,ticks;
        std::string tag;
        if(!(in>>tag))return false;
        if(tag=="@THEME"){music=true;in>>tag;}
        if(tag=="@BACK"){
            if(!(in>>departing>>tag)||departing<1||departing>departureTicks||tag!="@TRAIL")return false;
        }
        if(tag=="@CROSS"){crossing=true;in>>tag;}
        if(tag!="@TRAIL"||!(in>>id>>wait>>ticks))return false;
        for(int i=0;i<int(std::size(legs));++i)if(legs[i].room==id)index=i;
        if(index<0||wait<0||wait>limit()||ticks<0||ticks>1000)return false;
        if(crossing){
            if(id!=209||!forest.ravineOpen)return false;
            crossing=false;
            begin(*findRoom(id,forest));
            while(!guide.path.empty())guide.step(8,2);
            crossing=true;
        }
        if(ticks)begin(*findRoom(id,forest));
        for(int i=0;i<ticks;++i){
            walk();
            if(guide.path.empty()&&(!departing||i+1!=ticks))return false;
        }
        return !departing||(ticks&&guide.path.empty()&&atBackExit(id));
    }
};
}
