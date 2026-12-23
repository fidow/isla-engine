#pragma once
#include "engine/core/random.hpp"
#include "game/cinematics/cartelas.hpp"
#include "game/cinematics/raiz.hpp"
#include "game/cinematics/fuegos.hpp"
#include "game/cinematics/retrato.hpp"
#include "game/cinematics/vuelo.hpp"
#include "game/objects/doblones.hpp"
#include <bit>

namespace lookout::departure {
// LS 200 de la sala 45, desde 08F5. SC 130 conecta el altar y el astillero.
struct Finale {
    enum Stage { Inactive, Retort, Rhymes, Plan, Mercy, Jam, Launch, Map, Crash, Stan,
        Greeting, Pitch, Fall, Inside, Trapped, Rising, Ready, Retry, Spray, Replay,
        Aerial, Fireworks, Reunion, Portrait, Offer, StanCut, Worry, HermanCut, Lesson, LastWords, Credits, Complete };
    Stage stage=Inactive;
    int tick=0,used=0,card=0,musicTick=-1;
    bool beer=false,selected=false,repeated=false,crewStranded=false;
    Verb verb=Verb::Walk;
    bool active()const{return stage!=Inactive;}
    bool menu()const{return stage>=Retort&&stage<=Mercy;}
    PortraitLights lights;
    enum Gesture { Question=1, Romantic, StanReply, ElaineAsks, Answer };
    int gestureTick=0,lesson=-1;
    bool answering=false;
    static void gesture(Dialogue& d,const char* key,int actor,Gesture cue){
        for(auto& text:lines.at(key))d.say(actor?Voice::Other:Voice::Player,text,actor,0,cue);
    }
    bool prompt()const{return menu()||(stage==Offer&&!answering)||stage==Lesson;}
    bool resting()const{return prompt()||stage==Trapped||stage==Ready||stage==Complete;}
    std::array<int,3> mapPoses{6,7,7};
    std::vector<MapFlight> flight;
    bool captionVisible()const{
        // SC 129 y SC 134 dejan un ciclo en blanco entre destellos.
        if(stage==Replay)return tick>=replayStart&&tick<replayEnd&&(tick-replayStart)%replayLoop<replayText;
        return stage==Aerial&&tick>=SkyShow::cycle&&tick<SkyShow::boom&&
            (tick-SkyShow::cycle)%SkyShow::captionLoop<SkyShow::caption;
    }
    void start(Stage next){
        stage=next;tick=0;selected=false;verb=Verb::Walk;
        if(next==Map)for(auto& pose:mapPoses)pose=roll(3)?6:7;
        if(next==Retry)flight=MapFlight::route(venue(site).map,venue(destination).map);
    }
    // SC 125 usa tres puntos de mapa para cuatro escenarios.
    struct Venue {
        int room;
        const Room* scene;
        Point map,hero,rival,elaine;
        int target;
        const char* description;
        int camera()const{return room==59?120:room==32?24:0;}
    };
    static const Venue& venue(int id){
        static const Venue yard{59,&shipyard::scene,island::approach870,{297,106},{230,105},{511,108},924,"rival0033"};
        static const Venue gymHall{43,&gym::scene,island::approach871,{186,133},{124,133},{331,96},939,"gymRival"};
        static const Venue lane{32,&alley::scene,island::approach872,{190,134},{136,134},{370,136},935,"laneRival"};
        static const Venue dock{83,&pier::scene,island::approach872,{185,121},{140,121},{345,121},936,"dockRival"};
        return id==43?gymHall:id==32?lane:id==83?dock:yard;
    }
    int site=59,destination=59,spin=6;
    bool initialYard=true;
    static constexpr unsigned initialSeed=9;
    unsigned seed=initialSeed;
    Point opponent()const{return initialYard?Point{243,104}:venue(site).rival;}
    int roll(int n){
        return isla::drawSeeded(seed,n);
    }
    void retry(){
        int point=roll(3);
        if(site!=59&&!beer)point=1;
        destination=point==1?59:point==0?43:roll(2)?32:83;
        spin=roll(3)?6:7;
        if(venue(site).map==venue(destination).map)spin=roll(3)?6:7;
        start(Retry);
    }
    using Clock=isla::ScriptClock;
    static constexpr int cycle=Clock::cycles(1);
    static constexpr int replayStart=Clock::delay(60),replayText=Clock::delay(20);
    static constexpr int replayLoop=replayText+cycle,replayEnd=replayStart+5*replayLoop;
    static constexpr int blinkWait=Clock::delay(60)+PortraitLights::eyelids;
    static constexpr int greeting=blinkWait+Clock::delay(30);
    static constexpr int question=greeting+blinkWait+Clock::delay(60);
    static constexpr int replyWait=Clock::delay(30)+PortraitLights::eyelids;
    static constexpr int readyWait=Clock::cycles(2)+3*Clock::delay(180);
    static constexpr int launchSteps=Clock::cycles(22),startFlight=launchSteps+cycle;
    static constexpr int dropPose6=Clock::cycles(11),dropPose7=dropPose6+Clock::delay(60);
    static constexpr int dropPose8=dropPose7+Clock::cycles(7)+Clock::delay(30);
    static constexpr int dropSteps=dropPose8+Clock::cycles(12);
    // SC 125 cede un ciclo tras cada llamada antes de observar que acabó el hijo.
    int flightSteps()const{return Clock::cycles(int(flight.size()));}
    int endFlight()const{return startFlight+flightSteps()+cycle;}
    int landingTime()const{return tick-endFlight()-Clock::delay(60);}
    int retryLength()const{
        return endFlight()+Clock::delay(60)+dropSteps+cycle+(site!=destination?Clock::cycles(21):0)+cycle;
    }
    void drawDrop(Screen& s)const{
        auto& next=venue(destination);
        int t=landingTime();
        if(t>=0){
            int pose=t<dropPose6?0:t<dropPose7?6:t<dropPose8?7:8;
            int age=std::min(t,dropSteps-1)-(pose==8?dropPose8:pose==7?dropPose7:pose==6?dropPose6:0);
            Point p=next.hero;
            p.y-=20*std::max(0,10-t/cycle);
            Actor{fallen,p,Front,{},(age/cycle)*5,pose}.render(s,0,255,false);
        }
        if(site==destination)Actor{angry,opponent(),Right,{},tick,11}.render(s,0,255,false);
        else if(t>=dropSteps+cycle){
            int age=(t-dropSteps-cycle)/cycle;
            if(age<20)Actor{descending,next.rival,Front,{},age*5,6}.render(s,0,255,false);
            else Actor{groom,next.rival,Right,{}}.render(s,0,255,false);
        }
    }
    void begin(){used=0;start(Retort);}
    static void say(Dialogue& d,const char* key,int actor=9){RootReturn::page(d,key,actor);}
    static const std::u32string& line(const char* key){return lines.at(key).front();}
    std::vector<std::u32string> options()const{
        std::vector<std::u32string> result;
        auto add=[&](std::initializer_list<const char*> names){
            int index=0;
            for(auto name:names){
                if(stage!=Rhymes||!(used&(1<<index)))result.push_back(line(name));
                ++index;
            }
        };
        switch(stage){
        case Offer:add({"end021F","end0263"});break;
        case Lesson:add({"end04C3","end059D","end05F4"});break;
        case Retort:add({"duel0907","duel095F","duel09C5","duel0A0E","duel0A65"});break;
        case Rhymes:add({"duel0BE0","duel0C3C","duel0C98","duel0CF2","duel0D4E","duel0DAC"});break;
        case Plan:add({"duel0E82","duel0EDC","duel0F39","duel0F8B","duel0FDE"});break;
        case Mercy:add({"duel1137","duel1179","duel11E3","duel122E"});break;
        default:break;
        }
        return result;
    }
    void choose(int i,Dialogue& d,bool secondLine=false){
        auto list=options();
        if(!prompt()||!d.empty()||i<0||i>=int(list.size()))return;
        d.say(Voice::Player,secondLine?line("end0535"):list[i],0,0,stage==Lesson?Answer:0);
        if(stage==Offer){
            answering=true;tick=gestureTick=0;
            gesture(d,i==0?"end02D4":"end030A",0,StanReply);return;
        }
        if(stage==Lesson){
            lesson=i;
            d.say(Voice::Other,U"",0,cycle); // SC 135, 0661 tras retirar la capa 289.
            say(d,i==0?"end0669":i==1?"end06CD":"end06F7",10);
            start(LastWords);return;
        }
        if(stage==Rhymes||(stage==Retort&&i==0)){
            if(stage==Rhymes){
                for(int bit=1;bit<=32;bit<<=1)if(!(used&bit)&&i--==0){used|=bit;break;}
            }
            int round=std::popcount(unsigned(used));
            if(round<3){
                say(d,"duel0B1E");say(d,round==0?"duel0B32":round==1?"duel0B64":"duel0B95");
                start(Rhymes);return;
            }
        }else if(stage==Retort&&i==1){say(d,"duel0E37");start(Plan);return;}
        else if(stage==Retort&&i==2){say(d,"duel10EF");start(Mercy);return;}
        else if((stage==Retort&&i==3)||(stage==Plan&&i==1)||(stage==Mercy&&i==3)){
            say(d,"duel12FC",0);start(Jam);return;
        }else if(stage==Plan&&i==0)say(d,"duel109A");
        else if(stage==Plan&&i==2)say(d,"duel1064");
        else if(stage==Mercy&&i==2)say(d,"duel1296",10);
        else if(stage==Mercy||(stage==Plan&&i==3))say(d,"duel12D2");
        if(stage!=Retort) say(d,"duel12DC");
        start(Launch);
    }
    void skip(Dialogue& d){
        d.clear();
        switch(stage){
        case Credits:nextCard();break;
        case Jam:start(Launch);break;
        case Launch:start(Map);break;
        case Map:start(Crash);break;
        case Stan:case Greeting:start(Pitch);break;
        case Pitch:start(Fall);break;
        case Fall:case Inside:start(Trapped);break;
        default:break;
        }
    }
    void key(char code,Dialogue& d){
        if(prompt()&&code>='1'&&code<='6')choose(code-'1',d);
        else if(stage==Trapped)start(Rising);
        else if(stage==Ready)for(auto& b:verbs)if(b.key==code){verb=b.verb;selected=false;}
    }
    bool coinsTaken=false;
    const Hotspot* targetAt(Point p)const{
        auto& here=venue(site);
        p.x+=here.camera();
        const Hotspot* rival=nullptr;
        for(auto& obj:here.scene->objects)if(obj.contains(p)){
            if(obj.id==here.target)rival=&obj;
            if(site==59&&((obj.id==907&&!beer)||(obj.id==926&&!coinsTaken)||obj.id==927))
                return &obj;
        }
        return rival;
    }
    void click(Point p,bool secondary,const Screen& screen,Dialogue& d,Purse& purse){
        if(!d.empty()){d.advance();return;}
        if(stage==Credits){nextCard();return;}
        if(stage==Offer||stage==Lesson){
            choose(PortraitLights::answer(stage==Lesson,p.y),d,stage==Lesson&&p.y>=171&&p.y<181);return;
        }
        if(prompt()){
            for(auto& c:layoutChoices(screen,options()))if(c.contains(p.y)){choose(c.index,d);return;}
            return;
        }
        if(stage==Trapped){start(Rising);return;}
        if(stage!=Ready||p.x<0)return;
        if(int b=Actions::hit(p);b>=0){verb=verbs[b].verb;selected=false;return;}
        if(p.y>=144){
            if(beer&&p.x>=157&&p.y>=153&&p.y<164){selected=true;verb=Verb::Use;}
            return;
        }
        auto& here=venue(site);
        auto* obj=targetAt(p);
        if(obj&&(obj->id==926||obj->id==927)){
            // SC 122 interrumpe la orden si hay que caminar hasta los doblones.
            if(verb==Verb::Take||secondary){
                if(obj->approach!=here.hero)retry();
                else if(purse.balance<=32765){purse.change(2,0);coinsTaken=true;}
            }else if(verb==Verb::Walk)retry();
        }else if(obj&&obj->id==907){
            if(verb==Verb::Look)say(d,"beer003C",0);
            else if(secondary||verb==Verb::Take||verb==Verb::Use)beer=true;
            else retry();
        }else if(obj){
            if(beer&&(selected||secondary)){start(Spray);return;}
            if(verb==Verb::Look)say(d,here.description,0);
            else if(verb==Verb::Walk)retry();
        }else if(verb==Verb::Walk)retry();
        verb=Verb::Walk;selected=false;
    }
    SkyShow sky;
    void step(Dialogue& d){
        advanceStory(d);
        auto mode=SkyShow::Quiet;
        if(stage==Fireworks)mode=tick<SkyShow::variable?SkyShow::Opening:SkyShow::Visible;
        else if((stage==Reunion&&tick>=cycle)||stage==StanCut)mode=SkyShow::Offscreen;
        else if(stage>=Portrait&&stage<Credits&&stage!=HermanCut)mode=SkyShow::Visible;
        lights.step(mode==SkyShow::Visible&&stage!=Fireworks);
        sky.update(mode,tick);
        if(stage==Aerial&&tick==SkyShow::boom)sky.sound=20;
    }
    void advanceStory(Dialogue& d){
        if(musicTick<0){
            if(stage>=Offer||(stage==Portrait&&tick==greeting&&(d.empty()||d.current().cue==Romantic)))
                musicTick=0;
        }else if(stage<Complete&&musicTick<1000000000)++musicTick;
        if(stage!=Ready&&stage!=Retry&&!d.empty()){
            if(d.current().cue==Romantic||d.current().cue==StanReply)++gestureTick;
            return;
        }
        if(stage==Portrait&&tick==greeting&&gestureTick<blinkWait){++gestureTick;return;}
        if(stage==Offer&&answering&&!tick&&gestureTick<replyWait){++gestureTick;return;}
        ++tick;
        switch(stage){
        case Jam:
            if(tick==12)say(d,"duel1389");
            if(tick==218)say(d,"duel144B",0);
            if(tick==248)start(Launch);
            break;
        case Launch:
            if(tick==2)say(d,"duel14A3",0);
            if(tick>=119)start(Map);
            break;
        case Map:if(tick>=IslandChase::sequence().end)start(Crash);break;
        case Crash:if(tick>=Clock::delay(60)+Clock::cycles(23))start(Stan);break;
        case Stan:
            if(tick==69){say(d,"yard0238",3);say(d,"yard026E",3);}
            if(tick>=129)start(Greeting);
            break;
        case Greeting:
            if(tick==36){say(d,"yard0302",3);say(d,"yard0318",3);start(Pitch);}
            break;
        case Pitch:
            if(tick==5)say(d,"yard0374",3);
            if(tick==35)say(d,"yard039F",3);
            if(tick==80)start(Fall);
            break;
        case Fall:if(tick>=20)start(Inside);break;
        case Inside:if(tick>=175)start(Trapped);break;
        case Rising:if(tick>=Clock::cycles(12))start(Ready);break;
        case Ready:if(tick>=readyWait)retry();break;
        case Retry:
            if(tick==Clock::cycles(5))d.clear();
            if(tick>=retryLength()){
                if(site!=destination)initialYard=false;
                site=destination;
                start(Ready);
            }
            break;
        case Spray:
            if(tick==51)say(d,"foam006D");
            if(tick==72)say(d,"foam0096");
            if(tick==102)say(d,"foam00B8");
            if(tick>=151){start(repeated?Aerial:Replay);repeated=true;}
            break;
        case Replay:if(tick>=replayEnd){start(Spray);tick=50;}break;
        case Aerial:if(tick>=SkyShow::mapEnd)start(Fireworks);break;
        case Fireworks:if(tick>=SkyShow::finish)start(Reunion);break;
        case Reunion:
            if(tick==47){say(d,"back0084",10);say(d,"back0096",0);say(d,"back00BE",10);say(d,"back00CC",0);}
            if(tick>=62)start(Portrait);
            break;
        case Portrait:
            if(tick==greeting){
                gestureTick=0;say(d,"end003C",0);gesture(d,"end00AA",10,Question);
                say(d,"end00C7",0);gesture(d,"end0110",10,Romantic);
            }
            if(tick==question){say(d,"end0183",10);start(Offer);}
            break;
        case Offer:
            if(answering){
                if(tick==1)say(d,"end0362",0);
                else {answering=false;start(StanCut);}
            }
            break;
        case StanCut:if(tick>=83){say(d,crewStranded?"end03B2":"end03ED",0);start(Worry);}break;
        case Worry:
            if(tick>=8){
                if(!crewStranded){say(d,"hermit016A",7);say(d,"hermit0199",7);}
                start(HermanCut);
            }
            break;
        case HermanCut:
            if(crewStranded&&tick==30){say(d,"hermit0057",4);say(d,"hermit00C0",5);}
            if(crewStranded&&tick==90)say(d,"hermit0128",4);
            if(tick>=(crewStranded?120:20)){say(d,"end0451",0);gesture(d,"end0484",10,ElaineAsks);start(Lesson);}break;
        case LastWords:{
            int wait=lesson==0?Clock::delay(120):lesson==2?Clock::delay(60):0;
            if(wait&&tick==wait)say(d,lesson==0?"end06A4":"end071B",0);
            if(tick>=wait+Clock::delay(60)){start(Credits);tick=-creditGap;}
            break;
        }
        case Credits:if(tick>=creditTime(cards[card])+creditGap)nextCard();
            break;
        default:break;
        }
    }
    // SC 127. En el JSON se conservan las duraciones nominales a 30 Hz.
    static constexpr int creditGap=Clock::delay(30);
    static constexpr int creditTime(const Card& c){return Clock::delay(c.ticks*2);}
    static void creditLine(Screen& screen,int index,const Credit& text){
        const bool footnote=index==6&&text.y==180;
        const auto& face=index==0||index==12?narrationFont:
            index==1||footnote?font:prologue::smallFont;
        int x=footnote?20:std::max(0,160-(Screen::paragraphWidth(face,text.label)+1)/2);
        screen.paragraph(face,text.label,{x,text.y},320,prologue::smallHeight,text.color,false);
    }
    void nextCard(){
        if(card+1<int(cards.size())-1){++card;tick=0;}
        else start(Complete);
    }
    void endDraw(Screen& s,const Actions& actions,const Dialogue& d,int clock)const{
        auto& r=stage==StanCut?pier::scene:stage==HermanCut?(crewStranded?hut::scene:beach::scene):portraitEnd::scene;
        s.camera=0;s.palette=r.colors;s.mask=r.mask;
        if(stage>=Credits){
            s.pixels.fill(0xff000000);
            auto& current=stage==Complete?cards.back():cards.at(card);
            int visible=creditTime(current);
            if(stage==Complete&&tick%(visible+2*creditGap+Clock::delay(60))>=visible)return;
            if(stage==Credits&&(tick<0||tick>=visible))return;
            for(auto& text:current.lines)creditLine(s,stage==Complete?int(cards.size())-1:card,text);
            return;
        }
        if(stage!=StanCut&&stage!=HermanCut)s.palette=lights.colors(r.colors);
        s.background(r.background,0);
        sky.draw(s);
        if(stage==StanCut){
            if(tick<44)Actor{shipyard::seller,{138,std::max(0,tick-30)*5},Front,{},clock,4}.render(s,0,50,false);
            else if(tick<53)Actor{splashStan,{138,70},Front,{},(tick-44)*4,6}.render(s,0,128,false);
        }else if(stage==HermanCut){
            if(crewStranded){
                auto& [pic,origin]=hut::layers.at(321);
                s.tile(pic,origin,0);
                int who=d.empty()?-1:d.current().pose;
                Actor{hook::owner,{133,127},Right,{},clock}.render(s,0,255,false);
                Actor{jail::otis,{178,125},Front,{},clock}.render(s,0,255,false,who==4);
                Actor{duel::carla::resident,{208,120},Left,{},clock}.render(s,0,255,false,who==5);
                if(!d.empty())s.speech(d.current().text,who==4?178:208,64,who==4?14:10);
                return;
            }
            Actor{castaway,{168,120},Right,{},clock}.render(s,0,255,false,!d.empty());
        }else{
            auto tile=[&](int id){auto& [pic,p]=portraitEnd::layers.at(id);s.tile(pic,p,0);};
            int cue=d.empty()?0:d.current().cue;
            int eye=0;
            if(stage==Portrait){
                if(tick<greeting)eye=PortraitLights::blink(285,tick-Clock::delay(60));
                else if(tick==greeting)eye=PortraitLights::blink(283,gestureTick-Clock::delay(60));
                else eye=PortraitLights::blink(285,tick-greeting-Clock::delay(60));
            }else if(stage==Offer&&answering)eye=PortraitLights::blink(283,gestureTick-Clock::delay(30));
            if(eye)tile(eye);
            if(stage==Offer||(stage==Lesson&&(d.empty()||cue==ElaineAsks))||stage==LastWords)tile(288);
            if(cue==Question||cue==Answer||(stage==Lesson&&(d.empty()||cue==ElaineAsks)))tile(289);
            if(stage==LastWords&&tick>0&&(lesson==0||(lesson==2&&tick<Clock::delay(60))))tile(287);
            if(d.empty()&&prompt())PortraitLights::menu(s,stage==Lesson,actions.cursor.y,options());
        }
        if(!d.empty()){
            int actor=d.current().pose;
            s.speech(d.current().text,actor==10?92:actor==7?168:220,actor==7?64:32,actor==10?13:actor==7?14:15);
        }
    }
    static void boomCaption(Screen& s,Point at){
        const auto text=line("air0083");
        int x=at.x-(Screen::paragraphWidth(prologue::smallFont,text)+1)/2;
        s.paragraph(prologue::smallFont,text,{x,at.y},320,prologue::smallHeight,11);
    }
    void draw(Screen& s,const Actions& a,const Dialogue& d,int clock)const{
        if(stage>=Portrait){endDraw(s,a,d,clock);return;}
        bool arriving=stage==Retry&&tick>=endFlight();
        auto& here=venue(arriving?destination:site);
        auto hero=here.hero,rival=opponent();
        bool inAir=stage==Map||stage==Aerial||(stage==Retry&&tick>=launchSteps&&!arriving);
        const auto& r=inAir?island::scene:stage==Fireworks?nightSky::scene:stage<Map?altar::scene:*here.scene;
        s.camera=&r==here.scene?here.camera():0;s.palette=r.colors;s.mask=r.mask;s.background(r.background,0);
        int who=d.empty()?-1:d.current().pose;
        auto actor=[&](const Costume& suit,int x,int y,Direction dir,int pose,int frame,int scale=255,bool talk=false){
            Actor{suit,{x,y},dir,{},frame,pose}.render(s,0,scale,false,talk);
        };
        if(inAir){
            if(stage==Aerial){
                if(captionVisible())centeredCaption(s,line("air0056"),160,15);
                if(tick>=SkyShow::boom&&tick<SkyShow::burstAt)boomCaption(s,here.map);
                if(tick>=SkyShow::burstAt){
                    int frame=(tick-SkyShow::burstAt)/cycle;
                    actor(burst,here.map.x,here.map.y,Front,6,frame*5,std::min(245,5+20*frame));
                }
            }else if(stage==Retry){
                if(tick>=startFlight&&tick<startFlight+flightSteps()){
                    int age=(tick-startFlight)/cycle;
                    flight.at(age).draw(s,tumbling,Front,spin,age);
                }
            }else IslandChase::sequence().draw(s,tick,mapPoses);
            return;
        }
        if(stage==Fireworks){
            sky.draw(s);
            return;
        }
        if(stage<Map){
            int fly=stage==Launch?std::clamp(tick-95,0,10):0;
            if(fly<10){
                int pose=0;
                if(stage==Jam&&tick>0&&tick<218){
                    int t=(tick-12)%60;pose=tick<12?6:tick>=192?11:t<30?9:t<45?7:8;
                }
                actor(fly?flying:pose?bottleHero:guybrush,136-fly*20,132-fly*15,fly?Left:Right,fly?6:pose,clock,255,who==0);
            }
            int pose=stage!=Launch||!tick?0:tick<32?7:tick<62?8:tick<92?9:tick<105?10:11;
            actor(pose?angry:groom,178,132,Left,pose,clock,255,who==9);
            if(!d.empty())s.speech(d.current().text,who==10?280:who==9?178:136,who==10?40:71,who==10?13:who==9?11:15);
            else for(auto& c:layoutChoices(s,options())){
                int y=c.y;s.label(std::u32string(1,char32_t('1'+c.index)),{1,y},14);
                for(auto& row:c.rows){s.label(row,{12,y},c.contains(a.cursor.y)?14:11);y+=9;}
            }
            return;
        }
        if(stage==Crash){
            if(tick>=Clock::delay(60)){
                // SC 130 aplica los colores al actor 12, solo en el traje 117.
                int age=(tick-Clock::delay(60))/cycle;
                Actor hit{impact,{270,93},Front,{},age*5,6};
                hit.renderMode4(s,{{1,3},{4,5},{6,15},{7,7}},0,255,false);
                actor(shards,270,93,Front,6,age*5);
            }
            return;
        }
        if(here.room==59){
            if(!coinsTaken)s.tile(shipyard::img926,{256,96},0);
            s.tile(shipyard::img927,{216,96},0);
            if(!beer)s.tile(shipyard::img907,{264,104},0);
        }
        if(arriving){drawDrop(s);return;}
        if(stage<=Fall){
            int x=stage==Stan?std::max(315,460-4*std::max(0,tick-30)):stage==Greeting?std::max(270,315-3*std::max(0,tick-20)):270;
            if(stage==Fall)x+=30*std::max(0,tick-4);
            actor(shipyard::seller,x,stage==Fall?120-15*std::max(0,tick-4):100,Left,stage==Fall?7:0,clock,255,who==3);
            if(stage==Greeting&&tick<20)actor(descending,225,105,Front,6,tick*5);
            else if(stage>=Greeting)actor(stage==Greeting?groom:angry,225,105,Right,stage==Greeting?0:stage==Fall?10:tick<35?7:tick<69?8:9,clock);
        }else if(stage<=Rising){
            int pose=stage==Trapped?10:stage==Rising?11:tick<20?6:tick<130?(tick/12%2?7:8):tick<165?9:10;
            actor(trapped,247,102,Back,pose,tick);
            actor(machine,247,102,Back,pose,tick);
            if(stage!=Inside)actor(groom,243,104,Right,0,clock);
        }else if(stage==Ready||stage==Retry){
            int step=tick/cycle;
            if(stage==Retry&&step>=5){
                int fly=std::max(0,step-9);
                if(step<20)actor(flying,hero.x+20*fly,hero.y-15*fly,Right,6,(step-5)*5);
            }else actor(guybrush,hero.x,hero.y,Left,0,clock,255,who==0);
            constexpr int hold=Clock::delay(180)/cycle;
            int pose=stage==Retry?(step<20?10:11):step<2?6:7+(step-2)/hold;
            int age=stage==Retry?(step<20?step:step-20):step<2?step:(step-2)%hold;
            actor(angry,rival.x,rival.y,Right,pose,age*5);
            if(stage==Ready&&d.empty()){
                Actions controls=a;controls.selected=verb;
                controls.draw(s,targetAt(a.cursor));
                if(beer)s.label(U"cerveza de raíz",{157,153},selected?14:11);
            }
        }else if(stage==Spray||stage==Replay){
            int t=stage==Replay?151:tick;
            actor(bottleHero,hero.x,hero.y,Left,t<9?12:t<39?14:t<43?15:t<51?16:t<63?13:17,t);
            if(t<51)actor(angry,rival.x,rival.y,Right,8,t);
            else actor(fizz,rival.x,rival.y,Right,t<72?6:t<117?7:t<132?8:9,t-51,255,who==9);
            if(captionVisible())centeredCaption(s,line("foam0118"),120,15);
        }else{
            actor(guybrush,hero.x,hero.y,Right,0,clock,255,who==0);
            actor(governor,std::max(hero.x+30,here.elaine.x-tick*4),here.elaine.y,Left,0,clock,255,who==10);
        }
        if(!d.empty())s.speech(d.current().text,who==9?rival.x-s.camera:who==3?172:hero.x-s.camera+(who==10?30:0),45,who==9?11:who?13:15);
    }
};
}
