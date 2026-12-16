#pragma once
#include "game/rooms/vudu.hpp"

namespace lookout::hook {
struct House:BranchDialogue {
    House():BranchDialogue(lines){}
    enum class Phase { Arrive, Talk, Challenge, Lever, Crank, Rope, Door, Scream, CloseUp, Bird, Flee, Join, Exit };
    Phase phase=Phase::Arrive;
    Actor host{owner,{330,140},Left};
    Actor birdDoor{cage,{376,100},Front,{},0,11};
    bool met=false,bobbin=false,named=false,insulted=false,tattoo=false,sign=false;
    bool fled=false,seen=false,recruited=false,news=false;
    int tick=0;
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
        news=note;tick=0;phase=Phase::Arrive;menu.clear();pages.clear();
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
        if(key=="barber"||key=="meant"){insulted=true;say("because");phase=Phase::Exit;}
    }
    void escape(){
        tell({"escape",fled?"always":"first"});say("false",true);say("find");say("leaving",true);say("sureSure");
        fled=true;phase=Phase::Flee;
    }
    void interact(int id,Verb verb,Actor& hero){
        if(!testing())return;
        if(id==477){escape();return;}
        if(id!=486){say("stuck",true);return;}
        if(phase==Phase::Door){
            if(verb!=Verb::Open&&verb!=Verb::Use){say("prompt");return;}
            hero.facing=Back;hero.pose=12;tick=0;phase=Phase::Scream;
            host.path={{137,139}};say(seen?"shriek":"scream");return;
        }
        hero.facing=Back;hero.pose=12;
        say("squawk");tell({"believe","bold","ashamed"});
        if(named)say("cheer",true);
        else{say("mister",true);say("meathook");say("mr",true);}
        say(tattoo?"kind":"nice",true);
        if(!tattoo){say("speaks");say("later",true);}
        say("decks",true);say("reallyNow");say("course",true);say("join");say("pack",true);
        tell({"thanks","disappoint","teach"});say("better",true);
        phase=Phase::Join;host.path={{275,130}};
    }
    const Hotspot* hit(Point p)const{
        for(auto& obj:scene.objects){
            if(!obj.contains(p))continue;
            if(obj.id==486){
                if(phase!=Phase::Bird)return &obj;
                static const Hotspot beast=[](Hotspot h){h.name=lines.at("beast").front();return h;}(obj);
                return &beast;
            }
            if(obj.id==477||obj.id==482||obj.id==483||obj.id==484)return &obj;
        }
        return nullptr;
    }
    void skip(){
        if(phase==Phase::CloseUp)tick=105;
        else pages.clear();
    }
    bool step(Actor& hero,Screen& s,bool fullCrew){
        host.step();birdDoor.step();pages.step();++tick;
        if(phase==Phase::Arrive||phase==Phase::Lever)hero.step();
        if(phase==Phase::Join&&(!speaking()||pages.current().text!=lines.at("squawk").front()))hero.pose=0;
        if(phase==Phase::Scream)birdDoor.pos.y=std::max(76,100-tick);
        if(phase==Phase::Join||phase==Phase::Flee||phase==Phase::Exit)host.facing=Right;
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
                phase=seen?Phase::Bird:Phase::CloseUp;seen=true;tick=0;hero.pose=0;birdDoor.pos.y=76;
            }
            break;
        case Phase::CloseUp:if(tick>=105){s.camera=160;phase=Phase::Bird;}break;
        case Phase::Join:recruited=named=tattoo=true;hero.pose=0;return true;
        case Phase::Flee:case Phase::Exit:return true;
        default:break;
        }
        return false;
    }
    void closeUp(Screen& s)const{
        s.camera=0;s.palette=reaction::scene.colors;s.mask=reaction::scene.mask;
        s.background(reaction::background,0);
        if(tick>=5)Town::tile(s,reaction::scene,reaction::tiles,tick>=45?612:607+std::min(4,(tick-5)/2));
    }
    void draw(Screen& s)const{
        auto drawTile=[&](int id){Town::tile(s,scene,tiles,id);};
        drawTile(491+(host.tick/3)%3);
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
        else if(phase>=Phase::Door&&phase!=Phase::Exit){
            drawTile(481);
            if(phase==Phase::Bird||phase==Phase::Join)drawTile(host.tick%51<3?486:490);
            birdDoor.render(s,0,255,false);
            if(phase==Phase::Door&&tick<13){
                shutter(steel,9,376-4*tick,100);
                shutter(steel,10,376+4*tick,100);
            }
        }else drawTile(487);
        host.render(s,0,255,true,speaking()&&pages.current().voice==Voice::Other);
    }
};
}
