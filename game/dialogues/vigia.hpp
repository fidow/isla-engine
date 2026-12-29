#pragma once
#include "engine/dialogue/dialogue.hpp"
#include "engine/animation/actor.hpp"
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
    // LS 202 conserva el rumbo hasta iniciar la réplica. Una línea que
    // continúa el mismo mensaje no vuelve a ejecutar waitForMessage.
    std::vector<Topic> topics;
    int pause=0;
    bool chosen=false;
    Direction direction=Left;
    size_t index()const{return topics.size()-pages.remainingPages();}
    bool halfTurn()const{
        if(!pointedOut||pause||pages.empty())return false;
        const auto i=index();
        const auto part=topics.at(i);
        return (part==Topic::duties||part==Topic::visitors)&&(!i||topics.at(i-1)!=part);
    }
    void startVoice(){
        if(pages.empty())return;
        using enum Topic;
        switch(topics.at(index())){
        case help:direction=Front;break;
        case hereReply:case hereReplyAgain:direction=Right;break;
        case duties:direction=Left;break;
        case visitors:direction=pointedOut?Right:Front;break;
        default:break;
        }
    }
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
        if(pages.empty())topics.clear();
        for(auto text:phrases.at(key)){
            topics.push_back(key);
            if(!surname.empty())insertSurname(text,U"{apellido}",surname);
            // LS 202 empieza cuando Guybrush ya ha alcanzado el objeto 498.
            int center=voice==Voice::Player?154:107;
            if(key==Topic::blind){
                // FF 08 y cuatro @ en el búfer de impresión. 76 unidades
                // de texto en el reloj aunque la pregunta muestre solo 72.
                const int count=int(text.size())+4;
                pages.say(voice,std::move(text),0,0,0,1,count);
            }else pages.sayWrapped(voice,std::move(text),prologue::smallFont,Screen::fixedSpeechWidth(center));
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
    bool paused()const{return pause>0;}
    int age()const{return pages.empty()?0:pages.current().initial-pages.current().duration;}
    int faceAge()const{
        return halfTurn()&&age()>=ScriptClock::cycles(1)?age()-ScriptClock::cycles(1):age();
    }
    Direction facing()const{
        return halfTurn()&&age()<ScriptClock::cycles(1)?Front:direction;
    }
    bool active()const{return menu!=Menu::Closed;}
    void begin(bool afterKidnapping=false){
        pointedOut=allowCorrection=allowComplaint=chosen=false;
        direction=afterKidnapping?Front:Left;
        pause=0;pages.clear();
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
        if(pause){
            if(--pause)return;
            if(pages.empty()&&menu==Menu::Goodbye&&direction==Right){
                direction=Front;
                pause=ScriptClock::cycles(1);
            }else if(pages.empty())finishPage(draw);
            else startVoice();
            return;
        }
        const int before=pages.remainingPages();
        pages.step();
        if(active()&&before!=pages.remainingPages()){
            if(pages.empty())pause=ScriptClock::cycles(1);
            else {
                const auto next=index();
                if(topics.at(next)!=topics.at(next-1))
                    pause=ScriptClock::cycles(next==1&&chosen?3:1);
                if(!pause)startVoice();
            }
            if(pause)return;
        }
        finishPage(draw);
    }
    void advance(isla::ScriptRandom& draw){
        if(pages.empty())return;
        if(!pause)pages.advance();
        pause=0;
        finishPage(draw);
        if(active())startVoice();
    }
    void cancel(){
        pending=Pending::None;
        pause=0;
        pages.clear();
        if(menu==Menu::Greeting){menu=Menu::Closed;return;}
        if(active()&&menu!=Menu::Goodbye)goodbye();
    }
    std::vector<Topic> options()const{
        using enum Topic;
        std::vector<Topic> items;
        if(pause||!pages.empty()||pending!=Pending::None)return items;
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
        chosen=true;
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
            pointedOut=true;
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
