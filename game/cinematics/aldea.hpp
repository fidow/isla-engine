#pragma once
#include "engine/animation/room_walk.hpp"
#include "engine/graphics/camera.hpp"
#include "game/cinematics/entrega.hpp"
#include <bitset>
#include <optional>
#include "game/objects/puerta.hpp"

namespace lookout::departure {
struct VillageVisit {
    using L=Location;
    enum Phase { Free, Approach, Intro, Choose, Trick, Reply, WaitGift, PassIdol, Thanks, Arrest, March, EnterHut, LockDoor, ReturnTool, WalkToRack, FaceRack, BackToHole, ClimbThrough, Escape, HermanTalk, Exchange, Departure, Welcome, Favor, Withdraw, ShowingGift, GivingGuide, ResumeHosts };
    GuideDelivery delivery;
    bool visitedHall=false;
    VillageFavor favor;
    bool hostsPresent()const{return phase!=GivingGuide&&accepted&&!guide&&favor.knows(VillageFavor::Promise);}
    int gesturing=-1,gestureTicks=0;
    static constexpr int cycle=isla::ScriptClock::cycles(1);
    // LS 213 da tiempo a LS 215 en paralelo. LS 216 lo reinicia al final.
    bool hostGestures()const{
        return hostsPresent()&&(!busy()||(phase==ResumeHosts&&!favor.knows(VillageFavor::Repeated)));
    }
    void leaveVillage(){
        gesturing=-1;
        gestureTicks=0;
        ambientLine=-1;
        ambientTicks=0;
    }
    template<class Draw> void idleGesture(Draw draw){
        if(gestureTicks>0&&--gestureTicks)return;
        // LS 215 inicia al actor 3. La espera se reanuda al pasar de cero.
        gesturing=gesturing<0?2:draw(3);
        gestureTicks=(2+draw(4))*30+3;
    }
    static int hostPose(int i,bool walking,bool talking){
        return walking?12-i*5:talking?14-i*5:i==2?5:13-i*5;
    }
    // LS 214. Las tres rutas dependen solo de la geometría del poblado.
    struct HostFrame {Point pos;Direction facing;};
    static const std::vector<HostFrame>& hostRoute(int index){
        static const auto routes=[]{
            std::array<std::vector<HostFrame>,3> paths;
            for(int i=0;i<3;++i){
                auto start=nearest(village::scene.map,{230-25*i,136}).point;
                Actor host{villagers,start,Front,{}};
                isla::RoomWalk walk;
                walk.reset(host,village::scene);
                walk.go(host,village::scene,{380-25*i,i?136+2*i:135});
                paths[i].push_back({start,host.facing});
                while(walk.moving(host)){
                    walk.step(host,village::scene);
                    paths[i].push_back({host.pos,host.facing});
                }
            }
            return paths;
        }();
        return routes[index];
    }
    static constexpr int hostStart=3;
    static int hostArrival(int index){return hostStart+int(hostRoute(index).size())-1;}
    HostFrame welcomeFrame(int index)const{
        return hostRoute(index)[std::clamp(clock,hostStart,hostArrival(index))-hostStart];
    }
    Point hostPosition(int index)const{
        int x=380-index*25;
        int y=index?136+index*2:135;
        if(phase==GivingGuide)return delivery.host(index).pos;
        if(phase==Welcome){
            return welcomeFrame(index).pos;
        }
        if(phase==Withdraw)return VillageHost::leaving(index,clock,false).pos;
        return {x,index==0&&favor.knows(VillageFavor::Promise)?140:y};
    }
    void welcome(Actor& hero,bool lost,isla::RoomWalk* entry=nullptr){
        if(!accepted||guide||favor.knows(VillageFavor::Promise))return;
        favor.shipLost=lost;begin(Welcome);
        if(!entry)hero.walk(village::scene.map,{437,136});
    }
    bool key=false,keyReturned=false,guide=false;
    int farewell=0;
    std::bitset<5> inspected;
    static constexpr int distant=963;
    static int hutIndex(int id){
        if(id==957)return 0;
        return id>=959&&id<=962?id-958:-1;
    }
    void inspectHut(int id,Verb order,Actor& hero,Dialogue& text){
        if(order!=Verb::Look&&order!=Verb::Walk)return;
        for(auto& o:village::scene.objects)if(o.id==id)hero.facing=Direction(o.facing);
        if(id==distant){
            say(text,"hutDistant");
            if(inspected.any())text.say(Voice::Player,lines.at("hutProbably").front(),0,0,distant);
            return;
        }
        int index=hutIndex(id);
        if(inspected.test(index))say(text,order==Verb::Walk?"hutKnown":"hutAgain");
        else{
            inspected.set(index);
            say(text,"hutEmpty"+std::to_string(inspected.count()));
        }
    }
    int doorTicks=0;
    bool reinforced()const{return encounters>=4&&!accepted;}
    static int doorFrame(int tick){return 964+(tick/isla::ScriptClock::delay(60))%2;}
    int hermanCamera=-1;
    bool herman()const{return accepted&&picker&&!key;}
    // LS 218 espera la cámara en 352 y no bloquea la elección de verbos.
    // WaitForMessage sigue activo un ciclo cuando el contador llega a cero.
    int ambientLine=-1,ambientTicks=0;
    void ambientHerman(int camera,bool interrupted){
        if(!herman()||busy()){ambientLine=-1;ambientTicks=0;return;}
        if(interrupted){ambientTicks=0;return;}
        if(ambientLine<0&&camera<192)return;
        if(ambientTicks>0&&--ambientTicks>0)return;
        const auto& pages=lines.at("villageHerman");
        ambientLine=(ambientLine+1)%int(pages.size());
        int span=Screen::fixedSpeechWidth(std::clamp(521-camera,80,240));
        int glyphs=Screen::speechCharacters(prologue::smallFont,pages[ambientLine],span);
        ambientTicks=isla::TextSpeed::ticks(glyphs)+cycle;
    }
    bool choosing()const{return phase==Choose||phase==HermanTalk||(phase==Favor&&favor.topic!=VillageFavor::Finished);}
    auto options()const{
        if(phase==Favor)return favor.options();
        auto choices=lines.at(phase==HermanTalk?"villageHermanChoices":"villageChoices");
        if(phase==Choose&&!canDistract())choices.pop_back();
        return choices;
    }
    void exchange(Dialogue& text){
        begin(Exchange);
        for(int i=0;i<5;++i)say(text,"villageExchange",i<3?7:0,i);
    }
    Phase phase=Free;
    int encounters=0,replies=0,clock=0;
    bool idol=false,accepted=false,warned=false,hutClosed=false;
    bool picked=false,west=false,skull=false,hole=false,picker=false,escaped=false;
    bool busy()const{return phase!=Free;}
    bool items()const{return skull||picker||idol||key||guide;}
    static bool here(L l){return l==L::Village||l==L::Hut;}
    static void say(Dialogue& text,const std::string& key,int who=0,int index=-1){
        const auto& pages=lines.at(key);
        for(int i=0;i<int(pages.size());++i)if(index<0||index==i)
            text.say(who?Voice::Other:Voice::Player,pages[i],who);
    }
    void begin(Phase next){
        if(next==GivingGuide||next==Favor)leaveVillage();
        phase=next;clock=0;
    }
    void intro(Dialogue& text){
        begin(Intro);
        encounters=std::min(encounters+1,6);
        static const char* speakers[]={"","540554455","5455","554","54","5","5"};
        auto key="villageIntro"+std::to_string(encounters);
        std::string_view actors=speakers[encounters];
        for(int i=0;i<int(lines.at(key).size());++i){
            if(encounters==1&&i==8)text.say(Voice::Other,U"",0,2*cycle);
            int who=i<int(actors.size())?actors[i]-'0':5;
            auto at=speechAt(L::Village,{405,138},who);
            text.sayWrapped(who?Voice::Other:Voice::Player,lines.at(key)[i],prologue::smallFont,
                            Screen::fixedSpeechWidth(at.x),who);
        }
    }
    // LS 202, 07DB–0890. El primer intento devuelve al menú. LS 207
    // se ejecuta en paralelo mientras el jugador elige otra respuesta.
    enum TrickStage { Distract, Warn, ComeBack, LastWord };
    TrickStage trick=Distract;
    int visitorTime=-1,gestureWait=0,questionTicks=0;
    bool visitorActive()const{return visitorTime>=0;}
    bool canDistract()const{return !(replies&8)||visitorActive();}
    static constexpr int appear=isla::ScriptClock::delay(120);
    static constexpr int atTree=appear+6*cycle;
    static constexpr int gestureStart=atTree+cycle+isla::ScriptClock::delay(240);
    static constexpr int gestureDuration=29*cycle;
    template<class Draw> void stepVisitor(Draw draw){
        if(!visitorActive()||phase==Thanks||(phase==March&&clock>=5*cycle))return;
        if(++visitorTime==gestureStart+gestureDuration)
            gestureWait=isla::ScriptClock::delay(200+draw(201));
        if(gestureWait&&visitorTime>=gestureStart+gestureDuration+gestureWait){
            visitorTime=gestureStart;
            gestureWait=0;
        }
    }
    // LS 207 y 208 ignoran las cajas y caminan al 100 %. SC 102 parte
    // hacia el oeste cuatro ciclos después de que empiece Guybrush.
    std::optional<Actor> visitor()const{
        if(visitorTime<appear)return {};
        Actor extra{villageMonkey,{590,136},Left,{}};
        auto walk=[&](Point goal,int elapsed){
            isla::WalkCycle path;
            extra.path={goal};
            for(int t=0;t<=elapsed;++t)for(int k=0;k<cycle;++k)path.step(extra);
        };
        if(phase==Thanks||(phase==March&&clock>=5*cycle)){
            extra.pos={540,143};
            if(phase==Thanks){
                if(clock>=9*cycle)return {};
                walk({610,138},clock/cycle);
            }else walk({0,140},clock/cycle-5);
        }else if(visitorTime<atTree)walk({540,143},(visitorTime-appear)/cycle);
        else{
            extra.pos={540,143};
            bool moving=visitorTime>=gestureStart&&!gestureWait;
            int start=moving?gestureStart:gestureWait?gestureStart+gestureDuration:atTree;
            extra.tick=((visitorTime-start)/cycle)*5;
            extra.pose=moving?6:3;
        }
        return extra;
    }
    // Las dos marchas de LS 202 están en la misma caja y no requieren
    // cálculo de ruta. En la vuelta, el primer paso a escala 255 mide 7.
    isla::WalkCycle distractionWalk;
    void approachStep(Actor& hero,Dialogue& text){
        if(!text.empty())return;
        switch(trick){
            case Distract:
                if(clock==2*cycle+1){
                    hero.path={{365,138}};
                    distractionWalk={};
                }
                if(clock>2*cycle)distractionWalk.step(hero);
                if(clock==8*cycle){
                    say(text,"villageReply0814",5);
                    say(text,"villageReply0824",5);
                    trick=Warn;
                }
                break;
            case Warn:
                hero.path={{405,138}};
                distractionWalk={};
                trick=ComeBack;clock=0;
                for(int t=0;t<cycle;++t)distractionWalk.step(hero);
                break;
            case ComeBack:
                distractionWalk.step(hero);
                if(clock==6*cycle){
                    hero.facing=Right;
                    say(text,"villageReply086A",5);
                    trick=LastWord;
                }
                break;
            case LastWord:
                visitorTime=gestureWait=0;
                begin(Choose);
                break;
        }
    }
    Direction hostFacing(int i)const{
        if(phase==Escape)return i==0?Right:i==1?escapeHost:Left;
        if(phase!=Trick||trick!=Distract||clock<2*cycle)return Left;
        return clock<3*cycle||clock>=7*cycle?Front:Right;
    }
    void choose(int i,Dialogue& text){
        if(phase==Favor){favor.choose(i,text);return;}
        if(phase==HermanTalk){
            if(i<0||i>1)return;
            say(text,"villageHermanChoices",0,i);
            if(i==0)exchange(text);else begin(Free);
            return;
        }
        if(phase!=Choose||i<0||i>3||(i==3&&!canDistract()))return;
        say(text,"villageChoices",0,i);
        bool repeated=replies&(1<<i);
        // El encierro no activa el bit 354. La oferta sí, incluso si
        // se solicitó tras repetir la broma sin elegir las opciones 1 o 2.
        bool asked=(replies&3)||(replies&16);
        replies|=1<<i;
        auto reply=[&](const char* id){say(text,std::string("villageReply")+id,5);};
        if(i==2){reply("0772");begin(Arrest);return;}
        if(i==0){
            reply(repeated?"06F3":"0658");
            if(!asked)reply("06B2");
        }
        if(i==1)reply(repeated?"0740":"0726");
        if(i==3){
            if(!repeated){trick=Distract;begin(Trick);return;}
            replies|=16;
            reply("07A0");
            if(!asked)reply("08B7");
        }
        reply(asked?"09AB":"08FE");
        reply("0A09");
        begin(Reply);
    }
    bool offering()const{return phase==WaitGift;}
    bool waitingGroup(Point p)const{
        if(!offering())return false;
        for(auto& obj:village::scene.objects)if(obj.id==972)return obj.contains(p);
        return false;
    }
    template<class Draw> void offer(int id,Dialogue& text,Draw pick){
        if(!offering()||!text.empty())return;
        if(id==738&&idol){
            idol=false;accepted=true;begin(PassIdol);
        }else if(id==860)say(text,"villageRejectGuide",5);
        else if(id==317)say(text,"villageRejectSkull",5);
        else if(id==497)say(text,"villageRejectMoney",5);
        else if(id==273||id==274||id==275||id==298||id==299)say(text,"villageRejectFruit",5);
        else if(id==721)say(text,"villageRejectFiber",5);
        else say(text,"villageReject",5,pick(7));
    }
    // LS 203. Tras la promesa solo el folleto de navegación inicia SC 101.
    int shownItem=0;
    bool openedAtOffer=false;
    void showGift(Actor& hero,int item,bool opened){
        shownItem=item;openedAtOffer=opened;
        hero.facing=Left;hero.pose=10;hero.tick=0;
        begin(ShowingGift);
    }
    void answerGift(int item,bool opened,Dialogue& text){
        if(item==277&&key){
            // LS 203, 0036–00A5. La puerta 156 decide si pueden quedarse la llave.
            if(opened){key=false;keyReturned=true;}
            say(text,opened?"villageTakeKey":"villageKeepKey",5);
        }else if(item==800){
            for(int i=0;i<3;++i)say(text,"villageRejectCompass",i==1?4:5,i);
        }else say(text,"villageRejectEnough",5);
    }
    // LF 27 LS 200. La interrupción termina antes de retirar la herramienta.
    bool returningTool()const{
        return phase==ReturnTool||phase==WalkToRack||phase==FaceRack;
    }
    void putBackTool(Actor& hero,Dialogue& text){
        text.clear();
        picker=false;
        hero.walk(hut::scene.map,hut::approach316);
        begin(BackToHole);
    }
    void enterHole(Actor& hero){
        hero.facing=Back;
        hero.pose=11;
        hero.tick=0;
        begin(ClimbThrough);
    }
    // SC 99 y LS 210. La salida cruza el fondo por fuera de las zonas de suelo.
    static constexpr Point waypoints[]={{310,102},{376,102},{439,106},{502,107},{545,112},{559,107}};
    static constexpr int pauseOutside=isla::ScriptClock::delay(60);
    static constexpr int panStart=isla::ScriptClock::delay(30),panEnd=264;
    int segment=0,escapeCamera=0;
    isla::WalkCycle escapeWalk;
    Direction escapeHost=Left;
    bool skipEscape=false;
    int escapeScale()const{return segment<4?38:75;}
    void escape(Actor& hero,L& room){
        hero.pose=hero.tick=0;
        if(escaped){leave(hero,room);return;}
        escaped=true;room=L::Village;west=false;
        hero.pos={299,102};hero.facing=Back;
        hero.path.clear();
        escapeWalk={};segment=escapeCamera=doorTicks=0;escapeHost=Left;skipEscape=false;
        begin(Escape);
    }
    void escapeStep(Actor& hero,L& room,Dialogue& text){
        if(skipEscape){hero.walkFrame=-1;text.clear();leave(hero,room);return;}
        // SC 99, 01E0. El segundo anfitrión se vuelve hacia el tercero
        // y mantiene la mirada incluso si acaba la última frase antes de salir.
        if(text.remainingPages()==2){
            if(text.current().duration<=cycle)escapeHost=Right;
            else if(text.current().duration<=2*cycle)escapeHost=Front;
        }else if(text.remainingPages()==1)escapeHost=Right;
        // LS 210 espera una pasada al llegar a (559,107) antes de parar SC 99.
        if(segment==int(std::size(waypoints))){
            if(clock>=cycle){text.clear();leave(hero,room);}
            return;
        }
        if(!segment&&clock<=cycle+pauseOutside)return;
        if(segment==1&&clock<=pauseOutside){
            if(clock==cycle)hero.facing=Front;
            return;
        }
        if(segment==1&&clock==pauseOutside+panStart+cycle*(panEnd/8))escapeDialogue(text);
        // LS 210 llega a 376 después del barrido. El texto sigue mientras camina.
        if(segment==1&&clock>=pauseOutside+panStart)
            isla::FollowCamera::pan(escapeCamera,panEnd,clock-pauseOutside-panStart);
        if(hero.path.empty()){
            hero.path={waypoints[segment]};
            escapeWalk={};
        }
        escapeWalk.step(hero,escapeScale());
        if(!hero.path.empty())return;
        ++segment;
        if(segment==1||segment==int(std::size(waypoints)))clock=0;
    }
    static void escapeDialogue(Dialogue& text){
        // Las dos primeras páginas forman una impresión. Cada AE 02 posterior
        // deja un ciclo sin texto. Antes de la última hay otras dos cesiones.
        for(int i=0;i<int(lines.at("villageEscape").size());++i){
            if(i>=2)text.say(Voice::Other,U"",-1,(i==7?3:1)*cycle);
            say(text,"villageEscape",i==2||i==4||i>=6?4:5,i);
        }
    }
    // SC 102. Tras cerrar 314 se ve desde fuera el cerrojo de cada captura.
    static constexpr int doorSpeech=12*cycle,doorExit=20*cycle;
    static HostFrame doorActor(int i,int elapsed){
        static const auto frames=[]{
            std::array<std::array<HostFrame,doorExit+1>,3> path{};
            for(int i=0;i<3;++i){
                Actor host{villagers,{i==0?206:i==1?159:230,138},i==1?Right:Left,{}};
                isla::RoomWalk walk;
                walk.reset(host,village::scene);
                walk.go(host,village::scene,{700,0});
                for(auto& step:path[i]){
                    step={host.pos,host.facing};
                    walk.step(host,village::scene);
                }
            }
            return path;
        }();
        return frames[i][std::min(doorExit,elapsed)];
    }
    isla::RoomWalk intoHut;
    int doorWalk=0;
    bool skipDoor=false;
    void putInHut(Actor& hero,L& l){
        l=L::Hut;hero.pos=nearest(hut::scene.map,{230,140}).point;
        hero.facing=Left;hero.pose=0;intoHut.reset(hero,hut::scene);begin(Free);
    }
    void leave(Actor& hero,L& room){
        begin(Free);room=L::North;hero.path.clear();west=false;
        hero.pos=nearest(north::scene.map,{126,64}).point;
        hero.facing=Front;
    }
    bool step(Actor& hero,L& l,Dialogue& text,int& pending,isla::RoomWalk* entry=nullptr){
        if(!here(l))return false;
        if(l==L::Village)ambientHerman(cameraFor(l,hero.pos.x),!text.empty());
        // OC 963. El giro de 246 entre las dos frases pasa por la izquierda.
        if(!text.empty()&&text.current().cue==distant){
            const auto& line=text.current();
            hero.facing=line.initial-line.duration<cycle?Left:Front;
        }
        if(questionTicks&&(!text.empty()||(phase!=WaitGift&&phase!=PassIdol)))questionTicks=0;
        if(questionTicks)--questionTicks;
        if(phase!=Trick||text.empty())++clock;
        if(l==L::Village&&reinforced())doorTicks=(doorTicks+1)%(2*isla::ScriptClock::delay(60));
        if(!busy()){
            if(l==L::Village){
                if(hero.pos.x<260)west=true;
                if(west&&hero.pos.x>268){
                    west=false;
                    if(picked&&!accepted){
                        pending=0;begin(Approach);
                        hero.walk(village::scene.map,{405,138});
                    }
                }
            }
            return busy();
        }
        if(entry){
            entry->step(hero,village::scene);
            if(phase==Welcome&&clock==hostStart)entry->go(hero,village::scene,{437,136});
        }
        switch(phase){
            case ShowingGift:
                if(clock==2*cycle){hero.pose=0;leaveVillage();}
                if(clock==4*cycle){
                    if(shownItem==860){
                        begin(GivingGuide);
                        delivery.start(hero,!visitedHall&&!favor.knows(VillageFavor::Entrance));
                    }else{
                        begin(Free);answerGift(shownItem,openedAtOffer,text);
                    }
                    shownItem=0;
                }
                break;
            case GivingGuide:
                if(delivery.step(hero,text)){guide=true;begin(Free);}
                break;
            case Welcome:
                if(!entry)hero.step(8,2);
                // LS 214 espera al portavoz. LS 213 cede dos veces antes de hablar.
                if(clock>=hostArrival(0)+6){
                    if(!entry)hero.facing=Left;
                    begin(Favor);favor.start(text,favor.shipLost);
                }
                break;
            case Favor:
                if(text.empty()&&favor.topic==VillageFavor::Finished)
                    begin(favor.knows(VillageFavor::Promise)?ResumeHosts:Withdraw);
                break;
            case ResumeHosts:
                if(clock>=(favor.knows(VillageFavor::Repeated)?2*cycle:isla::ScriptClock::delay(30)))begin(Free);
                break;
            case Withdraw:
                if(hostPosition(0).x<hero.pos.x)hero.facing=Left;
                if(hostPosition(1).x<160)begin(Free);
                break;
            case Approach:
                hero.step(8,2);
                if(hero.path.empty()){hero.facing=Right;intro(text);}
                break;
            case Intro:if(text.empty())begin(Choose);break;
            case Trick:approachStep(hero,text);break;
            case Reply:
                // LS 202 inicia LS 204 antes de que termine «¿Y bien?».
                if(text.empty()||(text.remainingPages()==1&&text.current().initial-text.current().duration>=2*cycle)){
                    questionTicks=text.empty()?0:text.current().duration;
                    text.clear();warned=false;begin(WaitGift);
                    if(questionTicks)clock=2*cycle;
                }
                break;
            case PassIdol:
                if(clock==3*cycle+isla::ScriptClock::delay(40)){
                    begin(Thanks);questionTicks=0;
                    for(int i=0;i<int(lines.at("villageThanks").size());++i)
                        say(text,"villageThanks",i>=4&&i<10?3:5,i);
                }
                break;
            case Thanks:
                if(clock>=9*cycle||text.empty())visitorTime=-1;
                if(text.empty())begin(Free);
                break;
            case WaitGift:
                if(clock>=isla::ScriptClock::delay(1200)&&!questionTicks&&text.empty()){
                    say(text,"villageWait",5);begin(Arrest);
                }
                break;
            case Arrest:
                if(text.empty()){
                    if(encounters==1)say(text,"villageArrest",5);
                    begin(March);
                }
                break;
            case March:
                if(!text.empty()){clock=0;break;}
                if(hero.pos.x>200&&hero.path.empty())hero.walk(village::scene.map,village::approach303);
                hero.step(8,2);
                if(hero.path.empty()||(visitorActive()&&clock>=16*cycle)){
                    visitorTime=-1;
                    hero.pos=walkTarget(hut::scene.map,hut::approach314).point;
                    hero.facing=Left;hero.tick=0;
                    intoHut.reset(hero,hut::scene);
                    doorWalk=0;skipDoor=false;begin(EnterHut);
                }
                break;
            case EnterHut:
                if(skipDoor){skipDoor=false;putInHut(hero,l);break;}
                if(clock<2*cycle)break;
                if(clock==2*cycle)intoHut.go(hero,hut::scene,{230,140});
                else intoHut.step(hero,hut::scene);
                if(!intoHut.moving(hero))begin(LockDoor);
                break;
            case LockDoor:
                if(clock==5*cycle&&encounters>4){putInHut(hero,l);break;}
                if(skipDoor){skipDoor=false;putInHut(hero,l);break;}
                if(clock==doorSpeech)say(text,"villageLocked",5);
                if(clock>doorSpeech&&text.empty()&&++doorWalk>=doorExit)putInHut(hero,l);
                break;
            case Exchange:
                if(text.empty()){
                    picker=false;key=true;farewell=521;begin(Departure);
                }
                break;
            case Departure:
                farewell+=4;
                if(farewell>=640)begin(Free);
                break;
            case ReturnTool:
                if(text.empty()){
                    hero.walk(hut::scene.map,hut::approach321);
                    begin(WalkToRack);
                }
                break;
            case WalkToRack:
                hero.step(8,2);
                if(hero.path.empty()){hero.facing=Back;begin(FaceRack);}
                break;
            case FaceRack:
                if(clock>=3)putBackTool(hero,text);
                break;
            case BackToHole:
                hero.step(8,2);
                if(hero.path.empty())enterHole(hero);
                break;
            case ClimbThrough:
                if(++hero.tick>=6)escape(hero,l);
                break;
            case Escape:
                escapeStep(hero,l,text);
                break;
            default:break;
        }
        return true;
    }
    const Hotspot* hit(L l,Point p)const{
        auto& room=l==L::Village?village::scene:hut::scene;
        // LS 217 descubre OC 310. OC 972 solo está activo durante la primera oferta.
        if(l==L::Village&&offering())
            for(auto& obj:room.objects)if(obj.id==972&&obj.contains(p))return &obj;
        if(l==L::Village&&hostsPresent())
            for(auto& obj:room.objects)if(obj.id==310&&obj.contains(p))return &obj;
        static const Hotspot guest{7,U"Herman Toothrot",{503,81},{37,62},{477,140},1};
        if(l==L::Village&&herman()&&guest.contains(p))return &guest;
        const Hotspot* fallback=nullptr;
        for(auto& o:room.objects){
            if(!o.contains(p))continue;
            int id=o.id;
            if(l==L::Village){
                if(id==309&&!picked)return &o;
                if(id==300||id==303||id==308||id==975||hutIndex(id)>=0||id==distant)fallback=&o;
            }else{
                if(id==317&&skull)continue;
                if(id==316&&!skull)continue;
                if(id==321&&(picker||key||keyReturned))continue;
                if(id==294||id==317)return &o;
                if(id>=313&&id<=321)fallback=&o;
            }
        }
        return fallback;
    }
    Verb prefer(int id,Verb current=Verb::Walk)const{
        if(id==7||id==310)return Verb::Talk;
        if(id==303||id==314)return doorAction(accepted&&!hutClosed);
        return islandVerb(id,current);
    }
    void interact(int id,Verb order,Actor& hero,L& l,Dialogue& text,GroveVisit& visit,bool lost=false){
        bool take=order==Verb::Take,look=order==Verb::Look;
        if(l==L::Village&&(hutIndex(id)>=0||id==distant))inspectHut(id,order,hero,text);
        else if(id==310&&hostsPresent()){
            hero.facing=Left;
            if(order==Verb::Give&&favor.knows(VillageFavor::Promise)){
                showGift(hero,860,false);
            }else if(look)say(text,"favorLook0042");
            else if(order==Verb::Talk||order==Verb::Give){begin(Favor);favor.start(text,lost);}
        }else if(id==7&&herman()){
            hero.facing=Right;
            if(order==Verb::Give)exchange(text);
            else if(look)say(text,"hermanMuttering");
            else if(order==Verb::Walk||order==Verb::Talk)begin(HermanTalk);
            else say(text,"hermanNo");
        }else if(id==308&&order==Verb::Walk)leave(hero,l);
        else if(id==309||id==975){
            if(look){
                if(id==309)say(text,"villageFruit");
                else say(text,"villageBowl",0,picked?1:0);
            }else if(take){
                if(id==975)say(text,"villageBowl",0,picked?3:2);
                if(!picked){picked=true;visit.extra=std::min(4,visit.extra+2);}
            }
        }else if(id==300){
            if(look||order==Verb::Open)say(text,"villageHead",0,look?0:1);
            else{say(text,"villageHead",0,2);say(text,"villageHead",0,3);}
        }else if(id==303||id==314){
            // OC 303 comparte la misma entrada para Empujar, Tirar y Usar.
            if(order==Verb::Use||(id==303&&(order==Verb::Push||order==Verb::Pull)))
                order=prefer(id);
            if(order==Verb::Open||order==Verb::Close){
                // LS 205, 0252–0261. Al aceptar el ídolo se abren ambas
                // caras y se quita la clase 6 que conduce a SC 25, 003A.
                if(accepted)hutClosed=order==Verb::Close;
                else if(order==Verb::Open)text.say(Voice::Player,replies::lines.at("lockedDoor").front());
                return;
            }
            if(order==Verb::Walk){
                if(!accepted||hutClosed)return;
                l=id==303?L::Hut:L::Village;
                west=l==L::Village;
                hero.path.clear();
                hero.pos=west?nearest(village::scene.map,village::approach303).point
                             :nearest(hut::scene.map,hut::approach314).point;
                hero.facing=west?Front:Left;
            }else say(text,"villageDoor",0,accepted?1:0);
        }
        else if(id==317){
            if(look)say(text,"hutSkull",0,0);
            else if(take||order==Verb::Pull)skull=true;
            else if(order==Verb::Push)say(text,"hutSkull",0,1);
        }else if(id==316){
            if(look)say(text,"hutBoard",0,hole?0:1);
            else if(order==Verb::Close||(order==Verb::Pull&&hole)){
                if(!hole)say(text,"hutBoard",0,3);
                hole=false;
            }else if(hole&&(order==Verb::Walk||order==Verb::Use)){
                // OC 316 comprueba el permiso para usar la puerta, incluso cerrada.
                if(accepted)say(text,"hutBoard",0,4);
                else if(picker){hero.facing=Front;say(text,"hutTooBig");begin(ReturnTool);}
                else enterHole(hero);
            }else if(order==Verb::Open||order==Verb::Push||order==Verb::Pull||order==Verb::Use||take){
                if(hole)say(text,"hutBoard",0,2);
                hole=true;
            }
        }else if(id==321){
            if(take)picker=true;
            else if(look)say(text,"hutPicker",0,4);
        }else if(id==313)say(text,"hutBones",0,look?(accepted?1:0):2);
        else if(id==320)say(text,"hutWindow",0,order==Verb::Open?1:order==Verb::Close?2:0);
        else if(id==315||id==318||id==319)say(text,"hutVines");
    }
    int cameraFor(L l,int heroX)const{
        // El diálogo y la marcha de Herman conservan la última franja de SC 94.
        if(l==L::Village&&phase>=HermanTalk&&phase<=Departure&&hermanCamera>=0)
            return hermanCamera;
        if(phase==LockDoor)return 0;
        if(phase==Escape)return escapeCamera;
        if(phase==GivingGuide&&delivery.stage<=GuideDelivery::Thanks)return delivery.camera;
        if(phase==Withdraw||(phase==Favor&&!favor.knows(VillageFavor::Promise)))return 240;
        if(phase==Welcome)return std::max(240,320-(clock/cycle)*8);
        // LS 202 pide 465. La última franja de ocho píxeles deja el centro en 464.
        if((phase>=Approach&&phase<=Arrest)||(phase==March&&heroX>=405))
            return isla::FollowCamera::initial(465,640);
        return l==L::Hut||west?0:std::clamp(heroX-160,0,320);
    }
    Point initialHost(int i)const{
        constexpr Point normal[]={{445,138},{468,136},{496,134}};
        constexpr Point back[]={{405,138},{445,138},{468,136}};
        return phase==Escape?back[i]:normal[i];
    }
    // EN 0000 fija la altura de todas las voces de la sala 25 en 14.
    // SC 7 repone el ancla normal en la choza y el centro fijo del retrato.
    Point speechAt(L l,Point hero,int who)const{
        if(phase==GivingGuide&&delivery.closeUp())return {160,8};
        if(phase==LockDoor)return {206,14};
        int x=hero.x;
        if(who==7)x=phase==Departure?farewell:521;
        else if(who>=3&&who<=5)x=(busy()&&phase<HermanTalk?initialHost(5-who):hostPosition(5-who)).x;
        return {std::clamp(x-cameraFor(l,hero.x),80,240),l==L::Village?14:std::max(1,hero.y-80)};
    }
    void draw(Screen& s,L l,const Actor& hero,const Actions& actions,const Dialogue& text,int tick,bool note,bool handing=false)const{
        // SC 102 sigue a Guybrush hasta que se cierra la puerta y vuelve al portavoz.
        if(phase==EnterHut||(phase==LockDoor&&clock<5*cycle))l=L::Hut;
        auto& room=l==L::Village?village::scene:hut::scene;
        bool escaping=phase==Escape;
        if(phase==GivingGuide&&delivery.closeUp()){
            drawNavigatorPortrait(s,delivery.gaze,delivery.smiling());
            if(!text.empty())s.fixedSpeech(text.current().text,160,8,12);
            return;
        }
        if(l!=L::Village||busy())s.camera=cameraFor(l,hero.pos.x);
        s.palette=room.colors;s.mask=room.mask;s.background(room.background,0);
        auto tile=[&](int id){
            auto& [pic,origin]=(l==L::Village?village::layers:hut::layers).at(id);
            s.tile(pic,origin,0);
        };
        if(phase==LockDoor&&l==L::Village){
            tile(303+encounters);
            for(int i=0;i<3;++i){
                auto frame=doorActor(i,doorWalk);
                bool talking=i==0&&!text.empty();
                int pose=doorWalk?12-5*i:talking?14:13-5*i;
                Actor{villagers,frame.pos,frame.facing,{},tick,pose}.render(s,0,255,false);
            }
            if(!text.empty())s.fixedSpeech(text.current().text,206,14,12);
            return;
        }
        if(l==L::Village){
            if(picked)tile(309);
            if(accepted&&!hutClosed&&(!busy()||phase==Welcome||phase==Favor||phase==Withdraw||phase==ShowingGift||phase==GivingGuide||phase==ResumeHosts))tile(303);
            else if(!accepted&&encounters&&(!busy()||escaping)){
                tile(303+std::min(4,encounters));
                if(reinforced())tile(doorFrame(doorTicks));
            }
        }else{
            if(phase==EnterHut||(accepted&&!hutClosed))tile(314);
            if(note)tile(294);
            if(skull)tile(317);
            if(hole)tile(316);
            if(picker||key||keyReturned)tile(321);
        }
        int who=text.empty()?(questionTicks?5:-1):text.current().pose;
        int ink=who==5?12:who==4?7:who==3||who==7?14:15;
        if(l==L::Village&&((phase==Welcome&&clock>=hostStart)||phase==Favor||phase==Withdraw||phase==ShowingGift||phase==GivingGuide||phase==ResumeHosts||(!busy()&&(hostsPresent()||(guide&&!text.empty()&&who>=3&&who<=5))))){
            for(int i=0;i<3;++i){
                Point p=hostPosition(i);
                bool walking=(phase==Welcome&&clock<hostArrival(i))||phase==Withdraw||(phase==GivingGuide&&delivery.moving());
                bool talking=who==5-i||(hostGestures()&&gesturing==i);
                int pose=hostPose(i,walking,talking);
                auto facing=phase==Welcome?welcomeFrame(i).facing:
                    phase==Withdraw?VillageHost::leaving(i,clock,false).facing:
                    phase==GivingGuide&&delivery.moving()?delivery.host(i).facing:Right;
                Actor{villagers,p,facing,{},tick,pose}.render(s,0,255,false);
            }
        }
        if(l==L::Village&&(herman()||phase==Departure)){
            Point p{phase==Departure?farewell:521,140};
            static constexpr int gestures[]={8,9,6,7,9,6};
            int line=std::max(0,ambientLine);
            Actor guest{castaway,p,phase==Departure?Right:Left,{},tick,phase==Departure?2:gestures[line]};
            guest.render(s,0,255,false,who==7);
            if(!handing&&!busy()&&text.empty()&&s.camera>=192&&ambientTicks>cycle)
                s.fixedSpeech(lines.at("villageHerman")[line],s.actorSpeechCenter(p),14,14);
        }
        if(l==L::Village&&busy()&&phase<HermanTalk){
            for(int i=0;i<3;++i){
                Point p=initialHost(i);
                int pose=13-i*5;
                if(phase==March&&text.empty()){
                    p.x-=std::max(0,405-hero.pos.x);
                    --pose;
                }
                if(who==5-i)++pose;
                if(phase==PassIdol&&!i&&clock<3*cycle)pose=22;
                Actor{villagers,p,hostFacing(i),{},tick,pose}.render(s,0,255,false);
            }
        }
        int scale=escaping?escapeScale():room.actorScale(room.map.areas.at(nearest(room.map,hero.pos).area),hero.pos.y);
        if(phase==GivingGuide&&delivery.showingHead())
            hero.render(s,0,scale,false,who==0,&navigator,18);
        else if(phase==PassIdol&&clock<2*cycle)
            hero.render(s,0,scale,false,false,nullptr,10);
        else hero.render(s,0,scale,false,who==0);
        if(l==L::Village)if(auto extra=visitor())extra->render(s,0,255,false);
        if(questionTicks&&text.empty()){
            auto at=speechAt(l,hero.pos,5);
            s.fixedSpeech(lines.at("villageReply0A09").front(),at.x,at.y,12);
        }
        if(choosing()&&text.empty()){
            for(auto& c:layoutChoices(s,options())){
                int y=c.y;
                s.label(std::u32string(1,char32_t('1'+c.index)),{1,y},14);
                for(auto& row:c.rows){s.label(row,{12,y},c.contains(actions.cursor.y)?14:11);y+=9;}
            }
        }else if(!text.empty()){
            auto at=speechAt(l,hero.pos,who);
            if(!text.current().text.empty())s.fixedSpeech(text.current().text,at.x,at.y,ink);
        }
        else if(offering()||(!handing&&!busy())){
            auto o=hit(l,{actions.cursor.x+s.camera,actions.cursor.y});
            if(o&&o->id==294&&note)o=nullptr;
            if(o&&o->id==316&&hole){auto copy=*o;copy.name=U"agujero";actions.draw(s,&copy);}
            else actions.draw(s,o);
        }
    }
};
}
