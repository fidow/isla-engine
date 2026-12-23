#pragma once
#include "game/rooms/mansion.hpp"
#include "game/cinematics/ruidos.hpp"

namespace lookout::estate {
enum class OfficeBeat { Enter, Patrol, Speak, Follow, Vase, Return, Order, Reply, Pan, Crash,
                        WalkBooks, Grab, WalkBack, Jump, Exit, Finish, Racket, Button,
                        Door, Reach, Pocket, Pause, Shout, Throw, Away, Close, Turn };
struct OfficeCue {OfficeBeat beat;int duration=0;const char* text="";int value=0;};
struct Office {
    using Cue=OfficeCue;
    using Clock=isla::ScriptClock;
    using enum OfficeBeat;
    static constexpr int pause=Clock::delay(60);
    static constexpr int cycle=Clock::cycles(1);
    static constexpr int crashSound=Clock::cycles(13);
    static constexpr int crashEnd=crashSound+Clock::cycles(18);
    // LS 210 espera a cada ruta y a LS 218. El botón rojo es la excepción:
    // se imprime la protesta mientras se está componiendo la orden.
    static constexpr Cue sequence[]={
        {Enter},{Close,pause},{Patrol},{Pause,pause,"fester"},{Turn,2*cycle},{Speak,0,"fester"},
        {Follow},{Door,2*cycle},{Away},{Close,pause},
        {Racket,Clock::delay(180)+pause},{Door,4*cycle,"vase"},{Vase},{Reach},{Pocket,cycle},
        {Shout,4*cycle},{Return},{Away},{Close,pause},{Throw,pause},
        {Racket,Clock::delay(120)+pause,"",1},
        {Order,0,"hypnotize"},{Pan,0,"",80},{Reply,0,"red"},{Reply,0,"red",1},
        {Pause,pause},{Button},{Pan,0,"",128},
        {Order,0,"yak"},{Reply,0,"description"},{Order,0,"push"},{Reply,0,"stuck"},
        {Order,0,"pull"},{Reply,0,"stuck"},{Pause,Clock::delay(120)},
        {Order,0,"takeTool"},{Pause,Clock::delay(20)},{Order,0,"useTool"},
        {Crash,crashEnd},{Order,0,"walkBooks"},{WalkBooks},{Order,0,"takeBook"},
        {Grab,4*cycle,"need"},{WalkBack},{Turn,2*cycle},{Speak,0,"mad"},{Jump,13*cycle},
        {Pause,Clock::delay(30)},{Order,0,"lips"},{Pan,0,"",200},{Reply,0,"moo"},{Reply,0,"nuts"},
        {Order,0,"repellent"},{Order,0,"first"},{Order,0,"second"},{Order,0,"group"},
        {Order,0,"man"},{Pan,0,"",280},{Order,0,"idol"},{Reply,0,"beautiful"},
        {Order,0,"lock"},{Reply,0,"closed"},{Pause,pause},{Reply,0,"oops"},
        {Order,0,"chair"},{Pause,Clock::delay(120)},{Order,0,"sheriff"},{Pan,0,"",320},
        {Exit,4*cycle},{Finish}
    };
    OfficeEffects fx;
    OfficeWalk walk;
    OfficeOrder order;
    int index=-1,tick=0,duration=0;
    bool started=false,returnVase=false,buttonOrder=false,patrol=false;
    static constexpr Point doorway{170,94},inside{211,94},shelf{413,102},hole{318,135};
    bool active()const{return index>=0;}
    void start(){
        index=tick=0;started=returnVase=buttonOrder=patrol=false;
        fx={};order={};
    }
    void finish(Estate& yard,Actor& hero,Screen& screen,audio::Effects& effects,bool skip=true){
        fx.stop(effects,skip);
        if(skip){
            effects.stop(sounds::effect0002);
            effects.stop(sounds::effect0003);
        }
        index=-1;
        yard.raided=true;
        yard.study=yard.upstairs=false;
        screen.camera=320;
        hero.path.clear();
        hero.pos=nearest(foyer::damaged,{540,28}).point;
        hero.facing=Front;
        hero.pose=hero.tick=0;
    }
    void begin(Estate& yard,const Actor& hero,Screen& screen,audio::Effects& effects){
        auto cue=sequence[index];
        tick=0;duration=cue.duration;started=true;
        auto& actor=walk.actor;
        switch(cue.beat){
        case Enter:
            screen.camera=screen.camera/8*8;
            walk.put(hero.pos,hero.facing);
            walk.cross(inside);
            break;
        case Patrol:patrol=true;walk.put({25,131},Front);walk.cross({96,128});break;
        case Turn:actor.facing=Front;break;
        case Follow:walk.walk(foyer::scene,doorway,Right);break;
        case Door:
            yard.study=true;effects.play(sounds::effect0002);
            if(*cue.text)walk.put(inside,Right);
            break;
        case Away:walk.cross(inside);break;
        case Close:
            patrol=false;
            if(yard.study)effects.play(sounds::effect0003);
            yard.study=false;break;
        case Vase:walk.cross(doorway);break;
        case Reach:
            actor.pos=nearest(foyer::scene.map,actor.pos).point;
            walk.walk(foyer::scene,{206,104});break;
        case Pocket:actor.facing=Back;break;
        case Shout:
            actor.pose=10;actor.tick=0;
            returnVase=yard.vase;
            if(returnVase){
                yard.vase=false;
                duration=std::max(duration,isla::TextSpeed::ticks(int(foyer::script.at("returnVase").front().size())))+4*cycle;
            }else duration+=4*cycle;
            break;
        case Return:actor.pose=0;walk.walk(foyer::scene,doorway);break;
        case Throw:
            if(yard.vase){
                fx.burst(13,screen.camera);
                yard.vase=false;yard.vaseGone=true;
            }
            break;
        case Racket:fx.start();break;
        case Order:
            order={};
            order.step(fx,int(foyer::script.at(cue.text).size()));
            break;
        case Speak:case Reply:{
            const auto& text=foyer::script.at(cue.text).at(cue.value);
            duration=isla::TextSpeed::ticks(int(text.size()));
            if(cue.beat==Reply&&!cue.value&&std::string_view(cue.text)=="red"){
                buttonOrder=true;order={};order.step(fx,2);
            }
            break;
        }
        case Button:
            fx.burst(14,screen.camera);effects.play(sounds::effect0034);break;
        case Pan:if(cue.value==320)fx.burst(8,screen.camera);break;
        case Crash:fx.burst(8,screen.camera);break;
        case WalkBooks:walk.walk(foyer::broken,shelf,Back);break;
        case Grab:actor.pose=10;actor.tick=0;break;
        case WalkBack:actor.pose=0;walk.walk(foyer::broken,hole);break;
        case Exit:
            yard.upstairs=true;effects.play(sounds::effect0002);
            break;
        default:break;
        }
    }
    void step(Estate& yard,Actor& hero,Screen& screen,audio::Effects& effects){
        if(!started)begin(yard,hero,screen,effects);
        const auto cue=sequence[index];
        ++tick;
        fx.step(screen.camera,effects);
        if(buttonOrder&&order.step(fx,2))buttonOrder=false;
        bool done=tick>=duration;
        switch(cue.beat){
        case Enter:case Patrol:case Follow:case Away:case Vase:case Return:case Reach:
            done=walk.advance(foyer::scene);break;
        case WalkBooks:case WalkBack:
            if(cue.beat==WalkBack)isla::FollowCamera::pan(screen.camera,144,tick-1);
            done=walk.advance(foyer::broken);
            break;
        case Shout:
            if(tick==4*cycle){
                walk.actor.pose=0;
                if(!returnVase)yard.vase=true;
            }
            break;
        case Racket:
            if(tick==duration-pause){
                if(cue.value)fx.stop(effects);
                else fx.hide();
            }
            break;
        case Button:done=!fx.special;break;
        case Pan:done=fx.pan(tick,cue.value,screen.camera,effects);break;
        case Order:done=order.step(fx,int(foyer::script.at(cue.text).size()));break;
        case Crash:
            if(tick==crashSound)effects.play(sounds::effect0034);
            if(done){yard.raided=true;walk.put(hole,Front);}
            break;
        case Grab:if(tick==2*cycle)walk.actor.pose=0;break;
        case Exit:if(done)effects.play(sounds::effect0003);break;
        default:break;
        }
        if(!done)return;
        ++index;
        // LS 206 sale directamente si el barril ya destruyó el jarrón.
        if(sequence[index].beat==Door&&*sequence[index].text&&yard.vaseGone){
            while(sequence[index].beat!=Close)++index;
        }
        if(sequence[index].beat==Finish)finish(yard,hero,screen,effects,false);
        else begin(yard,hero,screen,effects);
    }
    void draw(Screen& screen,const Actor& hero,const Estate& yard)const{
        auto cue=sequence[index];
        auto& room=yard.raided?foyer::broken:foyer::scene;
        auto person=[&](bool sheriff=false,const char* key=nullptr){
            walk.draw(screen,room,key!=nullptr,sheriff?&foyer::sheriff:nullptr);
            if(key)screen.actorSpeech(foyer::script.at(key).front(),walk.actor.pos,sheriff?12:15);
        };
        switch(cue.beat){
        case Patrol:case Follow:person(true);break;
        case Pause:if(*cue.text)person(true);break;
        case Turn:person(!yard.raided);break;
        case Speak:person(!yard.raided,cue.text);break;
        case Door:case Away:person(patrol);break;
        case Enter:case Vase:case Return:case Reach:case Pocket:case WalkBooks:person();break;
        case Shout:
            person(false,returnVase&&tick<duration-4*cycle?"returnVase":nullptr);
            break;
        case Order:
            order.draw(screen,foyer::script.at(cue.text));
            if(std::string_view(cue.text)=="walkBooks"||std::string_view(cue.text)=="takeBook")person();
            break;
        case Reply:{
            std::string_view key=cue.text;
            screen.speech(foyer::script.at(cue.text).at(cue.value),160,key=="moo"||key=="nuts"?40:20,
                          key=="red"?12:15,Screen::TextAnchor::Top);
            break;
        }
        case Crash:case Jump:{
            if(cue.beat==Crash)screen.tile(foyer::img996,{248,32},0);
            Actor falling{foyer::fall,{280,116},Front,{}};
            falling.pose=cue.beat==Crash?6:7;
            falling.tick=5*(tick/cycle);
            // A igual altura LS 203 pinta al actor 8 antes que al 9.
            if(cue.beat==Crash)falling.render(screen,0,255,false,false,&foyer::debris);
            falling.render(screen,0,255,false);
            break;
        }
        case Grab:case WalkBack:
            person(false,((cue.beat==Grab?0:4*cycle)+tick)<isla::TextSpeed::ticks(int(foyer::script.at("need").front().size()))?"need":nullptr);
            break;
        case Exit:
            if(tick>=2*cycle)Actor{hero.costume,{540,28},Front,{}}.render(screen,0,255,false);
            break;
        default:break;
        }
        if(buttonOrder)order.draw(screen,foyer::script.at("button"));
        Estate::foreground(screen);
        fx.draw(screen);
        if(cue.beat==Button&&tick<4*cycle&&(tick/cycle)%2==0){
            constexpr int offset=2*Screen::width;
            auto first=screen.pixels.begin();
            std::move_backward(first,first+142*Screen::width,first+144*Screen::width);
            std::fill_n(first,offset,0xff000000);
        }
    }
};
}
