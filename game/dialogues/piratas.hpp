#pragma once
#include "engine/core/random.hpp"
#include "game/rooms/isla.hpp"
#include "engine/dialogue/dialogue.hpp"

namespace lookout {
// Sala 35, LS 216. Los indicadores conservan el orden de los bits 124 a 130.
struct StreetPirates {
    enum Flag { Rats=1, Circus=2, Met=4, Keg=8, Insult=16, Maps=32, Rescue=64 };
    int memory=0;
    bool minutes=false,ratGone=false,visited=false;
    Dialogue pages;
    enum Phase { Idle, Main, Offer, Likes, Monkeys, Business, Recruiting,
                 Correction, Question, Expulsion, Depressed, Refusal };
    Phase phase=Idle;
    bool metSeller=false,boughtMap=false,abducted=false;
    using Clock=isla::ScriptClock;
    enum Cue { None, Reading, Laugh, Scream, Hush, OfferPause, PointAtMap, Wave, Glance,
               Hands, FaceAway, Protest, Annoyed, Strike, Explain, CircusTalk,
               BarrelTalk, Gestures, OtherTalk, Dismiss };
    std::u32string squawkText;
    int menuWait=0;

    bool active()const{return phase!=Idle||!pages.empty();}
    void begin(bool bit16,bool bit65,bool bit304){
        if(active())return;
        visited=true;
        metSeller=bit16;
        boughtMap=bit65;
        abducted=bit304;
        phase=Main;
    }
    void say(const char* key,int pose=12,Cue cue=None,int duration=0){
        for(const auto& line:grog::lines.at(key))
            pages.sayWrapped(pose?Voice::Other:Voice::Player,line,prologue::smallFont,
                             Screen::fixedSpeechWidth(pose==255?80:110),pose,duration,cue);
    }
    void pause(int steps,Cue cue=None){
        pages.say(Voice::Other,U"",0,steps,cue);
    }
    // LS 217, 0000–004D. La acción 16 empieza seis ciclos antes del texto.
    // LS 216 vuelve a consultar el estado del hijo en el ciclo siguiente.
    static constexpr int lead=Clock::cycles(6),resume=Clock::cycles(1);
    void squawk(Cue cue){
        auto sound=replies::lines.at("streetSquawk").front();
        sound.replace(sound.find(U"{graznido}"),10,U"aa");
        pages.say(Voice::Other,sound,16,isla::TextSpeed::ticks(int(sound.size()))+resume,cue);
    }
    void interrupt(const char* key,int pose,Cue cue,int steps){
        say(key,pose,cue,steps+lead);
        squawk(cue);
    }
    static bool silent(const isla::Page& p){
        return p.text.empty()||(p.pose==16&&p.duration<=resume)
               ||(p.cue==Reading&&p.duration<=Clock::cycles(2));
    }
    // El traje 41 representa a los tres piratas. Cada orden modifica solo
    // sus propias capas, incluso mientras habla uno de los otros dos.
    struct Poses {
        std::array<Actor::ActionSample,7> actions{};
        int n=0;
        void add(int pose,int age=0){
            actions.at(n++)={pose,5*(age/Clock::cycles(1))};
        }
        std::span<const Actor::ActionSample> layers()const{return std::span(actions).first(n);}
    };
    Poses poses(const Dialogue& warnings,int ratAge,int idleAge=-1)const{
        Poses p;
        if(idleAge>=0)p.add(1,idleAge);
        const auto& d=ratAge>=0?warnings:pages;
        if(d.empty())return p;
        const auto& line=d.current();
        int age=line.initial-line.duration;
        if(ratAge>=0){
            if(line.pose==6){
                int since=line.cue==5?ratAge-Clock::cycles(11):ratAge;
                p.add(6,since);
                if(line.cue==1||line.cue==3||line.cue==5)p.add(7,since);
                if(line.cue==6){p.add(3);p.add(18);}
            }
            return p;
        }
        bool parrot=line.pose==16;
        if(line.pose&&line.pose<20&&!parrot)p.add(line.pose,age);
        if(line.pose==26){p.add(6,age);p.add(12,age);}
        switch(line.cue){
        case Scream:{
            int t=parrot?age+lead+Clock::cycles(10):age;
            if(parrot)p.add(6,t);
            p.add(9,t);
            if(t>=Clock::cycles(4))p.add(7,t-Clock::cycles(4));
            break;
        }
        case PointAtMap:if(age>=Clock::cycles(3))p.add(14,age-Clock::cycles(3));break;
        case Wave:p.add(15,age);break;
        case OfferPause:if(!parrot&&age>=Clock::delay(60))p.add(18);break;
        case Glance:p.add(9,age);p.add(5);p.add(13);break;
        case FaceAway:p.add(20);break;
        case Protest:if(age>=Clock::cycles(3))p.add(18);break;
        case Annoyed:p.add(8,age);break;
        case Strike:p.add(7,age);break;
        case Explain:if(age>=Clock::delay(60))p.add(9,age-Clock::delay(60));break;
        case CircusTalk:p.add(18);p.add(10,age);break;
        case BarrelTalk:p.add(10,age);break;
        case Hands:case Gestures:
            p.add(18);p.add(3);
            if(line.cue==Gestures)p.add(10,age);
            break;
        case Dismiss:p.add(18);break;
        case OtherTalk:p.add(3);break;
        default:break;
        }
        if(parrot)p.add(16,age+lead);
        else if((line.cue==OfferPause||line.cue==Scream||line.cue==Hush||line.cue==Laugh)&&line.duration<=lead)
            p.add(16,lead-line.duration);
        return p;
    }
    void together(const char* left,const char* right,Cue cue){
        pages.say(Voice::Other,grog::lines.at(left).front()+grog::lines.at(right).front(),26,0,cue);
        pause(Clock::delay(60),Hands);
    }
    // El destino de cada salto de escena se alcanza también al agotar sus páginas.
    void advance(){
        switch(phase){
            case Correction:say("gang0DBC");phase=Monkeys;break;
            case Question:say("gang11F4",6);phase=Business;break;
            case Expulsion:say("gang1CC2");interrupt("gang1CF6",9,Laugh,Clock::cycles(6));phase=Idle;break;
            case Depressed:say("gang1735");phase=Idle;break;
            case Refusal:say("gang1C86");phase=Idle;break;
            default:break;
        }
    }
    void step(isla::ScriptRandom& random){
        pages.step();
        if(pages.empty())advance();
        bool menu=pages.empty()&&phase>=Main&&phase<=Business;
        if(menu||(!pages.empty()&&pages.current().cue==Reading)){
            if(!menuWait){random(2);menuWait=Clock::cycles(1);}
            --menuWait;
        }else menuWait=0;
        if(!pages.empty()&&pages.current().pose==16){
            if(squawkText.empty()){
                squawkText=pages.current().text;
                auto at=replies::lines.at("streetSquawk").front().find(U"{graznido}");
                for(int i=0;i<2;++i)squawkText[at+i]=U'a'+random(26);
            }
        }else squawkText.clear();
    }
    void skip(){
        squawkText.clear();menuWait=0;
        if(pages.empty())phase=Idle;
        else{pages.clear();advance();}
    }
    enum Topic { AskRat, Offend, Apologize, Map, Accept, Decline, Leave, AskPirates,
                 Interest, Abduction, Vinegar, Believe, Doubt, Chimps, Barrel, Career,
                 Help, Cruise };
    struct Option {const char* key;Topic topic;};
    std::vector<Option> topics()const{
        if(!pages.empty())return {};
        std::vector<Option> menu;
        switch(phase){
            case Main:
                if(!(memory&Rats)){
                    if(memory&Insult)menu.push_back({"gang0041",Apologize});
                    else{
                        menu.push_back({ratGone?"gang00B6":"gang0166",AskRat});
                        menu.push_back({ratGone?"gang0102":"gang01AA",Offend});
                    }
                }
                if(!(memory&Maps))menu.push_back({metSeller?"gang0213":"gang028B",Map});
                else if(!minutes)menu.push_back({"gang02FD",Accept});
                if(!(memory&Circus)){
                    if(memory&Met)menu.push_back({"gang036F",Interest});
                    else menu.push_back({"gang03CF",AskPirates});
                }
                if(abducted&&!(memory&Rescue))menu.push_back({"gang0420",Abduction});
                menu.push_back({"gang047B",Leave});
                break;
            case Offer:return {{"gang07E2",Decline},{"gang0820",Leave},{"gang086C",Accept}};
            case Likes:return {{"gang0980",Apologize},{"gang09CD",Apologize},
                               {"gang0A17",Vinegar},{"gang0A71",Leave}};
            case Monkeys:return {{"gang0DF8",Believe},{"gang0E35",Doubt},
                                 {"gang0E7F",Chimps},{"gang0EED",Leave}};
            case Business:
                if(!(memory&Keg))menu.push_back({"gang1220",Barrel});
                if(!(memory&Rats)){
                    if(memory&Insult)menu.push_back({"gang127B",Apologize});
                    else menu.push_back({"gang12E1",AskRat});
                }
                menu.push_back({"gang1335",Leave});
                menu.push_back({"gang138B",Career});
                break;
            case Recruiting:return {{"gang17D7",Help},{"gang185A",Help},{"gang18E4",Cruise}};
            default:break;
        }
        return menu;
    }
    std::vector<std::u32string> options()const{
        std::vector<std::u32string> result;
        for(auto item:topics())result.push_back(grog::lines.at(item.key).front());
        return result;
    }
    void choose(int index){
        auto items=topics();
        if(index<0||index>=int(items.size()))return;
        auto item=items[index];
        if(phase==Recruiting)say(item.key,0);
        else{
            auto& line=grog::lines.at(item.key).front();
            int letters=Screen::speechCharacters(prologue::smallFont,line,Screen::fixedSpeechWidth(110));
            say(item.key,0,Reading,isla::TextSpeed::ticks(letters)+Clock::cycles(2));
        }
        switch(item.topic){
            case Leave:phase=Idle;break;
            case Map:
                memory|=Maps;
                if(boughtMap){
                    say("gang0565",12,PointAtMap);say("gang05A0",6);
                    interrupt("gang05C0",9,Laugh,Clock::delay(30));say("gang0600");
                }else say("gang063E");
                pause(Clock::cycles(8),Wave);say("gang066C");pause(Clock::delay(120),Gestures);
                pause(Clock::delay(60),Glance);say("gang06EA");pause(Clock::cycles(8),Wave);
                say("gang0715");pause(Clock::delay(60)+Clock::delay(30)+lead,OfferPause);
                squawk(OfferPause);say("gang07A4");
                phase=Offer;
                break;
            case Decline:say("gang08EF");phase=Main;break;
            case Accept:
                // OC 472 y dos doblones. El juego abona el dinero al adquirir las actas.
                minutes=true;
                say("gang0915");phase=Main;
                break;
            case AskRat:say("gang0953",6);phase=Likes;break;
            case Vinegar:
                memory|=Insult;
                interrupt("gang0B12",6,Scream,Clock::cycles(10));phase=Idle;
                break;
            case Offend:
                memory|=Insult;
                if(ratGone){say("gang0B7B",3,Protest);pause(Clock::delay(60),FaceAway);}
                else{say("gang0BBC",255);say("gang0BDF",255);pause(Clock::delay(30));say("gang0C04",3);}
                say("gang0C37",3);pause(Clock::cycles(6));phase=Expulsion;
                break;
            case Apologize:
                memory|=Rats;
                say("gang0C7A",6);interrupt("gang0CAD",9,Laugh,Clock::delay(30));
                say("gang0CD9",6,Annoyed);pause(Clock::delay(30));
                say("gang0D06",6);say("gang0D90",17);phase=Correction;
                break;
            case Believe:case Doubt:case Chimps:
                say(item.topic==Believe?"gang0F55":item.topic==Doubt?"gang0F77":"gang0FA0");
                say("gang0FF2");pause(Clock::delay(30),Hands);say("gang1082",3);phase=Main;
                break;
            case AskPirates:
                memory|=Met;
                pause(Clock::delay(60),Gestures);say("gang10B9",12,Explain);
                say(ratGone?"gang1126":"gang10F5",6);pause(Clock::cycles(5));
                pause(Clock::delay(30),Hands);interrupt("gang116B",17,Hush,Clock::cycles(2));
                say("gang1191");phase=Question;
                break;
            case Interest:phase=Question;break;
            case Barrel:
                memory|=Keg;
                together("gang143D","gang144F",BarrelTalk);together("gang1479","gang1491",None);
                say("gang14BD");phase=Main;
                break;
            case Career:
                memory|=Circus;
                say("gang155D",12,OtherTalk);say("gang159D",6,CircusTalk);say("gang15F5",12,OtherTalk);
                say("gang1625",6,Dismiss);say("gang1688",12,OtherTalk);
                if(ratGone)say("gang16DE",3);
                pause(Clock::delay(120),Gestures);
                phase=Depressed;
                break;
            case Abduction:
                memory|=Rescue;
                pause(Clock::delay(60),Gestures);say("gang1780",6);
                pause(Clock::delay(30));say("gang1795");phase=Recruiting;
                break;
            case Help:case Cruise:
                if(item.topic==Cruise){pause(Clock::delay(60));say("gang195B",0);say("gang19F7",0);say("gang1AA7",0);pause(Clock::delay(30));}
                pause(Clock::delay(60),Gestures);
                say("gang1AF8",6);say("gang1B09",12,OtherTalk);say("gang1B20",6,Dismiss);say("gang1B5D");say("gang1B87",6);
                if(memory&Circus){say("gang1BA6");say("gang1BD3",6);}
                if(ratGone){say("gang1C0B");say("gang1C26",6,Strike);}
                if(memory&Maps)say("gang1C46");
                pause(Clock::delay(120),Gestures);
                phase=Refusal;
                break;
        }
    }
};
}
