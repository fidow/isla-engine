#pragma once
#include "game/rooms/mansion.hpp"
#include "game/cinematics/ruidos.hpp"

namespace lookout::estate {
enum class OfficeBeat { Enter, Patrol, Speak, Follow, Vase, Return, Order, Reply, Pan, Crash,
                      WalkBooks, Grab, WalkBack, Jump, Exit, Finish, Racket, Button };
struct OfficeCue {OfficeBeat beat;int duration;const char* text="";int value=0;};
struct Office {
    using Cue=OfficeCue;
    using enum OfficeBeat;
    // Reloj del motor en pasos de 1/60 s. Los diálogos tienen una duración aproximada.
    static constexpr Cue sequence[]={
        {Enter,77},{Patrol,96},{Speak,155,"fester"},{Follow,85},{Racket,240},{Vase,112},{Return,105},{Racket,180,"",1},
        {Order,160,"hypnotize"},{Pan,0,"",80},{Order,160,"button"},
        {Reply,70,"red"},{Reply,100,"red",1},{Button,155},{Pan,0,"",130},
        {Order,160,"yak"},{Reply,155,"description"},{Order,160,"push"},{Reply,80,"stuck"},
        {Order,160,"pull"},{Reply,80,"stuck"},{Order,160,"takeTool"},{Order,225,"useTool"},
        {Crash,93},{Order,160,"walkBooks"},{WalkBooks,48},{Order,160,"takeBook"},
        {Grab,90,"need"},{WalkBack,48},{Speak,105,"mad"},{Jump,39},
        {Order,160,"lips"},{Pan,0,"",200},{Reply,76,"moo"},{Reply,80,"nuts"},
        {Order,160,"repellent"},{Order,225,"first"},{Order,225,"second"},{Order,225,"group"},
        {Order,225,"man"},{Pan,0,"",280},{Order,160,"idol"},{Reply,78,"beautiful"},
        {Order,160,"lock"},{Reply,98,"closed"},{Reply,72,"oops"},{Order,160,"chair"},
        {Order,225,"sheriff"},{Pan,0,"",320},{Exit,25},{Finish,1}
    };
    OfficeEffects fx;
    int index=-1,tick=0;
    bool active()const{return index>=0;}
    void start(){index=0;tick=0;fx=OfficeEffects{};}
    void finish(Estate& yard,Actor& hero,Screen& screen,audio::Effects& effects){
        fx.stop(effects,true);
        index=-1;
        yard.raided=true;
        yard.study=yard.upstairs=false;
        screen.camera=320;
        hero.path.clear();
        hero.pos=nearest(foyer::damaged,{540,28}).point;
        hero.facing=Front;
        hero.pose=hero.tick=0;
    }
    void step(Estate& yard,Actor& hero,Screen& screen,audio::Effects& effects){
        fx.step(screen.camera,effects);
        auto cue=sequence[index];
        ++tick;
        switch(cue.beat){
        case Racket:
            if(tick==1)fx.start();
            if(!cue.value&&tick==181)fx.hide();
            if(cue.value&&tick==121)fx.stop(effects);
            break;
        case Button:
            if(tick==61){
                fx.burst(14,screen.camera);
                effects.play(sounds::effect0034);
            }
            break;
        case Enter: if(tick==16)yard.study=false;break;
        case Follow:yard.study=tick>=55&&tick<75;break;
        case Vase:
            yard.study=tick<55;
            if(tick==54)yard.vase=!yard.vase;
            break;
        case Return:
            yard.study=tick>=12&&tick<29;
            if(tick==30&&yard.vase){fx.burst(13,screen.camera);yard.vase=false;yard.vaseGone=true;}
            break;
        case Pan:
            if(tick==1&&cue.value==320)fx.burst(8,screen.camera);
            if(fx.pan(tick,cue.value,screen.camera,effects)){tick=0;++index;}
            return;
        case Crash:
            if(tick==1)fx.burst(8,screen.camera);
            if(tick==92){yard.raided=true;effects.play(sounds::effect0034);}
            break;
        case WalkBooks:screen.camera=std::min(200,screen.camera+2);break;
        case WalkBack:screen.camera=std::max(150,screen.camera-2);break;
        case Exit:yard.upstairs=true;break;
        case Finish:finish(yard,hero,screen,effects);return;
        default:break;
        }
        if(tick>=cue.duration){
            tick=0;
            ++index;
            // LS 206 omite la búsqueda cuando el barril ya destruyó el jarrón.
            if(sequence[index].beat==Vase&&yard.vaseGone)index+=2;
        }
    }
    void draw(Screen& screen,const Actor& hero,const Estate& yard)const{
        auto cue=sequence[index];
        auto actor=[&](const Costume& suit,Point from,Point to,int start,int length,bool talking=false,int pose=0){
            int t=std::clamp(tick-start,0,length);
            Point p{from.x+(to.x-from.x)*t/length,from.y+(to.y-from.y)*t/length};
            Actor a{suit,p,to.x<from.x?Left:Right,{}};
            if(t<length&&from!=to)a.path.push_back(to);
            else if(from==to)a.facing=Front;
            a.tick=tick;a.pose=pose;
            a.render(screen,0,255,false,talking);
        };
        auto say=[&](const char* key,int x,int y,int ink,int page=0){
            screen.speech(foyer::script.at(key).at(page),x,y,ink);
        };
        constexpr Point shelf{413,102},hole{318,135},doorway{170,94},inside{211,94},table{206,104};
        switch(cue.beat){
        case Enter:if(tick<16)actor(hero.costume,doorway,inside,0,16);break;
        case Patrol:actor(foyer::sheriff,{25,131},{96,128},0,36);break;
        case Speak:
            if(!yard.raided){actor(foyer::sheriff,{96,128},{96,128},0,1,true);say(cue.text,96-screen.camera,46,12);}
            else {actor(hero.costume,hole,hole,0,1,true);say(cue.text,168,45,15);}
            break;
        case Follow:
            if(tick<55)actor(foyer::sheriff,{96,128},doorway,0,55);
            else if(tick<75)actor(foyer::sheriff,doorway,inside,55,20);
            break;
        case Vase:
            if(tick<20)actor(hero.costume,inside,doorway,0,20);
            else actor(hero.costume,doorway,table,20,20,tick>=54&&!yard.vase);
            if(tick>=54&&!yard.vase)say("returnVase",190,28,15);
            break;
        case Return:
            if(tick<12)actor(hero.costume,table,doorway,0,12);
            else if(tick<29)actor(hero.costume,doorway,inside,12,17);
            break;
        case Order:{
            auto& words=foyer::script.at(cue.text);
            std::u32string command=words[0];
            for(size_t i=1;i<words.size()&&tick>=65*int(i);++i)command+=U" "+words[i];
            screen.speech(command,160,148,tick>=cue.duration-30?11:14);
            break;
        }
        case Reply:say(cue.text,160,20,15,cue.value);break;
        case Crash:case Jump:{
            Actor falling{foyer::fall,{280,116},Front,{}};
            falling.pose=cue.beat==Crash?6:7;falling.tick=tick*5/3;
            falling.render(screen,0,255,false);
            if(cue.beat==Crash)falling.render(screen,0,255,false,false,&foyer::debris);
            break;
        }
        case WalkBooks:actor(hero.costume,hole,shelf,0,48);break;
        case Grab:actor(hero.costume,shelf,shelf,0,1,true);say(cue.text,210,26,15);break;
        case WalkBack:actor(hero.costume,shelf,hole,0,48);break;
        case Exit:if(tick>4)actor(hero.costume,{540,28},{540,28},0,1);break;
        default:break;
        }
        if(cue.beat==Order&&yard.raided){
            if(std::string_view(cue.text)=="walkBooks")actor(hero.costume,hole,hole,0,1);
            if(std::string_view(cue.text)=="takeBook")actor(hero.costume,shelf,shelf,0,1);
        }
        Estate::foreground(screen);
        fx.draw(screen);
        if(cue.beat==Button&&tick>=61&&tick<=64&&tick%2){
            constexpr int offset=2*Screen::width;
            auto first=screen.pixels.begin();
            std::move_backward(first,first+142*Screen::width,first+144*Screen::width);
            std::fill_n(first,offset,0xff000000);
        }
    }
};
}
