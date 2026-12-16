#pragma once
#include "engine/dialogue/dialogue.hpp"
#include "recursos.hpp"
namespace lookout {
struct WatchmanMemory {
    bool met=false, realName=false, alias=false, occupation=false, busy=false;
    bool visitors=false, blind=false, identityAsked=false, governorAsked=false;
};
class Conversation {
    enum class Menu { Closed, Greeting, Identity, Duty, Goodbye };
    Menu menu=Menu::Closed;
    bool pointedOut=false, allowComplaint=false, allowCorrection=false;
    std::uint32_t seed=1;
    int choose(int count){
        seed=std::uint32_t((48271ULL*seed)%2147483647ULL);
        return int(seed%count);
    }
    std::u32string mistakenName(){
        std::u32string name=U"Threepwood";
        name[5]=U"bdfkmntz"[choose(8)];
        switch(choose(6)){
        case 1:name[3]=name[4]=U'o';break;
        case 2:name[3]=U'a';name[4]=U'@';break;
        case 3:name[3]=U'u';name[4]=U'@';break;
        case 4:name[5]=U'@';break;
        case 5:name.replace(2,4,U"ump@");break;
        }
        switch(choose(4)){
        case 1:name[8]=U'r';break;
        case 2:name.replace(7,2,U"al");break;
        case 3:name.replace(7,2,U"in");break;
        }
        if(!choose(4))name[9]=U'k';
        std::erase(name,U'@');
        return name;
    }
    void say(Topic key,Voice voice=Voice::Other){
        for(auto text:phrases.at(key)){
            auto index=text.find(U"{apellido}");
            if(index!=text.npos)text.replace(index,10,mistakenName());
            pages.say(voice,std::move(text));
        }
    }
    void goodbye(){
        if(memory.visitors&&memory.blind)memory.busy=true;
        say(Topic::luck);
        menu=Menu::Goodbye;
    }
public:
    unsigned randomState()const{return seed;}
    void restoreRandom(unsigned state){seed=state;}
    WatchmanMemory memory;
    Dialogue pages;
    bool facePlayer=false;
    bool active()const{return menu!=Menu::Closed;}
    void begin(bool afterKidnapping=false){
        pointedOut=allowCorrection=allowComplaint=facePlayer=false;
        pages.clear();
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
    void step(){
        pages.step();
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
    void select(size_t i){
        using enum Topic;
        const auto available=options();
        if(i>=available.size())return;
        auto key=available[i];
        say(key,Voice::Player);
        if(menu==Menu::Greeting){
            say(help);
            if(memory.met){
                say(familiar);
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
            say(oh);if(choose(2))say(saidThat);break;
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
