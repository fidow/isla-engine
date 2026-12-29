#pragma once
#include "engine/dialogue/dialogue.hpp"
#include "game/rooms/cocina.hpp"

namespace lookout::bridge {
struct Toll {
    enum class Menu { Closed, First, Challenge, Offer, Guess, Done, Crossing };
    Menu menu=Menu::Closed;
    Actor guard{troll,{135,120},Front,{}};
    // EN 57, 001F, sustituye Overhead para todas las voces hasta EX.
    static constexpr Point anchor{160,40};
    Dialogue pages;
    // WaitForMessage se despacha un ciclo después de borrarse la frase.
    // Los saltos internos wait() de una misma impresión no dejan ese hueco.
    int pause=0;
    bool visiblePage()const{return !pause&&!pages.empty();}
    void advancePage(){pause=0;pages.advance();}
    static int speechWidth(){return Screen::fixedSpeechWidth(anchor.x);}
    static void speech(Screen& s,std::u32string_view text,int ink){
        s.fixedSpeech(text,anchor.x,anchor.y,ink);
    }
    isla::RoomWalk crossing;
    static const WalkMap& openMap(){
        // LS 204, 0050 y 0054 sustituyen ambas banderas por cero. En
        // particular, la zona 1 ya no fuerza una orientación vertical.
        static const WalkMap map=[](){
            auto copy=walkmap;
            copy.areas.at(1).flags=copy.areas.at(2).flags=0;
            return copy;
        }();
        return map;
    }
    bool paid=false,greeted=false,heardDog=false,guessed=false;
    int asked=0,attempts=0,animation=0;
    static constexpr int cycle=isla::ScriptClock::cycles(1);
    static constexpr int offerDuration=4*cycle;
    // Un guardado puede proceder de la velocidad de texto más lenta.
    static constexpr int shoutDuration=isla::ScriptClock::message(16,9);
    static constexpr int warningDelay(int choice){return isla::ScriptClock::delay((4+choice)*60);}
    int idle=warningDelay(0),shout=0;
    bool active()const{return menu!=Menu::Closed;}
    // LS 205. Cada valor indica las cesiones entre dos órdenes de animación.
    static constexpr int cycles[]={11,12,17,10,6,9,10};
    enum class Stage { None, HandOver, Walk, Reaction, LookBack };
    Stage stage=Stage::None;
    int offerTicks=0;
    void leave(){
        menu=Menu::Closed;pages.clear();stage=Stage::None;
        animation=guard.pose=guard.tick=offerTicks=shout=pause=0;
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
            if(!active())shout=isla::TextSpeed::ticks(
                Screen::speechCharacters(prologue::smallFont,lines.at(Cue::none).front(),speechWidth()));
            idle=warningDelay(draw());
        }
    }
    void useRepellent(){
        shout=0;
        say(Cue::squirrel);
        menu=Menu::Done;
    }
    using Samples=std::array<Actor::ActionSample,8>;
    int history(Samples& previous)const{
        int n=0;
        if(guard.pose>6)previous[n++]={6,9*5};
        if(guard.pose>7)previous[n++]={7,0};
        for(int action=8;action<guard.pose;++action)
            previous[n++]={action,(cycles[action-8]-1)*5};
        return n;
    }
    void drawGuard(Screen& screen,int depth=0)const{
        // El traje 20 reinicia la boca al imprimir. La acción 4 dura diez
        // ciclos y las cuatro demoras de LS 203 difieren justo en diez.
        // El contador idle guardado basta incluso al cambiar de velocidad.
        int age=-1;
        if(shout)age=(warningDelay(3)-idle)%(10*cycle);
        else if(visiblePage()&&pages.current().voice==Voice::Other)
            age=pages.current().initial-pages.current().duration;
        Samples previous{};
        int n=stage==Stage::None?0:history(previous);
        guard.renderActions(screen,0,255,depth,guard.costume,0,nullptr,false,age<0?0:4,0,{},true,
                            Actor::OverlayTime::script(age),std::span(previous).first(n));
    }
    void say(Cue key,bool player=false){
        const auto& group=lines.at(key);
        // OC 637 termina al imprimir. SC 55, 076C, espera otras 60
        // unidades antes de que el duende se ría de la pregunta.
        int wait=key==Cue::squirrel?0:cycle;
        if(key==Cue::hesitation)wait+=isla::ScriptClock::delay(60);
        for(size_t i=0;i<group.size();++i)
            pages.sayWrapped(player?Voice::Player:Voice::Other,group[i],prologue::smallFont,
                             speechWidth(),0,0,i+1==group.size()?wait:0);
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
        pages.sayWrapped(Voice::Player,title(key,balance),prologue::smallFont,speechWidth());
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
            offerTicks=offerDuration;
            say(item==497?small:item==586?attractive:wrong);
            if(attempts==3)say(distraction);
            if(attempts==6)say(salty);
            if(attempts==9)say(food);
            attempts=std::min(10,attempts+1);
            menu=Menu::Done;
        }
    }
    void skip(){
        pause=0;
        if(!pages.empty())pages.clear();
        else if(menu!=Menu::Crossing)menu=Menu::Closed;
        if(menu==Menu::Done){menu=Menu::Closed;offerTicks=0;}
    }
    bool step(Actor& hero){
        if(pause){
            if(!--pause)pages.advance();
        }else if(!pages.empty()&&pages.current().cue&&pages.current().duration==1)
            pause=pages.current().cue;
        else pages.step();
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
            hero.pose=animation>=2*cycle&&animation<4*cycle?10:0;
            if(animation<10*cycle){guard.tick=animation/cycle*5;return false;}
            guard.pose=7;guard.tick=(animation/cycle-10)*5;
            if(!pages.empty())return false;
            crossing.reset(hero,scene);
            crossing.go(hero,openMap(),approach636,Back);
            stage=Stage::Walk;
            return false;
        }
        if(stage==Stage::Walk){
            crossing.step(hero,scene,openMap());
            if(crossing.moving(hero))return false;
            stage=Stage::Reaction;animation=0;
        }
        if(stage==Stage::Reaction){
            int remaining=animation++;
            for(int i=0;i<7;++i){
                int duration=cycles[i]*cycle;
                if(remaining<duration){
                    guard.pose=8+i;
                    guard.tick=remaining/cycle*5;
                    return false;
                }
                remaining-=duration;
            }
            stage=Stage::LookBack;animation=0;
        }
        // LS 204, 0081–0095. Mirar atrás y volver a encarar el camino.
        constexpr int turn=isla::ScriptClock::delay(30),resume=turn+isla::ScriptClock::delay(60);
        // 246 y 247. La media vuelta pasa por un perfil durante un ciclo.
        if(animation==turn||animation==turn+cycle)
            hero.facing=isla::WalkCycle::turnToward(hero.facing,Front);
        if(animation==resume||animation==resume+cycle)
            hero.facing=isla::WalkCycle::turnToward(hero.facing,Back);
        if(animation++<resume+3*cycle)return false;
        leave();
        return true;
    }
};
}
