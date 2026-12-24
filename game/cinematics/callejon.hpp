#pragma once
#include "game/rooms/isla.hpp"
#include "engine/dialogue/dialogue.hpp"
#include "engine/animation/walk.hpp"

namespace lookout::alley {
// Sala 34, LS 203. El centro de cada llamada se fija al imprimirla.
struct StreetCall {
    static constexpr const char* keys[]={
        "call0028","call0043","call005F","call007C","call009A","call00BC","call00DD"
    };
    int index=-1,wait=0,center=0;
    bool visible()const{
        return index>=0&&wait>(index<4?0:ScriptClock::cycles(1));
    }
    template<class Random>
    void step(Point hero,int camera,bool still,bool silent,Random random){
        if(wait&&--wait)return;
        if(index==4||index==6){
            index=-1;
            wait=ScriptClock::delay(60*(3+random(6)));
            return;
        }
        if(!still||!silent)return;
        if(index<0){
            int distance=std::max(std::abs(hero.x-high::approach441.x),std::abs(hero.y-high::approach441.y));
            if(distance>=150)return;
            index=random(5)?0:5;
        }else ++index;
        center=761-(camera+160);
        // Las primeras cuatro órdenes solo ceden un ciclo. WaitForMessage
        // detecta el borrado de la frase anterior al ciclo siguiente.
        wait=ScriptClock::cycles(1);
        if(index>=4)wait+=isla::TextSpeed::ticks(int(lines.at(keys[index]).front().size()));
    }
    void draw(Screen& screen)const{
        if(visible())screen.fixedSpeech(lines.at(keys[index]).front(),center,78,12);
    }
};
// Sala 32, LS 200. Las dos rondas de preguntas separan las partes omitibles.
struct Encounter {
    enum Phase { Free, Enter, Search, Pause, Reveal, Warning, Reply, Name, Advice, Retreat, Face, Exit, Relief };
    WalkCycle heroWalk,sheriffWalk;
    int turn=0;
    Phase phase=Free;
    bool met=false;
    int tick=0;
    StreetCall call;
    Dialogue text;
    Actor sheriff{estate::foyer::sheriff,{0,122},Right,{}};
    bool busy()const{return phase!=Free||!text.empty();}
    void start(Phase p){phase=p;tick=0;}
    void enter(Actor& hero){
        if(met)return;
        met=true;
        start(Enter);
        hero.walk(scene.map,{100,134});
    }
    void say(const char* key,bool player=false){
        for(auto& line:lines.at(key))text.say(player?Voice::Player:Voice::Other,line);
    }
    void skip(Actor& hero){
        text.clear();
        if(phase!=Free&&phase<Reply){
            hero.pos={200,134};hero.facing=Left;hero.path.clear();
            sheriff.pos={150,134};sheriff.path.clear();start(Reply);
            heroWalk={};sheriffWalk={};hero.walkFrame=sheriff.walkFrame=-1;turn=0;
        }else if(phase>=Advice){
            hero.facing=Front;sheriff.path.clear();start(Free);
        }
    }
    std::vector<std::u32string> options()const{
        if(!text.empty())return {};
        if(phase==Reply)return {lines.at("meet017A").front(),lines.at("meet01DD").front(),lines.at("meet0235").front()};
        if(phase==Name)return {lines.at("meet0370").front(),lines.at("meet03CA").front(),lines.at("meet042F").front()};
        return {};
    }
    void choose(int i){
        auto choices=options();
        if(i<0||i>=int(choices.size()))return;
        text.say(Voice::Player,choices[i]);
        if(phase==Reply){
            sheriff.path={{175,134}};
            say(i==0?"meet02C8":i==1?"meet02FD":"meet0313");
            say("meet033F");start(Name);
        }else{
            say("meet04A7");say("meet04BF",true);say("meet04E9");say("meet0511");say("meet054E");
            start(Advice);
        }
    }
    void step(Actor& hero){
        if(!text.empty()){
            auto pos=text.current().voice==Voice::Player?hero.pos:sheriff.pos;
            text.wrapCurrent(prologue::smallFont,Screen::fixedSpeechWidth(std::clamp(pos.x,80,240)));
        }
        text.step();
        if(!sheriff.path.empty())sheriffWalk.step(sheriff);
        if(turn&&!--turn)hero.facing=Left;
        if(!text.empty())return;
        ++tick;
        switch(phase){
        case Enter:
            heroWalk.step(hero);
            if(hero.path.empty()){say("meet0038",true);hero.walk(scene.map,{150,134});start(Search);}
            break;
        case Search:
            heroWalk.step(hero);
            if(hero.path.empty()){say("meet0050",true);start(Pause);}
            break;
        case Pause:
            if(tick==ScriptClock::delay(30)){
                hero.walk(scene.map,{200,134});sheriff.path={{100,134}};start(Reveal);
            }
            break;
        case Reveal:
            heroWalk.step(hero);
            if(hero.path.empty()){
                // LS 200 interrumpe el primer trayecto cuando Guybrush acaba el suyo.
                sheriff.path={{150,134}};sheriffWalk.redirect(sheriff,-1,false);
                say("meet0079",true);start(Warning);
            }
            break;
        case Warning:
            turn=ScriptClock::cycles(1);say("meet00A8");say("meet0106");start(Reply);break;
        case Advice:sheriff.path={{125,134}};start(Retreat);break;
        case Retreat:
            if(sheriff.path.empty()){sheriff.facing=Right;start(Face);}
            break;
        case Face:
            if(tick==ScriptClock::cycles(2)){say("meet05EF");start(Exit);}
            break;
        case Exit:
            if(tick==1)sheriff.path={{0,134}};
            if(sheriff.path.empty()){hero.facing=Front;start(Relief);}
            break;
        case Relief:
            if(tick==ScriptClock::cycles(1)){say("meet0621",true);start(Free);}
            break;
        default:break;
        }
    }
    void draw(Screen& s,const Actor& hero,int mouseY)const{
        s.palette=scene.colors;s.mask=scene.mask;s.background(scene.background,0);
        bool ego=!text.empty()&&text.current().voice==Voice::Player;
        if(phase>=Reveal)sheriff.render(s,0,255,false,!ego&&!text.empty());
        hero.render(s,0,255,false,ego);
        if(!text.empty()){
            Point p=ego?hero.pos:sheriff.pos;
            s.actorSpeech(text.current().text,p,ego?15:12);
        }else for(auto& c:layoutChoices(s,options())){
            int y=c.y;
            s.label(std::u32string(1,char32_t('1'+c.index)),{1,y},14);
            for(auto& row:c.rows){s.label(row,{12,y},c.contains(mouseY)?14:11);y+=9;}
        }
    }
};
}
