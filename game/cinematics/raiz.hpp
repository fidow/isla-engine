#pragma once
#include "game/cinematics/aldea.hpp"
#include "game/cinematics/cartelas.hpp"
#include "engine/core/random.hpp"
#include "engine/core/script_clock.hpp"

namespace lookout::departure {
// Sala 70, LS 202. EN llama a LS 201 y éste a LS 204. Ni ellos ni
// OC 923 arrancan este bucle en los guiones disponibles.
struct BobIdle {
    static constexpr int rest=isla::ScriptClock::delay(180),drop=isla::ScriptClock::cycles(9);
    static Actor bob(int frame){
        return {sailor,{158,99},Right,{},frame<0?0:frame*5,frame<0?3:7};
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
                 RowTitle, Greeting, Bargain, Promise, Wedding, Farewell, Reaction, Gather, Welcome, CrewMenu, CallHerman, NeedShip, ExplainShip, Rescue, Depart, PartFour, Arrival };
    Phase phase=Free;
    bool bottle=false,learned=false,withHerman=false;
    bool askedShip=false,askedRescue=false,askedGuide=false;
    bool weather=false,warned=false,head=false,marriage=false,church=false,alone=false;
    int tick=0,protests=0;
    int menuWait=0;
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
    enum Gesture { Still, DropHead, DropAfterFive, ReadChoice, RaiseBottle, LowerBottle };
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
            int center=ego?(std::string_view(key)=="0BD1"?92:110):158;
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
    void cliffEntry(Actor& h,L& room,Dialogue& d){
        room=L::Cliff;h.pos={110,96};h.path.clear();h.facing=Right;
        if(!learned)greetBob(h,d);
        else resumeCrew(h);
    }
    void resumeCrew(Actor& h){
        h.pos={withHerman?87:124,98};h.facing=Left;h.path.clear();start(Gather);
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
        case CallHerman:return {"018C"};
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
            int letters=Screen::speechCharacters(prologue::smallFont,line,Screen::fixedSpeechWidth(110));
            int duration=isla::TextSpeed::ticks(letters)+afterChoice;
            d.say(Voice::Player,std::move(line),0,duration,ReadChoice);
            threat=id=="00BD";
            protestPending=id=="039C";
        }else{
            int center=phase==Monkey?192:withHerman?87:124;
            d.sayWrapped(Voice::Player,std::move(line),prologue::smallFont,Screen::fixedSpeechWidth(center));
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
    bool askedHead=false,askedBob=false,invited=false;
    int exchange=-1;
    bool chatter()const{return phase==CrewMenu&&exchange>=0;}
    static void page(Dialogue& d,const std::string& key,int actor,int span=0){
        for(auto& text:lines.at(key)){
            auto voice=actor?Voice::Other:Voice::Player;
            if(span>0)d.sayWrapped(voice,text,prologue::smallFont,span,actor);
            else d.say(voice,text,actor);
        }
    }
    void cliffPage(Dialogue& d,const std::string& key,int actor)const{
        int x=actor==6?158:actor==7?rescue.herman.pos.x:actor==5?94:actor?80:withHerman?87:124;
        page(d,key,actor,Screen::fixedSpeechWidth(std::clamp(x,80,240)));
    }
    // Sala 70, LS 205 y 207. Las opciones se identifican por su texto original.
    void rescueReply(Dialogue& d,const std::string& id){
        if(id=="018C"){rescue.called=true;start(Rescue);return;}
        if(id=="028A"||id=="0608"){
            askedGuide=true;cliffPage(d,"rescue0756",7);return;
        }
        if(id=="0227"){cliffPage(d,"rescue02E9",7);start(ExplainShip);return;}
        if(phase==ExplainShip){
            cliffPage(d,"rescue0495",7);cliffPage(d,"rescue049E",7);start(Rescue);return;
        }
        if(id=="04FC"){askedShip=true;cliffPage(d,"rescue0669",7);return;}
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
            else {say("034D",4);say("0395",6);invited=true;}
        }
    }
    void land(Actor& h,L& room,Dialogue& d){
        h.pos={80,121};h.path.clear();h.pose=0;h.facing=Right;
        room=L::ReturnDock;start(Arrival);
        page(d,"dockReturn005C",0,Screen::fixedSpeechWidth(80));
        page(d,withHerman?"dockReturn00A7":"dockReturn00FB",0,Screen::fixedSpeechWidth(80));
    }
    // LS 205 y 207, sala 70. La marcha sigue mientras Herman llama a Bob
    // y durante la única opción que permite pedirle que espere.
    struct RescueWalk {
        Actor herman{castaway,{6,122},Front};
        Actor bob{sailor,{158,99},Left};
        isla::RoomWalk approach,follow,player;
        bool visible=false,called=false;
        int bobWait=0;
        static Point exit(){return nearest(cliff::scene.map,{2,122}).point;}
        void arrive(bool alone){
            visible=true;called=false;
            herman.pos=exit();herman.facing=Front;
            approach.reset(herman,cliff::scene);
            if(alone)approach.go(herman,cliff::scene,{57,98});
            else approach.go(herman,cliff::scene,{118,94},Right);
        }
        void turnBack(){
            approach.go(herman,cliff::scene,{15,116});
            follow.reset(bob,cliff::scene);
            follow.go(bob,cliff::scene,exit(),Left);
        }
        void leave(){
            approach.go(herman,cliff::scene,exit(),Left);
            follow.go(bob,cliff::scene,exit(),Left);
        }
        void step(bool alone){
            if(approach.moving(herman)){
                approach.step(herman,cliff::scene);
                if(called&&herman.pos.x<=57){
                    approach.reset(herman,cliff::scene);
                    herman.facing=Right;
                }
            }
            if(!alone&&follow.moving(bob)){
                follow.step(bob,cliff::scene);
                if(called&&!approach.moving(herman)&&++bobWait==isla::ScriptClock::cycles(10)){
                    follow.reset(bob,cliff::scene);
                    bob.facing=Right;
                }
            }
        }
    } rescue;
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
        void step(){if(moving())path.step(actor,cliff::scene);}
    };
    struct CrewWalk {
        using Clock=isla::ScriptClock;
        CrewMember carla{duel::carla::resident},otis{jail::otis},meathook{hook::owner},bob{sailor};
        isla::RoomWalk player;
        int cleared=-1;
        bool gather(int elapsed){
            constexpr int first=Clock::delay(60);
            carla.step();otis.step();meathook.step();
            if(elapsed==first)carla.go({94,98});
            if(elapsed==first+Clock::cycles(6))otis.go({79,98});
            if(elapsed==first+Clock::cycles(14))meathook.go({64,98});
            if(!meathook.present||carla.moving()||otis.moving()||meathook.moving())return false;
            carla.actor.facing=otis.actor.facing=meathook.actor.facing=Right;
            return true;
        }
        static constexpr int others=Clock::cycles(3);
        bool depart(int elapsed,Actor& hero,bool takeBob){
            auto exit=RescueWalk::exit();
            carla.step();otis.step();meathook.step();bob.step();
            if(!elapsed)carla.go(exit,Left);
            if(elapsed==others){
                otis.go(exit,Left);meathook.go(exit,Left);
                if(takeBob){
                    bob.actor.pos={158,99};bob.actor.facing=Left;
                    bob.go(exit,Left);
                }
            }
            if(elapsed<others||carla.moving())return false;
            carla.present=false;
            if(meathook.moving())return false;
            meathook.present=false;
            if(otis.moving())return false;
            otis.present=false;
            if(bob.moving())return false;
            bob.present=false;
            if(cleared<0)cleared=elapsed;
            constexpr int turn=Clock::delay(30),walk=turn+Clock::delay(60);
            if(elapsed==cleared+turn)hero.facing=Front;
            if(elapsed==cleared+walk){
                player.reset(hero,cliff::scene);
                player.go(hero,cliff::scene,exit,Left);
            }else if(player.moving(hero))player.step(hero,cliff::scene);
            return elapsed==cleared+walk+Clock::cycles(10);
        }
    } crew;
    void crewDraw(Screen& s,int who,Point& speaker,int& ink)const{
        auto draw=[&](int id,const CrewMember& member,int color){
            if(!member.present)return;
            member.actor.render(s,0,255,false,who==id);
            if(who==id){speaker=member.actor.pos;ink=color;}
        };
        if(withHerman){
            if(!rescue.visible)return;
            auto& guest=rescue.herman;
            if(guest.pos.x>6)guest.render(s,0,255,false,who==7);
            if(who==7){speaker=guest.pos;ink=14;}
            return;
        }
        draw(8,crew.meathook,12);draw(4,crew.otis,14);draw(5,crew.carla,10);
    }
    void step(Actor& h,L& room,Dialogue& d,isla::ScriptRandom& random){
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
        if(withHerman&&rescue.visible&&phase>=Gather&&phase<=Depart)rescue.step(protests!=0);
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
                if(phase==RowTitle)cliffEntry(h,room,d);
                else villageEntry(h,room);
            }
            break;
        }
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
            if(tick==104){h.path={{512,143}};h.facing=Right;}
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
            if(withHerman){
                constexpr int arrive=isla::ScriptClock::delay(60);
                if(tick==arrive)rescue.arrive(protests!=0);
                if(!rescue.visible)break;
                if(protests){
                    if(rescue.approach.moving(rescue.herman))break;
                    rescue.herman.facing=Right;
                    cliffPage(d,"rescue003A",7);cliffPage(d,"rescue006C",7);start(NeedShip);
                }else{
                    if(tick<arrive+isla::ScriptClock::cycles(10))break;
                    cliffPage(d,"rescue00C1",7);cliffPage(d,"rescue00DB",7);
                    cliffPage(d,"rescue00F4",6);cliffPage(d,"rescue0124",7);start(Welcome);
                }
            }else if(crew.gather(tick)){
                cliffPage(d,"crew0076",5);cliffPage(d,"crew008C",4);start(Welcome);
            }
            break;
        case CallHerman:
            if(!rescue.approach.moving(rescue.herman)){
                cliffPage(d,"rescueCall000B",0);rescue.called=true;
                rescue.herman.facing=Right;start(Rescue);
            }
            break;
        case Welcome:
            if(withHerman){rescue.turnBack();h.facing=Front;start(CallHerman);break;}
            start(CrewMenu);
            if(!protests){exchange=0;greet(d);}
            break;
        case CrewMenu:if(chatter())greet(d);break;
        case Depart:
            if(withHerman){
                if(tick==1){rescue.called=false;rescue.leave();}
                if(tick==1+isla::ScriptClock::cycles(6)){
                    rescue.player.reset(h,cliff::scene);
                    rescue.player.go(h,cliff::scene,rescue.exit(),Left);
                }else if(rescue.player.moving(h))rescue.player.step(h,cliff::scene);
                if(tick==1+isla::ScriptClock::cycles(12)){h.path.clear();start(PartFour);}
                break;
            }
            if(tick-1==CrewWalk::others&&!protests&&!invited)cliffPage(d,"crew040E",4);
            if(crew.depart(tick-1,h,!protests&&invited)){
                d.clear();h.path.clear();start(PartFour);
            }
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
        else if(phase==RowTitle)cliffEntry(h,room,d);
        else if(phase==Depart){h.path.clear();start(PartFour);}
        else if(phase==PartFour)land(h,room,d);
        else if(phase==CrewMenu)exchange=-1;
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
        int who=d.empty()||pause?-1:d.current().pose;
        Point speaker=h.pos;
        int ink=15;
        if(phase>=Greeting){
            auto& r=cliff::scene;
            s.camera=0;s.palette=r.colors;s.mask=r.mask;s.background(r.background,0);
            for(int id:{746,747,748}){
                auto& [pic,p]=cliff::layers.at(id);s.tile(pic,p,0);
            }
            if(phase>=Gather)crewDraw(s,who,speaker,ink);
            if(!protests||phase<Reaction||(phase==Reaction&&bobScale()>0)){
                int frame=headFrame(d);
                if(frame>=0)BobIdle::bob(frame).render(s,0,255,false);
                else if(phase==Reaction){
                    auto [pose,age]=bobPose();
                    Actor{sailor,{158,99},Right}.render(s,0,bobScale(),false,false,nullptr,pose,0,Actor::OverlayTime::script(age));
                }
                else if(withHerman&&phase>=CallHerman){
                    if(rescue.bob.pos.x>6)rescue.bob.render(s,0,255,false,who==6);
                }else if(phase==Depart&&invited&&tick>CrewWalk::others){
                    if(crew.bob.present)crew.bob.actor.render(s,0,255,false,who==6);
                }else Actor{sailor,{158,99},phase>=Gather?Left:Right,{},
                    tick,phase<=Farewell?0:head?3:6}.render(s,0,255,false,who==6);
            }
            if(who==6){speaker={158,99};ink=11;}
            if(auto pose=bottlePose(d);pose.action){
                h.render(s,0,255,false,false,&bottleHero,pose.action,0,Actor::OverlayTime::script(pose.age));
            }else h.render(s,0,255,false,who==0);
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
