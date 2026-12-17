#pragma once
#include "game/rooms/isla.hpp"
#include "game/objects/doblones.hpp"
#include "game/dialogues/duelos.hpp"
#include "engine/dialogue/dialogue.hpp"

namespace lookout::gym {
struct Training {
    enum class Menu {Closed, Knocking, Request, Resolve, Price, Sword, Enter, Farmer, Skewer, EndLesson, Done};
    Menu menu=Menu::Closed;
    int knockTick=0;
    bool firstVisit=false;
    bool knocked=false,challenged=false,persuaded=false,paid=false,trained=false;
    int topics=0,repetitions=0;
    bool refused=false;
    Dialogue pages;
    Actor coach{smirk,{136,89},Left,{}};
    Actor pupil{student,{134,123},Left,{}};
    Actor device{machine,{194,123},Right,{}};
    duel::Record record;
    bool active()const{return menu!=Menu::Closed;}
    bool insideGym()const{return menu==Menu::Farmer||menu==Menu::Skewer||menu==Menu::EndLesson;}
    void say(Cue key,bool player=false,int pose=0){
        for(const auto& text:lines.at(key))pages.say(player?Voice::Player:Voice::Other,text,pose);
    }
    void begin(){
        using enum Cue;
        repetitions=0;refused=false;
        firstVisit=!knocked;
        knocked=true;knockTick=0;menu=Menu::Knocking;
        if(firstVisit)say(knock,true);
    }
    // LS 200. Cinco golpes con una pausa más corta después del tercero.
    static bool strikeAt(int t){
        return t==1||t==5||t==9||t==11||t==15;
    }
    void answerDoor(){
        using enum Cue;
        if(trained){say(absent,true);menu=Menu::Done;return;}
        say(firstVisit?worm:what);
        if(paid){say(back);say(show);menu=Menu::Sword;}
        else if(persuaded){say(back);say(offer);menu=Menu::Price;}
        else menu=challenged?Menu::Resolve:Menu::Request;
    }
    std::vector<Cue> options(int balance,bool hasSword,bool knowsMaster)const{
        using enum Cue;
        if(!pages.empty())return {};
        std::vector<Cue> items;
        switch(menu){
            case Menu::Request:
                items.push_back(knowsMaster?train:best);
                if(!(topics&1))items.push_back(cold);
                if(!(topics&2))items.push_back(where);
                if(!(topics&4))items.push_back(cigar);
                break;
            case Menu::Resolve:
                items={repetitions?insist:yes,right};
                if(!(topics&8))items.push_back(voice);
                break;
            case Menu::Price:
                if(balance>30)items.push_back(pay);
                items.push_back(free);items.push_back(wait);break;
            case Menu::Sword:items={hasSword?inspect:forgot,refuse};break;
            case Menu::Farmer:items={really,mother,glue,thinking};break;
            case Menu::Skewer:items={reallyAgain,motherAgain,glueAgain,cowAgain};break;
            default:break;
        }
        return items;
    }
    void select(int n,Purse& purse,bool hasSword,bool knowsMaster){
        using enum Cue;
        auto items=options(purse.balance,hasSword,knowsMaster);
        if(n<0||n>=int(items.size()))return;
        auto key=items[n];
        say(key,true);
        switch(key){
            case train:case best:
                if(key==best){say(except);say(everyone,true);}
                for(auto line:{better,you,laugh,carla,police,dancing,digress,guts})say(line);
                challenged=true;menu=Menu::Resolve;break;
            case cold:topics|=1;say(pardon);say(freezing,true);say(hmm);menu=Menu::Done;break;
            case where:topics|=2;say(forget);break;
            case cigar:topics|=4;say(health,true);say(extinguish);say(face);say(uh,true);say(idea);menu=Menu::Done;break;
            case yes:case insist:
                if(++repetitions<3){say(no);break;}
                persuaded=true;say(spirit);say(signQuestion);say(offer);menu=Menu::Price;break;
            case right:menu=Menu::Done;break;
            case voice:topics|=8;say(force);menu=Menu::Done;break;
            case free:say(wrong);say(more);break;
            case wait:say(coward);menu=Menu::Done;break;
            case pay:purse.change(0,30);paid=true;say(enough);say(show);menu=Menu::Sword;break;
            case inspect:say(good);say(start);menu=Menu::Enter;break;
            case forgot:say(suggest);menu=Menu::Done;break;
            case refuse:
                if(refused){say(choice);menu=Menu::Done;}
                else{refused=true;say(should);say(show);}
                break;
            case really:case mother:case glue:case thinking:
                for(auto line:{work,cow,see,another,imagine,skewer,answer})say(line);
                menu=Menu::Skewer;break;
            case reallyAgain:case motherAgain:case glueAgain:case cowAgain:
                say(key==cowAgain?incorrect:trouble);
                for(auto line:{sigh,valid,duster,understand,practice})say(line);
                menu=Menu::EndLesson;break;
            default:break;
        }
    }
    void advance(){
        using enum Cue;
        if(!pages.empty())return;
        if(menu==Menu::Enter){
            menu=Menu::Farmer;
            for(auto line:{louse,wow,waste,yesCoach,know,introduce,Cue::machine})say(line,false,1);
            say(question,true,1);say(horror,true,2);say(attack,false,2);
            say(hours,false,3);say(improving,false,2);say(later,false,3);
            for(auto line:{learned,secret,fighting,anyPirate,cut,timing,practiceNow,well,farmer})say(line);
        }else if(menu==Menu::EndLesson){
            trained=true;record.known.lesson();say(feeling,true);menu=Menu::Done;
        }else if(menu==Menu::Done)menu=Menu::Closed;
    }
    void step(audio::Effects& effects){
        if(menu==Menu::Knocking&&pages.empty()){
            ++knockTick;
            if(strikeAt(knockTick))effects.play(sounds::effect0049);
            if(knockTick>18)answerDoor();
            return;
        }
        coach.step();pupil.step();device.step();pages.step();advance();
    }
    void skip(){
        if(menu==Menu::Knocking){pages.clear();answerDoor();}
        if(!pages.empty()){pages.clear();advance();}
        else if(!insideGym())menu=Menu::Closed;
    }
    void draw(Screen& screen,const Actor& hero){
        bool talking=!pages.empty(),player=talking&&pages.current().voice==Voice::Player;
        int pose=talking?pages.current().pose:0;
        if(pose==3){screen.pixels.fill(0xff000000);screen.label(pages.current().text,{10,10},15);return;}
        if(insideGym()){
            screen.palette=inside::palette;screen.mask=inside::foreground;
            screen.background(inside::background,0);
            actorPair(screen,pose,player,talking);
        }else{
            screen.palette=palette;screen.mask=foreground;screen.background(background,0);
            if(!trained&&menu!=Menu::Knocking){screen.tile(door,{120,56},0);coach.render(screen,0,127,false,talking&&!player);}
            Actor visitor=hero;
            if(!trained&&menu!=Menu::Knocking)visitor.pos={113,87};
            if(menu==Menu::Knocking&&knockTick){
                visitor.pose=strikeAt(knockTick)||strikeAt(knockTick-1)?10:3;
                visitor.tick=0;
            }
            visitor.render(screen,0,127,false,player);
        }
        if(talking)screen.speech(pages.current().text,player?98:182,insideGym()?65:48,player?15:10);
    }
    void actorPair(Screen& screen,int pose,bool player,bool talking){
        // SC_0098 superpone dos acciones por traje en cada intercambio.
        constexpr int sequence[][4]={{6,14,7,15},{6,16,10,14},{11,16,11,15}};
        const auto& pair=sequence[(pupil.tick/30)%3];
        Actor studentFrame=pupil;
        studentFrame.pose=pose==2?pair[0]:3;
        if(pose==2)studentFrame.tick%=30;
        studentFrame.render(screen,0,255,false,player,nullptr,pose==2?pair[1]:0);
        if(pose==2){
            Actor machineFrame=device;
            machineFrame.pose=pair[2];machineFrame.tick%=30;
            machineFrame.render(screen,0,255,false,false,nullptr,pair[3]);
        }else{
            Actor tutor=coach;tutor.pos={184,123};tutor.render(screen,0,255,false,talking&&!player);
        }
    }
};
}
