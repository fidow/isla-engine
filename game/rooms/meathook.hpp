#pragma once
#include "game/rooms/vudu.hpp"
#include "engine/animation/room_walk.hpp"
#include "engine/inventory/actions.hpp"

namespace lookout::hook {
struct House:BranchDialogue {
    House():BranchDialogue(lines){}
    enum class Phase { Arrive, Talk, Challenge, Lever, Crank, Rope, Door, Scream, CloseUp, Bird, Flee, Join, Promise, RunOff, ReturnToDoor, Teach, LastWord, Exit, WalkOut, OpenDoor };
    Phase phase=Phase::Arrive;
    Actor host{owner,{330,140},Left};
    Actor birdDoor{cage,{376,100},Front,{},0,11};
    bool met=false,bobbin=false,named=false,insulted=false,tattoo=false,sign=false;
    bool fled=false,seen=false,recruited=false,news=false;
    int tick=0;
    // EN 37 inicia LS 206 antes de SC 60 y de la animación del loro.
    struct Animation {
        int image=491,remaining=0,birdWait=0;
        ReplyWait reply;
        static constexpr int blink=isla::ScriptClock::cycles(3);
        static constexpr int longest=blink+isla::ScriptClock::delay(150);
        int birdImage()const{return birdWait>blink?490:486;}
        void step(isla::ScriptRandom& draw,bool menuOpen,bool birdActive){
            if(!remaining||!--remaining){
                int next;
                do next=491+draw(3);while(next==image);
                image=next;
                remaining=isla::ScriptClock::cycles(1);
            }
            if(menuOpen)reply.step(draw);
            else reply={};
            if(!birdActive)birdWait=0;
            else if(!birdWait||!--birdWait)
                birdWait=blink+isla::ScriptClock::delay(50+draw(101));
        }
    } animation;
    enum class JoinStep { Touch, Approach, Believe, Handle, Close, Talk };
    JoinStep join=JoinStep::Touch;
    isla::RoomWalk hostWalk;
    bool cageSound=false;
    static constexpr int cycle=isla::ScriptClock::cycles(1);
    void animate(isla::ScriptRandom& draw){
        if(phase==Phase::CloseUp){animation={};return;}
        bool bird=phase==Phase::Bird||(phase==Phase::Flee&&birdVisible);
        if(phase==Phase::Join)bird=join<JoinStep::Close;
        animation.step(draw,!speaking()&&!menu.empty(),bird);
    }
    bool testing()const{return phase==Phase::Door||phase==Phase::Bird;}
    bool busy()const{return active()||!testing();}
    void topics(){
        if(news)menu.push_back("news");
        else if(!bobbin)menu.push_back("bobbin");
        menu.push_back(!named?"pirate":tattoo?"tattoo":"name");
        if(!sign)menu.push_back("sign");
        menu.push_back("mistake");
    }
    void enter(Actor& hero,bool note){
        animation={};
        news=note;tick=0;exitDelay=0;skipFarewell=chasing=false;birdVerb=-1;birdVisible=false;phase=Phase::Arrive;menu.clear();pages.clear();
        host.pos={330,140};host.path={{155,129}};host.pose=0;
        hero.path={{105,129}};
    }
    void greet(bool fullCrew){
        phase=Phase::Talk;
        if(!met){met=true;say("hey");}
        else if(recruited){
            tell({"captain","change"});say("eh",true);say("um",true);
            if(fullCrew)say("crew",true);
            say("fine",true);say("glad");say("yes",true);phase=Phase::Exit;return;
        }else if(fled){
            say("well");say("actually",true);say("back");say("coward",true);say("see");
            phase=Phase::Challenge;return;
        }else say(tattoo?"busy":insulted?"invite":"already");
        topics();
    }
    void skull(){
        tell({"watch","greet","skull"});
        if(!tattoo){tattoo=true;say("notBad");}
        topics();
    }
    void choose(int index){
        auto key=pick(index);
        if(key.empty())return;
        animation.reply={};
        if(key=="bobbin"){bobbin=true;say("duck");phase=Phase::Exit;return;}
        if(key=="news"){
            say("absurd");say("really",true);say("note",true);tell({"horror","awful","plan"});
            menu={"ideas","wait","gather","surrender"};return;
        }
        if(key=="ideas"||key=="wait"||key=="gather"||key=="surrender"){
            if(key=="ideas")tell({"hmm","think"});
            if(key=="wait")say("could");
            if(key=="surrender")say("option");
            if(key=="gather")say("idea");
            else{say("gotIt");say("good",true);}
            say("captainNeeded");say("me",true);tell({"you","joke"});say("serious",true);
            say("true");say("sure",true);tell({"prove","follow"});phase=Phase::Challenge;return;
        }
        if(key=="sign"){
            sign=true;tell({"old","circus","accident","broke","company","monster","hooks","deformed","sad"});topics();return;
        }
        if(key=="mistake"){
            say("okay");if(tattoo)tell({"bye","farewell"});phase=Phase::Exit;return;
        }
        if(key=="tattoo"){say("again");skull();return;}
        if(key=="pirate"||key=="name"){
            named=true;
            if(insulted)say("repeat");
            tell({"called",insulted?"still":"attitude"});
            menu={insulted?"hairAgain":"hair","sorry"};return;
        }
        if(key=="hair"||key=="hairAgain"||key=="picture"){say("wow");menu={"barber","kidding"};return;}
        if(key=="sorry"){say("relax");menu={"laugh","meant"};return;}
        if(key=="laugh"){say("funny");menu={"refuse","picture","show"};return;}
        if(key=="show"){skull();return;}
        if(key=="refuse"){say("come");skull();return;}
        if(key=="kidding"){say("fun");skull();return;}
        if(key=="barber"||key=="meant"){insulted=chasing=true;say("because");phase=Phase::Exit;}
    }
    // SC 22 conserva dos botones distintos con el mismo texto («Empujar»).
    static constexpr std::string_view birdKeys="ocsxwptgulnf";
    int birdVerb=-1;
    bool birdPanel()const{return phase==Phase::Bird&&!active();}
    void birdActions(Screen& s,const Actions& actions,const Hotspot* obj)const{
        const auto& labels=lines.at("birdVerbs");
        int hover=Actions::hit(actions.cursor);
        for(int i=0;i<12;++i){
            s.label(labels.at(i),Actions::origin(i),hover==i?14:birdVerb==i?11:2);
            if(birdVerb==i){
                auto title=labels.at(i);
                if(obj)title+=U" "+obj->name;
                s.label(title,{(320-s.textWidth(title))/2,144},11);
            }
        }
    }
    // LS 207. Huir por el túnel y hacer retroceder la cámara comparten la despedida.
    enum class Retreat { CatchUp, Challenge, Accuse, Retort, Door, Last, Farewell, Open };
    Retreat retreat=Retreat::CatchUp;
    bool birdVisible=false,skipFarewell=false,chasing=false;
    int exitDelay=0;
    bool recruiting()const{return phase>=Phase::Join&&phase<=Phase::LastWord;}
    bool leaving()const{return phase>=Phase::Exit;}
    bool exitOpen()const{return phase==Phase::OpenDoor||(phase==Phase::Flee&&retreat==Retreat::Open);}
    void escape(int camera){
        birdVisible=phase==Phase::Bird;
        birdVerb=-1;phase=Phase::Flee;retreat=Retreat::CatchUp;
        host.path.clear();
        if(host.pos.x<camera+10)host.path={{camera+40,host.pos.y}};
    }
    void openExit(){
        pages.clear();retreat=Retreat::Open;tick=0;
    }
    bool retreatStep(Actor& hero,Screen& s){
        using enum Retreat;
        hero.step();
        if(retreat==Door||retreat==Last)
            s.camera+=std::clamp(std::clamp(hero.pos.x-160,0,160)-s.camera,-6,6);
        if(speaking())return false;
        switch(retreat){
        case CatchUp:
            if(!host.path.empty())break;
            host.facing=hero.pos.x<host.pos.x?Left:Right;
            say("escape");retreat=Challenge;break;
        case Challenge:
            say(fled?"always":"first");fled=true;retreat=Accuse;break;
        case Accuse:
            if(!hero.path.empty())break;
            say("false",true);say("find");retreat=Retort;break;
        case Retort:
            hero.walk(scene.map,approach477);retreat=Door;break;
        case Door:
            if(!hero.path.empty())break;
            hero.facing=Front;say("leaving",true);retreat=Last;break;
        case Last:
            host.facing=Left;
            say("sureSure");retreat=Farewell;break;
        case Farewell:
            hero.facing=Back;openExit();break;
        case Open:
            return tick>=2;
        }
        return false;
    }
    void interact(int id,Verb verb,Actor& hero){
        if(!testing())return;
        if(id!=486){say("stuck",true);return;}
        if(phase==Phase::Door){
            if(verb==Verb::Walk)return;
            if(verb!=Verb::Open){say("prompt");return;}
            hero.facing=Back;hero.pose=12;tick=0;phase=Phase::Scream;
            host.path={{137,139}};say(seen?"shriek":"scream");return;
        }
        if(verb==Verb::Walk)return;
        birdVerb=-1;hero.facing=Back;hero.pose=12;
        phase=Phase::Join;join=JoinStep::Touch;tick=0;
        host.path.clear();
    }
    // LS 205, 0019–00BB. El texto se puede adelantar sin omitir la marcha.
    void advanceJoin(Actor& hero){
        switch(join){
        case JoinStep::Touch:
            if(tick==2*cycle)say("squawk");
            if(tick<2*cycle+isla::ScriptClock::delay(60))return;
            pages.clear();hero.pose=0;
            host.pos={137,140};host.facing=Right;
            hostWalk.reset(host,scene);
            hostWalk.go(host,scene,{275,130});
            join=JoinStep::Approach;
            return;
        case JoinStep::Approach:
            if(hostWalk.moving(host))return;
            say("believe");join=JoinStep::Believe;
            return;
        case JoinStep::Believe:
            if(speaking())return;
            for(const auto& object:scene.objects)if(object.id==483){
                hostWalk.go(host,scene,object.approach,object.facing);
                break;
            }
            join=JoinStep::Handle;
            return;
        case JoinStep::Handle:
            if(hostWalk.moving(host))return;
            join=JoinStep::Close;tick=0;cageSound=true;
            return;
        case JoinStep::Close:
            if(tick<26*cycle){
                if(tick%cycle==0){
                    birdDoor.pos.y=75+tick/cycle;
                    cageSound=true;
                }
                return;
            }
            host.facing=hero.pos.x<host.pos.x?Left:Right;
            join=JoinStep::Talk;
            break;
        case JoinStep::Talk:return;
        }
        tell({"bold","ashamed"});
        if(named)say("cheer",true);
        else{say("mister",true);say("meathook");say("mr",true);}
        say(tattoo?"kind":"nice",true);
        if(!tattoo){say("speaks");say("later",true);}
        say("decks",true);say("reallyNow");say("course",true);say("join");say("pack",true);
        say("thanks");
    }
    const Hotspot* hit(Point p)const{
        for(auto& obj:scene.objects){
            if(!obj.contains(p))continue;
            if(obj.id==486){
                if(phase!=Phase::Bird)return &obj;
                static const Hotspot beast=[](Hotspot h){h.name=lines.at("beast").front();return h;}(obj);
                return &beast;
            }
            if(obj.id==488||obj.id==477||obj.id==482||obj.id==483||obj.id==484)return &obj;
        }
        return nullptr;
    }
    // Sala 50, LS 200. Cinco cesiones iniciales, dos por imagen y
    // dos esperas de 60 y 120 unidades de 1/60 s. Motor a 30 Hz.
    static constexpr int reactionStart=5*cycle,reactionStride=2*cycle;
    static constexpr int reactionLast=reactionStart+5*reactionStride+isla::ScriptClock::delay(60);
    // SC 49 consulta Var[105] antes de que LS 200 la escriba en este ciclo.
    static constexpr int reactionEnd=reactionLast+isla::ScriptClock::delay(120)+cycle;
    bool skipOpening=false;
    int reactionFrame()const{
        if(tick<reactionStart)return 0;
        if(tick>=reactionLast)return 612;
        return 607+std::min(4,(tick-reactionStart)/reactionStride);
    }
    void skip(){
        if(phase==Phase::Flee){
            if(retreat!=Retreat::CatchUp&&retreat!=Retreat::Open)openExit();
            return;
        }
        if(recruiting()){
            // LS 205, 0076. El salto a 04F6 sólo se instala tras la primera réplica.
            if(phase==Phase::Join&&join<JoinStep::Handle)return;
            host.path.clear();pages.clear();phase=Phase::LastWord;skipFarewell=true;return;
        }
        if(phase==Phase::Scream||phase==Phase::CloseUp){
            // SC 49 sólo instala el salto 0033–009A en la primera apertura.
            if(!seen||phase==Phase::CloseUp)skipOpening=true;
            return;
        }
        pages.clear();
    }
    bool step(Actor& hero,Screen& s,bool fullCrew){
        cageSound=false;
        if(skipOpening){
            skipOpening=false;pages.clear();host.path.clear();host.pos={137,139};
            hero.pose=0;birdDoor.pos.y=76;s.camera=160;
            seen=true;phase=Phase::Bird;tick=0;
            return false;
        }
        if(phase==Phase::Join&&(join==JoinStep::Approach||join==JoinStep::Handle))
            hostWalk.step(host,scene);
        else host.step();
        birdDoor.step();pages.step();++tick;
        if(phase==Phase::Flee)return retreatStep(hero,s);
        if(phase==Phase::Arrive||phase==Phase::Lever||phase==Phase::WalkOut||phase==Phase::ReturnToDoor)hero.step();
        if(phase==Phase::Join&&join!=JoinStep::Talk){advanceJoin(hero);return false;}
        if(phase==Phase::Scream)birdDoor.pos.y=std::max(76,100-tick);
        if(phase==Phase::Join||phase==Phase::Exit)host.facing=Right;
        if(speaking()||!menu.empty())return false;
        switch(phase){
        case Phase::Arrive:
            if(hero.path.empty()&&host.path.empty()){hero.facing=Right;host.facing=Left;greet(fullCrew);}
            break;
        case Phase::Challenge:
            phase=Phase::Lever;hero.path={{280,130}};host.path={{299,130}};
            if(!fled)tell({"something","horrible","terrible","scare","brave"});
            break;
        case Phase::Lever:
            if(hero.path.empty()&&host.path.empty()){
                phase=Phase::Crank;host.path={{381,130}};tick=0;
                if(!fled)say("faster");
            }
            break;
        case Phase::Crank:
            if(host.path.empty()&&tick>=32){
                phase=Phase::Rope;host.path={{444,120}};tick=0;
                if(!fled)say("byWay");
                say("notice");
            }
            break;
        case Phase::Rope:
            if(host.path.empty()&&tick>=32){
                host.path={{201,129}};host.facing=Left;
                if(!fled){
                    say("leaveDoor");say("stop",true);say("cold");say("unsure",true);say("open");say("just",true);
                }
                say("ready");say(fled?"chicken":"guts");phase=Phase::Door;tick=0;
                hero.pos={299,130};hero.facing=Right;birdDoor.pos={376,100};
            }
            break;
        case Phase::Scream:
            if(host.path.empty()){
                cageSound=!seen;
                phase=seen?Phase::Bird:Phase::CloseUp;seen=true;tick=0;hero.pose=0;birdDoor.pos.y=76;
            }
            break;
        case Phase::CloseUp:
            if(tick>=reactionEnd){s.camera=160;phase=Phase::Bird;}
            else cageSound=tick%cycle==0;
            break;
        // LS 205, 040A–0508. Meathook se va, reaparece en la parte alta y se despide.
        case Phase::Join:
            host.path={{137,140}};phase=Phase::Promise;tick=0;break;
        case Phase::Promise:
            if(tick==5)host.path.clear();
            if(tick==6)host.facing=Right;
            if(tick==7){say("disappoint");phase=Phase::RunOff;tick=0;}
            break;
        case Phase::RunOff:
            if(host.path.empty()&&host.pos.x>=s.camera-15)host.path={{0,130}};
            if(host.pos.x<s.camera-15){
                host.path.clear();host.pos={0,0};
                hero.walk(scene.map,approach477);phase=Phase::ReturnToDoor;tick=0;
            }
            break;
        case Phase::ReturnToDoor:
            if(tick==30)host.path={{137,0}};
            if(tick>30&&host.path.empty()&&hero.path.empty()&&!s.camera){
                host.facing=Front;phase=Phase::Teach;say("teach");
            }
            break;
        case Phase::Teach:
            hero.facing=Front;say("better",true);phase=Phase::LastWord;tick=0;break;
        case Phase::LastWord:
            hero.facing=Back;
            if(!skipFarewell&&++exitDelay<2*cycle)break;
            recruited=named=tattoo=true;hero.pose=0;return true;
        case Phase::Exit:
            hero.walk(scene.map,approach477);
            if(chasing)host.walk(scene.map,approach477);
            phase=Phase::WalkOut;break;
        case Phase::WalkOut:
            if(hero.path.empty()){hero.facing=Back;phase=Phase::OpenDoor;}
            break;
        case Phase::OpenDoor:return true;
        default:break;
        }
        return false;
    }
    void closeUp(Screen& s)const{
        Screen::FullScreen view(s,reaction::scene.colors,reaction::scene.mask);
        s.background(reaction::background,0);
        if(int frame=reactionFrame())Town::tile(s,reaction::scene,reaction::tiles,frame);
    }
    void draw(Screen& s,bool doorOpen)const{
        auto drawTile=[&](int id){Town::tile(s,scene,tiles,id);};
        drawTile(animation.image);
        auto shutter=[&](const Costume& suit,int pose,int x,int y){
            Actor panel{suit,{x,y},Front,{},tick,pose};
            panel.render(s,0,255,false);
        };
        if(phase==Phase::Crank){
            drawTile(478);
            if(tick<19){
                shutter(cage,6,376,100-3*tick);
                shutter(cage,7,376,100+3*tick);
            }
        }
        else if(phase==Phase::Rope){
            drawTile(480);drawTile(479);
            if(tick<21)shutter(steel,8,376,100-4*tick);
        }
        else if(phase>=Phase::Door&&!leaving()){
            drawTile(481);
            if(phase==Phase::Join&&join==JoinStep::Close&&tick<cycle)drawTile(483);
            if(animation.birdWait)drawTile(animation.birdImage());
            birdDoor.render(s,0,255,false);
            if(phase==Phase::Door&&tick<13){
                shutter(steel,9,376-4*tick,100);
                shutter(steel,10,376+4*tick,100);
            }
        }else drawTile(487);
        if(doorOpen)drawTile(477);
        host.renderMode4(s,{{7,0}},0,255,true,speaking()&&pages.current().voice==Voice::Other);
    }
};
}
