#pragma once
#include "engine/core/random.hpp"
#include "engine/graphics/camera.hpp"
#include "game/rooms/isla.hpp"
#include "game/rooms/transeuntes.hpp"
#include "game/rooms/accesos_calle.hpp"
namespace lookout {
struct Town {
    FootTraffic traffic;
    Actor pirates{bar::leaders,{440,132},Front};
    Actor citizen{street::seller,{323,117},Front};
    Actor gang{street::men,{50,123},Front};
    Actor rodent{street::rat,{72,135},Left};
    bool shipSeen=false,shopOpen=false,checkedClock=false;
    int ratCount=0,ratAge=-1,ratScan=0;
    bool ratHover=false;
    isla::RoomWalk ratWalk;
    bool onRat(Point p)const{
        if(ratCount>=5)return false;
        for(const auto& obj:street::scene.objects)
            if(obj.id==461)return obj.contains(p);
        return false;
    }
    void startRat(int count){
        ratCount=count;
        ratHover=true;ratAge=0;
        rodent.facing=Right;rodent.tick=0;
    }
    bool ratVisible()const{
        return ratCount<5||(ratAge>=0&&(ratAge<ScriptClock::cycles(1)||ratWalk.moving(rodent)));
    }
    void reactRat(Actor& hero,bool quiet){
        ++ratAge;
        // LS 215 vuelve a orientar a la rata tras 4, 6, 8 o 10 cesiones.
        if(ratCount<5){
            ++rodent.tick;
            int turn=ScriptClock::cycles(2+2*ratCount);
            if(ratAge<turn)return;
            if(ratAge==turn){rodent.facing=Left;rodent.tick=0;}
        }else{
            if(ratAge==ScriptClock::cycles(1)){
                ratWalk.reset(rodent,street::scene);
                ratWalk.speed={10,2};
                ratWalk.go(rodent,street::scene,{400,135});
            }else if(ratWalk.moving(rodent))ratWalk.step(rodent,street::scene);
            if(ratAge==ScriptClock::cycles(11))hero.facing=hero.pos.x<gang.pos.x?Right:Left;
            if(ratVisible())return;
        }
        if(quiet){
            ratAge=-1;
            // LS 214 observa el final en 003A y cede una vez más en 0043.
            ratScan=ScriptClock::cycles(2);
        }
    }
    Actor::ActionSample ratPose()const{
        // La orden de marcha deja un ciclo más en reposo. El traje 42
        // empieza la acción 6 al dar el primer paso, en X=81.
        int frame=(ratCount==5?ratAge:rodent.tick)/ScriptClock::cycles(1);
        if(ratCount==5&&frame>=2)return {6,0,frame-2};
        return {1,0,frame};
    }
    void drawStreetRat(Screen& screen)const{
        auto pose=ratPose();
        rodent.renderActions(screen,0,255,0,rodent.costume,0,nullptr,false,
            0,0,{},false,-1,{&pose,1});
    }
    int clockVisits=0;
    // LS 201. Reloj independiente para no cambiar las rutas de los peatones.
    unsigned callSeed=350201;
    int callDelay=0,callCamera=-1,callTicks=0,callWait=0;
    int callText=0,callAnchor=0;
    void resetCall(bool keepText=false){
        if(!keepText)callText=0;
        callDelay=isla::ScriptClock::delay(800+isla::drawSeeded(callSeed,201));
        callWait=0;
        callCamera=-1;
        callTicks=0;
        citizen.pose=0;
    }
    void citizenCall(int camera,bool talking,bool message){
        if(callText){
            if(talking||message||camera!=callAnchor)callText=0;
            else --callText;
        }
        if(talking){
            if(callTicks||callCamera>=0||--callDelay<=0)resetCall();
            return;
        }
        if(callTicks){
            // LS 201, 0056. El nuevo sorteo no retira el mensaje de 0039.
            if(!--callTicks)resetCall(true);
            return;
        }
        if(callCamera>=0){
            if(callWait&&--callWait)return;
            if(camera!=callCamera){resetCall();return;}
            citizen.pose=9;
            if(message)return;
            callTicks=isla::ScriptClock::cycles(10);
            callAnchor=camera;
            callText=isla::TextSpeed::ticks(8);
            return;
        }
        if(!callDelay){resetCall();return;}
        if(!--callDelay){
            if(camera>20){callCamera=camera;callWait=isla::ScriptClock::cycles(1);}
            else resetCall();
        }
    }
    unsigned seed=7919;
    int random(int n){
        return isla::drawSeeded(seed,n);
    }
    std::array<int,4> exits{};
    // LS_0206 asigna destinos 3, 2 y 1. El hueco restante conserva el cero.
    void shuffle(){
        if(exits[1]||exits[2]||exits[3])return;
        for(int dest=3;dest>0;--dest){
            int index;
            do index=random(4);while(index==dest||exits[index]);
            exits[index]=dest;
        }
    }
    StreetAccess access;
    isla::RoomWalk path;
    int passage=0,source=0,target=0;
    int passageTicks=0,panTarget=0;
    bool busy()const{return passage||access.route!=StreetAccess::None;}
    void through(int id){
        shuffle();
        source=id;
        target=453+exits[id-453];
        passage=1;
        passageTicks=0;
    }
    static Point approach(int id){
        for(auto& obj:street::scene.objects)if(obj.id==id)return obj.approach;
        return {};
    }
    void enter(Actor& hero,bool steps=false){
        access.begin(steps?StreetAccess::EnterSteps:StreetAccess::EnterArch,hero);
        checkedClock=false;
    }
    StreetAccess::Route transition(Actor& hero,Screen& screen){
        if(access.route!=StreetAccess::None){
            auto route=access.route;
            if(!access.step(hero))return StreetAccess::None;
            if(route==StreetAccess::ExitArch||route==StreetAccess::ExitSteps)return route;
            path.reset(hero,street::scene);
            path.go(hero,street::scene,route==StreetAccess::EnterArch?Point{413,131}:Point{160,116});
        }else if(passage){
            // LS 207. Solo se centra el destino si dista al menos 100 píxeles
            // del centro actual. La espera y el barrido transcurren a la vez.
            constexpr int cycle=isla::ScriptClock::cycles(1);
            auto dest=approach(target);
            ++passageTicks;
            if(passage==1&&passageTicks==cycle)passage=2;
            if(passage==2&&passageTicks==3*cycle){
                passage=4;
                passageTicks=0;
                panTarget=std::abs(screen.camera+160-dest.x)>=100?
                    isla::FollowCamera::initial(dest.x,street::background.width):screen.camera;
            }
            if(passage==4&&isla::FollowCamera::pan(screen.camera,panTarget,passageTicks)
               &&passageTicks>=isla::ScriptClock::delay(30)){
                passage=19;
                passageTicks=0;
            }
            if(passage==19&&passageTicks==cycle){
                passage=20;
                hero.pos=nearest(street::walkmap,dest).point;
                hero.facing=Front;
                path.reset(hero,street::scene);
            }
            if(passage==20&&passageTicks==2*cycle)passage=0;
        }
        return StreetAccess::None;
    }
    static void tile(Screen& screen,const Room& room,const std::map<int,Bitmap>& tiles,int id){
        for(auto& obj:room.objects)if(obj.id==id){
            screen.tile(tiles.at(id),obj.origin,0);
            return;
        }
    }
    // LS 204 y 207–210. Las cuatro mesas de clase 6 alternan sus extremos.
    struct Diners {
        std::array<int,9> poses{};
        int seat=0,frame=6,wait=0,direction=0;
        int pirate=368,turns=0,pirateWait=0;
        static bool alternating(int i){return i==1||i==3||i==5||i==8;}
        void begin(int index,int ticks){
            seat=index;wait=ticks;frame=0;
            direction=alternating(index)?(poses[index]==0?1:-1):0;
        }
        void advance(){
            constexpr int cycle[]={0,1,2,2,1,0};
            if(direction){
                if(frame<3)poses[seat]=direction>0?frame:2-frame;
            }else if(frame<6)poses[seat]=cycle[frame];
            if(frame<6)++frame;
        }
        // LS 207 y 210 consultan la franja de destino solo al comenzar una
        // vuelta. El desplazamiento no suspende los retardos ni LS 208/209.
        template<class Draw> void step(int camera,int target,Draw&& draw){
            constexpr int cycle=ScriptClock::cycles(1);
            bool ready=camera/isla::FollowCamera::strip==target/isla::FollowCamera::strip;
            if(pirateWait>0)--pirateWait;
            if(!pirateWait){
                if(pirate==369){
                    pirate=368;
                    pirateWait=ScriptClock::delay(120)/cycle;
                }else if(ready&&turns<100){
                    ++turns;
                    pirate=369;
                    pirateWait=ScriptClock::delay(60)/cycle;
                }
            }
            if(wait>0)--wait;
            // LS 208 puede terminar en el mismo ciclo en que LS 210
            // arranca la siguiente mesa. Conservar su regreso a la base.
            advance();
            if(!wait&&ready){
                int index=draw(9);
                begin(index,ScriptClock::delay(24+draw(19))/cycle);
                advance();
            }
        }
    } diners;
    int fire=325,lightsWait=300;
    // LS 206 y el traje 24 avanzan en cada ciclo. Al cambiar de pose se
    // reinician las tres capas del traje, pero la lámpara sigue girando.
    int leadersAt=0;
    int barCycle()const{return std::max(0,pirates.tick-1)/ScriptClock::cycles(1);}
    void leadersPose(int pose){
        if(pirates.pose==pose)return;
        pirates.pose=pose;
        leadersAt=barCycle();
    }
    void drawLeaders(Screen& screen)const{
        const int frame=barCycle()-leadersAt;
        const int action=pirates.pose?pirates.pose:1;
        const auto clock=Actor::OverlayTime::script(frame*ScriptClock::cycles(1));
        // La máscara de la sala oculta las piernas detrás del tablón en diagonal.
        pirates.render(screen,0,255,1,false,nullptr,action,0,clock);
    }
    std::array<bool,10> lights{};
    // Los contadores se reanudan entre dos ciclos del guion, antes de
    // decidir si toca sortear una mesa o cambiar de vista de la lámpara.
    void writeBar(std::ostream& out)const{
        if(!pirates.tick)return;
        const auto& d=diners;
        out<<" @BAR28 "<<pirates.tick<<' '<<fire<<' '<<d.pirate<<' '<<d.turns<<' '<<d.pirateWait
           <<' '<<d.seat<<' '<<d.frame<<' '<<d.wait<<' '<<d.direction;
        for(int pose:d.poses)out<<' '<<pose;
        if(leadersAt)out<<" @POSE28 "<<leadersAt;
    }
    bool readBar(std::istream& in){
        auto& d=diners;
        if(!(in>>pirates.tick>>fire>>d.pirate>>d.turns>>d.pirateWait>>d.seat>>d.frame>>d.wait>>d.direction)
           ||pirates.tick<1||pirates.tick>0x3fffffff||fire<325||fire>327
           ||(d.pirate!=368&&d.pirate!=369)||d.turns<0||d.turns>100
           ||d.pirateWait<0||d.pirateWait>(d.pirate==369?11:21)
           ||(d.pirate==369&&(!d.pirateWait||!d.turns))||(!d.turns&&d.pirateWait)
           ||d.seat<0||d.seat>=int(d.poses.size())||d.frame<1||d.frame>6
           ||d.wait<0||d.wait>8||d.direction< -1||d.direction>1
           ||Diners::alternating(d.seat)!=(d.direction!=0))return false;
        for(int& pose:d.poses)if(!(in>>pose)||pose<0||pose>2)return false;
        return true;
    }
    void tick(Location location,int camera=0,int target=0,bool deserted=false){
        if(location==Location::Bar){
            pirates.step();
            // LS 200 sigue activo incluso en el bar vacío.
            if((pirates.tick-1)%ScriptClock::cycles(1))return;
            fire=325+random(3);
            if(!deserted)diners.step(camera,target,[this](int n){return random(n);});
        }else if(location==Location::Street){
            citizen.step();gang.step();
            if(--lightsWait<=0){
                int n=random(10);
                lights[n]=!lights[n];
                lightsWait=300+random(151);
            }
        }
    }
    void barView(Screen& screen,bool doorOpen,bool kitchen,bool deserted=false)const{
        auto draw=[&](int id){tile(screen,bar::scene,bar::tiles,id);};
        if(doorOpen)draw(322);
        if(kitchen)draw(323);
        draw(fire);
        if(deserted)return;
        for(int i=0;i<9;++i)draw(341+3*i+diners.poses[i]);
        int cycle=barCycle();
        draw(335+cycle%6);
        draw(370+cycle%3);
        draw(diners.pirate);
    }
    static void streetLights(Screen& screen,const std::array<bool,10>& on){
        for(int i=0;i<10;++i)if(on[i])tile(screen,street::scene,street::tiles,462+i);
    }
    void streetObjects(Screen& screen)const{
        auto draw=[&](int id){tile(screen,street::scene,street::tiles,id);};
        for(int id=452;id<=456;++id)
            if((id==452&&shopOpen)||(passage>0&&passage<=3&&id==source)
               ||(passage>=19&&id==target)||traffic.door(id))draw(id);
        streetLights(screen,lights);
    }
    const Hotspot* hit(Location loc,Point point,bool deserted=false)const{
        if(loc==Location::Street&&ratCount<5)for(auto& obj:street::scene.objects)
            if(obj.id==461&&obj.contains(point))return &obj;
        for(auto& obj:findRoom(int(loc))->objects){
            if(deserted&&loc==Location::Bar){
                if(obj.id>=335&&obj.id<=372)continue;
                if(obj.id==332&&obj.contains(point)){
                    static const Hotspot chef=[](Hotspot h){h.name=U"cocinero";return h;}(obj);
                    return &chef;
                }
            }
            if(obj.id==461||obj.id==116||obj.id==449||obj.id==472||(obj.id>=373&&obj.id<=377))continue;
            if((!obj.name.empty()||(loc==Location::Bar&&obj.id==328))&&obj.contains(point))return &obj;
        }
        return nullptr;
    }
};
}
