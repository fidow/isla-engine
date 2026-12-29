#pragma once
#include "game/rooms/isla.hpp"
#include "game/cinematics/arte_buitres.hpp"
#include <optional>
#include "engine/animation/room_walk.hpp"
#include "engine/inventory/actions.hpp"
#include "engine/dialogue/dialogue.hpp"

namespace lookout::departure {
struct GroveVisit {
    enum Motion { Roam, ToTree, Climb, Waiting, Eat, Refuse, Follow };
    Motion motion=Roam;
    Actor tiny{smallMonkey,{141,128},Right,{}};
    Actor ape{monkey,{214,106},Left,{}};
    isla::RoomWalk heroWalk,apeWalk;
    // LF 21 EN fija el ancho de los dos actores en 24. SC 2 pasa 255
    // al acercarse, de modo que DOS suma el ancho propio y medio ajeno.
    static constexpr int actorWidth=24,spacing=actorWidth+actorWidth/2;
    static Point approach(Point from,Point to){
        return {to.x+(from.x<=to.x?-spacing:spacing),to.y};
    }
    Point apeStart{};
    Direction apeFacing=Left;
    int apeElapsed=-1;
    enum ApproachStage { TurnMonkey, WalkToMonkey, FaceEachOther };
    ApproachStage approachStage=TurnMonkey;
    void walkApe(Point goal){
        apeStart=ape.pos;apeFacing=ape.facing;
        apeWalk.reset(ape,grove::scene);
        apeWalk.go(ape,grove::scene,goal);
        apeElapsed=ape.path.empty()?-1:0;
    }
    void moveApe(){
        if(apeElapsed<0){ape.step(8,2);return;} // Tramo heredado de una partida anterior.
        apeWalk.step(ape,grove::scene);
        if(ape.path.empty())apeElapsed=-1;
        else ++apeElapsed;
    }
    bool replayApe(Point start,Direction facing,int elapsed){
        if(elapsed<0||elapsed>512||ape.path.empty())return false;
        auto stored=ape;
        ape.pos=start;ape.facing=facing;
        walkApe(stored.path.back());
        for(int i=0;i<elapsed;++i)moveApe();
        return apeElapsed==elapsed&&ape.path==stored.path&&ape.facing==stored.facing
            &&ape.tick==stored.tick&&ape.pos==stored.pos;
    }
    void walkHero(Actor& hero,Point p,int facing=-1){
        if(!heroWalk.moving(hero))heroWalk.reset(hero,grove::scene);
        heroWalk.go(hero,grove::scene,p,facing);
    }
    void beginApproach(Actor& hero){
        apeElapsed=-1;
        motion=Waiting;approachStage=TurnMonkey;
        apeWalk.reset(ape,grove::scene);
        ape.pose=0;
        if(!following)ape.tick=0;
        turnAfterRefusal=pause=0;
        apeWalk.go(ape,grove::scene,ape.pos,hero.pos.x<ape.pos.x?Left:Right);
        if(!apeWalk.moving(ape))startWalkToMonkey(hero);
    }
    void startWalkToMonkey(Actor& hero){
        approachStage=WalkToMonkey;
        // Después del primer plátano VAR_VERB_SCRIPT vuelve a 4.
        // LS 204 solo aplica la acción 8 antes de la primera entrega.
        if(!following){ape.pose=8;ape.tick=0;}
        walkHero(hero,approach(hero.pos,ape.pos));
    }
    bool approached(Actor& hero){
        if(approachStage==TurnMonkey){
            apeWalk.step(ape,grove::scene);
            if(!apeWalk.moving(ape))startWalkToMonkey(hero);
            return false;
        }
        heroWalk.step(hero,grove::scene);
        if(heroWalk.moving(hero))return false;
        if(approachStage==WalkToMonkey){
            approachStage=FaceEachOther;
            heroWalk.go(hero,grove::scene,hero.pos,hero.pos.x<ape.pos.x?Right:Left);
        }
        return !heroWalk.moving(hero);
    }
    Point entrance{151,126};
    int pause=0,frame=0,fed=0,extra=0;
    bool variant=false;
    bool following=false;
    // LF 2 activa LS 202 incluso si SC 43 llega desde el claro. El paseo
    // local conserva su espera y continúa después de que termine SC 43.
    struct Return {
        int resume=0; // 01AB y, según la fase de salida, 0142 de SC 43.
        int wait=-3;  // -3 inicia 202, -2 espera al árbol, -1 al paseo de 200, >=0 demora.
        Point origin{};
    };
    std::optional<Return> returning;
    Point trailStart()const{
        if(returning&&returning->resume<0)return returning->origin;
        return nearest(jungle::scene.map,{entrance.x-3,entrance.y}).point;
    }
    bool outsideTrail()const{
        auto start=trailStart();
        int dx=std::abs(start.x-tiny.pos.x),dy=std::abs(start.y-tiny.pos.y);
        return std::max(dx,dy)+std::min(dx,dy)/2>30;
    }
    // SC 43 vuelve a elegir destino cada dos ciclos. En el mapa comprueba
    // en ambos ciclos si ya puede pararse. En la plaza descuenta los anchos.
    int followTick=-1;
    // La primera entrega de cada visita pasa por LS 204. Las siguientes
    // arrancan SC 43 en la ranura 4, antes de la espera de LS 202.
    bool earlyFollow=false;
    static void directFollow(Actor& companion,const Actor& hero,isla::RoomWalk& walk,int& clock,
                       const Room& room,const WalkMap& map,bool large,bool first=false){
        constexpr int cycle=isla::ScriptClock::cycles(1);
        int gap=distance(hero.pos,companion.pos);
        if(clock<0){
            walk.reset(companion,room);
            clock=0;
        }else if(!first&&!large&&clock%cycle==0&&gap<=2&&walk.moving(companion)){
            walk.reset(companion,room);
        }
        if(!clock){
            if(gap>(large?96:4)){
                // 8281 y BD0C proyectan por separado. En las pendientes
                // de un solo píxel la segunda proyección puede cambiar la meta.
                Point goal=large?approach(companion.pos,hero.pos):hero.pos;
                walk.go(companion,map,walkTarget(map,goal).point);
            }else if(!walk.moving(companion)){
                int dx=hero.pos.x-companion.pos.x;
                auto facing=std::abs(dx)<(large?actorWidth/2:1)
                    ?(hero.pos.y<companion.pos.y?Back:Front):(dx<0?Left:Right);
                if(companion.facing!=facing)walk.approach.redirect(companion,facing,true);
            }
        }
    }
    static void follow(Actor& companion,const Actor& hero,isla::RoomWalk& walk,int& clock,
                       const Room& room,const WalkMap& map,bool large){
        directFollow(companion,hero,walk,clock,room,map,large);
        walk.step(companion,room,map);
        clock=(clock+1)%isla::ScriptClock::cycles(2);
    }
    enum Offer { None, Fruit, Other, Scenery };
    Offer offer=None;
    int offeredRow=-1,offeredDoor=0;
    // LF 21 LS 202 y 203. El objeto elegido sale del inventario al llegar al mono.
    static constexpr int bananas[]={273,274,275,298,299};
    unsigned delivered=0,offeredFruit=0;
    static int distance(Point a,Point b){
        return std::max(std::abs(a.x-b.x),std::abs(a.y-b.y));
    }
    bool locked()const{return motion==Waiting||motion==Eat||motion==Refuse;}
    bool onMap(Point p,const Actor& hero)const{
        // LS 203 solo intercepta el clic si LS 200 ya está activo.
        if(returning?returning->wait<=-2:tinyElapsed>=0&&!pause)return false;
        if(overMapActor(p,hero,hiker))return distance(hero.pos,tiny.pos)<4;
        return overMapActor(p,tiny,smallMonkey);
    }
    // Sala 2. LS 200 y 202 esperan a que termine el trayecto a velocidad (1,1).
    isla::RoomWalk tinyWalk;
    Point tinyStart{};
    Direction tinyFacing=Right;
    int tinyElapsed=-1;
    void walkTiny(Point goal,const WalkMap& map=jungle::scene.map){
        tinyStart=tiny.pos;tinyFacing=tiny.facing;
        tinyWalk.speed={1,1};
        int previous=tinyWalk.trail.destination;
        tinyWalk.reset(tiny,jungle::scene);
        // EN de LF 2 ordena el regreso antes de cerrar las cajas de tierra.
        // Después LS 200 puede seguir andando dentro de su última caja.
        if(map.areas.front().blocked()&&previous>=0)tinyWalk.trail.destination=previous;
        tinyWalk.go(tiny,map,goal);
        tinyElapsed=tiny.path.empty()?-1:0;
    }
    void moveTiny(){
        if(tinyElapsed<0){tiny.stepGrid(1);return;} // ROAM de una partida anterior.
        tinyWalk.step(tiny,jungle::scene);
        if(tiny.path.empty())tinyElapsed=-1;
        else ++tinyElapsed;
    }
    bool replayTiny(Point start,Direction facing,int elapsed){
        if(elapsed<0||elapsed>4096||tiny.path.empty())return false;
        auto stored=tiny;
        tiny.pos=start;tiny.facing=facing;
        walkTiny(stored.path.back());
        for(int i=0;i<elapsed;++i)moveTiny();
        return tinyElapsed==elapsed&&tiny.path==stored.path&&tiny.facing==stored.facing
            &&tiny.pos==stored.pos;
    }
    void returnToTree(){
        returning.reset();followTick=-1;earlyFollow=false;
        following=false;pause=0;
        walkTiny({151,126});
    }
    template<class Draw> void partialStep(const Actor& hero,int speed,Draw random,
                                          const Room& room,const WalkMap& map){
        constexpr int cycle=isla::ScriptClock::cycles(1);
        auto& scripts=*returning;
        tinyWalk.speed=following?Point{speed,speed}:Point{1,1};
        auto local=[&]{
            // LS 202 cede al primer LS 200 en el mismo ciclo de llegada.
            auto& wait=scripts.wait;
            if(wait==-3){
                tinyWalk.go(tiny,map,{151,126});
                wait=-2;
            }
            if(wait>0)--wait;
            if(wait==-2&&!tinyWalk.moving(tiny))wait=0;
            if(!wait){
                earlyFollow=false;
                tinyWalk.go(tiny,map,{149+random(5),124+random(5)});
                wait=-1;
            }
            if(wait==-1&&!tinyWalk.moving(tiny))wait=isla::ScriptClock::delay(40+random(31))/cycle;
        };
        bool turn=followTick%cycle==0;
        bool late=earlyFollow&&scripts.wait==-2;
        if(turn&&!late)local();
        bool first=scripts.resume==0;
        if(first){
            // El origen se lee en 0000, después de la cesión 01AB.
            scripts.origin=tiny.pos;
            scripts.resume=-1;
        }
        if(following&&scripts.resume<0){
            if(!followTick&&outsideTrail()){
                following=false;
                tinyWalk.reset(tiny,room);
            }else{
                directFollow(tiny,hero,tinyWalk,followTick,room,map,false,first);
            }
        }
        // Si SC 43 acaba de parar al actor, LS 202 ya puede soltarlo a
        // LS 200 en este mismo ciclo. Después LS 200 ocupa la ranura 3.
        if(turn&&late)local();
        if(scripts.resume>0)--scripts.resume;
        tinyWalk.step(tiny,room,map);
        followTick=(followTick+1)%(2*cycle);
    }
    template<class Draw> void mapStep(const Actor& hero,int speed,Draw random,
                                      const Room& room=jungle::scene,const WalkMap& map=jungle::scene.map){
        if(returning){
            partialStep(hero,speed,random,room,map);
            return;
        }
        if(following&&fed<5&&!followTick&&outsideTrail())returnToTree(); // Partidas anteriores sin LS 202.
        if(fed==5||following){
            tinyWalk.speed={speed,speed};
            follow(tiny,hero,tinyWalk,followTick,room,map,false);
            return;
        }
        if(tiny.path.empty()){
            // LS 200 de la sala 2 espera al actor antes de sortear la demora.
            if(pause< -1)++pause;
            else if(pause<0)pause=isla::ScriptClock::delay(40+random(31))-1;
            else if(pause>0)--pause;
            else{
                walkTiny({149+random(5),124+random(5)},map);
                // En la barca el intento de marcha sin camino pasa por dos
                // ciclos de LS 200 en 0028 antes de sortear la demora.
                if(tinyWalk.trail.destination==16&&map.areas.front().blocked())
                    pause=-isla::ScriptClock::cycles(2);
                // Si el destino coincide con la posición, LS 200 atraviesa
                // la espera en esa misma vuelta y sortea la demora ahora.
                else pause=tiny.path.empty()?isla::ScriptClock::delay(40+random(31))-1:-1;
            }
        }
        moveTiny();
    }
    void exitMap(){
        // LF 2 EX 0060–0067 interrumpe SC 43 al abandonar el mapa incompleto.
        if(fed==5)return;
        returning.reset();following=false;followTick=-1;earlyFollow=false;
    }
    void enter(Actor& hero,bool alternate){
        exitMap();
        entrance=hero.pos;
        hero.pos=nearest(grove::scene.map,grove::approach279).point;
        heroWalk.reset(hero,grove::scene);
        walkHero(hero,{89,101});
        ape.pos={214,106};ape.facing=Left;apeWalk.reset(ape,grove::scene);ape.pose=0;apeElapsed=-1;
        following=fed==5;motion=following?Follow:Roam;
        turnAfterRefusal=0;pause=16;variant=alternate;offer=None;
    }
    void leave(Actor& hero){
        hero.pos=entrance;
        constexpr int cycle=isla::ScriptClock::cycles(1);
        bool extraCycle=followTick>0&&followTick<=cycle;
        tiny.pos=trailStart();tiny.path.clear();tiny.walkFrame=tinyElapsed=followTick=-1;
        if(!following&&fed<5)returnToTree();
        else if(fed<5){
            tiny.facing=ape.facing;
            tinyWalk.speed={1,1};
            tinyWalk.reset(tiny,jungle::scene);
            returning.emplace().resume=extraCycle?2*cycle:cycle;
            followTick=extraCycle?0:cycle;
        }
        pause=0;offer=None;motion=Roam;
    }
    static constexpr int climbTicks=isla::ScriptClock::cycles(32);
    int climbCycle()const{return frame/isla::ScriptClock::cycles(1);}
    int climbPose()const{
        if(motion!=Climb)return 0;
        int cycle=climbCycle();
        return cycle<6?6:cycle<17?7:cycle<28?11:12;
    }
    int elevation()const{
        if(motion!=Climb)return 0;
        int cycle=climbCycle();
        return 4*std::clamp(std::min(cycle-6,27-cycle),0,10);
    }
    bool hit(Point p)const{
        int dy=ape.pos.y-elevation()-p.y;
        return std::abs(p.x-ape.pos.x)<=14&&dy>=0&&dy<=28;
    }
    static void say(Dialogue& text,const char* key){
        for(auto& page:lines.at(key))text.say(Voice::Player,page);
    }
    void click(Point p,bool secondary,Actor& hero,Actions& actions,Dialogue& text,int& pending,Verb& order){
        if(locked())return;
        if(int button=Actions::hit(p);button>=0){offer=None;actions.selected=verbs[button].verb;return;}
        if(p.y>=144)return;
        auto verb=actions.selected;
        bool target=hit(p);
        // SC 23 deja la orden Dar en espera si el mono se ha apartado antes
        // del clic. La salida tampoco es un destinatario de la entrega.
        if(offer!=None&&!target)return;
        if(!target||offer==Scenery){
            if(verb==Verb::Talk)return;
            for(auto& obj:grove::scene.objects)if((obj.id==279||obj.id==280)&&
                    (offer==Scenery?obj.id==offeredDoor:obj.contains(p))){
                if(verb==Verb::Give&&offer==None){
                    offeredDoor=obj.id;offeredRow=-1;offer=Scenery;return;
                }
                // Para dar algo del escenario, SC 2 intenta recogerlo primero.
                order=offer==Scenery?Verb::Take:verb;
                offer=None;actions.selected=Verb::Walk;
                pending=obj.id;walkHero(hero,obj.approach,obj.facing);return;
            }
            if(verb!=Verb::Walk)return;
        }
        actions.selected=Verb::Walk;
        if(target&&(verb==Verb::Look||secondary||offer!=None)){
            heroWalk.reset(hero,grove::scene);
            if(offer==None||motion==Climb)hero.facing=hero.pos.x<ape.pos.x?Right:Left;
            if(offer==None){
                say(text,fed<2?"monkeyHungry":fed<5?"monkeyMore":"monkeyHappy");
            }else if(motion==Climb){
                say(text,"monkeyWait");offer=None;
            }else{
                beginApproach(hero);
            }
            return;
        }
        offer=None;
        walkHero(hero,p);
    }
    int turnAfterRefusal=0;
    Direction desired=Left;
    template<class Draw> void roam(Draw random,bool refused){
        if(!refused)ape.pose=0;
        if(random(4))walkApe({100+random(121),100+random(21)});
        else if(random(2)){
            desired=random(2)?Left:Right;
            if(refused){
                // LS 202, 0095. LS 200 consume los sorteos antes de
                // devolver el control. 004A espera a la media vuelta.
                turnAfterRefusal=isla::ScriptClock::cycles(ape.facing==desired?1:3);
                if(ape.facing!=desired)ape.facing=Front;
            }else{
                ape.facing=desired;ape.pose=8;pause=isla::ScriptClock::cycles(22)-1;
            }
            return;
        }else{motion=ToTree;walkApe({73,103});}
        if(refused)for(int j=0;j<isla::ScriptClock::cycles(1);++j)moveApe();
    }
    template<class Draw> void step(Actor& hero,Dialogue& text,Draw random){
        ++frame;
        if(motion!=Waiting){
            if(motion==Follow)
                follow(ape,hero,apeWalk,followTick,grove::scene,grove::scene.map,true);
            else moveApe();
            heroWalk.step(hero,grove::scene);
        }
        switch(motion){
            case Roam:
                if(!ape.path.empty())break;
                if(turnAfterRefusal){
                    if(--turnAfterRefusal==isla::ScriptClock::cycles(2)){
                        ape.facing=desired;ape.tick=0;
                    }
                    if(!turnAfterRefusal)pause=isla::ScriptClock::cycles(22)-1;
                    break;
                }
                if(pause){--pause;break;}
                roam(random,false);
                break;
            case ToTree:
                if(ape.path.empty()){motion=Climb;frame=0;ape.facing=Left;}
                break;
            case Climb:
                if(frame>=climbTicks){motion=Roam;frame=0;ape.tick=0;}
                break;
            case Waiting:
                if(approachStage!=TurnMonkey)++ape.tick;
                if(approached(hero)){
                    hero.facing=hero.pos.x<ape.pos.x?Right:Left;
                    ape.facing=hero.facing==Left?Right:Left;
                    frame=0;
                    if(offer==Fruit&&fed<5&&offeredFruit&&!(delivered&offeredFruit)){
                        delivered|=offeredFruit;
                        earlyFollow=following&&fed<4;
                        ++fed;motion=Eat;ape.pose=9;
                    }
                    else{motion=Refuse;hero.pose=10;hero.tick=0;}
                    offer=None;
                }
                break;
            case Refuse:
                if(frame>=isla::ScriptClock::cycles(3)){
                    hero.pose=0;say(text,"monkeyRefuse");
                    motion=following?Follow:Roam;
                    if(!following)roam(random,true);
                }
                break;
            case Eat:
                // LS 203 arranca SC 43 un ciclo antes de devolver el control.
                if(frame==isla::ScriptClock::cycles(4)){hero.pose=10;hero.tick=0;}
                if(frame==isla::ScriptClock::cycles(7)){hero.pose=0;hero.tick=0;}
                if(frame==isla::ScriptClock::cycles(13))ape.pose=10;
                if(frame==isla::ScriptClock::cycles(34)){ape.pose=0;following=true;}
                if(frame>=isla::ScriptClock::cycles(35)){motion=Follow;followTick=-1;}
                break;
            case Follow:
                break;
        }
    }
    void drawApe(Screen& s,int depth)const{
        if(motion==Climb){
            int cycle=climbCycle();
            int start=cycle<6?0:cycle<17?6:cycle<28?17:28;
            Actor climber{climbing,{ape.pos.x,ape.pos.y-elevation()},Left,{},
                          (cycle-start)*5,climbPose()};
            climber.render(s,0,255,depth);
            return;
        }
        if(!ape.path.empty()){ape.render(s,0,255,depth);return;}
        // El cuerpo del traje 6 cambia al comer. La segunda capa conserva
        // su cola de siete celdas, que avanza una vez por ciclo de guion.
        constexpr int cycle=isla::ScriptClock::cycles(1);
        Actor rest{monkey,ape.pos,ape.facing,{},5*((ape.tick/cycle)%7)};
        int age=ape.tick;
        if(turnAfterRefusal>2*cycle){
            // La acción 8 frontal mantiene la celda del cuerpo anterior.
            // Solo cambia la cola de la capa 1 al fotograma frontal.
            Actor previous{monkey,ape.pos,desired==Left?Right:Left,{},(age/cycle)*5,8};
            auto body=previous.sampleLayers(monkey);
            auto tail=Actor{monkey,ape.pos,Front,{}}.sampleLayers(monkey);
            Point offset{};
            for(int cell:{body[0],tail[1]})if(cell>=0)
                s.draw(monkey.atlas,monkey.cells.at(cell).positioned(offset),ape.pos,false,255,0,depth);
            return;
        }
        if(ape.pose==9)age=frame;
        else if(ape.pose==10)age=frame-13*cycle;
        else if(ape.pose==8&&motion==Roam&&pause)age=22*cycle-1-pause;
        rest.render(s,0,255,depth,false,nullptr,ape.pose,0,Actor::OverlayTime::script(age));
    }
    void draw(Screen& s,const Actor& hero,const Actions& actions,const Dialogue& text)const{
        if(variant)s.tile(grove::img281,{88,0},0);
        auto behind=[](Point p){
            auto& map=grove::scene.map;
            return map.areas.at(nearest(map,p).area).depth;
        };
        if(ape.pos.y<=hero.pos.y)drawApe(s,behind(ape.pos));
        hero.render(s,0,255,behind(hero.pos),!text.empty());
        if(ape.pos.y>hero.pos.y)drawApe(s,behind(ape.pos));
        if(!text.empty())s.actorSpeech(text.current().text,hero.pos,15);
        else if(!locked()){
            static const Hotspot target{2,U"mono",{},{},{},0};
            auto obj=grove::scene.find(actions.cursor);
            actions.draw(s,hit(actions.cursor)?&target:obj);
        }
    }
};
}
