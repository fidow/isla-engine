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
    bool beer=false,repeated=false,crewStranded=false;
    int selected=0;
    Verb verb=Verb::Walk;
    bool active()const{return stage!=Inactive;}
    bool menu()const{return stage>=Retort&&stage<=Mercy;}
    PortraitLights lights;
    enum Gesture { Question=1, Romantic, StanReply, ElaineAsks, Answer };
    int gestureTick=0,lesson=-1;
    bool answering=false;
    void gesture(Dialogue& d,const char* key,int actor,Gesture cue)const{
        for(auto& text:lines.at(key))d.sayWrapped(actor?Voice::Other:Voice::Player,text,
            prologue::smallFont,speechSpan(actor),actor,0,cue);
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
        stage=next;tick=0;selected=0;verb=Verb::Walk;
        if(next==Spray)shoutAt=0;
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
        // SC 125, 00DE–00EB. La carga centra en 160. Solo 59 ordena el centro 280.
        int camera()const{return room==59?120:0;}
    };
    static const Venue& venue(int id){
        static const Venue yard{59,&shipyard::scene,island::approach870,{297,106},{230,105},{511,108},924,"rival0033"};
        static const Venue gymHall{43,&gym::scene,island::approach871,{186,133},{124,133},{331,96},939,"gymRival"};
        static const Venue lane{32,&alley::scene,island::approach872,{190,134},{136,134},{370,136},935,"laneRival"};
        static const Venue dock{83,&pier::scene,island::approach872,{185,121},{140,121},{345,121},936,"dockRival"};
        return id==43?gymHall:id==32?lane:id==83?dock:yard;
    }
    // SC 130, 0436–0465. La máquina usa la posición propia del traje.
    // Al levantarse se recupera el punto de juego indicado por SC 125.
    static constexpr Point machineSpot{247,102};
    void placeHero(Actor& hero)const{
        if(stage>=Inside&&stage<=Rising){
            hero.pos=machineSpot;hero.facing=Back;
        }else if(stage==Ready){
            hero.pos=venue(site).hero;hero.facing=Left;
        }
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
    // SC 129. Solo 00B2 espera el mensaje. El resto de los gestos y
    // el disparo del traje 115 transcurren mientras habla el actor.
    static constexpr int shake=Clock::cycles(5),uncork=shake+Clock::delay(60);
    static constexpr int point=uncork+Clock::cycles(3),sprayHit=point+Clock::cycles(8);
    static constexpr int recoil=sprayHit+Clock::cycles(10),gasp=recoil+Clock::cycles(9);
    int shoutAt=0;
    int fizzAt()const{return shoutAt+Clock::delay(30);}
    int dissolveAt()const{return fizzAt()+Clock::cycles(20)+Clock::delay(30);}
    int sprayEnd()const{return dissolveAt()+Clock::cycles(26);}
    Actor sprayHero()const{
        int t=stage==Replay?sprayEnd():tick;
        int pose=t<shake?12:t<uncork?14:t<point?15:t<sprayHit?16:t<recoil?13:17;
        int first=t<shake?0:t<uncork?shake:t<point?uncork:t<sprayHit?point:t<recoil?sprayHit:recoil;
        return {bottleHero,venue(site).hero,Left,{},5*((t-first)/cycle),pose};
    }
    Actor sprayRival()const{
        int t=stage==Replay?sprayEnd():tick;
        if(t<sprayHit)return {angry,opponent(),Right,{},t,8};
        int pose=t<gasp?6:!shoutAt||t<fizzAt()?7:t<dissolveAt()?8:9;
        int first=pose==6?sprayHit:pose==7?gasp:pose==8?fizzAt():dissolveAt();
        int frame=(t-first)/cycle;
        // BC60 dispara el efecto al terminar la celda 24. La orden 78h
        // ocupa una entrada del traje pero no consume un ciclo de dibujo.
        if(pose==8&&frame>=12)++frame;
        return {fizz,opponent(),Right,{},5*frame,pose};
    }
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
    // SC 135 y 146 colocan cada voz a una altura fija en el retrato.
    // En el resto de escenas se parte de los pies y de la cámara de la sala.
    Point speechPoint(int who)const{
        auto overhead=[](Point p,int camera=0){
            return Point{std::clamp(p.x-camera,80,240),std::max(1,p.y-80)};
        };
        if(stage>=Portrait){
            if(who==4)return overhead({178,125});
            if(who==5)return overhead({208,120});
            if(who==7)return overhead({168,120});
            return {who==10?92:220,8};
        }
        if(stage<Map){
            if(who==10)return {280,40}; // LS 200, 1296
            return overhead({who==9?178:136,132});
        }
        auto& here=venue(site);
        if(who==3)return overhead(stage==Stan?Point{315,100}:Point{270,105},here.camera());
        if(who==9)return overhead(opponent(),here.camera());
        if(who==10)return overhead({here.hero.x+30,here.elaine.y},here.camera());
        return overhead(here.hero,here.camera());
    }
    int speechSpan(int actor)const{return Screen::fixedSpeechWidth(speechPoint(actor).x);}
    void say(Dialogue& d,const char* key,int actor=9)const{RootReturn::page(d,key,actor,speechSpan(actor));}
    void sayOnScreen(Screen& s,const Dialogue& d)const{
        const auto& page=d.current();
        int who=page.pose;
        auto at=speechPoint(who);
        int color=who==4||who==7?14:who==5?10:who==9?11:who?13:15;
        s.fixedSpeech(page.text,at.x,at.y,color);
    }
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
        auto& reply=secondLine?line("end0535"):list[i];
        int count=Screen::speechCharacters(prologue::smallFont,reply,speechSpan(0));
        // SC 146, verbos 120 y 121 de la segunda pregunta. FE 08 y los tres
        // espacios que 9EB4 convierte en @ cuentan en el reloj, sin tinta.
        if(stage==Lesson&&i==0)count+=4;
        d.say(Voice::Player,reply,0,0,stage==Lesson?Answer:0,1,count);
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
    // SC 130, 001C retira la botella 783 durante el primer ciclo del mapa.
    // La cerveza 907 es un objeto distinto. Si no quedan monedas ocupa la primera fila.
    std::vector<InventorySlot> inventory(const Screen& screen,const Purse& purse)const{
        std::vector<InventorySlot> result;
        auto add=[&](int id,std::u32string label){
            int end=176+screen.textWidth(label),y=152+8*int(result.size());
            result.push_back({id,std::move(label),{176,y},end,8});
        };
        if(purse.balance)add(497,purse.name());
        if(stage<Map||(stage==Map&&tick<cycle))add(783,U"botella mágica de seltz");
        else if(beer)add(907,U"cerveza de raíz");
        return result;
    }
    void inspect(int id,Dialogue& d,const Purse& purse,Verb& action,int& item)const{
        if(!item&&(id==497||id==783||id==907)&&(action==Verb::Use||action==Verb::Give)){
            item=id;return;
        }
        auto reply=[&](const char* key){d.say(Voice::Player,replies::lines.at(key).front());};
        if(item){
            if(item!=id){
                if(action==Verb::Use&&(item==783||id==783))d.say(Voice::Player,lines.at("brig783")[3]);
                else reply("other");
            }
        }else if(action==Verb::Look){
            if(id==497)d.say(Voice::Player,purse.look());
            else if(id==783)d.say(Voice::Player,lines.at("brig783")[1]);
            else if(id==907)say(d,"beer003C",0);
            else reply("look");
        }else if(action==Verb::Take){
            if(id!=907)reply("take");
        }else if(action==Verb::Push||action==Verb::Pull)reply("move");
        else if(action==Verb::Open)reply("open");
        else if(action!=Verb::Walk)reply("other");
        action=Verb::Walk;item=0;
    }
    void inspect(int id,Dialogue& d,const Purse& purse){
        inspect(id,d,purse,verb,selected);
    }
    void key(char code,Dialogue& d,const Screen& screen,const Purse& purse){
        if(prompt()&&code>='1'&&code<='6')choose(code-'1',d);
        else if(stage==Trapped)start(Rising);
        else if(stage==Ready){
            if(code=='1'||code=='2'){
                auto slots=inventory(screen,purse);
                if(int(slots.size())>code-'1')inspect(slots[code-'1'].id,d,purse);
                return;
            }
            for(auto& b:verbs)if(b.key==code){verb=b.verb;selected=0;}
        }
    }
    bool coinsTaken=false;
    const Hotspot* targetAt(Point p)const{
        auto& here=venue(site);
        p.x+=here.camera();
        // findObject visita 924 antes que 927. En la sala 43 la puerta
        // y el camino se consultan antes que la zona de uso de 939.
        for(auto& obj:here.scene->objects)if(obj.contains(p)){
            if(site==43&&(obj.id==592||obj.id==593))return nullptr;
            if(obj.id==here.target)return &obj;
            if(site==59&&((obj.id==907&&!beer)||(obj.id==926&&!coinsTaken)||obj.id==927))
                return &obj;
        }
        return nullptr;
    }
    void click(Point p,bool /*secondary*/,const Screen& screen,Dialogue& d,Purse& purse){
        if(!d.empty()){d.advance();return;}
        if(stage==Credits){nextCard();return;}
        if(stage==Offer||stage==Lesson){
            choose(PortraitLights::answer(stage==Lesson,p.y),d,stage==Lesson&&p.y>=171&&p.y<181);return;
        }
        if(prompt()){
            for(auto& c:layoutChoices(screen,options(),145,8,320))if(c.overText(screen,p)){choose(c.index,d);return;}
            return;
        }
        if(stage==Trapped){start(Rising);return;}
        if(stage!=Ready||p.x<0)return;
        if(int b=Actions::hit(p);b>=0){verb=verbs[b].verb;selected=0;return;}
        if(p.y>=144){
            for(auto& slot:inventory(screen,purse))
                if(slot.contains(p)){inspect(slot.id,d,purse);break;}
            return;
        }
        auto& here=venue(site);
        auto* obj=targetAt(p);
        if(obj&&(obj->id==926||obj->id==927)){
            // SC 122 interrumpe la orden si hay que caminar hasta los doblones.
            if(obj->approach!=here.hero)retry();
            else if(verb==Verb::Take){
                if(purse.balance<=32765){purse.change(2,0);coinsTaken=true;}
            }else {inspect(obj->id,d,purse);return;}
        }else if(obj&&obj->id==907){
            if(verb==Verb::Take)beer=true;
            else{
                // OC 907 admite Usar antes de recogerla. La segunda
                // pulsación recoge la botella antes de ejecutar la frase.
                if(selected&&verb==Verb::Use)beer=true;
                inspect(907,d,purse);
                return;
            }
        }else if(obj){
            // OC 924, 935, 936 y 939 exigen el operando 907.
            if(verb==Verb::Use&&selected==907){beer=true;start(Spray);return;}
            if(verb==Verb::Talk||verb==Verb::Give)return;
            if(verb==Verb::Look)say(d,here.description,0);
            else if(verb==Verb::Use)d.say(Voice::Player,replies::lines.at("other").front());
            else {inspect(obj->id,d,purse);return;}
        }else if(verb==Verb::Walk)retry();
        verb=Verb::Walk;selected=0;
    }
    SkyShow sky;
    void step(Dialogue& d){step(d,sky.drawRandom);}
    void step(Dialogue& d,isla::ScriptRandom& random){
        advanceStory(d);
        updateSky(random);
        if(stage==Spray&&shoutAt&&tick==fizzAt()+Clock::cycles(11))sky.sound=20;
        if(stage==Aerial&&tick==SkyShow::boom)sky.sound=20;
    }
    void updateSky(isla::ScriptRandom& random,int elapsed=Clock::normal){
        auto mode=SkyShow::Quiet;
        if(stage==Fireworks)mode=tick<SkyShow::variable?SkyShow::Opening:SkyShow::Visible;
        else if((stage==Reunion&&tick>=cycle)||stage==StanCut)mode=SkyShow::Offscreen;
        else if(stage>=Portrait&&stage<Credits&&stage!=HermanCut)mode=SkyShow::Visible;
        // SC 127 congela a SC 159 si sigue activo. Si SC 160 ya esperaba
        // el próximo estallido, sigue generando figuras en la sala vacía.
        else if(stage>=Credits&&(sky.mode==SkyShow::Hidden||
                 (sky.mode==SkyShow::Visible&&!sky.pose)))mode=SkyShow::Hidden;
        bool portrait=mode==SkyShow::Visible&&stage!=Fireworks;
        // EN 89 inicia LS 202 antes de SC 135. Una vez en marcha la
        // ranura 3 de SC 160 precede a la 4 de LS 202 en cada ciclo.
        bool entering=portrait&&sky.mode!=mode;
        if(entering)lights.step(true,random,elapsed);
        sky.update(mode,tick,random,elapsed);
        if(!entering)lights.step(portrait,random,elapsed);
        if(mode==SkyShow::Hidden)sky.sound=0;
    }
    void advanceStory(Dialogue& d){
        if(musicTick<0){
            if(stage>=Offer||(stage==Portrait&&tick==greeting&&(d.empty()||d.current().cue==Romantic)))
                musicTick=0;
        }else if(stage<Complete&&musicTick<1000000000)++musicTick;
        if(stage!=Ready&&stage!=Retry&&stage!=Spray&&!d.empty()){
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
            if(tick==sprayHit)say(d,"foam006D");
            if(tick==gasp){d.clear();say(d,"foam0096");}
            // WaitForMessage se libera en el ciclo siguiente al borrado.
            if(tick>gasp&&!shoutAt&&d.empty()&&tick%cycle==0)shoutAt=tick+cycle+Clock::delay(60);
            if(shoutAt){
                if(tick==shoutAt)say(d,"foam00B8");
                if(tick>=sprayEnd()){start(repeated?Aerial:Replay);repeated=true;}
            }
            break;
        case Replay:
            // 0152 vuelve directamente a 006A sin repetir la preparación.
            if(tick>=replayEnd){start(Spray);tick=sprayHit;say(d,"foam006D");}
            break;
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
                if(!d.empty())sayOnScreen(s,d);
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
        if(!d.empty())sayOnScreen(s,d);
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
            if(!d.empty())sayOnScreen(s,d);
            else for(auto& c:layoutChoices(s,options(),145,8,320)){
                int y=c.y,ink=c.overText(s,a.cursor)?14:2;
                for(auto& row:c.rows){s.label(row,{0,y},ink);y+=c.rowHeight;}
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
            actor(shipyard::seller,x,stage==Fall?120-15*std::max(0,tick-4):stage==Pitch?105:100,Left,stage==Fall?7:0,clock,255,who==3);
            if(stage==Greeting&&tick<20)actor(descending,225,105,Front,6,tick*5);
            else if(stage>=Greeting)actor(stage==Greeting?groom:angry,225,105,Right,stage==Greeting?0:stage==Fall?10:tick<35?7:tick<69?8:9,clock);
        }else if(stage<=Rising){
            int pose=stage==Trapped?10:stage==Rising?11:tick<20?6:tick<130?(tick/12%2?7:8):tick<165?9:10;
            actor(trapped,machineSpot.x,machineSpot.y,Back,pose,tick);
            actor(machine,machineSpot.x,machineSpot.y,Back,pose,tick);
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
            }
        }else if(stage==Spray||stage==Replay){
            sprayHero().render(s,0,255,false);
            sprayRival().render(s,0,255,false,who==9);
            if(captionVisible())centeredCaption(s,line("foam0118"),120,15);
        }else{
            actor(guybrush,hero.x,hero.y,Right,0,clock,255,who==0);
            actor(governor,std::max(hero.x+30,here.elaine.x-tick*4),here.elaine.y,Left,0,clock,255,who==10);
        }
        if(!d.empty())sayOnScreen(s,d);
    }
};
}
