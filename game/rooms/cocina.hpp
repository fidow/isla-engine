#pragma once
#include "engine/core/random.hpp"
#include "game/rooms/pueblo.hpp"
namespace lookout {
// LS_0211, 212, 216 del bar. Se puede entrar cuando el cocinero queda tras la cortina.
struct Service {
    Actor cook{bar::chef,{595,125},Left};
    int delay=0,table=0,phase=0,elapsed=0;
    bool open=false,warning=false,waiting=false,returning=false;
    int warningTicks=0;
    bool shortWait=false;
    bool legacyWalk=false;
    // Un paso de marcha por ciclo de guion. El reloj de la animación sigue a 30 Hz.
    static void walkStep(Actor& actor,int age){
        if(age%ScriptClock::cycles(1)==0)actor.step(8,2);
        else ++actor.tick;
    }
    // LS 211 y 212 solo comprueban la conversación y la puerta al vencer el plazo.
    bool waitForService(Town& town,bool busy){
        if(delay>0){--delay;return true;}
        if(!busy)return false;
        if(shortWait)delay=150;
        else start(town);
        return true;
    }
    // LS 218 permite entrar en la zona 10 solo durante el cruce de la puerta.
    bool crossing=false;
    static const WalkMap& doorFloor(){
        static const WalkMap floor=[]{
            auto map=bar::scene.map;
            map.areas.at(10).flags=0;
            return map;
        }();
        return floor;
    }
    void enterKitchen(Actor& hero){
        hero.walk(doorFloor(),{660,120});
        crossing=true;
    }
    bool blocking()const{return crossing||warning||returning;}
    void warn(Point hero){
        warning=true;warningTicks=0;
        if(!phase)return;
        cook.path.clear();
        cook.facing=hero.x<cook.pos.x?Left:Right;
    }
    // LS 215, 0047. Cerca de la cocina el regreso es parte de la secuencia.
    void afterWarning(Town& town){
        warning=false;
        if(!phase){reset(300,town.random(29));shortWait=true;return;}
        if(cook.pos.x<520){redirect(town.random(29),cook.pos,cook.facing);return;}
        returning=true;phase=3;
        if(cook.pos.x>bar::approach323.x) cook.path={bar::approach323};
        else cook.walk(bar::walkmap,bar::approach323);
    }
    // LS 217 vigila la mesa durante la ida. El último desvío sirve
    // de origen para repetir solo la parte pendiente al cargar.
    Point departure{};
    Direction heading=Left;
    Point target()const{
        for(auto& obj:bar::scene.objects)if(obj.id==341+table)return obj.approach;
        return bar::approach323;
    }
    void redirect(int index,Point from,Direction facing){
        waiting=false;departure=from;heading=facing;table=index;elapsed=0;phase=2;
        cook.pos=from;cook.facing=facing;
        cook.walk(bar::walkmap,target());
    }
    void watchTable(Point hero,Town& town){
        if(phase!=2||cook.path.empty())return;
        auto at=cook.path.back();
        if(std::max(std::abs(hero.x-at.x),std::abs(hero.y-at.y))<5)
            redirect(town.random(29),cook.pos,cook.facing);
    }
    void reset(int ticks,int index){
        departure={};heading=Left;legacyWalk=false;
        delay=ticks;table=index;phase=elapsed=0;
        waiting=open=warning=returning=shortWait=crossing=false;warningTicks=0;
        cook.path.clear();
        cook.pos={595,125};
        cook.facing=Left;
        cook.tick=0;
    }
    void start(Town& town){int ticks=900+30*town.random(21);reset(ticks,town.random(29));}
    bool behind()const{return phase&&cook.pos.x<=310;}
    // LS 203 detiene la marcha y la vigilancia de la mesa detrás de la cortina.
    void waitBehindCurtain(){
        if(!behind())return;
        waiting=true;
        cook.path.clear();
    }
    // LS 202 y 205 vuelven a lanzar LS 216 sin sacar otra vez al cocinero de la cocina.
    void resume(Town& town){
        if(waiting)redirect(town.random(29),cook.pos,cook.facing);
    }
    void step(){
        if(waiting)return;
        if(!phase){
            if(delay>0){--delay;return;}
            phase=1;shortWait=false;
            open=true;
            cook.pos={660,100};
            cook.path.push_back(bar::approach323);
        }
        ++elapsed;
        if(legacyWalk)cook.step(4,2);
        else walkStep(cook,elapsed-1);
        if(!cook.path.empty())return;
        if(phase==1){
            cook.walk(bar::walkmap,target());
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
    static const std::vector<std::u32string>& description(int item){
        static const std::vector<std::u32string> empty;
        switch(item){
            case Meat:return replies::lines.at("kitchenMeat");
            case Pan:return replies::lines.at("kitchenPan");
            case Fish:return replies::lines.at("kitchenFish");
            default:return empty;
        }
    }
    enum Place { Counter,Bag,Stew,Consumed };
    std::array<int,3> place{};
    bool cooked[3]{};
    bool outside=false,spicy=false,gullSeen=false;
    int arrival=0;
    bool stuck=false;
    mutable Hotspot pot{};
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
            if(o.id==901){
                pot=o;
                if(contents()==Meat)pot.name=U"carne estofada";
                else if(contents()==Fish)pot.name=U"pescado estofado";
                else if(spicy)pot.name=U"cocido picante";
                return &pot;
            }
            if(index<0||place[index]==Counter)return &o;
        }
        return nullptr;
    }
    // LS 206–210. Cada tramo especifica duración, destino, velocidad y
    // cambio de altura. En los descensos acelerados se multiplica por el paso.
    struct Leg {int ticks,x,speed,rise;bool accelerating=false;};
    bool flap=false;
    int leaving=0,landed=0,flightWait=0;
    int bubbleDelay=0;
    unsigned bubbleSeed=671;
    bool bubble(){
        if(bubbleDelay>0&&--bubbleDelay)return false;
        bubbleDelay=std::max(1,3*isla::drawSeeded(bubbleSeed,5));
        return true;
    }
    void depart(){
        // LS 211. El ave busca el pescado antes de alejarse.
        constexpr Direction looks[]={Left,Front,Left,Front,Right,Back,Right};
        int elapsed=leaving-1;
        constexpr int pause=ScriptClock::delay(30),turn=ScriptClock::delay(20);
        constexpr int lift=pause+7*turn,departAt=lift+ScriptClock::cycles(7);
        if(elapsed<pause)bird.pose=10;
        else if(elapsed<lift)bird.facing=looks[(elapsed-pause)/turn];
        else if(elapsed<departAt)bird.pose=7;
        else{
            if(elapsed==departAt){bird.pose=7;bird.pos={260,120};bird.facing=Right;}
            bird.pos.x+=4;
            bird.pos.y=120-(bird.pos.x-260)*25/80;
            if(bird.pos.x>=340){leaving=0;return;}
        }
        ++leaving;
    }
    void flight(){
        constexpr int lift[]={0,30,54,72,84,90};
        int t=air++;
        if(t<=5){bird.pos.y=133-lift[t];return;}
        if(jumps<2)bird.pose=3;
        t-=6;
        if(!jumps&&t<5){
            bird.pos.y=43+3*(t+1)*(t+2);
            return;
        }
        auto leg=[&](Leg part){
            if(t>=part.ticks){t-=part.ticks;return false;}
            flap=t==0;
            bird.facing=bird.pos.x<part.x?Right:Left;
            bird.pos.x+=std::clamp(part.x-bird.pos.x,-part.speed,part.speed);
            bird.pos.y-=part.rise*(part.accelerating?t+1:1);
            return true;
        };
        if(jumps==1){
            if(t==0){bird.pos.y=45;bird.facing=Right;return;}
            --t;
            if(leg({5,282,6,-4,true})||leg({4,260,4,-2,true}))return;
        }else if(jumps>=2){
            if(!t)bird.pos.y=45;
            auto loop=[&](){
                return leg({9,400,6,2})||leg({6,200,4,-5})||leg({6,200,5,2});
            };
            if(leg({10,310,7,3}))return;
            if(!t){bird.facing=Left;bird.pos.x-=4;return;}
            --t;
            if(leg({5,290,4,-2,true})||leg({3,250,4,-4}))return;
            if(jumps>2&&loop())return;
            if(leg({7,290,4,-3})||leg({8,260,4,-5}))return;
            if(jumps>3&&loop())return;
        }
        bird.pos={252,133};
        bird.facing=Left;
        bird.pose=jumps?6:8;
        landed=jumps?ScriptClock::cycles(6):0;
        air=0;
        if(place[Fish]!=Counter)leaving=1;
        else jumps=jumps==4?2:jumps+1;
    }
    void enter(){
        bubbleDelay=leaving=landed=flightWait=air=arrival=0;
        stuck=flap=false;
        bird.path.clear();
        bird.pos={252,133};
        bird.facing=Left;
        bird.pose=8;
    }
    void approach(const Actor& hero){
        if(place[Fish]!=Counter)return;
        if(!gullSeen&&hero.pos.x>170){
            gullSeen=true;
            arrival=1;
            bird.pos={340,100};
            bird.facing=Left;
            bird.pose=0;
            bird.tick=0;
            // La trayectoria aérea no sigue las zonas transitables del muelle.
            bird.path.clear();
            bird.path.push_back({260,120});
        }else if(arrival&&bird.path.empty()){
            arrival=0;
            bird.pos={252,133};
            bird.pose=6;
            landed=ScriptClock::cycles(6);
        }
    }
    void tick(Actor& hero){
        ++time;
        stuck=flap=false;
        bool approaching=arrival!=0;
        approach(hero);
        if(approaching||arrival){
            if(approaching&&arrival)bird.step(4,1);
            return;
        }
        bird.step();
        if(outside&&place[Fish]!=Counter&&hero.path.empty()&&distance2(hero.pos,galley::approach902)<9){
            hero.pos={294,131};
            stuck=true;
        }
        if(landed){
            if(!--landed)bird.pose=8;
            return;
        }
        if(leaving){depart();return;}
        if(!outside||(!air&&place[Fish]!=Counter))return;
        if(!air&&hero.path.empty()&&distance2(hero.pos,galley::approach902)<9){
            air=1;flightWait=0;
            hero.pos={294,131};
            bird.tick=0;
            bird.pose=10;
        }
        if(air){
            if(flightWait){--flightWait;return;}
            flight();
            flightWait=ScriptClock::cycles(1)-1;
        }
    }
    void draw(Screen& screen,const Service& service)const{
        auto tile=[&](int id){Town::tile(screen,galley::scene,galley::tiles,id);};
        if(service.open)tile(894);
        if(outside)tile(324);
        // El fondo incluye los tres objetos. Sus imágenes restauran el hueco al retirarlos.
        if(place[Meat]!=Counter)tile(331);
        if(place[Pan]!=Counter)tile(333);
        tile(898+time/3%3);
        if(outside&&place[Fish]!=Counter)tile(378);
        if(air&&air<5)tile(902);
    }
    bool birdVisible()const{return gullSeen&&(place[Fish]==Counter||air||leaving);}
};
}
