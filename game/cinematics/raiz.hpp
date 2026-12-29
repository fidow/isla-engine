#pragma once
#include "game/cinematics/aldea.hpp"
#include "game/cinematics/cartelas.hpp"
#include "engine/core/random.hpp"
#include "engine/core/script_clock.hpp"
#include "engine/graphics/actor_order.hpp"

namespace lookout::departure {
// Sala 70, LS 202. EN llama a LS 201 y éste a LS 204. Ni ellos ni
// OC 923 arrancan este bucle en los guiones disponibles.
struct BobIdle {
    static constexpr int rest=isla::ScriptClock::delay(180),drop=isla::ScriptClock::cycles(9);
    static Actor bob(int frame,Direction facing=Right){
        return {sailor,{158,99},facing,{},frame<0?0:frame*5,frame<0?3:7};
    }
    static void draw(Screen& s,int elapsed){
        int elapsedDrop=elapsed%(rest+drop)-rest;
        bob(elapsedDrop<0?-1:elapsedDrop/isla::ScriptClock::cycles(1)).render(s,0,255,false);
    }
};

// SC 167, 103, 168 y diálogo LS 204. La raíz y la botella comparten el objeto 783.
struct RootReturn {
    using L=Location;
    enum Phase { Free, WalkTitle, Meet, Deliver, Brew, Monkey, Answer, Collect, Leave,
                 RowTitle, ApproachBob, Greeting, Bargain, Promise, Wedding, Farewell, Reaction, Gather, Welcome, CrewMenu, CallHerman, NeedShip, ExplainShip, Rescue, Depart, PartFour, Arrival };
    Phase phase=Free;
    bool bottle=false,learned=false,withHerman=false;
    bool askedShip=false,askedRescue=false,askedGuide=false;
    bool weather=false,warned=false,head=false,marriage=false,church=false,alone=false;
    int tick=0,protests=0;
    int menuWait=0,groupWait=0;
    bool protestPending=false,threat=false;
    bool active()const{return phase!=Free;}
    void start(Phase p){phase=p;tick=0;}
    void title(bool returning,Dialogue& d){
        d.clear();
        start(returning?RowTitle:WalkTitle);
    }
    void villageEntry(Actor& h,L& room){
        room=L::Village;h.pos={506,133};h.path={{446,134}};h.facing=Left;start(Meet);
    }
    void complete(Actor& h,L& room){
        room=L::Village;h.pos=nearest(village::scene.map,{512,143}).point;
        h.path.clear();h.facing=Left;h.pose=0;bottle=true;start(Free);
    }
    // LS 204. La acción 7 del traje 54 tiene nueve fotogramas y vuelve a la postura 3.
    enum Gesture { Still, DropHead, DropAfterFive, ReadChoice, RaiseBottle, LowerBottle,
                   GroupChoice, GroupPause, FirstCall, TurnAway, InviteBob };
    using Clock=isla::ScriptClock;
    static constexpr int afterChoice=Clock::cycles(2);
    static constexpr int raise=Clock::cycles(11),hold=Clock::delay(60),lower=Clock::cycles(6);
    // LS 204. Desde el giro de 0B38, tras la marcha a (92,98).
    static constexpr int shrink=135,burst=168,vanish=177,reactionEnd=228;
    struct Pose {int action,age;};
    Pose bottlePose(const Dialogue& d)const{
        if(phase==Reaction&&tick<reactionEnd){
            if(tick>=210)return {11,tick-210};
            if(tick>=vanish)return {8,tick-vanish};
            if(tick>=111)return {10,tick-111};
            if(tick>=81)return {9,tick-81};
            if(tick>=57)return {8,tick-57};
            if(tick>=39)return {7,tick-39};
            if(tick>=6)return {6,tick-6};
        }
        if(threat&&!d.empty()){
            const auto& p=d.current();
            if(p.cue==RaiseBottle)return {6,raise-p.duration};
            if(p.cue==LowerBottle&&p.duration<=lower)return {11,lower-p.duration};
            if(p.cue!=ReadChoice)return {6,raise};
        }
        return {};
    }
    // La última escala es cero. Al restaurar la escala se ve la acción 10.
    int bobScale()const{
        if(phase!=Reaction)return 255;
        if(tick>=vanish)return -1;
        if(tick<shrink||tick>=burst)return 255;
        return 250-25*((tick-shrink)/Clock::cycles(1));
    }
    Pose bobPose()const{
        if(tick>=burst)return {10,tick-burst};
        if(tick>=93)return {8,tick-93};
        return {3,tick};
    }
    static int headFrame(const Dialogue& d){
        if(d.empty()||d.current().pose!=6||!d.current().cue)return -1;
        auto& p=d.current();
        int frame=p.initial-p.duration;
        if(p.cue==DropAfterFive)frame-=isla::ScriptClock::cycles(5);
        return frame>=0&&frame<BobIdle::drop?frame/isla::ScriptClock::cycles(1):-1;
    }
    static void ghost(Dialogue& d,const char* key,bool ego=false,Gesture gesture=Still){
        for(auto& text:lines.at(std::string("returnGhost")+key)){
            int center=ego?(std::string_view(key)=="0BD1"?92:atBob.x):158;
            d.sayWrapped(ego?Voice::Player:Voice::Other,text,prologue::smallFont,
                         Screen::fixedSpeechWidth(center),ego?0:6,0,gesture);
            gesture=Still;
        }
    }
    static void dropHead(Dialogue& d){d.say(Voice::Other,U"",6,BobIdle::drop,DropHead);}
    void native(Dialogue& d,const char* key,int actor=5)const{
        bool returning=phase==Collect;
        int center=actor?(returning?156:128)-(5-actor)*30:(returning?192:160);
        page(d,std::string("returnRoot")+key,actor,Screen::fixedSpeechWidth(center));
    }
    void greetBob(Actor& h,Dialogue& d){
        h.facing=Right;
        ghost(d,"0024",false,DropHead);start(Greeting);
    }
    static constexpr Point atBob{118,99};
    void cliffEntry(Actor& h,L& room,Dialogue& d,bool walk=false){
        room=L::Cliff;h.pos=atBob;h.path.clear();h.facing=Right;
        if(learned){resumeCrew(h);return;}
        if(!walk){greetBob(h,d);return;}
        // SC 168 se dirige a (110,96). Dos ciclos después LS 204 sustituye
        // esa meta por una posición a cuarenta píxeles de Bob.
        h.pos=RescueWalk::exit();
        rescue.player.reset(h,cliff::scene);
        rescue.player.go(h,cliff::scene,{110,96});
        start(ApproachBob);
    }
    void resumeCrew(Actor& h){
        h.pos={withHerman?87:124,98};h.facing=withHerman?Left:Front;
        h.path.clear();rescue.bob.pose=head?3:6;start(Gather);
    }
    std::vector<std::string> topics()const{
        std::vector<std::string> ids;
        switch(phase){
        case Monkey:return {"025B","0299","02D9","0330"};
        case Greeting:
            if(!weather)ids.push_back("0076");
            ids.push_back("00BD");ids.push_back("0125");
            if((weather||warned)&&!head)ids.push_back("017F");
            break;
        case Bargain:return {"0348","039C"};
        case Promise:return {"0549","0595","05E1"};
        case CallHerman:if(!rescue.called)ids.push_back("018C");break;
        case NeedShip:
            ids.push_back("0227");
            if(!askedGuide)ids.push_back("028A");
            break;
        case ExplainShip:return {"0326","036A","03C1","042D"};
        case Rescue:
            if(!askedShip)ids.push_back("04FC");
            else if(!askedRescue)ids.push_back("0547");
            ids.push_back("05AE");
            if(!askedGuide)ids.push_back("0608");
            break;
        case CrewMenu:
            ids.push_back("00D4");
            if(!askedHead)ids.push_back("012F");
            if(!protests&&!askedBob)ids.push_back("019C");
            break;
        case Wedding:
            if(!church){
                if(!marriage)ids.push_back("06D9");
                ids.push_back("0715");
            }
            else {ids.push_back("075C");ids.push_back("07B8");}
            if(!alone)ids.push_back("0825");
            break;
        default:break;
        }
        return ids;
    }
    std::vector<std::u32string> options()const{
        std::vector<std::u32string> result;
        for(auto& id:topics())result.push_back(lines.at((phase==Monkey?"returnRoot":phase==CrewMenu?"crew":phase>=CallHerman?"rescue":"returnGhost")+id).front());
        return result;
    }
    void choose(int i,Dialogue& d){
        auto ids=topics();
        if((!d.empty()&&!chatter())||i<0||i>=int(ids.size()))return;
        auto& id=ids[i];
        if(chatter()){d.clear();exchange=-1;}
        auto line=options()[i];
        if(phase>=Greeting&&phase<=Wedding){
            // SC 14, 00F7–0105. Durante la lectura y las dos cesiones
            // siguientes LS 204 sigue esperando el verbo en Var[193].
            int letters=Screen::speechCharacters(prologue::smallFont,line,Screen::fixedSpeechWidth(atBob.x));
            int duration=isla::TextSpeed::ticks(letters)+afterChoice;
            d.say(Voice::Player,std::move(line),0,duration,ReadChoice);
            threat=id=="00BD";
            protestPending=id=="039C";
        }else if(phase==ExplainShip){
            // LS 205, 0312 y 0485. El bit 118 silencia la elección. Al
            // dar el motivo del naufragio siempre se lee el verbo 123.
            pauseGroup(d,1);
            cliffPage(d,"rescue042D",0);
        }else{
            int center=phase==Monkey?192:withHerman?87:124;
            d.sayWrapped(Voice::Player,std::move(line),prologue::smallFont,Screen::fixedSpeechWidth(center),
                         0,0,phase==Monkey?Still:GroupChoice);
            // SC 14, 00FE y 0100–0105. Espera del texto, dos cesiones y
            // lectura de Var[193] por el guion anterior en el ciclo siguiente.
            if(phase!=Monkey)pauseGroup(d,4,GroupChoice);
        }
        if(phase>=CallHerman&&phase<=Rescue){rescueReply(d,id);return;}
        if(phase==CrewMenu){crewReply(d,id);return;}
        if(phase==Monkey){start(Answer);return;}
        if(id=="0076"){weather=true;ghost(d,"01E7",false,DropAfterFive);}
        if(id=="017F"){head=true;ghost(d,"0308");dropHead(d);}
        if(id=="00BD"){
            d.say(Voice::Player,U"",0,raise,RaiseBottle);
            if(!warned){ghost(d,"024C",false,DropHead);ghost(d,"026E");}
            else ghost(d,"02B0");
            d.say(Voice::Player,U"",0,hold+lower,LowerBottle);
            warned=true;start(Bargain);
        }
        if(id=="039C")++protests;
        if(id=="0125"||id=="0348"||id=="0549"){
            if(warned&&id!="0549"){ghost(d,"0506");start(Promise);}
            else {
                if(id=="0549")ghost(d,"0644");
                ghost(d,"069C");start(Wedding);
            }
        }
        if(id=="0595"||id=="05E1"){ghost(d,id=="0595"?"0659":"068B");start(Greeting);}
        if(id=="06D9"){marriage=true;ghost(d,"0878");ghost(d,"08B8",true);}
        if(id=="0715"){
            church=true;ghost(d,"08F0",false,DropHead);
            if(!marriage){ghost(d,"094B");ghost(d,"097B",true);}
            ghost(d,"0993",true);
        }
        if(id=="0825"){alone=true;ghost(d,"09C5");dropHead(d);ghost(d,"0A38");}
        if(id=="075C"||id=="07B8"){
            if(id=="07B8"){ghost(d,"0AA5");ghost(d,"0AF8",true);}
            ghost(d,"0A6C",true);ghost(d,"0B11");start(Farewell);
        }
    }
    // LS 206 y 208 comparten la pantalla. LS 209 interrumpe el saludo al elegir.
    bool askedHead=false,askedBob=false,invited=false,inviting=false;
    int exchange=-1;
    bool chatter()const{return phase==CrewMenu&&exchange>=0;}
    static void page(Dialogue& d,const std::string& key,int actor,int span=0){
        for(auto& text:lines.at(key)){
            auto voice=actor?Voice::Other:Voice::Player;
            if(span>0)d.sayWrapped(voice,text,prologue::smallFont,span,actor);
            else d.say(voice,text,actor);
        }
    }
    static void pauseGroup(Dialogue& d,int cycles,Gesture cue=GroupPause){
        d.say(Voice::Other,U"",0,Clock::cycles(cycles),cue);
    }
    // El reloj de la frase se agota después del planificador. Un nuevo
    // print espera hasta el siguiente ciclo, las páginas de un print no.
    void cliffPage(Dialogue& d,const std::string& key,int actor,int wait=1,Gesture cue=Still)const{
        int x=actor==6?158:actor==7?rescue.herman.pos.x:actor==5?94:actor?80:withHerman?87:124;
        for(auto& text:lines.at(key)){
            d.sayWrapped(actor?Voice::Other:Voice::Player,text,prologue::smallFont,
                         Screen::fixedSpeechWidth(std::clamp(x,80,240)),actor,0,cue);
        }
        if(wait)pauseGroup(d,wait);
    }
    // Sala 70, LS 205 y 207. Las opciones se identifican por su texto original.
    void rescueReply(Dialogue& d,const std::string& id){
        if(id=="018C"){rescue.called=true;return;}
        // LS 205, 04E3–04E8. La primera oferta se consume al mostrarla,
        // incluso si se responde preguntando por la cabeza.
        if(phase==Rescue)askedShip=true;
        if(id=="028A"||id=="0608"){
            askedGuide=true;cliffPage(d,"rescue0756",7);return;
        }
        if(id=="0227"){cliffPage(d,"rescue02E9",7);start(ExplainShip);return;}
        if(phase==ExplainShip){
            cliffPage(d,"rescue0495",7);cliffPage(d,"rescue049E",7);start(Rescue);return;
        }
        if(id=="04FC"){cliffPage(d,"rescue0669",7);return;}
        if(id=="0547"){
            askedRescue=true;cliffPage(d,"rescue0684",7);cliffPage(d,"rescue06C3",7);return;
        }
        if(id=="05AE"){
            cliffPage(d,"rescue06F1",7);cliffPage(d,"rescue072F",0);cliffPage(d,"rescue0783",7);
            invited=!protests;start(Depart);
        }
    }
    void greet(Dialogue& d){
        static constexpr const char* keys[]={"0005","0013","0024","0036","005D","009F","00C1","0176","01D1","0235","027A"};
        static constexpr int actors[]={4,8,6,4,6,4,6,4,6,5,6};
        if(exchange==11){exchange=-1;return;}
        if(exchange==10)invited=true;
        cliffPage(d,std::string("friends")+keys[exchange],actors[exchange]);
        ++exchange;
    }
    void crewReply(Dialogue& d,const std::string& id){
        auto say=[&](const char* key,int actor){cliffPage(d,std::string("crew")+key,actor);};
        if(id=="00D4"){
            say("0207",5);say("0219",4);say("03B9",5);
            start(Depart);
        }else if(id=="012F"){
            askedHead=true;say("025A",5);say("0265",0);say("02AA",5);say("02B5",0);
        }else{
            askedBob=true;say("02E1",0);
            if(askedHead)say("030A",5);
            else {say("034D",4);cliffPage(d,"crew0395",6,1,InviteBob);inviting=true;}
        }
    }
    void land(Actor& h,L& room,Dialogue& d){
        h.pos={80,121};h.path.clear();h.pose=0;h.facing=Left;
        room=L::ReturnDock;start(Arrival);
        page(d,"dockReturn005C",0,Screen::fixedSpeechWidth(80));
        page(d,withHerman?"dockReturn00A7":"dockReturn00FB",0,Screen::fixedSpeechWidth(80));
    }
    // LS 205 y 207, sala 70. La marcha sigue mientras Herman llama a Bob
    // y durante la única opción que permite pedirle que espere.
    static void cycle(isla::RoomWalk& walk,Actor& a){
        for(int i=0;i<Clock::cycles(1)&&walk.moving(a);++i)walk.step(a,cliff::scene);
    }
    struct RescueWalk {
        Actor herman{castaway,{6,122},Front};
        Actor bob{sailor,{158,99},Left};
        isla::RoomWalk approach,player;
        isla::WalkCycle follow;
        Point callFrom{};
        bool visible=false,called=false,automatic=false,received=false,turned=false;
        bool firstQuestion=false;
        int bobWait=0;
        static Point exit(){return nearest(cliff::scene.map,{2,122}).point;}
        void arrive(bool alone){
            visible=true;
            herman.pos=exit();herman.facing=Front;
            approach.reset(herman,cliff::scene);
            if(alone)approach.go(herman,cliff::scene,{57,98});
            else approach.go(herman,cliff::scene,{118,94},Right);
        }
        // LS 201 da a Bob las clases 150 y 148. En LS 205 aún camina
        // directamente hasta la posición de 745, sin proyectarla en BX.
        void sendBob(){
            Point door{2,122};
            if(bob.pos!=door)bob.path={door};
            follow.redirect(bob,Left,bob.path.empty());
            bob.pose=0;
        }
        void turnBack(){
            approach.go(herman,cliff::scene,{15,116});
            sendBob();
        }
        void leave(bool alone){
            approach.go(herman,cliff::scene,exit(),Left);
            if(!alone)sendBob();
        }
        void move(Actor& h){
            cycle(approach,herman);
            cycle(player,h);
            for(int i=0;i<Clock::cycles(1)&&(!bob.path.empty()||follow.turnTicks);++i)
                follow.stepTo(bob,[]{return 255;},{8,2},[]{return 0;});
        }
        // LS 205, 01CE–020C. Una respuesta abreviada puede interrumpir
        // la marcha antes de que los dos hayan pasado a Guybrush.
        bool answer(Actor& h){
            if(!received){received=true;return false;}
            if(!turned){
                if(herman.pos.x<98){h.facing=Left;turned=true;}
                return false;
            }
            if(!bobWait){
                if(std::max(std::abs(h.pos.x-herman.pos.x),std::abs(h.pos.y-herman.pos.y))<30)return false;
                approach.reset(herman,cliff::scene);
                approach.go(herman,cliff::scene,herman.pos,Right);
                if(!bob.path.empty()){bobWait=10;return false;}
            }else if(--bobWait)return false;
            bob.path.clear();follow.redirect(bob,Right,true);
            return true;
        }
    } rescue;
    void callHerman(Actor& h,Dialogue& d){
        if(rescue.called&&d.empty()){
            if(rescue.answer(h))start(Rescue);
        }else if(!rescue.automatic&&!rescue.approach.moving(rescue.herman)){
            // LS 207 arranca sin esperar al verbo. Si SC 14 aún está
            // leyendo la opción, la llamada automática reemplaza su frase.
            rescue.automatic=rescue.called=true;
            d.clear();cliffPage(d,"rescueCall000B",0,2);
        }
        rescue.move(h);
    }
    // LS 206. Las tres marchas de entrada se solapan. Las salidas se
    // retiran en el orden de WaitForActor, no por la distancia a la puerta.
    struct CrewMember {
        Actor actor;
        isla::RoomWalk path;
        bool present=false;
        explicit CrewMember(const Costume& costume):actor{costume,{6,122},Front}{}
        void go(Point p,int facing=-1){
            present=true;
            path.reset(actor,cliff::scene);
            path.go(actor,cliff::scene,p,facing);
        }
        bool moving()const{return present&&path.moving(actor);}
        void step(){if(present)cycle(path,actor);}
    };
    struct CrewWalk {
        using Clock=isla::ScriptClock;
        CrewMember carla{duel::carla::resident},otis{jail::otis},meathook{hook::owner},bob{sailor};
        isla::RoomWalk player;
        int cleared=-1;
        bool gather(int elapsed){
            constexpr int first=Clock::delay(60);
            if(elapsed==first)carla.go({94,98});
            if(elapsed==first+Clock::cycles(6))otis.go({79,98});
            if(elapsed==first+Clock::cycles(14))meathook.go({64,98});
            if(carla.present&&!carla.moving())carla.actor.facing=Right;
            if(otis.present&&!otis.moving())otis.actor.facing=Right;
            if(meathook.present&&!meathook.moving()){
                meathook.actor.facing=Right;
                return true;
            }
            carla.step();otis.step();meathook.step();
            return false;
        }
        static constexpr int others=Clock::cycles(3);
        bool depart(int elapsed,Actor& hero,bool takeBob){
            auto exit=RescueWalk::exit();
            if(!elapsed)carla.go(exit,Left);
            if(elapsed==others){
                otis.go(exit,Left);meathook.go(exit,Left);
                if(takeBob){
                    bob.actor.pos={158,99};bob.actor.facing=Left;
                    bob.go(exit,Left);
                }
            }
            if(elapsed>=others&&!carla.moving()){
                carla.present=false;
                if(!meathook.moving()){
                    meathook.present=false;
                    if(!otis.moving()){
                        otis.present=false;
                        if(!bob.moving())bob.present=false;
                    }
                }
            }
            carla.step();otis.step();meathook.step();bob.step();
            if(otis.present||bob.present)return false;
            if(elapsed<others)return false;
            if(cleared<0)cleared=elapsed;
            constexpr int turn=Clock::delay(30),walk=turn+Clock::delay(60);
            if(elapsed==cleared+turn)hero.facing=Front;
            if(elapsed==cleared+walk){
                player.reset(hero,cliff::scene);
                player.go(hero,cliff::scene,exit,Left);
            }
            cycle(player,hero);
            return elapsed==cleared+walk+Clock::cycles(10);
        }
    } crew;
    // B83E. En la llegada y la despedida se cruzan los pies de cinco
    // personajes, incluso los de quienes ya alcanzaron el borde izquierdo.
    template<class Draw>
    void groupActors(const Actor& h,Draw draw)const{
        isla::ActorOrder order;
        const Actor* cast[9]={};
        auto add=[&](int id,const Actor& actor){
            order.add(id,actor.pos.y);cast[id]=&actor;
        };
        add(1,h);
        if(withHerman){
            if(rescue.visible)add(7,rescue.herman);
        }else{
            if(crew.otis.present)add(4,crew.otis.actor);
            if(crew.carla.present)add(5,crew.carla.actor);
            if(crew.meathook.present)add(8,crew.meathook.actor);
        }
        if(!protests){
            if(!withHerman&&phase==Depart&&invited&&tick>CrewWalk::others){
                if(crew.bob.present)add(6,crew.bob.actor);
            }else add(6,rescue.bob);
        }
        order.each([&](int id){draw(id,*cast[id]);});
    }
    Point groupSpeech(int who,const Actor& h,const Dialogue& d)const{
        // La posición se toma al iniciar la impresión, antes de B81C.
        if(who==7)return d.current().cue==FirstCall?rescue.callFrom:rescue.herman.pos;
        if(who==4&&phase==Depart)return {79,98};
        if(who==4)return crew.otis.actor.pos;
        if(who==5)return crew.carla.actor.pos;
        if(who==6)return rescue.bob.pos;
        if(who==8)return crew.meathook.actor.pos;
        return h.pos;
    }
    void step(Actor& h,L& room,Dialogue& d,isla::ScriptRandom& random){
        advance(h,room,d,random);
        // LS 205 y 206 sortean en cada espera de Var[193]. El saludo
        // simultáneo de LS 208 y la lectura en SC 14 no detienen el bucle.
        bool waiting=(phase==CallHerman&&!rescue.received)
                  || (!d.empty()&&d.current().cue==GroupChoice)
                  || (phase==CrewMenu&&(d.empty()||chatter()))
                  || ((phase==NeedShip||phase==Rescue)&&d.empty());
        if(waiting){
            if(!groupWait){random(2);groupWait=Clock::cycles(1);}
            --groupWait;
        }else groupWait=0;
    }
    void advance(Actor& h,L& room,Dialogue& d,isla::ScriptRandom& random){
        if(protestPending&&d.empty()){
            // 0413 se ejecuta tras salir del bucle de 03F0.
            constexpr const char* reply[]={"041E","0453","049D","04C1"};
            ghost(d,reply[random(4)]);
            protestPending=false;
        }
        bool menu=phase>=Greeting&&phase<=Wedding&&d.empty();
        if(menu||(!d.empty()&&d.current().cue==ReadChoice)){
            // 01D1, 03F0, 0633 y 0862 consumen un sorteo en cada ciclo.
            if(!menuWait){random(2);menuWait=Clock::cycles(1);}
            --menuWait;
        }else menuWait=0;
        constexpr int interval=Clock::cycles(1);
        if(phase==CallHerman){
            if(++tick%interval==0)callHerman(h,d);
            return;
        }
        if(withHerman&&phase==Welcome&&!d.empty()){
            if(++tick%interval==0){
                if(tick==Clock::cycles(5))rescue.player.go(h,cliff::scene,h.pos,Right);
                rescue.move(h);
            }
            return;
        }
        if(withHerman&&phase>=NeedShip&&phase<=Rescue){
            if(rescue.firstQuestion){
                if(!d.empty()&&d.current().cue==TurnAway&&d.current().duration==Clock::cycles(3))
                    rescue.approach.go(rescue.herman,cliff::scene,rescue.herman.pos,Left);
                if(d.empty()){
                    rescue.approach.go(rescue.herman,cliff::scene,rescue.herman.pos,Right);
                    rescue.firstQuestion=false;
                }
            }
            if(++tick%interval==0)rescue.move(h);
            return;
        }
        if(inviting&&(d.empty()||d.current().cue==InviteBob)){invited=true;inviting=false;}
        // La despedida de Otis en 040E coincide con la salida del grupo.
        if(!d.empty()&&(withHerman||phase!=Depart||!tick))return;
        ++tick;
        switch(phase){
        case WalkTitle:case RowTitle:{
            // SC 167 y 168. delay(30) a 60 Hz en negro, seguido de WaitForMessage.
            constexpr int black=isla::ScriptClock::delay(30);
            if(tick==black){
                auto& text=lines.at(phase==RowTitle?"returnRow":"returnWalk").front();
                d.say(Voice::Player,text,0,captionTime(text,314));
            }else if(tick>black){
                if(phase==RowTitle)cliffEntry(h,room,d,true);
                else villageEntry(h,room);
            }
            break;
        }
        case ApproachBob:
            if(tick==Clock::cycles(2)+1)rescue.player.go(h,cliff::scene,atBob);
            if(rescue.player.moving(h))rescue.player.step(h,cliff::scene);
            else if(tick==Clock::cycles(18))greetBob(h,d);
            break;
        case Meet:
            h.step(4,1);
            if(tick==93){native(d,"005F",0);h.path={{453,134}};start(Deliver);}
            break;
        case Deliver:
            h.step(3,1);
            if(tick==16){
                native(d,"00A6");native(d,"00B8");native(d,"00E6",4);native(d,"011B");native(d,"018F");
                start(Brew);
            }
            break;
        case Brew:
            if(tick==104){h.path={nearest(village::scene.map,{512,143}).point};h.facing=Right;}
            if(tick>=104)h.step(4,1);
            if(tick>=133)start(Monkey);
            break;
        case Answer:if(tick>=48){h.facing=Left;start(Collect);}break;
        case Collect:
            if(tick==65){
                native(d,"0415");native(d,"0425",4);native(d,"0470");native(d,"04C8");native(d,"04E1",0);
                start(Leave);
            }
            break;
        case Leave:if(tick>=52)complete(h,room);break;
        case Farewell:
            // LS 204, 0B21 y 0C04. Sin el bit 441 se recuperan los verbos.
            if(!church){start(Free);break;}
            learned=true;
            if(!afterTalk(h,tick==1,protests?92:withHerman?87:124))break;
            if(protests){h.facing=Right;start(Reaction);}
            else resumeCrew(h);
            break;
        case Reaction:
            if(tick==reactionEnd)ghost(d,"0BD1",true);
            if(tick>reactionEnd&&afterTalk(h,tick==reactionEnd+1,withHerman?87:124))resumeCrew(h);
            break;
        case Gather:
            if(tick%interval)break;
            if(withHerman){
                constexpr int arrive=isla::ScriptClock::delay(60);
                if(tick==arrive)rescue.arrive(protests!=0);
                if(!rescue.visible)break;
                if(protests&&!rescue.approach.moving(rescue.herman)){
                    rescue.herman.facing=Right;rescue.firstQuestion=true;
                    cliffPage(d,"rescue003A",7,0);pauseGroup(d,4,TurnAway);
                    cliffPage(d,"rescue006C",7);start(NeedShip);
                }else if(!protests&&tick==arrive+Clock::cycles(10)){
                    rescue.callFrom=rescue.herman.pos;
                    cliffPage(d,"rescue00C1",7,1,FirstCall);cliffPage(d,"rescue00DB",7);
                    cliffPage(d,"rescue00F4",6);cliffPage(d,"rescue0124",7);start(Welcome);
                }
                rescue.move(h);
            }else{
                if(tick==Clock::delay(60))h.facing=Left;
                if(crew.gather(tick)){
                    cliffPage(d,"crew0076",5);cliffPage(d,"crew008C",4);start(Welcome);
                }
            }
            break;
        case Welcome:
            if(withHerman){
                if(rescue.approach.moving(rescue.herman)){
                    if(tick%interval==0)rescue.move(h);
                    break;
                }
                rescue.player.reset(h,cliff::scene);
                rescue.turnBack();h.facing=Front;start(CallHerman);rescue.move(h);
                break;
            }
            start(CrewMenu);
            if(!protests){exchange=0;greet(d);}
            break;
        case CrewMenu:if(chatter())greet(d);break;
        case Depart:
            if((tick-1)%interval)break;
            if(withHerman){
                if(tick==1)rescue.leave(protests!=0);
                if(tick==1+isla::ScriptClock::cycles(6)){
                    rescue.player.reset(h,cliff::scene);
                    rescue.player.go(h,cliff::scene,rescue.exit(),Left);
                }
                if(tick==1+Clock::cycles(12)){h.path.clear();start(PartFour);}
                else rescue.move(h);
                break;
            }
            if(tick-1==CrewWalk::others&&!protests&&!invited)cliffPage(d,"crew040E",4,0);
            if(crew.depart(tick-1,h,!protests&&invited)){
                d.clear();h.path.clear();start(PartFour);
            }
            if(!crew.otis.present)d.clear();
            break;
        case PartFour:if(tick*returnMusic.rate>=30*returnMusic.length)land(h,room,d);break;
        case Arrival:start(Free);break;
        default:break;
        }
    }
    bool afterTalk(Actor& h,bool begin,int x){
        auto& walk=rescue.player;
        if(begin){
            walk.reset(h,cliff::scene);
            walk.go(h,cliff::scene,{x,98});
        }
        if(walk.moving(h))walk.step(h,cliff::scene);
        return !walk.moving(h);
    }
    void skip(Actor& h,L& room,Dialogue& d){
        d.clear();
        protestPending=false;menuWait=0;
        if(phase==WalkTitle)villageEntry(h,room);
        else if(phase>=Meet&&phase<=Leave)complete(h,room);
        else if(phase==RowTitle||phase==ApproachBob)cliffEntry(h,room,d);
        else if(phase==Depart){h.path.clear();start(PartFour);}
        else if(phase==PartFour)land(h,room,d);
        else if(phase==CrewMenu){exchange=-1;if(inviting){invited=true;inviting=false;}}
        else if(phase==CallHerman&&rescue.called){
            // Omitir hasta el siguiente menú conserva las dos marchas.
            while(phase==CallHerman)callHerman(h,d);
        }
    }
    void draw(Screen& s,const Actor& h,const Actions& actions,const Dialogue& d)const{
        if(phase==PartFour||phase==Arrival){
            auto& r=phase==PartFour?partFour::scene:pier::scene;
            s.camera=0;s.palette=r.colors;s.mask=r.mask;s.background(r.background,0);
            if(phase==Arrival){
                h.render(s,0,255,false,!d.empty());
                if(!d.empty())s.actorSpeech(d.current().text,h.pos,15);
            }
            return;
        }
        if(phase==WalkTitle||phase==RowTitle){
            s.camera=0;s.palette=village::scene.colors;s.pixels.fill(0xff000000);
            if(!d.empty())drawNarration(s,d.current().text,{5,5},phase==RowTitle?12:10);
            return;
        }
        bool pause=!d.empty()&&d.current().cue==ReadChoice&&d.current().duration<=afterChoice;
        int who=d.empty()||pause||(phase>=Gather&&d.current().text.empty())?-1:d.current().pose;
        Point speaker=h.pos;
        int ink=15;
        if(phase>=ApproachBob){
            auto& r=cliff::scene;
            s.camera=0;s.palette=r.colors;s.mask=r.mask;s.background(r.background,0);
            for(int id:{746,747,748}){
                auto& [pic,p]=cliff::layers.at(id);s.tile(pic,p,0);
            }
            if(phase>=Gather){
                groupActors(h,[&](int id,const Actor& actor){
                    actor.render(s,0,255,false,(id==1?0:id)==who);
                });
                speaker=groupSpeech(who,h,d);
                ink=who==4||who==7?14:who==5?10:who==6?11:who==8?12:15;
            }else{
                if(!protests||phase<Reaction||(phase==Reaction&&bobScale()>0)){
                    int frame=headFrame(d);
                    if(frame>=0)BobIdle::bob(frame,Left).render(s,0,255,false);
                    else if(phase==Reaction){
                        auto [pose,age]=bobPose();
                        Actor{sailor,{158,99},Left}.render(s,0,bobScale(),false,false,nullptr,pose,0,Actor::OverlayTime::script(age));
                    }else{
                        Direction face=Left;
                        if(phase==ApproachBob&&tick<Clock::cycles(17))
                            face=tick<Clock::cycles(16)?Right:Front;
                        Actor{sailor,{158,99},face,{},tick}.render(s,0,255,false,who==6);
                    }
                }
                if(who==6){speaker={158,99};ink=11;}
                if(auto pose=bottlePose(d);pose.action){
                    h.render(s,0,255,false,false,&bottleHero,pose.action,0,Actor::OverlayTime::script(pose.age));
                }else h.render(s,0,255,false,who==0);
            }
        }else{
            auto& r=village::scene;
            s.camera=std::min(320,h.pos.x-160);s.palette=r.colors;s.mask=r.mask;s.background(r.background,0);
            for(int id:{309,303}){
                auto& [pic,p]=village::layers.at(id);s.tile(pic,p,0);
            }
            for(int i=2;i>=0;--i){
                int dest=421-i*30;
                if(i==2)dest=355;
                int x=dest;
                if(phase==Meet)x=std::min(dest,std::max(0,50-i*30)+tick*4);
                if(phase==Brew)x-=tick*4;
                if(phase==Monkey||phase==Answer)continue;
                if(phase==Collect)x=std::min(476-i*30,280+tick*4-i*30);
                if(phase==Leave)x=476-i*30-tick*4;
                Point p{x,134+i*2};
                bool moving=(phase==Meet&&x<dest)||phase==Brew||(phase==Leave&&tick>0)||(phase==Collect&&tick<49);
                int pose=(moving?12:13)-i*5+int(who==5-i);
                if(!i&&phase==Deliver)pose=tick<8?19:20;
                if(!i&&phase==Collect&&tick>=49)pose=18;
                Actor{villagers,p,phase==Brew||(phase==Leave&&tick)?Left:Right,{},tick,pose}.render(s,0,255,false);
                if(who==5-i){speaker=p;ink=i==0?12:7;}
            }
            if((phase==Brew&&tick>=76)||phase==Monkey||phase==Answer){
                int x=phase==Brew?std::max(540,590-3*(tick-76)):phase==Answer?540+std::max(0,tick-30)*4:540;
                Actor{villageMonkey,{x,140},phase==Answer&&tick>30?Right:Left,{},tick,phase==Answer&&d.empty()?6:3}.render(s,0,255,false);
            }
            bool receiving=(phase==Collect&&tick>=49)||(phase==Leave&&who>0);
            h.render(s,0,255,false,who==0,receiving?&bottleHero:nullptr,receiving?8:phase==Deliver?10:0);
        }
        if(!d.empty()&&!pause&&!d.current().text.empty()){
            s.actorSpeech(d.current().text,speaker,ink);
        }
        if(d.empty()||chatter())for(auto& c:layoutChoices(s,options(),145,8,320)){
            int y=c.y,ink=c.overText(s,actions.cursor)?14:2;
            for(auto& row:c.rows){s.label(row,{0,y},ink);y+=c.rowHeight;}
        }
    }
};
}
