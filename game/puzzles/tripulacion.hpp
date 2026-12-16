#pragma once
#include "game/puzzles/receta.hpp"
#include "engine/dialogue/dialogue.hpp"

namespace lookout::departure {
// Sala 19, LS 204. Los temas usados persisten entre visitas a cubierta.
struct Mutiny {
    enum Flag : unsigned {
        Visited=1, Weather=2, Mutineers=4, Help=8, Map=16, Exhausted=32, Arrival=64
    };
    static constexpr unsigned allTopics=Weather|Mutineers|Help|Map;
    unsigned flags=0;
    bool choosing=false,followup=false,firstVisit=false;

    static void say(Dialogue& pages,const char* key,int actor=1){
        for(const auto& text:lines.at(key))
            pages.say(actor==1?Voice::Player:Voice::Other,text,actor==1?0:actor);
    }
    void look(Dialogue& pages)const{
        say(pages,"crewLook");
        say(pages,"crewWhat",4);
        say(pages,"crewNothing");
    }
    void cancel(){choosing=followup=firstVisit=false;}
    void talk(bool seen,bool /*paper*/,Dialogue& pages,int replyRoll=0){
        cancel();
        if(seen){
            if(flags&Arrival){
                say(pages,"crewNoHelp");
                if(replyRoll==1)say(pages,"crewTrue",8);
            }else{
                flags|=Arrival;
                say(pages,"crewHey");
                say(pages,"crewHere");
                say(pages,"crewChair",8);
            }
            return;
        }
        if((flags&allTopics)==allTopics){
            say(pages,"crewNoHelp");
            if(!(flags&Exhausted)){
                flags|=Exhausted;
                say(pages,"crewPardon",8);
                say(pages,"crewNothing");
            }
            return;
        }
        // 0438 marca la primera pregunta al abrir el menú, aunque se elija otra.
        firstVisit=!(flags&Visited);
        flags|=Visited;
        choosing=true;
    }
    struct Topic {const char* key;unsigned flag;};
    std::vector<Topic> topics(bool paper)const{
        if(!choosing)return {};
        if(followup)return {{"crewThanks",0},{"crewDefinition",0}};
        std::vector<Topic> result;
        if(firstVisit)result.push_back({"crewGuys",Visited});
        else if(!(flags&Help))result.push_back({"crewHelp",Help});
        if(!(flags&Weather))result.push_back({"crewWeather",Weather});
        if(paper&&!(flags&Map))result.push_back({"crewMap",Map});
        if(!(flags&Mutineers))result.push_back({"crewMutiny",Mutineers});
        result.push_back({"crewBack",0});
        return result;
    }
    std::vector<std::u32string> options(bool paper)const{
        std::vector<std::u32string> result;
        for(auto topic:topics(paper)){
            std::u32string text;
            for(const auto& line:lines.at(topic.key)){
                for(char32_t c:line){
                    if(c==U'\n'||c==U' '){
                        if(!text.empty()&&text.back()!=U' ')text+=U' ';
                    }else text+=c;
                }
                text+=U' ';
            }
            while(!text.empty()&&text.back()==U' ')text.pop_back();
            result.push_back(std::move(text));
        }
        return result;
    }
    void choose(int index,bool paper,Dialogue& pages){
        auto list=topics(paper);
        if(index<0||index>=int(list.size())||!pages.empty())return;
        if(followup){
            // Bit 118 suprime la lectura de la definición. Ambas vías llegan a 066C.
            cancel();
            say(pages,"crewThanks");
            return;
        }
        auto topic=list[index];
        cancel();
        flags|=topic.flag;
        say(pages,topic.key);
        switch(topic.flag){
            case Visited:say(pages,"crewEnough",4);break;
            case Weather:say(pages,"crewTry",4);break;
            case Mutineers:
                say(pages,"crewBoot");
                say(pages,"crewKeelhaul",8);
                choosing=followup=true;
                break;
            case Help:say(pages,"crewSun",8);break;
            case Map:
                say(pages,"crewSo",8);
                say(pages,"crewSoToo",4);
                break;
        }
    }
};
}
