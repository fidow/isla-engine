#pragma once
#include "game/rooms/pueblo.hpp"
namespace lookout {
// LS_0211, 212, 216 del bar. Se puede entrar cuando el cocinero queda tras la cortina.
struct Service {
    Actor cook{bar::chef,{595,125},Left};
    int delay=0,table=0,phase=0,elapsed=0;
    bool open=false,warning=false;
    void reset(int ticks,int index){
        delay=ticks;table=index;phase=elapsed=0;
        open=warning=false;
        cook.path.clear();
        cook.pos={595,125};
        cook.facing=Left;
        cook.tick=0;
    }
    void start(Town& town){int ticks=900+30*town.random(21);reset(ticks,town.random(29));}
    bool behind()const{return phase&&cook.pos.x<=310;}
    void step(){
        if(!phase){
            if(delay>0){--delay;return;}
            phase=1;
            open=true;
            cook.pos={660,100};
            cook.path.push_back(bar::approach323);
        }
        ++elapsed;
        cook.step(4,2);
        if(!cook.path.empty())return;
        if(phase==1){
            for(auto& obj:bar::scene.objects)if(obj.id==341+table) cook.walk(bar::walkmap,obj.approach);
            phase=2;
        }else if(phase==2){
            cook.walk(bar::walkmap,bar::approach323);
            phase=3;
        }else if(phase==3){
            open=true;
            cook.path.push_back({660,123});
            phase=4;
        }else{phase=0;open=false;}
    }
};
struct Kitchen {
    enum Item { Meat,Pan,Fish };
    enum Place { Counter,Bag,Stew,Consumed };
    std::array<int,3> place{};
    bool cooked[3]{};
    bool outside=false;
    int selected=-1,usingItem=-1;
    int jumps=0,air=0,time=0;
    Actor bird{galley::gull,{252,133},Left};
    WalkMap indoor=galley::walkmap;
    Kitchen(){
        indoor.areas[3].flags|=128;
        indoor.areas[4].flags|=128;
        bird.pose=8;
    }
    const WalkMap& map()const{return outside?galley::walkmap:indoor;}
    static int item(int id){return id==331?Meat:id==333?Pan:id==378?Fish:-1;}
    std::u32string title(int index)const{
        if(index==Meat)return cooked[Meat]?U"estofado de carne":U"cacho de carne";
        if(index==Fish)return cooked[Fish]?U"estofado de pescado":U"pescado";
        return U"cacerola";
    }
    int contents()const{return place[Meat]==Stew?Meat:place[Fish]==Stew?Fish:-1;}
    const Hotspot* hit(Point p)const{
        for(auto& o:galley::scene.objects){
            if(o.name.empty()||!o.contains(p))continue;
            if((o.id==324&&outside)||(o.id==378&&!outside))continue;
            int index=item(o.id);
            if(index<0||place[index]==Counter)return &o;
        }
        return nullptr;
    }
    void tick(Actor& hero){
        ++time;
        bird.step();
        if(place[Fish]!=Counter){air=0;return;}
        if(!outside)return;
        if(!air&&hero.path.empty()&&distance2(hero.pos,galley::approach902)<9){
            air=1;
            hero.pos={294,131};
            bird.tick=0;
            bird.pose=10;
        }
        if(!air)return;
        // LS_0206 eleva al ave en cinco pasos. Las tres trayectorias tienen duraciones distintas.
        constexpr int lift[]={0,30,54,72,84,90};
        int duration=jumps==0?10:jumps==1?21:80;
        int height=lift[std::min({5,air,duration-air})];
        bird.pos={252+int((jumps==0?0:45)*std::sin(3.14159265*air/duration)),133-height};
        bird.facing=2*air<duration?Right:Left;
        if(air>5)bird.pose=3;
        if(++air>duration){
            bird.pose=8;
            jumps=std::min(2,jumps+1);
            air=0;
        }
    }
    void draw(Screen& screen,const Service& service)const{
        auto tile=[&](int id){Town::tile(screen,galley::scene,galley::tiles,id);};
        if(service.open)tile(894);
        if(outside)tile(324);
        if(place[Meat]==Counter)tile(331);
        if(place[Pan]==Counter)tile(333);
        tile(898+time/3%3);
        if(outside&&place[Fish]==Counter){
            tile(378);
            if(air&&air<5)tile(902);
            bird.render(screen,0,255,false);
        }
    }
};
}
