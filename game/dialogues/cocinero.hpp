#pragma once
#include "game/rooms/isla.hpp"
#include "engine/dialogue/dialogue.hpp"

namespace lookout {
// SC 59. Los cinco primeros indicadores son los bits 66 a 70 y el último es 402.
struct CookTalk {
    enum Flag { News=1, Why=2, Ship=4, Companion=8, Drink=16, Farewell=32 };
    enum Phase { Idle, Greeting, Introduction, Advice, Menu, Reply, Leaving };
    Phase phase=Idle;
    int memory=0;
    bool learnedRaid=false,firstMenu=false;
    Dialogue pages;
    bool active()const{return phase!=Idle;}
    void say(const char* key,int actor=6){
        for(const auto& line:grog::lines.at(key))
            pages.say(actor==1?Voice::Player:Voice::Other,line,actor==1?0:actor);
    }
    void menu(){
        // 045A consume la pregunta al ofrecerla, aunque se elija otra.
        firstMenu=!(memory&Why);
        memory|=Why;
        phase=Menu;
    }
    void begin(){
        if(active())return;
        learnedRaid=false;
        if(memory&News)menu();
        else phase=Greeting;
    }
    void advice(){
        phase=Advice;
        say("cook0393");say("cook0422");
    }
    void step(){
        pages.step();
        if(!pages.empty())return;
        switch(phase){
            case Introduction:advice();break;
            case Advice:case Reply:menu();break;
            case Leaving:phase=Idle;break;
            default:break;
        }
    }
    void skip(){
        pages.clear();
        // El salto 01DD conduce al consejo, que se pronuncia fuera del bloque omitible.
        if(phase==Introduction)advice();
        else if(phase==Advice||phase==Reply)menu();
        else phase=Idle;
    }
    struct Option {const char* key;int topic;};
    std::vector<Option> topics()const{
        if(!pages.empty())return {};
        if(phase==Greeting)return {{"cook003D",0},{"cook008D",1},{"cook00DE",2}};
        if(phase!=Menu)return {};
        std::vector<Option> items;
        if(firstMenu)items.push_back({"cook0470",Why});
        if(!(memory&Ship))items.push_back({"cook04C2",Ship});
        if(!(memory&Companion))items.push_back({"cook051B",Companion});
        items.push_back({"cook055E",Farewell});
        if(!(memory&Drink))items.push_back({"cook05BB",Drink});
        return items;
    }
    std::vector<std::u32string> options()const{
        std::vector<std::u32string> result;
        for(auto item:topics())result.push_back(grog::lines.at(item.key).front());
        return result;
    }
    void choose(int index,bool hasGrog){
        auto items=topics();
        if(index<0||index>=int(items.size()))return;
        auto item=items[index];
        say(item.key,1);
        if(phase==Greeting){
            if(item.topic==1){say("cook0137");learnedRaid=true;}
            else if(item.topic==2)say("cook018A");
            memory|=News;
            phase=Introduction;
            say("cook01E3");say("cook0203");say("cook0284");say("cook030C");say("cook035B",1);
            return;
        }
        phase=Reply;
        switch(item.topic){
            case Why:say("cook0605");say("cook0663",255);break;
            case Ship:say("cook068B");memory|=Ship;break;
            case Companion:
                say("cook071B");say("cook0745");say("cook0766");
                memory|=Companion;
                break;
            case Farewell:
                say("cook0793");
                if(!(memory&Farewell)){
                    memory|=Farewell;
                    say("cook07B7");say("cook07F4");
                }
                phase=Leaving;
                break;
            case Drink:
                if(hasGrog)say("cook0831");
                else{say("cook085A");memory|=Drink;}
                break;
        }
    }
};
}
