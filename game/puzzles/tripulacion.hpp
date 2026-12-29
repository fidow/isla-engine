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
    enum Scene { Idle, Greeting, Pan, Announcement, Chair, Return, Repeat,
                 NoHelp, Pardon, Inspection, What, Question, Delivery, Boot, Objection,
                 Shade, MapFirst, MapSecond, MapExit, Reply };
    Scene scene=Idle;
    int elapsed=0;
    unsigned selected=0;
    bool staging()const{return scene!=Idle;}
    bool hidesPanel()const{return staging()&&scene!=Inspection&&scene!=What;}
    // EN 19, 0137. El sorteo de LS 205 solo se ejecuta en cubierta y se
    // suspende en los diálogos. Las tres animaciones acaban en reposo.
    static constexpr int restPeriod=ScriptClock::delay(180);
    static constexpr int actors[]={0,8,4,5};
    int restTick=0,restIndex=0;
    bool lookingBack=false;
    void enterDeck(){restTick=restIndex=0;lookingBack=false;}
    void rest(isla::ScriptRandom& random){
        if(++restTick==restPeriod){
            restTick=0;restIndex=1+random(3);
            if(actors[restIndex]==4)lookingBack=false;
        }
        if(restTick==ScriptClock::cycles(10))restIndex=0;
    }
    unsigned restState()const{return unsigned(restTick|(restIndex<<7)|(lookingBack<<9));}
    bool resumeRest(unsigned state){
        restTick=state&127;restIndex=(state>>7)&3;lookingBack=(state&512)!=0;
        return state&&state<1024&&restTick<restPeriod&&(!restIndex||restTick<ScriptClock::cycles(10))
            &&!(lookingBack&&actors[restIndex]==4);
    }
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
        return actor==8?Point{155,120}:actor==4?Point{199,119}:actor==5?Point{231,118}:Point{114,125};
    }
    static void say(Dialogue& pages,const char* key,int actor=1,int camera=0){
        const int center=std::clamp(feet(actor).x-camera,80,240);
        for(const auto& text:lines.at(key))
            pages.sayWrapped(actor==1?Voice::Player:Voice::Other,text,
                             prologue::smallFont,Screen::fixedSpeechWidth(center),actor==1?0:actor);
    }
    void begin(Scene next){
        scene=next;elapsed=0;
    }
    void inspect(Dialogue& pages,bool push){
        begin(Inspection);
        restIndex=0;
        say(pages,push?"crewPush":"crewLook");
    }
    void cancel(){choosing=followup=firstVisit=false;}
    void talk(bool seen,Dialogue& pages,isla::ScriptRandom& random){
        cancel();
        pages.clear();
        elapsed=0;
        selected=0;
        restIndex=0;
        lookingBack=false;
        if(seen){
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
            scene=NoHelp;
            say(pages,"crewNoHelp");
            return;
        }
        // 0438 marca la primera pregunta al abrir el menú, aunque se elija otra.
        firstVisit=!(flags&Visited);
        flags|=Visited;
        choosing=true;
        random(2); // 0444 también en el ciclo de apertura.
    }
    // SC 14, 00FE–0105. Var[193] se publica dos ciclos después de que
    // termine la pregunta. La ranura de entrada precede aquí a LS 204.
    static constexpr int delivery=ScriptClock::cycles(2);
    int replyActor=0;
    void reply(Dialogue& pages,const char* key,int actor){
        begin(Reply);replyActor=actor;
        say(pages,key,actor);
    }
    void answer(Dialogue& pages){
        flags|=selected;
        switch(selected){
            case Visited:reply(pages,"crewEnough",4);break;
            case Weather:reply(pages,"crewTry",4);break;
            case Mutineers:begin(Boot);say(pages,"crewBoot");break;
            case Help:begin(Shade);break;
            case Map:begin(MapFirst);break;
            default:
                // Al pulsar la escena en el submenú, SC 14 leyó primero
                // el verbo predeterminado. LS 204 imprime después 066C.
                if(followup){cancel();reply(pages,"crewThanks",1);}
                else begin(Idle);
        }
    }
    // 0703–078B. Las cesiones entre gestos duran un ciclo, no un delay.
    static constexpr int beat=ScriptClock::cycles(1);
    static constexpr int mapRest8=beat+ScriptClock::delay(60);
    static constexpr int mapRaise8=mapRest8+beat;
    static constexpr int mapTurn4=mapRaise8+rise5;
    static constexpr int mapTurn5=mapTurn4+rise5;
    static constexpr int mapRest4=mapTurn5+rise5;
    static constexpr int mapRaise4=mapRest4+beat;
    static constexpr int mapLower4=mapRaise4+rise5;
    static constexpr int mapTurnAgain4=mapLower4+beat;
    static constexpr int mapLower8=mapTurnAgain4+rise5;
    static constexpr int mapTurnAgain8=mapLower8+beat;
    static constexpr int mapSpeak8=mapTurnAgain8+rise5;
    static constexpr int mapStop8=ScriptClock::delay(30);
    static constexpr int mapStop5=mapStop8+rise5;
    static constexpr int mapSpeak4=mapStop5+ScriptClock::delay(90);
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
                    if(random(5)==1)reply(pages,"crewTrue",8);
                    else begin(Idle);
                }
                break;
            case NoHelp:
                if(pages.empty()){
                    if(flags&Exhausted)begin(Idle);
                    else{flags|=Exhausted;begin(Pardon);say(pages,"crewPardon",8);}
                }
                break;
            case Pardon:
                if(pages.empty())reply(pages,"crewNothing",1);
                break;
            case Inspection:
                if(pages.empty()){begin(What);say(pages,"crewWhat",4);}
                break;
            case What:
                if(pages.empty()){
                    // OC 267, 0087 y 01A9 devuelven el control sin esperar.
                    begin(Idle);
                    lookingBack=true;
                    pages.sayInterruptible(Voice::Player,lines.at("crewNothing").front());
                }
                break;
            case Question:
                if(!followup&&elapsed%beat==0)random(2);
                if(pages.empty())begin(Delivery);
                break;
            case Delivery:
                if(elapsed==delivery)answer(pages);
                else if(!followup&&elapsed%beat==0)random(2);
                break;
            case Boot:
                if(pages.empty()){begin(Objection);say(pages,"crewKeelhaul",8);}
                break;
            case Objection:
                if(pages.empty()){begin(Idle);choosing=followup=true;}
                break;
            case Shade:
                if(elapsed==ScriptClock::delay(30))reply(pages,"crewSun",8);
                break;
            case MapFirst:
                if(elapsed==mapSpeak8)say(pages,"crewSo",8);
                if(elapsed>mapSpeak8&&pages.empty())begin(MapSecond);
                break;
            case MapSecond:
                if(elapsed==mapSpeak4)say(pages,"crewSoToo",4);
                if(elapsed>mapSpeak4&&pages.empty())begin(MapExit);
                break;
            case MapExit:
                if(elapsed==rise5)begin(Idle);
                break;
            case Reply:
                if(pages.empty())begin(Idle);
                break;
            case Idle:
                if(choosing&&!followup&&elapsed%beat==0)random(2);
                break;
        }
    }
    int pose(int actor)const{
        if(scene==Idle&&!choosing&&actors[restIndex]==actor)return 6;
        if(lookingBack&&actor==4&&scene!=What)return 11;
        if(scene==What&&actor==4)return 9;
        if((scene==Pardon||scene==Objection)&&actor==8)return 9;
        if(scene==Shade)return 11;
        if(scene==Reply){
            if(actor==replyActor)return 9;
            if(replyActor==8&&selected==Help)return 11;
            if(replyActor==1&&actor==8)return 11;
        }
        if(followup&&actor==8)return 11;
        if(scene==MapFirst){
            if(actor==8){
                if(elapsed>=mapSpeak8)return 9;
                if(elapsed>=mapTurnAgain8)return 11;
                if(elapsed>=mapLower8)return 5;
                if(elapsed>=mapRaise8)return 10;
                if(elapsed>=mapRest8)return 5;
                if(elapsed>=beat)return 11;
            }
            if(actor==4){
                if(elapsed>=mapTurnAgain4)return 11;
                if(elapsed>=mapLower4)return 5;
                if(elapsed>=mapRaise4)return 10;
                if(elapsed>=mapRest4)return 5;
                if(elapsed>=mapTurn4)return 11;
            }
            if(actor==5&&elapsed>=mapTurn5)return 11;
        }
        if(scene==MapSecond){
            if(actor==8)return elapsed<mapStop8?11:5;
            if(actor==5)return elapsed<mapStop5?11:5;
            return elapsed<mapSpeak4?11:9;
        }
        if(scene==MapExit)return actor==4?11:5;
        if(scene==Pan)return actor==8?10:3;
        if(scene==Announcement){
            int rise=actor==8?0:actor==5?rise5:rise4;
            int lower=actor==8?lower8:actor==5?lower5:lower4;
            return elapsed<rise?3:elapsed<lower?10:11;
        }
        if(scene==Chair)return actor==8?9:11;
        return scene==Return?11:3;
    }
    int poseTime()const{
        if(scene==Idle&&!choosing)return restTick;
        if(scene==MapFirst&&elapsed>=mapSpeak8)return elapsed-mapSpeak8;
        if(scene==MapSecond&&elapsed>=mapSpeak4)return elapsed-mapSpeak4;
        return elapsed;
    }
    void draw(Screen& screen)const{
        auto show=[&](int actor,const Costume& clothes,Point pos){
            Actor{clothes,pos,Front}.render(screen,0,255,0,false,nullptr,pose(actor),0,
                                          Actor::OverlayTime::script(poseTime()));
        };
        show(8,hammock,feet(8));show(4,resting,feet(4));show(5,sun,feet(5));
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
            auto text=lines.at(topic.key).front();
            // 035B. FE 08 corta el rótulo tras el carácter 43. SC 14
            // omite la sangría cuando el protagonista pronuncia la frase.
            if(topic.flag==Mutineers&&text.size()>43)text.insert(43,U"\n   ");
            result.push_back(std::move(text));
        }
        return result;
    }
    void choose(int index,bool paper,Dialogue& pages,bool fromScene=false){
        auto list=topics(paper);
        if(fromScene)index=followup?0:int(list.size())-1;
        if(index<0||index>=int(list.size())||!pages.empty())return;
        selected=list[index].flag;
        if(followup&&!fromScene){
            // Bit 118 suprime la lectura de la definición. Ambas vías llegan a 066C.
            cancel();
            reply(pages,"crewThanks",1);
            return;
        }
        firstVisit=choosing=false;
        begin(Question);
        if(selected==Mutineers){
            // El reloj cuenta cuatro caracteres sin tinta (FE 08 y
            // los espacios de la sangría) en la lectura de getVerb.
            const auto& text=lines.at(list[index].key).front();
            int glyphs=Screen::speechCharacters(prologue::smallFont,text,Screen::fixedSpeechWidth(feet(1).x));
            pages.say(Voice::Player,text,0,0,0,1,glyphs+4);
        }else say(pages,list[index].key);
    }
};
}
