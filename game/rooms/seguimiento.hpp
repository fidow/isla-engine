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
    bool music=false,crossing=false;
    Actor guide{keeper,{},Right};
    int room()const{return index<0?0:legs[index].room;}
    int limit()const{return room()==33||room()==85?1800:900;}
    void stop(){index=-1;music=crossing=false;wait=steps=0;guide.path.clear();}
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
    // Devuelve true al accionar el cartel por primera vez.
    bool step(int here,const woods::State& forest){
        if(!room())return false;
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
        if(room()==61)stop();
        else {++index;wait=steps=0;crossing=false;}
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
            guide.render(screen,0,scene.actorScale(area,guide.pos.y),area.depth);
        }
    }
    void write(std::ostream& out)const{
        if(!room())return;
        if(music)out<<" @THEME";
        if(crossing)out<<" @CROSS";
        out<<" @TRAIL "<<room()<<' '<<wait<<' '<<steps;
    }
    bool read(std::istream& in,const woods::State& forest){
        int id,ticks;
        std::string tag;
        if(!(in>>tag))return false;
        if(tag=="@THEME"){music=true;in>>tag;}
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
            if(guide.path.empty())return false;
        }
        return true;
    }
};
}
