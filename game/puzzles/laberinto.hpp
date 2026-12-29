#pragma once
#include <optional>
#include "engine/animation/room_walk.hpp"
#include "engine/core/random.hpp"
#include "engine/navigation/exit_probe.hpp"
#include "engine/core/script_clock.hpp"
#include "game/cinematics/luces_cueva.hpp"

namespace lookout::departure {
struct Catacombs {
    using L=Location;
    int left=0,right=0,entry=0,target=0,progress=0,side=0,pan=0,returnEdge=0;
    bool equipped=false;
    // LS 212, 0000–0005. Tras delay(30) cede un ciclo antes de mirar Var[273].
    static constexpr int firstHint=isla::ScriptClock::delay(30)+isla::ScriptClock::cycles(1);
    int probeTicks=0;
    Direction probeFacing=Front;
    // La búsqueda se calcula al recibir la orden. Si LS 205 cambia de
    // sala antes de terminar, sólo cuentan los sorteos y giros ya ocurridos.
    struct ProbeMark {
        int at;
        isla::ScriptRandom random;
        unsigned legacy;
        Direction facing;
    };
    struct Retry {
        int at=0;
        unsigned doors=0,passages=0;
        bool afterChange=false;
    } retry;
    std::vector<ProbeMark> probeMarks;
    int probeAge=0;
    void markProbe(int offset,Direction facing){
        int at=probeAge+offset;
        if(!probeMarks.empty()){
            auto& last=probeMarks.back();
            if(last.at==at)probeMarks.pop_back();
            else if(last.facing==facing&&last.random==random&&last.legacy==legacySeed.value_or(0))return;
        }
        probeMarks.push_back({at,random,legacySeed.value_or(0),facing});
    }
    void interruptProbe(bool beforeDraw=false){
        if(probeTicks)for(auto& mark:probeMarks){
            if(mark.at>probeAge||(beforeDraw&&mark.at==probeAge))break;
            random=mark.random;
            if(legacySeed)legacySeed=mark.legacy;
            probeFacing=mark.facing;
        }
        probeMarks.clear();probeAge=0;retry={};
    }
    // Var[163] puede tener destino antes de que LS 207 publique Var[273].
    int bearingTicks=0;
    bool readingExit=false;
    Direction bearingFacing=Front;
    // LS 207 coloca a los auxiliares al inicio del giro. Un paso breve
    // entre 009F y 00B1 no los desplaza aunque cambie la posición del héroe.
    bool bearingFixed=false;
    bool searching()const{return probeTicks||bearingTicks;}
    static int turnDelay(Direction from,Direction to){
        int cycles=1;
        while(from!=to){
            from=isla::WalkCycle::turnToward(from,to);
            ++cycles;
        }
        return isla::ScriptClock::cycles(3+cycles);
    }
    void advanceBearing(const Actor& hero){
        if(probeTicks){
            ++probeAge;
            if(!--probeTicks){probeMarks.clear();probeAge=0;retry={};}
            return;
        }
        // LS 207, 00B1–00CC. Una nueva marcha invalida el rumbo al
        // regresar al bucle. El giro ya iniciado termina antes de ese control.
        if(bearingTicks&&--bearingTicks)return;
        if(walking(hero)&&target){
            bearingFixed=false;
            readingExit=true;
            bearingTicks=isla::ScriptClock::cycles(1);
            return;
        }
        if(!readingExit)return;
        readingExit=false;
        auto o=door(target);
        // 0097 omite tanto el paseo del actor 11 como el giro del 10.
        if(!o||(mobile(target)&&scriptDistance(hero.pos,destination(*o))<=25))return;
        auto next=Direction(direction(hero.pos));
        bearingFixed=true;
        bearingTicks=turnDelay(bearingFacing,next);
        bearingFacing=next;
    }
    // SC 109, 0013–004B. Si la cabeza lee el rumbo antes que LS 207,
    // entra en WaitForActor y puede copiar el valor 4 justo al detenerse.
    struct HeadTurn {
        bool first=false;
        int action=0,wait=0;
        bool waitingActor=false;
    } turn;
    void advanceGuide(const Actor& hero){
        bool moving=walking(hero);
        if(!equipped||!target||(!turn.action&&(!moving||searching()))){
            advanceBearing(hero);
            return;
        }
        bool pending=searching();
        advanceBearing(hero);
        if(turn.wait){--turn.wait;return;}
        turn.wait=isla::ScriptClock::cycles(1)-1;
        bool unknown=turn.first?pending:searching();
        if(turn.waitingActor){
            if(moving)return;
            turn.waitingActor=false;
            if(unknown)return; // 13 + 4, vigilar el cambio en el próximo ciclo.
        }
        if(turn.action==17&&!moving&&unknown)return;
        if(unknown)turn.action=12;
        else if(moving){
            turn.action=17;
            turn.waitingActor=true;
        }else turn.action=turn.wait=0;
    }
    void clearSearch(){
        probeMarks.clear();probeAge=0;retry={};
        turn={};
        bearingFixed=false;
        probeTicks=bearingTicks=0;
        readingExit=false;
    }
    // SC 109 arranca la pista de la cabeza al detenerse o cambiar de rumbo.
    // El reloj del cuerpo puede llevar muchos pasos al llegar a la puerta.
    int headPose=0,headTick=0,strideTick=-1;
    Direction headFacing=Front;
    int guidePose(L room,const Actor& hero)const{
        if(!equipped)return 0;
        if(!turnTicks&&searchPose())return searchPose();
        if(room==L::Maze&&turn.action)return turn.action;
        if(!hero.path.empty())return 17;
        int facing=room==L::Maze?indication(hero.pos):Right;
        return facing>3?12:13+facing;
    }
    void animateHead(L room,const Actor& hero,bool wasMoving){
        if(!equipped||(!here(room)&&room!=L::HellHall)){headPose=headTick=0;strideTick=-1;return;}
        int next=guidePose(room,hero);
        // El cuerpo inicia la marcha por separado. La pista oculta de
        // la cabeza sigue avanzando hasta que la acción 3 la hace visible.
        if(hero.path.empty())strideTick=-1;
        else if(!wasMoving||strideTick<0||hero.facing!=headFacing)strideTick=0;
        else if(strideTick<1000000000)++strideTick;
        // SC 109, 0013. La orden de reposo se dibuja al detener los pies.
        // WaitForActor no entrega el rumbo del pasillo hasta el ciclo siguiente.
        if(room==L::HellHall&&wasMoving&&hero.path.empty())
            headTick=-isla::ScriptClock::cycles(1);
        else if(next!=headPose||hero.facing!=headFacing)headTick=0;
        else if(headTick<1000000000)++headTick;
        headPose=next;
        headFacing=hero.facing;
    }
    Actor::OverlayTime guideTime(int pose,const Actor& hero)const{
        if(searchPose()&&!turnTicks)return Actor::OverlayTime::script(searchAge());
        int age=headPose==pose&&headFacing==hero.facing?std::max(0,headTick):0;
        int stride=hero.path.empty()?-1:std::max(0,strideTick);
        auto time=Actor::OverlayTime::script(age,stride);
        // Un giro entre dos tramos puede reiniciar la acción 2 y terminar
        // mirando en la misma dirección. La fase real la conserva WalkCycle.
        if(!hero.path.empty()&&hero.walkFrame>=0)time.stride=hero.walkFrame;
        return time;
    }
    // Bit 545 se comparte entre el primer uso (SC107) y la entrada (LS212).
    // La última acción de la cara se conserva al girar con el traje 92.
    bool spoke=false;
    bool explained=false,emptySearchSeen=false,watchHall=false;
    using Clock=isla::ScriptClock;
    static constexpr int drawTime=Clock::cycles(4),putTime=Clock::cycles(1);
    // El cero indica que no se busca. El primer paso visible lleva el uno.
    static constexpr int question=1+Clock::delay(120);
    static constexpr int sound=question+Clock::delay(48),repeat=sound+Clock::cycles(8);
    static constexpr int silence=repeat+Clock::cycles(12),nothing=silence+Clock::delay(60);
    int hintDelay=0,stowDelay=0,searchTicks=0,handTicks=0,turnTicks=0;
    bool searchSound()const{
        // SC 107, 01C1 y las cinco repeticiones de 01DC.
        return searchTicks==sound||(searchTicks>=repeat&&searchTicks<repeat+Clock::cycles(10)
                                    &&(searchTicks-repeat)%Clock::cycles(2)==0);
    }
    int searchPose()const{
        if(handTicks&&!collarWarning)return 10;
        if(!searchTicks)return 0;
        return (searchTicks>=sound&&searchTicks<sound+Clock::cycles(4))||
               (searchTicks>=repeat&&searchTicks<silence)?10:12;
    }
    int searchAge()const{
        if(handTicks)return handTicks>0?drawTime-handTicks:putTime+handTicks;
        if(searchTicks>=silence)return searchTicks-silence;
        if(searchTicks>=repeat){
            int cycle=std::min(4,(searchTicks-repeat)/Clock::cycles(2));
            return searchTicks-repeat-cycle*Clock::cycles(2);
        }
        if(searchTicks>=sound+Clock::cycles(4))return searchTicks-sound-Clock::cycles(4);
        if(searchTicks>=sound)return searchTicks-sound;
        return std::max(0,searchTicks-1);
    }
    bool collarWarning=false;
    int returnTicks=0;
    bool handlingGuide()const{return collarWarning||stowDelay||searchTicks||handTicks||returnTicks;}
    bool freezesScripts()const{
        // SC 107/108 y LS 200 dejan SC 156 en estado 130 durante el giro,
        // los cambios de traje y la espera anterior a guardar la cabeza.
        if(handTicks)return true;
        if(!returnTicks||!equipped)return false;
        int delay=stowDelay?stowDelay:returnTicks-Clock::cycles(3);
        return delay>0&&delay<=Clock::delay(60);
    }
    void putAway(){
        turn={};equipped=collarWarning=spoke=false;headPose=headTick=0;strideTick=-1;watchHall=false;
        hintDelay=stowDelay=searchTicks=handTicks=turnTicks=0;
    }
    int indication(Point pos,bool moving=false)const{
        if(searching()||pan||moving)return 4;
        return bearingFixed?int(bearingFacing):direction(pos);
    }
    void explain(Point pos,Dialogue& text){
        int facing=indication(pos);
        VillageVisit::say(text,"mazeDirections",0,facing);
        explained=true;hintDelay=0;
    }
    static bool restricted(Point pos){
        int area=scriptFloor(cliff::scene.map,pos).area;
        return area==8||area==9||area==12;
    }
    // SC 107 y 108 omiten la orden 245 al mirar a la izquierda. Al mirar
    // a la derecha la orden también espera a B81C durante un ciclo.
    static constexpr int guideTurn(Direction facing){
        return Clock::cycles(facing==Left?0:facing==Right?1:2);
    }
    void returnFromPortrait(Actor& hero,bool skip=false){
        // SC 137, 0C0A–0C4F. EN 70 arranca LS 200 si sigue activo el bit 426.
        // Durante el retraso de LS 200 y la maniobra de SC 108 el padre se congela.
        constexpr int storage=Clock::cycles(4)+Clock::delay(60);
        if(restricted(hero.pos)){
            // Las zonas 8, 9 y 12 impiden tanto sacar como guardar la cabeza.
            returnTicks=skip?0:equipped?storage+Clock::cycles(3):Clock::delay(30)+Clock::cycles(2);
            return;
        }
        if(skip){
            if(hero.facing!=Left)hero.facing=Right;
            putAway();
            returnTicks=0;
            return;
        }
        // SC 107 la sacó antes del retrato si íbamos con las manos libres.
        // En ese caso SC 137 comprueba una segunda llamada a SC 108.
        int extra=equipped?0:Clock::cycles(1);
        if(!equipped&&hero.facing!=Left)hero.facing=Right;
        equipped=true;
        stowDelay=storage;
        returnTicks=storage+guideTurn(hero.facing)+putTime+Clock::cycles(3)+extra;
    }
    void readyGuide(Dialogue& text){
        if(collarWarning)VillageVisit::say(text,"navigatorCollar");
        else equipped=true;
    }
    void useGuide(L room,Actor& hero,Dialogue& text){
        if(room==L::Cliff&&restricted(hero.pos))return;
        turnTicks=guideTurn(hero.facing);
        handTicks=equipped?-putTime:drawTime;
        if(!turnTicks)readyGuide(text);
    }
    bool guideStep(L room,Actor& hero,Dialogue& text){
        bool returning=returnTicks>0;
        if(returning)--returnTicks;
        if(turnTicks){
            if(--turnTicks%Clock::cycles(1)==0){
                hero.facing=isla::WalkCycle::turnToward(hero.facing,Right);
                if(!turnTicks)readyGuide(text);
            }
            return true;
        }
        if(collarWarning){
            if(text.empty()){collarWarning=false;equipped=true;}
            return true;
        }
        if(handTicks<0){
            if(!++handTicks)putAway();
            return true;
        }
        if(handTicks>0){
            if(--handTicks)return true;
            if(room==L::Maze){
                if(!explained)explain(hero.pos,text);
            }else if(room!=L::HellHall&&room!=L::Cliff)searchTicks=1;
            return true;
        }
        if(searchTicks){
            if(!text.empty())return true;
            if(++searchTicks==question){
                if(emptySearchSeen)searchTicks=sound;
                else{
                    emptySearchSeen=true;
                    VillageVisit::say(text,"navigatorSearch");
                }
            }else if(searchTicks==nothing)VillageVisit::say(text,"navigatorNothing");
            else if(searchTicks>nothing){searchTicks=0;useGuide(room,hero,text);}
            return true;
        }
        if(room==L::Maze)advanceGuide(hero);
        if(room==L::Maze&&hintDelay){
            if(hintDelay>1)--hintDelay;
            else if(!equipped||explained)hintDelay=0;
            else if(indication(hero.pos,walking(hero))==4)hintDelay=isla::ScriptClock::cycles(1);
            else if(text.empty())explain(hero.pos,text);
        }
        if(watchHall&&room==L::HellHall&&hero.pos.x<900){
            watchHall=false;
            stowDelay=Clock::delay(60);
        }
        if(!stowDelay)return returning;
        if(!hero.path.empty()){hero.step(8,2);return true;}
        if(!--stowDelay)useGuide(room,hero,text);
        return true;
    }

    isla::ScriptRandom random;
    // Las partidas de hasta 0.62.96 guardaban una única semilla.
    std::optional<unsigned> legacySeed;
    WalkMap map;
    isla::RoomWalk movement;
    int blockedTicks=0;
    bool walking(const Actor& hero)const{return blockedTicks||movement.moving(hero);}
    void resetWalk(Actor& hero){
        movement={};blockedTicks=0;
        hero.path.clear();hero.walkFrame=-1;hero.pausedLayers=0;
        movement.trail.current=movement.trail.destination=walkTarget(map,hero.pos).area;
    }
    void walk(Actor& hero,Point p,int facing=-1){
        if(movement.trail.current<0)resetWalk(hero);
        auto finish=walkTarget(map,p,movement.trail.destination);
        // BE68 conserva el bit 2 si el actor ya está dando pasos. Cuando
        // no hay ruta, DOS espera un ciclo y termina sólo el tramo en curso.
        if(!hero.path.empty()&&movement.approach.phase>=3&&finish.point!=hero.pos){
            auto route=movement.trail;
            if(route.plan(map,hero.pos,finish).empty()){
                hero.path.resize(1);
                auto& trail=movement.trail;
                if(!trail.legs.empty())trail.legs.resize(1);
                trail.destination=trail.current;
                blockedTicks=isla::ScriptClock::cycles(1);
                return;
            }
        }
        movement.go(hero,map,p,facing);
        // B81C mantiene el indicador 8 un ciclo ante una zona sin ruta.
        // La orden de reposo llega en el segundo ciclo sin iniciar la marcha.
        blockedTicks=hero.path.empty()&&finish.point!=hero.pos?isla::ScriptClock::cycles(2):0;
        if(blockedTicks){
            movement.trail.current=movement.trail.destination=walkTarget(map,hero.pos).area;
            movement.trail.legs.clear();
        }
    }
    void stepWalk(Actor& hero){
        if(blockedTicks){
            if(!--blockedTicks){
                hero.tick=0;
                // BD0C conserva la orientación del objeto incluso sin ruta.
                if(movement.approach.arrival>=0)movement.approach.turnTicks=isla::ScriptClock::cycles(1);
            }
            return;
        }
        movement.step(hero,maze::scene,map);
    }
    std::vector<Hotspot> doors;
    // La identidad persiste aunque dos capas tengan el mismo nombre.
    enum DetailId { Brain=526, HeartWest=528, HeartEast=529, EyesWest=530, EyesEast=531,
        Face=532, Eyeball=534, HeadsWest=536, HeadsEast=537, EyesPile=539, Hands=541,
        NoseWest=543, NoseEast=544, MushroomWest=545, MushroomEast=546 };
    static bool sharedReaction(int id){
        switch(id){
        case Brain:case HeartWest:case HeartEast:case EyesWest:case EyesEast:case Face:
        case Eyeball:case HeadsWest:case HeadsEast:case EyesPile:case Hands:case NoseWest:case NoseEast:
            return true;
        default:return false;
        }
    }
    static bool mushroom(int id){return id==MushroomWest||id==MushroomEast;}
    struct Detail { Hotspot object; bool walkToCursor; };
    std::vector<Detail> details;
    int lastDetail=0,reactions=0;
    const Detail* detail(int id)const{
        for(auto& d:details)if(d.object.id==id)return &d;
        return nullptr;
    }
    // getDist (70A0) recibe la posición del objeto ajustada al suelo por AC42.
    static int scriptDistance(Point a,Point b){
        return std::max(std::abs(a.x-b.x),std::abs(a.y-b.y));
    }
    void inspect(const Detail& d,Verb order,Point from,Dialogue& text){
        int id=d.object.id;
        if(!d.walkToCursor&&scriptDistance(from,nearest(map,d.object.approach).point)>16){
            VillageVisit::say(text,"mazeTooFar");return;
        }
        if(order==Verb::Walk)return;
        if(order!=Verb::Look){
            VillageVisit::say(text,mushroom(id)?"mazeLeaveMushroom":"mazeLeaveDetail");return;
        }
        if(mushroom(id)){
            VillageVisit::say(text,id==MushroomWest?"mazeMushroomWest":"mazeMushroomEast");return;
        }
        // LS 210 responde igual después del cambio número 26.
        if(lastDetail!=id){
            lastDetail=id;
            reactions=std::min(26,reactions+1);
        }
        VillageVisit::say(text,"mazeReactions",0,reactions-1);
    }

    static bool here(L l){return l==L::Maze||l==L::Cliff;}
    static bool mobile(int id){return id>=507&&id<=510;}
    static int entranceSide(int id){
        if(id==507||id==509)return 0;
        if(id==508||id==510||id==538)return 1;
        return -1;
    }
    static bool crossing(int id){return id==905||id==906;}
    static auto& piece(int id){return maze::pieces.at(id-1);}
    static bool validPiece(int id,bool east){
        return id>0&&size_t(id)<=maze::pieces.size()&&piece(id).east==east;
    }
    int pick(int count){
        if(!legacySeed)return random(count);
        auto& seed=*legacySeed;
        seed=seed*1664525u+1013904223u;
        return (seed>>8)%count;
    }
    // Var[263] pertenece al banco global que se borra al inicializar el juego.
    static constexpr int initialGroup=0;
    static int chooseGroup(int previous,auto&& draw){
        int next;
        do{next=draw(3);}while(next==previous);
        return next;
    }
    static int choosePiece(int group,bool east,int previous,auto&& draw){
        std::vector<int> choices;
        for(int i=1;i<=int(maze::pieces.size());++i)
            if(piece(i).east==east&&piece(i).group==group)choices.push_back(i);
        // LS 200/201. El cambio de mitad repite el sorteo si sale la misma.
        int next;
        do{next=choices.at(draw(int(choices.size())));}while(next==previous);
        return next;
    }
    int roll(int group,bool east,int previous=0){
        return choosePiece(group,east,previous,[this](int count){return pick(count);});
    }
    // Sólo las cajas habilitadas y en contacto se comunican. Recalcular
    // el primer salto evita pasar por una rampa de la variante anterior.
    void connect(){
        int n=int(map.areas.size());
        std::vector<std::vector<int>> edges(n);
        for(int i=0;i<n;++i)if(!map.areas[i].blocked())
            for(int j=0;j<i;++j)if(!map.areas[j].blocked()&&
                isla::crossing(map.areas[i],map.areas[j],{},{},false)){
                edges[i].push_back(j);edges[j].push_back(i);
            }
        map.routes.assign(n,{});
        for(int i=0;i<n;++i){
            std::vector<int> via(n,-1),queue{i};
            via[i]=i;
            // 5D47–5DA5. A igual distancia se procesa antes la zona
            // de menor índice, incluso si se descubrió por otra rama.
            for(size_t begin=0;begin<queue.size();){
                const size_t end=queue.size();
                std::sort(queue.begin()+begin,queue.end());
                for(size_t k=begin;k<end;++k){
                    int a=queue[k];
                    for(int b:edges[a])if(via[b]<0){
                        via[b]=a==i?b:via[a];
                        queue.push_back(b);
                        map.routes[i].push_back({b,b,via[b]});
                    }
                }
                begin=end;
            }
        }
    }
    static Hotspot original(int id){
        for(auto& o:maze::scene.objects)if(o.id==id)return o;
        return {};
    }
    static bool opens29(int id){
        auto& areas=piece(id).areas;
        return std::find(areas.begin(),areas.end(),29)!=areas.end();
    }
    bool changed29()const{
        return map.areas.at(29).blocked()==(opens29(left)||opens29(right));
    }
    void rebuild(std::optional<bool> zone29={}){
        map=maze::scene.map;doors.clear();details.clear();
        for(int i=0;i<int(map.areas.size());++i)if(i>=4||i==2)map.areas[i].flags|=128;
        for(int id:{left,right}){
            for(int i:piece(id).areas)map.areas.at(i).flags&=~128;
            for(auto layer:piece(id).layers){
                if(!mobile(layer.id)&&!sharedReaction(layer.id)&&!mushroom(layer.id))continue;
                auto o=original(layer.id);
                o.approach.x+=layer.origin.x;o.approach.y+=layer.origin.y;
                o.origin=layer.origin;
                if(mobile(layer.id))doors.push_back(o);
                else details.push_back({o,layer.walkToCursor});
            }
        }
        if(zone29){
            if(*zone29)map.areas.at(29).flags&=~128;
            else map.areas.at(29).flags|=128;
        }
        doors.push_back(original(538));
        for(int id:{905,906}){
            auto o=original(id);o.name=U"paso";doors.push_back(o);
        }
        connect();
    }
    const Hotspot* door(int id)const{
        for(auto& o:doors)if(o.id==id)return &o;
        return nullptr;
    }
    bool visible(const Hotspot& o)const{return crossing(o.id)||int(o.approach.x>=320)==side;}
    Point destination(const Hotspot& o)const{
        Point p=o.approach;
        if(crossing(o.id))p.x=side?304:336;
        return scriptFloor(map,p).point;
    }
    // LS 208 mide la distancia al objeto antes de prolongar el paso
    // al otro lado de la pantalla para activar el desplazamiento de cámara.
    static bool withinExit(Point actor,Point object){
        return scriptDistance(actor,object)<8;
    }
    bool reachable(Point from,const Hotspot& o)const{
        if(!visible(o))return false;
        Point floor=scriptFloor(map,o.approach).point;
        if(!withinExit(floor,o.approach))return false;
        Point p=floor;
        if(crossing(o.id)){
            p=destination(o);
            // Una proyección lejana puede alcanzar el otro lado por otra planta.
            // La guía solo debe señalar un paso que tenga suelo en la unión.
            if(floor.x!=320)return false;
            if(int(p.x>320)==side||p.x==320||std::abs(p.y-o.approach.y)>14)return false;
        }
        if(from==p)return true;
        auto path=route(map,from,p);
        return !path.empty()&&path.back()==p;
    }
    template<class Emit>
    isla::ExitProbe probeExit(Point from,const Hotspot& exit,Direction initial,Emit emit)const{
        auto start=walkTarget(map,from);
        isla::ExitProbe actor{start.point,initial,start.area};
        actor.run(map,maze::scene,walkTarget(map,exit.approach),exit.facing,emit);
        return actor;
    }
    // LS 206 conserva en Bit[172] el lado de la última puerta sorteada.
    // Los pasos 905/906 no modifican ese bit.
    bool candidateEast=false;
    unsigned triedDoors=0,triedPassages=0;
    int nextStep(Point from)const{
        auto o=door(target);
        if(!o||crossing(target)||reachable(from,*o))return target;
        // La salida puede estar fuera del encuadre o quedar aislada
        // tras el cambio de suelo. F8 indica primero el paso disponible.
        auto passages=from.y<85?std::array{905,906}:std::array{906,905};
        for(int id:passages)
            if(auto passage=door(id);passage&&reachable(from,*passage))return id;
        return 0;
    }
    struct ProbeAttempt { int start,id,duration,delivery;bool accepted; };
    using ProbeTrace=std::vector<ProbeAttempt>;
    void guide(Point from,bool afterChange=false,bool resume=false,ProbeTrace* trace=nullptr,
               const Actor* entering=nullptr){
        bool firstProbe=!resume;
        turn={turn.first};
        bearingFixed=false;
        if(!resume){
            probeMarks.clear();probeAge=0;retry={};
            probeTicks=0;
            triedDoors=triedPassages=0;
        }
        // LS 206 vuelve a sortear sobre la lista completa. Cada repetición
        // consume un número, incluso si ya se descartó esa opción.
        auto search=[&](const auto& candidates,unsigned& seen){
            const unsigned all=(1u<<candidates.size())-1;
            while(seen!=all){
                // LS 203 puede gastar el siguiente sorteo antes del nuevo
                // intento de LS 206. Guardar qué opciones se han probado.
                if(pan&&probeTicks>=pan-1)return 0;
                // Guardar las opciones ya ensayadas antes del siguiente
                // sorteo. LS 208 volverá a consultar la posición del actor.
                if(!pan&&probeTicks&&!retry.at&&(entering||afterChange))
                    retry={probeAge+probeTicks,triedDoors,triedPassages,afterChange};
                const int index=pick(int(candidates.size()));
                const unsigned bit=1u<<index;
                seen|=bit;
                const int id=candidates[index];
                // 0129 salta a 0142. La entrada fija 538 sigue siendo candidata.
                if(!crossing(id))candidateEast=id==510||id==508||id==538;
                if(mobile(id)&&id==entry)continue;
                if(auto o=door(id)){
                    // LS 206 inicia LS 208 incluso cuando repite una puerta.
                    int start=probeTicks;
                    Point origin=from;
                    // LS 208 vuelve a leer la posición de Guybrush en cada
                    // intento mientras LS 204 lo aleja de la puerta 538.
                    if(entering&&start&&entry==538){
                        auto actor=*entering;
                        auto motion=movement;
                        for(int t=0;t<start&&motion.moving(actor);++t)motion.step(actor,maze::scene,map);
                        origin=actor.pos;
                    }
                    markProbe(start,probeFacing);
                    auto probe=probeExit(origin,*o,probeFacing,[&](const auto& frame){
                        probeTicks+=isla::ScriptClock::cycles(1);
                        markProbe(probeTicks,frame.facing);
                    });
                    // LS 203 libera su turno al cambiar la pieza. Desde el
                    // segundo intento LS 208 corre antes de LS 206 y entrega
                    // el resultado en el mismo ciclo. Al reanudar ya está libre.
                    int duration=probeTicks-start;
                    if(!afterChange||firstProbe)probeTicks+=isla::ScriptClock::cycles(1);
                    firstProbe=false;
                    probeFacing=probe.facing;
                    bool accepted=withinExit(probe.pos,o->approach);
                    if(trace)trace->push_back({start,id,duration,probeTicks,accepted});
                    if(accepted&&(entering||pan||afterChange||reachable(from,*o)))return id;
                }
            }
            return 0;
        };
        target=search(std::array{509,510,507,508,538},triedDoors);
        if(!target)target=search(std::array{905,906},triedPassages);
        if(retry.at>=probeAge+probeTicks)retry={};
        if(!target&&!pan)if(auto o=door(entry);o&&reachable(from,*o))target=entry;
        readingExit=target!=0;
        bearingTicks=readingExit?isla::ScriptClock::cycles(1):0;
    }
    void enter(Actor& hero,L& room,bool ownsGuide,ProbeTrace* trace=nullptr){
        interruptProbe();
        int previous=left?piece(left).group:initialGroup;
        turn={equipped};
        room=L::Maze;pan=returnEdge=0;lastDetail=0;
        watchHall=false;stowDelay=0;
        hintDelay=equipped&&!explained?firstHint:0;
        do{
            // EN 0052 vuelve a elegir entre los tres grupos.
            int g=chooseGroup(previous,[this](int count){return pick(count);});
            previous=g;left=roll(g,false);right=roll(g,true);
            rebuild();
        }while(doors.size()==3);
        // LS 204, 001B. El orden de entrada difiere del de la guía.
        constexpr std::array entrances{510,509,507,508,538};
        const Hotspot* start=nullptr;
        do{start=door(entrances[pick(5)]);}while(!start);
        entry=start->id;side=start->approach.x>=320;
        hero.pos=walkTarget(map,start->approach).point;
        hero.facing=Front;hero.path.clear();
        // LS 204, 00CA..00D4. El paseo comienza en la puerta fija.
        resetWalk(hero);
        if(entry==538)walk(hero,{585,53});
        // EN 007B..008D consulta el propietario del objeto 311.
        // Guardarlo en el inventario no detiene los guiones 206 y 207.
        if(ownsGuide)guide(hero.pos,false,false,trace,&hero);
        else{target=0;clearSearch();}
    }
    void back(Actor& hero,L& room){
        interruptProbe();
        room=L::HellHall;hintDelay=stowDelay=0;watchHall=equipped;hero.path.clear();hero.facing=Left;
        hero.pos=nearest(hall::scene.map,{940,101}).point;
        clearSearch();progress=target=entry=side=pan=returnEdge=0;
    }
    // La primera franja se desplaza en el mismo ciclo que panCameraTo.
    // LS 203 puede volver a ejecutarse al ciclo siguiente de la última franja.
    static constexpr int panTicks=isla::ScriptClock::cycles(40);
    int cameraLeft()const{
        int remaining=pan?8*((pan-1)/isla::ScriptClock::cycles(1)):0;
        return side?320-remaining:remaining;
    }
    bool beyondEdge(Point p)const{
        int edge=returnEdge?returnEdge:(side?336:304);
        return side?p.x<edge:p.x>edge;
    }
    void stepMaze(Actor& hero,int& pending){
        // 046C, 04AE, 04B3. LS 202 lee el paso anterior. La nueva
        // orden se aplica antes de mover al actor y desplazar la cámara.
        if(crossing(pending)&&beyondEdge(hero.pos)){
            pending=0;
            side=1-side;
            pan=panTicks;
            walk(hero,{side?336:304,hero.pos.y});
        }
        stepWalk(hero);
        if(!pan&&retry.at&&probeAge==retry.at){
            // Recuperar el estado anterior al sorteo de este ciclo. El
            // intento en curso no cambia de origen al recibir otra orden.
            auto next=retry;
            auto currentTurn=turn;
            interruptProbe(true);
            triedDoors=next.doors;
            triedPassages=next.passages;
            probeTicks=0;
            guide(hero.pos,next.afterChange,true,nullptr,&hero);
            turn=currentTurn;
        }
        if(crossing(pending)&&!walking(hero)&&!beyondEdge(hero.pos))pending=0;
    }
    bool searchedDuringPan=false;
    void advanceCamera(Actor& hero,ProbeTrace* trace=nullptr,bool ownsGuide=true){
        // LS 202, 005E y 0091. LS 209 arranca LS 206 al parar en la
        // otra mitad si la pista era un paso, antes de esperar a la cámara.
        if(ownsGuide&&!searchedDuringPan&&!walking(hero)&&!probeTicks&&crossing(target)){
            guide(hero.pos,false,false,trace);
            searchedDuringPan=true;
        }
        stepWalk(hero);
        if(pan>1){--pan;return;}
        if(walking(hero))return;
        // LS 203 espera tanto a la cámara como al actor antes de cambiar la pieza.
        int group=piece(left).group;
        replaceHalf(hero,side?roll(group,false,left):roll(group,true,right),trace,ownsGuide);
    }
    void replaceHalf(Actor& hero,int replacement,ProbeTrace* trace=nullptr,bool ownsGuide=true){
        pan=0;
        // LS 202 conserva en Local[0] la X alcanzada tras ajustar el destino al suelo.
        returnEdge=hero.pos.x==(side?336:304)?0:hero.pos.x;
        // LS 200/201 retiran la entrada y consultan Var[169] después de LS 213,
        // antes de dibujar otra pieza que podría reutilizar el mismo objeto.
        if(entranceSide(entry)==1-side)entry=0;
        if(lastDetail){
            auto d=detail(lastDetail);
            if(!d||int(d->object.origin.x>=320)!=side)lastDetail=0;
        }
        // LS 200 cierra 4..35. LS 201 cierra 36..60 y 2, pero las
        // piezas 15 y 16 pueden abrir la zona 29 sin cerrarla al salir.
        bool zone29=opens29(replacement)||(!side&&!map.areas.at(29).blocked());
        if(side)left=replacement;else right=replacement;
        rebuild(zone29);hero.pos=nearest(map,hero.pos).point;resetWalk(hero);
        if(!ownsGuide){target=0;clearSearch();searchedDuringPan=false;return;}
        // LS 200/201 conservan la pista de la mitad que queda en pantalla.
        auto exit=door(target);
        if(searchedDuringPan&&candidateEast==bool(side)){
            // El sorteo de pieza ya se consumió incluso si se interrumpe
            // el intento que sigue en marcha al terminar el desplazamiento.
            for(auto& mark:probeMarks){
                mark.random=random;
                mark.legacy=legacySeed.value_or(0);
            }
            if(!exit)guide(hero.pos,true,true,trace);
        }else if(searchedDuringPan||!exit||!visible(*exit)||crossing(target)){
            guide(hero.pos,true,false,trace);
        }
        // Si tampoco se puede volver por un paso, buscar una salida local.
        auto step=door(nextStep(hero.pos));
        if(!step||!reachable(hero.pos,*step))guide(hero.pos);
        searchedDuringPan=false;
    }
    void finish(Actor& hero,L& room,int id,Verb order,Dialogue& text,bool ownsGuide){
        if(room==L::Cliff){if(id==745)back(hero,room);return;}
        if(auto d=detail(id)){inspect(*d,order,hero.pos,text);return;}
        // OC 507/508 sólo definen Ir a. OC 509/510 añaden Mirar.
        // OC 538 usa la entrada comodín 255 para el paso al laberinto.
        if(order==Verb::Look&&(id==509||id==510||id==538)){
            VillageVisit::say(text,"mazeCave");return;
        }
        if(order!=Verb::Walk&&id!=538){refusal(text,order);return;}
        if(equipped&&!probeTicks&&target==id){
            if(++progress==6){
                room=L::Cliff;hintDelay=returnEdge=0;clearSearch();stowDelay=equipped?Clock::delay(60):0;hero.pos=nearest(cliff::scene.map,{110,96}).point;
                hero.facing=Right;target=entry=side=0;
            }else enter(hero,room,ownsGuide);
        }else if(id==entry)back(hero,room);
        else{progress=std::max(0,progress-1);enter(hero,room,ownsGuide);}
    }
    const Hotspot* hit(L l,Point p,bool gone=false)const{
        if(l==L::Cliff){
            // EN y LS 201. Bob sustituye a los tres puntos del barco.
            for(auto& o:cliff::scene.objects)
                if((o.id==745||(gone?o.id==923:o.id>=746&&o.id<=748))&&o.contains(p))return &o;
        }else{
            for(auto& o:doors)if(visible(o)&&o.contains(p))return &o;
            for(auto& d:details)if(d.object.contains(p))return &d.object;
        }
        return nullptr;
    }
    void click(Point p,L l,Actor& hero,int& pending,Verb& order,Actions& actions,bool secondary=false,
               bool gone=false,isla::RoomWalk* cliffWalk=nullptr){
        if(pan)return;
        if(l==L::Maze)p.x+=side*320;
        auto o=hit(l,p,gone);
        order=actions.selected;actions.selected=Verb::Walk;pending=0;
        if(l==L::Cliff){
            if(o&&o->id==923&&secondary)order=Verb::Talk;
            if(o&&o->id!=745&&order==Verb::Look)hero.path.clear();
            else if(cliffWalk){
                auto& map=cliff::scene.map;
                cliffWalk->go(hero,map,o?scriptFloor(map,o->approach).point:p,o?o->facing:-1);
            }else hero.walk(cliff::scene.map,o?o->approach:p);
            if(o)pending=o->id;
            return;
        }
        if(o&&crossing(o->id)){
            if(order!=Verb::Walk&&!secondary){resetWalk(hero);return;}
            order=Verb::Walk;
            pending=o->id;
            walk(hero,p);
            return;
        }
        if(o)if(auto d=detail(o->id)){
            if(secondary)order=Verb::Look;
            pending=o->id;
            // SC 2, 02BF–02D9. La clase 138 camina al cursor. Los demás
            // detalles usan walkActorToObject con orientación de llegada.
            walk(hero,d->walkToCursor?p:o->approach,d->walkToCursor?-1:o->facing);
            return;
        }
        if(o){
            if(!reachable(hero.pos,*o))return;
            p=destination(*o);pending=o->id;
        }else p.x=std::clamp(p.x,side?336:0,side?639:304);
        walk(hero,p);
    }
    // LS 207 observa al actor 11 tras tres ciclos de marcha a velocidad (8,2).
    // El destino es el punto de uso real, incluso en los pasos 905 y 906.
    std::array<Point,3> bearingPath(Point from,const Hotspot& exit)const{
        auto start=walkTarget(map,from);
        isla::AreaPath trail;
        trail.current=start.area;
        auto path=trail.plan(map,start.point,walkTarget(map,exit.approach));
        Actor actor{navigator,start.point,Front,std::move(path)};
        isla::WalkCycle walk;
        std::array<Point,3> positions;
        for(auto& pos:positions){
            for(int step=0;step<isla::ScriptClock::cycles(1);++step){
                walk.stepScaled(actor,[&]{
                    trail.advance(map,actor.pos,actor.path.size());
                    return maze::scene.actorScale(map.areas.at(trail.current),actor.pos.y);
                });
            }
            pos=actor.pos;
        }
        return positions;
    }
    int direction(Point from)const{
        auto o=door(target);
        if(!o)return 4;
        // LS 207, 0058–009C. Solo las cuatro cuevas móviles usan getDist.
        Point dest=destination(*o);
        if(mobile(target)&&scriptDistance(from,dest)<=25)
            return Back;
        // 009F–00AD. El actor 10 mira al 11 tras tres cesiones del guion.
        return facingProbe(walkTarget(map,from).point,bearingPath(from,*o).back());
    }
    static Direction facingProbe(Point from,Point probe){
        // faceActor compara la separación horizontal con la mitad del ancho (24).
        int dx=probe.x-from.x;
        if(std::abs(dx)<12)return probe.y<from.y?Back:Front;
        return dx<0?Left:Right;
    }
    // SC 137, 0065 y OC 312, 020E. La cabeza saluda a la derecha y
    // al negar el collar habla desde la abscisa del protagonista.
    static int speechCenter(Point feet,int camera,const Page& page){
        int x=feet.x-camera;
        if(page.voice==Voice::Player)return std::clamp(x,80,240);
        return x+(page.text==lines.at("nav0085").front()?15:0);
    }
    void drawPieces(Screen& s)const{
        for(int part:{left,right})for(auto layer:piece(part).layers)
            s.tile(maze::layers.at(layer.id).first,layer.origin,0);
    }
    void draw(Screen& s,L l,const Actor& hero,const Actions& actions,const Dialogue& text,int tick,bool gone,const CaveLighting& lights)const{
        bool cave=l==L::Maze;
        auto& r=cave?maze::scene:cliff::scene;
        auto& m=cave?map:r.map;
        s.camera=cave?cameraLeft():0;
        s.palette=r.colors;
        CaveLighting::Frame colorFrame(s,lights,cave);
        s.mask=r.mask;s.background(r.background,0);
        if(cave){
            drawPieces(s);
        }else if(gone){
            for(int id:{746,747,748}){
                auto& [pic,p]=cliff::layers.at(id);s.tile(pic,p,0);
            }
            Actor{sailor,{158,99},Right,{},tick,3}.render(s,0,255,false);
        }else for(int i:{908,911,914,917}){
            auto& [pic,origin]=cliff::layers.at(i+(tick/2)%3);s.tile(pic,origin,0);
        }
        const auto& area=m.areas.at(nearest(m,hero.pos).area);
        int scale=r.actorScale(area,hero.pos.y);
        int pose=guidePose(l,hero);
        // LS 202 conserva al actor quieto al desplazar la última franja.
        // LS 203 lo vuelve a dibujar al sustituir la mitad de la sala.
        auto time=guideTime(pose,hero);
        bool carried=false;
        if(cave&&pan&&s.camera==320*side&&!walking(hero)&&hero.facing==(side?Right:Left)&&
           equipped&&text.empty()&&time.frame>0){
            // Si cambia una capa de la cabeza se repinta el traje entero.
            auto previous=time;--previous.frame;
            carried=hero.sampleLayers(navigator,0,false,pose,0,{},true,time)==
                    hero.sampleLayers(navigator,0,false,pose,0,{},true,previous);
        }
        // De espaldas, la acción 5 conserva la celda 40 en lugar de la 9.
        int expression=cave&&equipped&&spoke&&!hero.pose&&hero.path.empty()&&text.empty()?5:0;
        hero.render(s,0,scale,area.depth,!text.empty(),equipped?&navigator:nullptr,
                    pose,expression,time,carried);
        if(pan)return;
        if(!text.empty()){
            if(text.current().voice==Voice::Player)s.actorSpeech(text.current().text,hero.pos,15);
            else s.fixedSpeech(text.current().text,speechCenter(hero.pos,s.camera,text.current()),hero.pos.y-30,6);
        }
        if(!text.blocksInput())
            actions.draw(s,hit(l,{actions.cursor.x+s.camera,actions.cursor.y},gone),{4,4,4,14,12});
    }
    void hint(Screen& s,Point from)const{
        int step=nextStep(from);
        auto o=door(step);
        if(!pan&&!searching()&&equipped&&o){
            int x=crossing(step)?(side?8:311):o->origin.x+o->size.x/2-s.camera;
            int y=crossing(step)?o->approach.y:o->origin.y+o->size.y/2;
            s.label(crossing(step)?(side?U"<":U">"):U"v",{x-2,y-4},14);
        }
    }
};
}
