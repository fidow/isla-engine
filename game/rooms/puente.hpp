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
    int asked=0,attempts=0,animation=0,idle=165;
    bool active()const{return menu!=Menu::Closed;}
    void enter(){greeted=false;idle=165;animation=0;guard.pose=0;}
    void say(Cue key,bool player=false){
        for(const auto& text:lines.at(key))pages.say(player?Voice::Player:Voice::Other,text);
    }
    void begin(){
        if(paid)return;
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
        if(item==Kitchen::Fish&&kitchen.place[item]==Kitchen::Bag){
            kitchen.place[item]=Kitchen::Consumed;
            paid=true;guard.pose=6;say(herring);say(pass);
            menu=Menu::Crossing;
        }else{
            say(item==497?small:wrong);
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
        if(menu==Menu::Done)menu=Menu::Closed;
    }
    bool step(Actor& hero){
        guard.step();pages.step();
        if(menu==Menu::Done&&pages.empty())menu=Menu::Closed;
        if(menu!=Menu::Crossing)return false;
        if(!pages.empty())return false;
        if(!animation){guard.pose=7;hero.walk(walkmap,approach636);animation=1;}
        if(!hero.path.empty()){hero.step();return false;}
        guard.pose=8+std::min(6,animation/10);
        if(++animation<110)return false;
        menu=Menu::Closed;
        return true;
    }
};
}
