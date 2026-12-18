#pragma once
#include "engine/dialogue/dialogue.hpp"
#include "recursos.hpp"
#include "game/dialogues/apellido.hpp"
namespace lookout {
struct WatchmanMemory {
    // Campo de compatibilidad de las partidas antiguas. SC 141 ya usa el estado común.
    unsigned legacySeed=1;
    bool met=false, realName=false, alias=false, occupation=false, busy=false;
    bool visitors=false, blind=false, identityAsked=false, governorAsked=false;
};
class Conversation {
    enum class Menu { Closed, Greeting, Identity, Duty, Goodbye };
    Menu menu=Menu::Closed;
    bool pointedOut=false, allowComplaint=false, allowCorrection=false;
    // LS 202, 06A6 y 0C76. La primera lista de saludos no usa este bucle.
    static constexpr int menuCycle=3;
    int waitTicks=0;
    bool waiting()const{return pages.empty()&&(menu==Menu::Identity||menu==Menu::Duty);}
    void poll(isla::ScriptRandom& draw){
        draw(2);
        waitTicks=menuCycle;
    }
    void say(Topic key,Voice voice=Voice::Other,std::u32string_view surname={}){
        for(auto text:phrases.at(key)){
            if(!surname.empty())insertSurname(text,U"{apellido}",surname);
            pages.say(voice,std::move(text));
        }
    }
    void goodbye(){
        if(memory.visitors&&memory.blind)memory.busy=true;
        say(Topic::luck);
        menu=Menu::Goodbye;
    }
public:
    WatchmanMemory memory;
    Dialogue pages;
    bool facePlayer=false;
    bool active()const{return menu!=Menu::Closed;}
    void begin(bool afterKidnapping=false){
        pointedOut=allowCorrection=allowComplaint=facePlayer=false;
        pages.clear();
        waitTicks=0;
        menu=Menu::Greeting;
        if(afterKidnapping){
            if(!memory.governorAsked){
                say(Topic::askGovernor,Voice::Player);
                say(Topic::lostGovernor);
                memory.governorAsked=true;
            }else say(Topic::alreadyAnswered);
            menu=Menu::Goodbye;
        }else if(memory.busy){
            say(Topic::busy);
            menu=Menu::Goodbye;
        }
    }
    void step(isla::ScriptRandom& draw){
        pages.step();
        if(waiting()&&(!waitTicks||!--waitTicks))poll(draw);
        if(pages.empty()&&menu==Menu::Goodbye){
            memory.met=true;
            menu=Menu::Closed;
        }
    }
    void cancel(){
        pages.clear();
        if(menu==Menu::Greeting){menu=Menu::Closed;return;}
        if(active()&&menu!=Menu::Goodbye)goodbye();
    }
    std::vector<Topic> options()const{
        using enum Topic;
        std::vector<Topic> items;
        if(!pages.empty())return items;
        if(menu==Menu::Greeting){
            items={party,nightlife,riddle,novel};
            if(memory.occupation)items.push_back(joke);
        }else if(menu==Menu::Identity){
            if(!memory.realName)items.push_back(memory.alias?correctName:introduce);
            else if(allowComplaint)items.push_back(complain);
            if(!memory.alias)items.push_back(alias);
            if(!pointedOut)items.push_back(here);
            if(!memory.occupation)items.push_back(profession);
            else if(!memory.identityAsked)items.push_back(askVisitors);
            items.push_back(leave);
        }else if(menu==Menu::Duty){
            if(allowCorrection)items.push_back(spellName);
            if(allowComplaint)items.push_back(complainAgain);
            if(!memory.visitors)items.push_back(visitorsQuestion);
            if(!memory.blind)items.push_back(blind);
            if(!pointedOut)items.push_back(hereAgain);
            items.push_back(farewell);
        }
        return items;
    }
    void select(size_t i,isla::ScriptRandom& draw){
        using enum Topic;
        const auto available=options();
        if(i>=available.size())return;
        // Un clic puede cerrar la última página y elegir antes del siguiente paso.
        if(waiting()&&!waitTicks)poll(draw);
        waitTicks=0;
        auto key=available[i];
        say(key,Voice::Player);
        if(menu==Menu::Greeting){
            say(help);
            if(memory.met){
                say(familiar,Voice::Other,mistakenName(draw));
                allowCorrection=true;
            }else{
                say(frightened);
                say(askName);
                allowComplaint=true;
            }
            menu=memory.occupation?Menu::Duty:Menu::Identity;
            return;
        }
        switch(key){
        case introduce:case correctName:
            memory.realName=true;
            say(ambition,Voice::Player);say(goodPlace);say(stupidName);
            if(memory.alias)say(worseName);
            allowComplaint=true;
            break;
        case complain:case complainAgain:
            allowComplaint=false;
            say(shoes);say(suggestions);break;
        case alias:
            memory.alias=true;
            allowComplaint=false;
            if(memory.realName){say(wrongName);say(shoutName,Voice::Player);say(whatever);}
            else say(agreeAlias);
            break;
        case here:case hereAgain:
            pointedOut=facePlayer=true;
            say(key==here?hereReply:hereReplyAgain);
            break;
        case profession:
            memory.occupation=true;
            allowComplaint=false;
            say(occupation);say(duties);say(visitors);
            menu=Menu::Duty;
            break;
        case visitorsQuestion:
            memory.visitors=true;
            allowComplaint=false;
            say(expected);
            break;
        case blind:
            memory.blind=true;
            allowComplaint=false;
            say(sheriff);
            break;
        case spellName:
            say(oh);if(draw(2))say(saidThat);break;
        case askVisitors:
            memory.identityAsked=true;
            allowComplaint=false;
            say(askIdentity);break;
        case leave:case farewell:goodbye();break;
        default:break;
        }
    }
};
}
