#pragma once
#include "engine/dialogue/dialogue.hpp"
#include "game/rooms/cocina.hpp"

namespace lookout::bridge {
struct Toll {
    enum class Menu { Closed, First, Challenge, Offer, Guess, Done, Crossing };
    Menu menu=Menu::Closed;
    Actor guard{troll,{135,120},Front,{}};
    Dialogue pages;
    bool paid=false,greeted=false,heardDog=false,guessed=false;
    int asked=0,attempts=0,animation=0;
    static constexpr int shoutDuration=45;
    static constexpr int warningDelay(int choice){return (4+choice)*30;}
    int idle=warningDelay(0),shout=0;
    bool active()const{return menu!=Menu::Closed;}
    // LS 205. Cada cesión dura dos pasos del motor a 30 Hz.
    static constexpr int cycles[]={11,12,17,10,6,9,10};
    enum class Stage { None, HandOver, Walk, Reaction, LookBack };
    Stage stage=Stage::None;
    int offerTicks=0;
    void leave(){
        menu=Menu::Closed;pages.clear();stage=Stage::None;
        animation=guard.pose=guard.tick=offerTicks=shout=0;
        guard.path.clear();
    }
    void enter(int choice){leave();greeted=false;idle=warningDelay(choice);}
    // LS 203 sortea el intervalo antes de esperar. Si SC 55 sigue activo
    // al vencer el plazo, se omite el aviso y se sortea el siguiente.
    template<class Draw> void warningStep(Draw draw){
        if(paid){shout=0;return;}
        if(active())shout=0;
        else if(shout)--shout;
        if(--idle==0){
            if(!active())shout=shoutDuration;
            idle=warningDelay(draw());
        }
    }
    void useRepellent(){
        shout=0;
        say(Cue::squirrel);
        menu=Menu::Done;
    }
    void drawGuard(Screen& screen)const{
        bool speaking=shout||(!pages.empty()&&pages.current().voice==Voice::Other);
        if(stage==Stage::None){guard.render(screen,0,255,false,speaking);return;}
        std::array<Actor::ActionSample,8> previous{};
        int n=0;
        if(guard.pose>6)previous[n++]={6,9*5};
        if(guard.pose>7)previous[n++]={7,0};
        for(int action=8;action<guard.pose;++action)
            previous[n++]={action,(cycles[action-8]-1)*5};
        guard.renderActions(screen,0,255,0,guard.costume,0,nullptr,speaking,0,0,{},true,-1,
                            std::span(previous).first(n));
    }
    void say(Cue key,bool player=false){
        for(const auto& text:lines.at(key))pages.say(player?Voice::Player:Voice::Other,text);
    }
    void begin(){
        if(paid)return;
        shout=0;
        if(!greeted){say(Cue::stop);say(Cue::toll);greeted=true;}
        else say(Cue::again);
        menu=Menu::First;
    }
    std::u32string title(Cue key,int balance)const{
        auto text=lines.at(key).front();
        auto at=text.find(U"{saldo}");
        if(at!=text.npos){
            auto digits=std::to_string(balance);
            text.replace(at,7,std::u32string(digits.begin(),digits.end()));
        }
        return text;
    }
    std::vector<Cue> options(int balance,const Kitchen& kitchen)const{
        using enum Cue;
        if(!pages.empty())return {};
        std::vector<Cue> choices;
        if(menu==Menu::First){
            if(!(asked&1))choices.push_back(boast);
            if(!(asked&2))choices.push_back(please);
            choices.push_back(asked&8?repeat:price);
            if(attempts>=3&&!(asked&16))choices.push_back(eaten);
            if(!(asked&4))choices.push_back(mouse);
            choices.push_back(leave);
        }else if(menu==Menu::Challenge)choices={really,insult,ear,bye};
        else if(menu==Menu::Offer){
            if(kitchen.place[Kitchen::Meat]==Kitchen::Bag)choices.push_back(meat);
            if(kitchen.place[Kitchen::Pan]==Kitchen::Bag)choices.push_back(pan);
            choices.push_back(threaten);
            if(balance>30)choices.push_back(thirty);
            if(balance>0)choices.push_back(balance==1?coin:money);
            choices.push_back(nothing);choices.push_back(forget);
        }else if(menu==Menu::Guess)choices={diapers,necklace,rubber,album,similar};
        return choices;
    }
    void select(int n,int balance,const Kitchen& kitchen){
        using enum Cue;
        auto items=options(balance,kitchen);
        if(n<0||n>=int(items.size()))return;
        auto key=items[n];
        pages.say(Voice::Player,title(key,balance));
        menu=Menu::Done;
        switch(key){
            case boast:case threaten:asked|=1;say(pirate);menu=Menu::Challenge;break;
            case please:asked|=2;say(tease);break;
            case mouse:asked|=4;say(trick);break;
            case price:asked|=8;say(offer);menu=Menu::Offer;break;
            case eaten:asked|=16;say(hungry);break;
            case leave:say(laugh);break;
            case really:say(yes);break;
            case insult:say(heardDog?fool:dog);heardDog=true;break;
            case ear:say(hesitation);say(chuckle);break;
            case bye:say(good);break;
            case forget:say(fine);break;
            case diapers:case necklace:case rubber:case album:say(silly);say(chances);break;
            case similar:say(chances);break;
            default:say(want);if(!guessed)menu=Menu::Guess;guessed=true;break;
        }
    }
    void give(int item,Kitchen& kitchen){
        using enum Cue;
        if(paid)return;
        shout=0;
        if(item==Kitchen::Fish&&kitchen.place[item]==Kitchen::Bag){
            kitchen.place[item]=Kitchen::Consumed;
            paid=true;stage=Stage::HandOver;animation=guard.tick=0;
            guard.pose=6;say(herring);say(pass);
            menu=Menu::Crossing;
        }else{
            offerTicks=8;
            say(item==497?small:item==586?attractive:wrong);
            if(attempts==3)say(distraction);
            if(attempts==6)say(salty);
            if(attempts==9)say(food);
            attempts=std::min(10,attempts+1);
            menu=Menu::Done;
        }
    }
    void skip(){
        if(!pages.empty())pages.clear();
        else if(menu!=Menu::Crossing)menu=Menu::Closed;
        if(menu==Menu::Done){menu=Menu::Closed;offerTicks=0;}
    }
    bool step(Actor& hero){
        pages.step();
        if(menu!=Menu::Crossing){
            guard.step();
            if(offerTicks)--offerTicks;
            if(menu==Menu::Done&&pages.empty()){menu=Menu::Closed;offerTicks=0;}
            return false;
        }
        // LS 204 espera dos cesiones antes de extender el brazo y otras
        // dos antes de retirarlo. El gesto continúa al adelantar el texto.
        if(stage==Stage::HandOver){
            ++animation;
            hero.pose=animation>=4&&animation<8?10:0;
            if(animation<20){guard.tick=animation/2*5;return false;}
            guard.pose=7;guard.tick=0;
            if(!pages.empty())return false;
            hero.walk(walkmap,approach636);
            stage=Stage::Walk;
        }
        if(stage==Stage::Walk){
            if(!hero.path.empty()){hero.step();return false;}
            stage=Stage::Reaction;animation=0;
        }
        if(stage==Stage::Reaction){
            int remaining=animation++;
            for(int i=0;i<7;++i){
                int duration=cycles[i]*2;
                if(remaining<duration){
                    guard.pose=8+i;
                    guard.tick=remaining/2*5;
                    return false;
                }
                remaining-=duration;
            }
            stage=Stage::LookBack;animation=0;
        }
        // LS 204, 0081–0095. Mirar atrás y volver a encarar el camino.
        if(animation==15)hero.facing=Left;
        if(animation==45)hero.facing=Right;
        if(animation++<51)return false;
        leave();
        return true;
    }
};
}
