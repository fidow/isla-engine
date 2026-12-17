#pragma once
#include "game/cinematics/aldea.hpp"
#include "game/cinematics/cartelas.hpp"
#include "engine/core/random.hpp"

namespace lookout::departure {
// Sala 70, LS 202. EN llama a LS 201 y éste a LS 204. Ni ellos ni
// OC 923 arrancan este bucle en los guiones disponibles.
struct BobIdle {
    static constexpr int rest=90,drop=9; // delay(180) a 60 Hz y nueve breakHere.
    static Actor bob(int frame){
        return {sailor,{158,99},Right,{},frame<0?0:frame*5,frame<0?3:7};
    }
    static void draw(Screen& s,int elapsed){
        bob(elapsed%(rest+drop)-rest).render(s,0,255,false);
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
    isla::ScriptRandom protestDraw;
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
    enum Gesture { Still, DropHead, DropAfterFive };
    static int headFrame(const Dialogue& d){
        if(d.empty()||d.current().pose!=6||!d.current().cue)return -1;
        auto& p=d.current();
        int frame=30+2*int(p.text.size())-p.duration;
        if(p.text.empty())frame=BobIdle::drop-p.duration;
        if(p.cue==DropAfterFive)frame-=5;
        return frame>=0&&frame<BobIdle::drop?frame:-1;
    }
    static void ghost(Dialogue& d,const char* key,bool ego=false,Gesture gesture=Still){
        for(auto& text:lines.at(std::string("returnGhost")+key)){
            d.say(ego?Voice::Player:Voice::Other,text,ego?0:6,0,gesture);
            gesture=Still;
        }
    }
    static void dropHead(Dialogue& d){d.say(Voice::Other,U"",6,BobIdle::drop,DropHead);}
    static void native(Dialogue& d,const char* key,int actor=5){
        page(d,std::string("returnRoot")+key,actor);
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
        d.say(Voice::Player,options()[i]);
        if(phase>=CallHerman&&phase<=Rescue){rescueReply(d,id);return;}
        if(phase==CrewMenu){crewReply(d,id);return;}
        if(phase==Monkey){start(Answer);return;}
        if(id=="0076"){weather=true;ghost(d,"01E7",false,DropAfterFive);}
        if(id=="017F"){head=true;ghost(d,"0308");dropHead(d);}
        if(id=="00BD"){
            if(!warned){ghost(d,"024C",false,DropHead);ghost(d,"026E");}
            else ghost(d,"02B0");
            warned=true;start(Bargain);
        }
        if(id=="039C"){
            constexpr const char* reply[]={"041E","0453","049D","04C1"};
            ++protests;ghost(d,reply[protestDraw(4)]);
        }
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
    static void page(Dialogue& d,const std::string& key,int actor){
        for(auto& text:lines.at(key))d.say(actor?Voice::Other:Voice::Player,text,actor);
    }
    // Sala 70, LS 205 y 207. Las opciones se identifican por su texto original.
    void rescueReply(Dialogue& d,const std::string& id){
        if(id=="018C"){start(Rescue);return;}
        if(id=="028A"||id=="0608"){
            askedGuide=true;page(d,"rescue0756",7);return;
        }
        if(id=="0227"){page(d,"rescue02E9",7);start(ExplainShip);return;}
        if(phase==ExplainShip){
            page(d,"rescue0495",7);page(d,"rescue049E",7);start(Rescue);return;
        }
        if(id=="04FC"){askedShip=true;page(d,"rescue0669",7);return;}
        if(id=="0547"){
            askedRescue=true;page(d,"rescue0684",7);page(d,"rescue06C3",7);return;
        }
        if(id=="05AE"){
            page(d,"rescue06F1",7);page(d,"rescue072F",0);page(d,"rescue0783",7);
            invited=!protests;start(Depart);
        }
    }
    void greet(Dialogue& d){
        static constexpr const char* keys[]={"0005","0013","0024","0036","005D","009F","00C1","0176","01D1","0235","027A"};
        static constexpr int actors[]={4,8,6,4,6,4,6,4,6,5,6};
        if(exchange==11){exchange=-1;return;}
        if(exchange==10)invited=true;
        page(d,std::string("friends")+keys[exchange],actors[exchange]);
        ++exchange;
    }
    void crewReply(Dialogue& d,const std::string& id){
        auto say=[&](const char* key,int actor){page(d,std::string("crew")+key,actor);};
        if(id=="00D4"){
            say("0207",5);say("0219",4);say("03B9",5);
            if(!protests&&!invited)say("040E",4);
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
        page(d,"dockReturn005C",0);page(d,withHerman?"dockReturn00A7":"dockReturn00FB",0);
    }
    void crewDraw(Screen& s,int who,Point& speaker,int& ink)const{
        auto draw=[&](int actor,const Costume& costume,int x,int delay,int color){
            if(phase==Gather&&tick<delay)return;
            bool walking=false;
            if(phase==Gather){int pos=12+3*(tick-delay);walking=pos<x;x=std::min(pos,x);}
            if(phase==Depart){x-=tick*3;if(x<5)return;walking=tick>0;}
            Point p{x,98+std::max(0,84-x)/5};
            Actor a{costume,p,phase==Depart&&tick?Left:Right,{},tick};
            if(walking)a.path.push_back({x,98});
            a.render(s,0,255,false,who==actor);
            if(who==actor){speaker=p;ink=color;}
        };
        if(withHerman){
            draw(7,castaway,phase==CallHerman?std::max(15,124-tick*3):protests||phase>=Rescue?57:124,30,14);
            return;
        }
        draw(8,hook::owner,64,44,12);draw(4,jail::otis,79,36,14);draw(5,duel::carla::resident,94,30,10);
    }
    void step(Actor& h,L& room,Dialogue& d){
        if(!d.empty())return;
        ++tick;
        switch(phase){
        case WalkTitle:case RowTitle:
            // SC 167 y 168. delay(30) a 60 Hz en negro, seguido de WaitForMessage.
            if(tick==15)d.say(Voice::Player,lines.at(phase==RowTitle?"returnRow":"returnWalk").front());
            else if(tick>15){
                if(phase==RowTitle)cliffEntry(h,room,d);
                else villageEntry(h,room);
            }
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
            learned=true;h.pos={protests?92:124,98};h.facing=protests?Right:Left;
            if(protests)start(Reaction);else resumeCrew(h);break;
        case Reaction:
            if(tick==106)ghost(d,"0BD1",true);
            if(tick>106)resumeCrew(h);
            break;
        case Gather:
            if(withHerman&&tick==66){
                if(protests){
                    page(d,"rescue003A",7);page(d,"rescue006C",7);start(NeedShip);
                }else{
                    page(d,"rescue00C1",7);page(d,"rescue00DB",7);
                    page(d,"rescue00F4",6);page(d,"rescue0124",7);start(Welcome);
                }
            }else if(tick==66){page(d,"crew0076",5);page(d,"crew008C",4);start(Welcome);}
            break;
        case CallHerman:
            if(tick>=37){page(d,"rescueCall000B",0);start(Rescue);}
            break;
        case Welcome:
            if(withHerman){start(CallHerman);break;}
            start(CrewMenu);
            if(!protests){exchange=0;greet(d);}
            break;
        case CrewMenu:if(chatter())greet(d);break;
        case Depart:
            if(tick>=82){h.pos.x-=3;h.pos.y=98+std::max(0,84-h.pos.x)/5;}
            if(h.pos.x<=12)start(PartFour);
            break;
        case PartFour:if(tick*returnMusic.rate>=30*returnMusic.length)land(h,room,d);break;
        case Arrival:start(Free);break;
        default:break;
        }
    }
    void skip(Actor& h,L& room,Dialogue& d){
        d.clear();
        if(phase==WalkTitle)villageEntry(h,room);
        else if(phase>=Meet&&phase<=Leave)complete(h,room);
        else if(phase==RowTitle)cliffEntry(h,room,d);
        else if(phase==Depart)start(PartFour);
        else if(phase==PartFour)land(h,room,d);
        else if(phase==CrewMenu)exchange=-1;
    }
    void draw(Screen& s,const Actor& h,const Actions& actions,const Dialogue& d)const{
        if(phase==PartFour||phase==Arrival){
            auto& r=phase==PartFour?partFour::scene:pier::scene;
            s.camera=0;s.palette=r.colors;s.mask=r.mask;s.background(r.background,0);
            if(phase==Arrival){
                h.render(s,0,255,false,!d.empty());
                if(!d.empty())s.speech(d.current().text,80,65,15);
            }
            return;
        }
        if(phase==WalkTitle||phase==RowTitle){
            s.camera=0;s.palette=village::scene.colors;s.pixels.fill(0xff000000);
            if(!d.empty())drawNarration(s,d.current().text,{5,5},phase==RowTitle?12:10);
            return;
        }
        int who=d.empty()?-1:d.current().pose;
        Point speaker=h.pos;
        int ink=15;
        if(phase>=Greeting){
            auto& r=cliff::scene;
            s.camera=0;s.palette=r.colors;s.mask=r.mask;s.background(r.background,0);
            for(int id:{746,747,748}){
                auto& [pic,p]=cliff::layers.at(id);s.tile(pic,p,0);
            }
            if(phase>=Gather)crewDraw(s,who,speaker,ink);
            if(!protests||phase<Reaction||(phase==Reaction&&tick<61)){
                int scale=phase==Reaction&&tick>=51?(61-tick)*25:255;
                int x=withHerman&&phase>=Rescue?0:158-((phase==Depart&&invited)||phase==CallHerman?tick*3:0);
                int frame=headFrame(d);
                int pose=phase==Reaction&&tick>=29?8:phase<=Farewell?0:head?3:6;
                if(frame>=0)BobIdle::bob(frame).render(s,0,255,false);
                else if(x>4)Actor{sailor,{x,99+std::max(0,84-x)/5},phase>=Gather?Left:Right,{},
                    tick,pose}.render(s,0,scale,false,who==6);
            }
            if(who==6){speaker={158,99};ink=11;}
            if(phase==Reaction&&tick<106){
                int pose=tick<11?6:tick<26?7:tick<34?8:tick<53?9:tick<66?10:tick<98?8:11;
                h.render(s,0,255,false,false,&bottleHero,pose);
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
        if(!d.empty()&&!d.current().text.empty())s.speech(d.current().text,speaker.x-s.camera,speaker.y-54,ink);
        if(d.empty()||chatter())for(auto& c:layoutChoices(s,options())){
            int y=c.y;s.label(std::u32string(1,char32_t('1'+c.index)),{1,y},14);
            for(auto& row:c.rows){s.label(row,{12,y},c.contains(actions.cursor.y)?14:11);y+=9;}
        }
    }
};
}
