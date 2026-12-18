#pragma once
#include "engine/core/random.hpp"
#include "game/rooms/isla.hpp"
#include "engine/dialogue/dialogue.hpp"

namespace lookout {
// Sala 35, LS 216. Los indicadores conservan el orden de los bits 124 a 130.
struct StreetPirates {
    enum Flag { Rats=1, Circus=2, Met=4, Keg=8, Insult=16, Maps=32, Rescue=64 };
    int memory=0;
    bool minutes=false,ratGone=false;
    Dialogue pages;
    enum Phase { Idle, Main, Offer, Likes, Monkeys, Business, Recruiting,
                 Correction, Question, Expulsion, Depressed, Refusal };
    Phase phase=Idle;
    bool metSeller=false,boughtMap=false,abducted=false;
    unsigned seed=217;

    bool active()const{return phase!=Idle||!pages.empty();}
    void begin(bool bit16,bool bit65,bool bit304){
        if(active())return;
        metSeller=bit16;
        boughtMap=bit65;
        abducted=bit304;
        phase=Main;
    }
    // La pose identifica el par de fotogramas de habla de cada pirata.
    void say(const char* key,int pose=12){
        for(const auto& line:grog::lines.at(key))
            pages.say(pose?Voice::Other:Voice::Player,line,pose);
    }
    void squawk(){
        // LS 217 sustituye los caracteres 3 y 4 del graznido del loro.
        auto sound=replies::lines.at("streetSquawk").front();
        std::u32string letters;
        for(int i=0;i<2;++i){
            letters.push_back(U'a'+isla::drawSeeded(seed,26));
        }
        sound.replace(sound.find(U"{graznido}"),10,letters);
        pages.say(Voice::Other,sound,16);
    }
    void together(const char* left,const char* right){
        pages.say(Voice::Other,grog::lines.at(left).front()+grog::lines.at(right).front(),26);
    }
    // El destino de cada salto de escena se alcanza también al agotar sus páginas.
    void advance(){
        switch(phase){
            case Correction:say("gang0DBC");phase=Monkeys;break;
            case Question:say("gang11F4",6);phase=Business;break;
            case Expulsion:say("gang1CC2");say("gang1CF6",9);squawk();phase=Idle;break;
            case Depressed:say("gang1735");phase=Idle;break;
            case Refusal:say("gang1C86");phase=Idle;break;
            default:break;
        }
    }
    void step(){
        pages.step();
        if(pages.empty())advance();
    }
    void skip(){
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
        say(item.key,0);
        switch(item.topic){
            case Leave:phase=Idle;break;
            case Map:
                memory|=Maps;
                if(boughtMap){
                    say("gang0565");say("gang05A0",6);say("gang05C0",9);squawk();say("gang0600");
                }else say("gang063E");
                say("gang066C");say("gang06EA");say("gang0715");squawk();say("gang07A4");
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
                say("gang0B12",6);squawk();phase=Idle;
                break;
            case Offend:
                memory|=Insult;
                if(ratGone)say("gang0B7B",3);
                else{say("gang0BBC",255);say("gang0BDF",255);say("gang0C04",3);}
                say("gang0C37",3);phase=Expulsion;
                break;
            case Apologize:
                memory|=Rats;
                say("gang0C7A",6);say("gang0CAD",9);squawk();say("gang0CD9",6);
                say("gang0D06",6);say("gang0D90",17);phase=Correction;
                break;
            case Believe:case Doubt:case Chimps:
                say(item.topic==Believe?"gang0F55":item.topic==Doubt?"gang0F77":"gang0FA0");
                say("gang0FF2");say("gang1082",3);phase=Main;
                break;
            case AskPirates:
                memory|=Met;
                say("gang10B9");say(ratGone?"gang1126":"gang10F5",6);
                say("gang116B",17);squawk();say("gang1191");phase=Question;
                break;
            case Interest:phase=Question;break;
            case Barrel:
                memory|=Keg;
                together("gang143D","gang144F");together("gang1479","gang1491");
                say("gang14BD");phase=Main;
                break;
            case Career:
                memory|=Circus;
                say("gang155D");say("gang159D",6);say("gang15F5");say("gang1625",6);say("gang1688");
                if(ratGone)say("gang16DE",3);
                phase=Depressed;
                break;
            case Abduction:
                memory|=Rescue;
                say("gang1780",6);say("gang1795");phase=Recruiting;
                break;
            case Help:case Cruise:
                if(item.topic==Cruise){say("gang195B",0);say("gang19F7",0);say("gang1AA7",0);}
                say("gang1AF8",6);say("gang1B09");say("gang1B20",6);say("gang1B5D");say("gang1B87",6);
                if(memory&Circus){say("gang1BA6");say("gang1BD3",6);}
                if(ratGone){say("gang1C0B");say("gang1C26",6);}
                if(memory&Maps)say("gang1C46");
                phase=Refusal;
                break;
        }
    }
};
}
