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
    enum Scene { Idle, Greeting, Pan, Announcement, Chair, Return, Repeat };
    Scene scene=Idle;
    int elapsed=0;
    bool staging()const{return scene!=Idle;}
    // LS 204, 002B–00E4. La cámara recibe el centro y la pantalla
    // conserva el borde izquierdo. La llegada del actor 1 está en x=114.
    static constexpr int center=264,edge=center-160;
    static constexpr int firstPan=ScriptClock::cycles(3);
    static constexpr int panTime=ScriptClock::cycles(edge/8);
    static constexpr int rise5=ScriptClock::delay(45);
    static constexpr int rise4=rise5+ScriptClock::delay(30);
    static constexpr int lower8=rise4+ScriptClock::delay(120);
    static constexpr int lower4=lower8+ScriptClock::delay(10);
    static constexpr int lower5=lower4+ScriptClock::delay(45);
    static constexpr int response=lower5+ScriptClock::cycles(2);

    static Point feet(int actor){
        return actor==8?Point{155,120}:actor==4?Point{199,119}:Point{114,125};
    }
    static void say(Dialogue& pages,const char* key,int actor=1,int camera=0){
        const int center=std::clamp(feet(actor).x-camera,80,240);
        for(const auto& text:lines.at(key))
            pages.sayWrapped(actor==1?Voice::Player:Voice::Other,text,
                             prologue::smallFont,Screen::fixedSpeechWidth(center),actor==1?0:actor);
    }
    void look(Dialogue& pages)const{
        say(pages,"crewLook");
        say(pages,"crewWhat",4);
        say(pages,"crewNothing");
    }
    void cancel(){choosing=followup=firstVisit=false;}
    void talk(bool seen,Dialogue& pages){
        cancel();
        if(seen){
            elapsed=0;
            if(flags&Arrival){
                scene=Repeat;
                say(pages,"crewNoHelp");
            }else{
                scene=Greeting;
                say(pages,"crewHey");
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
    void step(Dialogue& pages,int& camera,isla::ScriptRandom& random){
        pages.step();
        ++elapsed;
        switch(scene){
            case Greeting:
                camera=0;
                if(pages.empty()){scene=Pan;elapsed=0;}
                break;
            case Pan:
                if(elapsed>=firstPan&&elapsed<firstPan+panTime&&elapsed%3==0)camera+=8;
                if(elapsed==firstPan+panTime){
                    scene=Announcement;elapsed=0;
                    say(pages,"crewHere",1,camera);
                }
                break;
            case Announcement:
                if(elapsed==response){
                    scene=Chair;elapsed=0;
                    pages.clear();say(pages,"crewChair",8,camera);
                }
                break;
            case Chair:
                if(pages.empty()){scene=Return;elapsed=0;camera-=8;}
                break;
            case Return:
                if(elapsed==panTime){scene=Idle;flags|=Arrival;}
                else if(elapsed%3==0)camera-=8;
                break;
            case Repeat:
                if(pages.empty()){
                    scene=Idle;
                    if(random(5)==1)say(pages,"crewTrue",8);
                }
                break;
            case Idle:break;
        }
    }
    int pose(int actor)const{
        if(scene==Pan)return actor==8?10:3;
        if(scene==Announcement){
            int rise=actor==8?0:actor==5?rise5:rise4;
            int lower=actor==8?lower8:actor==5?lower5:lower4;
            return elapsed<rise?3:elapsed<lower?10:11;
        }
        if(scene==Chair)return actor==8?9:11;
        return scene==Return?11:3;
    }
    void draw(Screen& screen)const{
        auto show=[&](int actor,const Costume& clothes,Point pos){
            Actor{clothes,pos,Front}.render(screen,0,255,0,false,nullptr,pose(actor),0,
                                          Actor::OverlayTime::script(elapsed));
        };
        show(8,hammock,feet(8));show(4,resting,feet(4));show(5,sun,{231,118});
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
