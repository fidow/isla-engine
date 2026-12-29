#pragma once
#include "engine/core/random.hpp"
#include "game/rooms/pueblo.hpp"
#include "engine/animation/room_walk.hpp"
namespace lookout {
// LS_0211, 212, 216 del bar. Se puede entrar cuando el cocinero queda tras la cortina.
struct Service {
    Actor cook{bar::chef,{595,125},Left};
    int delay=0,table=0,phase=0,elapsed=0;
    bool open=false,warning=false,waiting=false,returning=false;
    int warningTicks=0;
    // LS 212 se puede solapar con la espera ordinaria de LS 211.
    static constexpr int recheck=ScriptClock::delay(300);
    static constexpr int maxDelay=ScriptClock::cycles(1)+ScriptClock::delay(50*60);
    int shortWait=0,closing=0;
    bool restarting=false;
    bool legacyWalk=false,priorRoute=false;
    isla::RoomWalk cookPath;
    isla::WalkCycle leaving;
    int pause=0;
    // Un paso de marcha por ciclo de guion. El reloj de la animación sigue a 30 Hz.
    static void walkStep(Actor& actor,int age){
        if(age%ScriptClock::cycles(1)==0)actor.step(8,2);
        else ++actor.tick;
    }
    // LS 211 vuelve a consultar LS 220 antes de sortear otro plazo.
    // LS 212 solo repite su segunda pausa. El primer turno libre inicia
    // LS 216, que detiene ambas esperas antes de abrir la puerta.
    bool waitForService(Town& town,bool busy,bool speaking=false){
        bool ordinary=!shortWait||delay>0;
        bool early=shortWait==1;
        if(shortWait)--shortWait;
        if(ordinary&&delay>0)--delay;
        if(ordinary&&!delay&&restarting){
            if(speaking)delay=ScriptClock::cycles(1);
            else{delay=ScriptClock::delay((30+town.random(21))*60);restarting=false;}
        }
        bool due=ordinary&&!delay;
        if(!early&&!due)return true;
        if(!busy){
            delay=shortWait=0;
            restarting=false;
            return false;
        }
        if(early)shortWait=recheck;
        if(due){delay=ScriptClock::cycles(1);restarting=true;}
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
    isla::RoomWalk player;
    void go(Actor& hero,Point goal){
        if(hero.path.empty())player.reset(hero,bar::scene);
        player.go(hero,crossing?doorFloor():bar::scene.map,goal);
    }
    void enterKitchen(Actor& hero){
        crossing=true;
        go(hero,{660,120});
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
        if(!phase){shortWait=2*recheck;return;}
        if(cook.pos.x<520){redirect(town.random(29),cook.pos,cook.facing);return;}
        returning=true;phase=3;
        if(!priorRoute&&!legacyWalk)backToDoor();
        else if(cook.pos.x>bar::approach323.x)cook.path={bar::approach323};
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
    // walkActorToObject obtiene el punto de acceso ya proyectado. La
    // orden de marcha lo ajusta de nuevo y conserva la dirección de OC.
    void goToObject(int id){
        auto& map=bar::scene.map;
        // La mesa de (114,130) termina con los pies en la zona 1, pero
        // B81C conserva la zona 2 para iniciar el siguiente tramo.
        if(id!=323||returning||cookPath.trail.current<0) cookPath.reset(cook,bar::scene);
        for(auto& obj:bar::scene.objects)if(obj.id==id){
            cookPath.go(cook,map,isla::walkTarget(map,obj.approach).point,obj.facing);
            return;
        }
    }
    void backToDoor(){
        phase=3;pause=0;
        goToObject(323);
    }
    void redirect(int index,Point from,Direction facing){
        waiting=false;departure=from;heading=facing;table=index;elapsed=0;phase=2;
        cook.pos=from;cook.facing=facing;pause=0;
        if(priorRoute||legacyWalk)cook.walk(bar::walkmap,target());
        else goToObject(341+table);
    }
    void watchTable(Point hero,Town& town){
        if(phase!=2||cook.path.empty())return;
        auto at=cook.path.back();
        if(std::max(std::abs(hero.x-at.x),std::abs(hero.y-at.y))<5)
            redirect(town.random(29),cook.pos,cook.facing);
    }
    void reset(int ticks,int index){
        departure={};heading=Left;legacyWalk=priorRoute=false;
        cookPath={};leaving={};pause=0;
        cook.walkFrame=-1;cook.pausedLayers=0;cook.gesture={};
        delay=ticks;table=index;phase=elapsed=0;
        waiting=open=warning=returning=restarting=crossing=false;
        warningTicks=shortWait=closing=0;
        cook.path.clear();
        cook.pos={595,125};
        cook.facing=Left;
        cook.tick=0;
    }
    void start(Town& town){
        int ticks=ScriptClock::cycles(1)+ScriptClock::delay((30+town.random(21))*60);
        reset(ticks,town.random(29));
    }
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
    void step(bool leadersTalking=false){
        if(waiting)return;
        if(legacyWalk||priorRoute){oldStep();return;}
        constexpr int cycle=ScriptClock::cycles(1);
        // LS 216, 0067. Si LS 220 sigue activo, no se consume el último
        // paso de espera ni se inicia el regreso. No avanza la ruta guardada.
        if(phase==2&&pause==1&&leadersTalking)return;
        if(!phase){
            if(delay>0){--delay;return;}
            phase=1;shortWait=0;restarting=false;
            open=true;
            cook.pos={660,100};
        }
        ++elapsed;
        if(phase==1){
            // LS 216, 002A–0040. putActor sustituye a walkActorTo
            // sin ninguna cesión entre ambas órdenes.
            if(elapsed==cycle)cook.pos=isla::walkTarget(bar::scene.map,bar::approach323).point;
            if(elapsed==2*cycle){phase=2;goToObject(341+table);}
        }else if(phase==2&&pause){
            if(!--pause)backToDoor();
        }else if(phase==2||phase==3){
            cookPath.step(cook,bar::scene);
            if(cookPath.moving(cook))return;
            if(phase==2){pause=cycle;return;}
            open=true;phase=4;
            leaving={};cook.path={{660,123}};
        }else{
            leaving.stepScaled(cook,[]{return 255;});
            if(cook.path.empty()){phase=0;open=false;}
        }
    }
    // Las partidas anteriores guardaron tiempo transcurrido, sin coordenadas
    // intermedias. Repetir su algoritmo hasta que termine esa visita.
    void oldStep(){
        if(!phase){
            if(delay>0){--delay;return;}
            phase=1;shortWait=0;restarting=false;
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
    bool flap=false;
    int leaving=0,landed=0,flightWait=0;
    int bubbleDelay=0;
    bool bubble(isla::ScriptRandom& random){
        if(bubbleDelay>0&&--bubbleDelay)return false;
        bubbleDelay=ScriptClock::delay(6*random(5));
        return true;
    }
    // LS 204, 205 y 208–211. La elevación desplaza el dibujo del traje,
    // sin cambiar la posición del actor respecto al resto de la sala.
    WalkCycle flightPath;
    Point speed={8,2};
    int elevation=0;
    void pose(int action){
        bird.pose=action;
        bird.tick=0;
    }
    void placeBird(Point where){
        bird.pos=where;
        bird.path.clear();
        bird.walkFrame=-1;
        flightPath={};
        elevation=0;
    }
    void aim(Point destination){
        bird.path.assign(1,destination);
        flightPath.redirect(bird,-1,false,speed);
        pose(0);
    }
    void advanceBird(){
        // El guion emite sus órdenes antes de B81C en cada ciclo.
        for(int i=0;i<ScriptClock::cycles(1);++i)
            flightPath.stepScaled(bird,[]{return 255;},false,speed,[]{return 0;});
    }
    void depart(){
        constexpr Direction looks[]={Left,Front,Left,Front,Right,Back,Right};
        int elapsed=leaving-1;
        constexpr int pause=ScriptClock::delay(30),turn=ScriptClock::delay(20);
        constexpr int lift=pause+7*turn,departAt=lift+ScriptClock::cycles(7);
        if(!elapsed)pose(10);
        if(elapsed>=pause&&elapsed<lift)bird.facing=looks[(elapsed-pause)/turn];
        if(elapsed==lift)pose(7);
        if(elapsed==departAt){
            placeBird({260,120});
            aim({340,95});
        }
        if(elapsed>=departAt&&(elapsed-departAt)%ScriptClock::cycles(1)==0){
            // LS 211 conserva la velocidad que dejó el último vuelo.
            advanceBird();
            if(bird.path.empty()){leaving=0;return;}
        }
        ++leaving;
    }
    void flight(){
        constexpr int rise[]={30,54,72,84,90};
        int t=air++-1;
        if(t<5){elevation=rise[t];return;}
        t-=5;
        auto leg=[&](int count,int x,int dz,Point velocity={},bool accelerated=false){
            if(t>=count){t-=count;return false;}
            if(!t){
                flap=true;
                if(velocity.x)speed=velocity;
                aim({x,133});
            }
            elevation+=dz*(accelerated?t+1:1);
            advanceBird();
            return true;
        };
        if(!jumps){
            if(t<5){
                if(!t)pose(3);
                elevation=90-3*(t+1)*(t+2);
                return;
            }
        }else if(jumps==1){
            if(!t){elevation=88;bird.facing=Right;pose(3);return;}
            --t;
            if(t<5){
                flap=!t;
                bird.pos.x+=6;
                elevation-=4*(t+1);
                return;
            }
            t-=5;
            if(leg(4,260,-2,{4,3},true))return;
        }else{
            if(!t)elevation=88;
            auto loop=[&](){
                if(leg(9,400,2,{6,6})||leg(6,200,-5,{4,4})||leg(6,200,2,{5,5}))return true;
                // LS 209 consulta LS 210 antes de que este termine su último ciclo.
                if(!t){advanceBird();return true;}
                --t;return false;
            };
            if(leg(10,310,3,{7,7}))return;
            if(!t){speed={4,4};aim({290,133});advanceBird();return;}
            --t;
            if(t<5){flap=!t;elevation-=2*(t+1);advanceBird();return;}
            t-=5;
            if(leg(3,250,-4)||(jumps>2&&loop()))return;
            if(leg(7,290,-3)||leg(8,260,-5)||(jumps>3&&loop()))return;
        }
        placeBird({252,133});
        bird.facing=Left;
        if(jumps)pose(6);
        // Tras las seis cesiones de aterrizaje, LS 206 reanuda en el ciclo siguiente.
        landed=ScriptClock::cycles(jumps?7:1);
        air=0;
        if(jumps==4)jumps=1;
        if(place[Fish]==Counter)++jumps;
    }
    void enter(){
        bubbleDelay=leaving=landed=flightWait=air=arrival=0;
        stuck=flap=false;
        speed={8,2};
        placeBird({252,133});
        bird.facing=Left;
        pose(8);
    }
    void approach(const Actor& hero){
        if(place[Fish]!=Counter)return;
        if(!gullSeen&&hero.pos.x>170){
            gullSeen=true;
            arrival=1;
            placeBird({340,100});
            bird.facing=Left;
            aim({260,120});
        }else if(arrival&&bird.path.empty()){
            arrival=0;
            placeBird({252,133});
            pose(6);
            landed=ScriptClock::cycles(6);
        }
    }
    bool boardSequence(const Actor& hero)const{
        // LS 202:001A–005C, dos cesiones desde el golpe del tablón.
        return air==2||(!air&&outside&&gullSeen&&!arrival&&!landed&&!leaving&&
            place[Fish]==Counter&&hero.path.empty()&&distance2(hero.pos,galley::approach902)<9);
    }
    void tick(Actor& hero){
        ++time;
        stuck=flap=false;
        bool approaching=arrival!=0;
        approach(hero);
        if(approaching||arrival){
            if(approaching&&arrival)flightPath.step(bird);
            return;
        }
        ++bird.tick;
        if(outside&&place[Fish]!=Counter&&hero.path.empty()&&distance2(hero.pos,galley::approach902)<9){
            hero.pos={294,131};
            stuck=true;
        }
        if(landed){
            if(!--landed){
                if(place[Fish]==Counter)pose(8);
                else{leaving=1;depart();}
            }
            return;
        }
        if(leaving){depart();return;}
        if(!outside||(!air&&place[Fish]!=Counter))return;
        if(!air&&hero.path.empty()&&distance2(hero.pos,galley::approach902)<9){
            air=1;flightWait=0;
            hero.pos={294,131};
            pose(10);
        }
        if(air){
            if(flightWait){--flightWait;return;}
            flight();
            flightWait=ScriptClock::cycles(1)-1;
        }
    }
    Actor::OverlayTime poseClock()const{return Actor::OverlayTime::script(bird.tick);}
    void drawBird(Screen& screen)const{
        // La silueta del muelle tapa el extremo del ala al despegar.
        // En los saltos de la tabla vuela por delante del poste.
        bird.render(screen,-elevation,255,leaving?1:0,false,nullptr,bird.pose,0,poseClock());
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
        if(air&&air<=3)tile(902);
    }
    bool birdVisible()const{return gullSeen&&(place[Fish]==Counter||air||leaving);}
};
}
