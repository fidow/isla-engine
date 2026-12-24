#pragma once
#include "engine/dialogue/dialogue.hpp"
#include "recursos.hpp"
#include "game/dialogues/apellido.hpp"
#include "game/dialogues/espera.hpp"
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
    ReplyWait wait;
    enum class Pending { None, Familiar, Correction };
    Pending pending=Pending::None;
    bool waiting()const{return pages.empty()&&(menu==Menu::Identity||menu==Menu::Duty);}
    void finishPage(isla::ScriptRandom& draw){
        if(!pages.empty())return;
        auto reply=pending;
        pending=Pending::None;
        if(reply==Pending::Familiar)say(Topic::familiar,Voice::Other,mistakenName(draw));
        if(reply==Pending::Correction&&draw(2))say(Topic::saidThat);
        if(waiting())wait.step(draw);
        if(pages.empty()&&menu==Menu::Goodbye){
            memory.met=true;
            menu=Menu::Closed;
        }
    }
    void say(Topic key,Voice voice=Voice::Other,std::u32string_view surname={}){
        for(auto text:phrases.at(key)){
            if(!surname.empty())insertSurname(text,U"{apellido}",surname);
            // LS 202 empieza cuando Guybrush ya ha alcanzado el objeto 498.
            int center=voice==Voice::Player?154:107;
            pages.sayWrapped(voice,std::move(text),prologue::smallFont,Screen::fixedSpeechWidth(center));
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
        wait={};pending=Pending::None;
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
        finishPage(draw);
    }
    void advance(isla::ScriptRandom& draw){
        if(pages.empty())return;
        pages.advance();
        finishPage(draw);
    }
    void cancel(){
        pending=Pending::None;
        pages.clear();
        if(menu==Menu::Greeting){menu=Menu::Closed;return;}
        if(active()&&menu!=Menu::Goodbye)goodbye();
    }
    std::vector<Topic> options()const{
        using enum Topic;
        std::vector<Topic> items;
        if(!pages.empty()||pending!=Pending::None)return items;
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
        if(waiting()&&!wait.remaining)wait.open(draw);
        wait={};
        auto key=available[i];
        say(key,Voice::Player);
        if(menu==Menu::Greeting){
            say(help);
            if(memory.met){
                pending=Pending::Familiar; // 0336 espera a que termine «¡Socorro!».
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
            say(oh);pending=Pending::Correction;break;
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
