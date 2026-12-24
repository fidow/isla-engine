#pragma once
#include "game/rooms/isla.hpp"
#include "engine/animation/actor.hpp"
#include "engine/core/random.hpp"
#include "engine/dialogue/dialogue.hpp"

namespace lookout {
// SC 59. Los cinco primeros indicadores son los bits 66 a 70 y el último es 402.
struct CookTalk {
    enum Flag { News=1, Why=2, Ship=4, Companion=8, Drink=16, Farewell=32 };
    enum Phase { Idle, Greeting, Returning, Question, Opening, Introduction, Advice, Menu, Reply, Leaving };
    Phase phase=Idle;
    int memory=0;
    bool learnedRaid=false,firstMenu=false;
    Dialogue pages;
    bool active()const{return phase!=Idle;}
    struct Option {const char* key;int topic;};
    std::vector<Option> topics()const{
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

    std::vector<Choice> choices(const Screen& screen)const{
        return layoutChoices(screen,options(),145,8,320);
    }

    // CO 37. Los gestos 9 y 10 mueven capas distintas de la boca.
    // Una orden repetida sustituye solo su versión anterior.
    std::vector<Actor::ActionSample> layers{{7,0,0}};
    int poseTicks=0;
    void animate(int action){
        std::erase_if(layers,[=](const auto& a){return a.action==action;});
        layers.push_back({action,0,0});
        poseTicks=0;
    }
    void stepPose(){
        if(++poseTicks<ScriptClock::cycles(1))return;
        poseTicks=0;
        for(auto& a:layers)++a.frame;
    }
    void draw(Screen& screen,const Actor& actor)const{
        actor.renderActions(screen,0,255,0,actor.costume,0,nullptr,false,0,0,{},true,-1,layers);
    }

    // SC 59, 0010 selecciona posición fija para las dos voces. En 0663
    // se cambia el centro y la tinta solo para la palabra de la cartela.
    void drawPage(Screen& screen)const{
        if(pages.empty())return;
        const auto& page=pages.current();
        if(page.pose==255)screen.fixedSpeech(page.text,155,95,4);
        else screen.fixedSpeech(page.text,160,40,page.voice==Voice::Player?15:11);
    }

    enum Kind { Speak, Wait, Gesture, Face, Mark, Start, OrderDrink };
    struct Cue {Kind kind;int value;const char* text=nullptr;};
    std::deque<Cue> cues;
    int remaining=0,nextDraw=0;
    bool answeringMenu=false;
    void pause(int cycles){cues.push_back({Wait,ScriptClock::cycles(cycles)});}
    void gesture(int action){cues.push_back({Gesture,action});}
    void start(Phase part){cues.push_back({Start,part});}
    void say(const char* key,int actor=6){
        cues.push_back({Speak,actor,key});
        // WaitForMessage se despacha un ciclo después de retirar el texto.
        pause(1);
    }
    void begin(){
        if(active())return;
        learnedRaid=false;
        if(!(memory&News)){phase=Greeting;return;}
        phase=Returning;
        animate(8);
        remaining=ScriptClock::cycles(6);
        start(Menu);
    }
    void speak(const char* key,int actor){
        if(actor==6)animate(4);
        for(const auto& line:grog::lines.at(key))
            pages.sayWrapped(actor==1?Voice::Player:Voice::Other,line,prologue::smallFont,
                             Screen::fixedSpeechWidth(actor==255?155:160),actor==1?0:actor);
    }
    void choose(int index){
        auto items=topics();
        if(index<0||index>=int(items.size()))return;
        auto item=items[index];
        answeringMenu=phase==Menu;
        phase=Question;
        speak(item.key,1);
        // SC 14, 00FE–0105. Espera al texto, cede dos veces y entrega la
        // decisión. SC 59 ya consultó 193 y la lee en el siguiente ciclo.
        pause(4);
        if(!answeringMenu){
            start(Opening);
            gesture(8);pause(8);
            if(item.topic==1){
                // 0137 no espera. Se sustituye en el mismo ciclo por 01E3.
                cues.push_back({Mark,551});
            }else if(item.topic==2){
                gesture(10);gesture(9);say("cook018A");gesture(11);pause(2);
            }
            start(Introduction);
            gesture(9);
            // Sustituir el texto de 0137 cierra la boca antes de abrirla de nuevo.
            if(item.topic==1)gesture(5);
            say("cook01E3");pause(2);say("cook0203");
            gesture(9);say("cook0284");gesture(10);pause(2);gesture(9);say("cook030C");
            gesture(11);gesture(6);pause(5);gesture(7);pause(11);
            say("cook035B",1);pause(6);gesture(8);pause(5);
            advice();
            return;
        }
        start(item.topic==Farewell?Leaving:Reply);
        switch(item.topic){
            case Why:
                say("cook0605");pause(6);cues.push_back({Face,Front});pause(6);
                say("cook0663",255);pause(6);cues.push_back({Face,Left});pause(1);
                break;
            case Ship:
                gesture(9);cues.push_back({Mark,Ship});say("cook068B");
                break;
            case Companion:
                say("cook071B");gesture(9);say("cook0745");
                cues.push_back({Mark,Companion});say("cook0766");
                break;
            case Farewell:
                say("cook0793");
                if(!(memory&Farewell)){
                    cues.push_back({Mark,Farewell});
                    pause(3);gesture(9);say("cook07B7");
                    pause(2);gesture(9);gesture(10);say("cook07F4");
                }
                gesture(11);gesture(6);pause(5);gesture(7);start(Idle);
                return;
            case Drink:
                gesture(9);cues.push_back({OrderDrink,0});pause(1);
                break;
        }
        start(Menu);
    }
    void advice(){
        start(Advice);gesture(1);gesture(9);say("cook0393");say("cook0422");start(Menu);
    }
    bool talking=false;
    void proceed(bool hasGrog,Direction& facing){
        if(talking&&pages.empty()){animate(5);talking=false;}
        while(!cues.empty()&&pages.empty()&&!remaining){
            const auto cue=cues.front();
            cues.pop_front();
            switch(cue.kind){
                case Speak:speak(cue.text,cue.value);talking=cue.value==6;break;
                case Wait:remaining=cue.value;break;
                case Gesture:animate(cue.value);break;
                case Face:facing=Direction(cue.value);break;
                case Mark:
                    if(cue.value==551)learnedRaid=true;
                    else memory|=cue.value;
                    break;
                case Start:
                    phase=Phase(cue.value);
                    if(phase==Introduction)memory|=News;
                    if(phase==Menu){
                        // 045A consume la pregunta al ofrecerla, aunque se elija otra.
                        firstMenu=!(memory&Why);
                        memory|=Why;
                        nextDraw=0;
                    }
                    break;
                case OrderDrink:
                    // 0828 consulta SC 65 al responder, cuando la jarra puede haberse fundido.
                    if(!hasGrog)memory|=Drink;
                    speak(hasGrog?"cook0831":"cook085A",6);talking=true;
                    break;
            }
        }
    }
    void roll(ScriptRandom& rng){
        // 05F4 continúa mientras SC 14 pronuncia la pregunta.
        if((phase==Menu||(phase==Question&&answeringMenu))&&--nextDraw<=0){
            rng(2);
            nextDraw=ScriptClock::cycles(1);
        }
    }
    void advance(){
        pages.advance();
        if(talking&&!pages.empty())animate(4);
    }
    void step(ScriptRandom& rng,bool hasGrog,Direction& facing){
        if(remaining)--remaining;
        const int before=pages.remainingPages();
        pages.step();
        if(talking&&!pages.empty()&&before!=pages.remainingPages())animate(4);
        proceed(hasGrog,facing);
        roll(rng);
    }
    void skip(ScriptRandom& rng,bool hasGrog,Direction& facing){
        if(phase==Menu||phase==Greeting){phase=Idle;return;}
        // El salto 01DB empieza después del saludo. Una pulsación previa
        // termina la respuesta inicial sin saltar además el relato.
        const bool inAdvice=phase==Advice;
        if(phase==Introduction){cues.clear();advice();}
        do{
            pages.clear();
            remaining=0;
            proceed(hasGrog,facing);
        }while(phase!=Idle&&phase!=Menu&&phase!=Introduction&&(inAdvice||phase!=Advice));
        if(phase==Menu)roll(rng);
    }
};
}
