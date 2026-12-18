#pragma once
#include "game/cinematics/zarpar.hpp"
#include "game/rooms/isla.hpp"
#include "engine/dialogue/dialogue.hpp"
#include "engine/inventory/actions.hpp"

namespace lookout::departure {
struct Voyage {
    using Phase=Boarding::Phase;
    using Speaker=Boarding::Speaker;
    enum class Mode { Idle, Dock, Debate, EnterCabin };
    Mode mode=Mode::Idle;
    Boarding scene;
    Actor player{guybrush,{0,121},Right,{}};
    Actor dealer{shipyard::seller,{168,121},Left,{}};
    Actor prisoner{jail::otis,{345,121},Left,{}};
    Actor master{duel::carla::resident,{-25,120},Right,{}};
    Actor sailor{hook::owner,{-25,121},Right,{}};
    Actor hull{ship,{155,63},Front,{},0,6};
    Actor pennant{ship,{156,108},Left,{},0,9};
    Actor spray{effect,{155,6},Front,{},0,6};
    Dialogue pages;
    Speaker voice=Speaker::Guybrush;
    int wait=0,deckLine=0,hullSteps=0;
    bool started=false,splash=false,manual=false;
    bool active()const{return mode!=Mode::Idle;}
    static int titleSteps(){return (voyageTitleMusic.length*30+voyageTitleMusic.rate-1)/voyageTitleMusic.rate;}
    bool titleCard()const{return mode==Mode::Dock&&scene.phase==Phase::Title&&wait<=titleSteps();}
    bool onDeck()const{return mode==Mode::Debate;}
    void begin(){
        scene.start();mode=Mode::Dock;wait=60;
        player.path={{143,121}};
    }
    void say(Speaker who,std::string_view key){
        voice=who;
        for(auto& text:lines.at(std::string(key)))pages.say(who==Speaker::Guybrush?Voice::Player:Voice::Other,text,0,key=="plan"?240:0);
    }
    std::vector<std::u32string> options()const{
        std::vector<std::u32string> result;
        for(auto key:scene.options())result.push_back(lines.at(std::string(key)).front());
        return result;
    }
    void choose(int index){if(scene.choose(index))started=false;}
    void change(Phase before){
        using enum Boarding::Phase;
        if(scene.phase==before)return;
        switch(scene.phase){
            case OtisArrives:
                dealer.pos.x=-30;prisoner.path={{169,121}};player.facing=Right;break;
            case AskOtis:
                prisoner.pos={169,121};prisoner.path.clear();prisoner.facing=Left;
                player.pose=0;player.pos={143,121};player.path.clear();player.facing=Right;
                dealer.pos.x=-30;dealer.path.clear();hull.pose=8;splash=false;break;
            case CarlaArrives:master.path={{118,120}};player.facing=Left;break;
            case AskCarla:master.facing=Right;break;
            case MeathookArrives:sailor.path={{93,121}};break;
            case Crew:sailor.facing=Right;master.facing=player.facing=prisoner.facing=Left;break;
            case Title:wait=30+titleSteps();break;
            case Crossing:pennant.tick=0;wait=90;break;
            case Deck:
                mode=Mode::Debate;wait=1;
                player.pos={110,110};player.facing=Right;
                sailor.pos={143,107};prisoner.pos={178,105};master.pos={208,110};
                sailor.facing=Right;prisoner.facing=Front;master.facing=Left;
                break;
            default:break;
        }
    }
    void advance(){
        auto before=scene.phase;
        scene.advance();started=false;
        change(before);
    }
    void stopHull(audio::Effects& effects){
        effects.stop(sounds::effect0015);
        effects.stop(sounds::effect0016);
        hullSteps=0;
    }
    void skip(audio::Effects& effects){
        if(mode==Mode::Debate){
            pages.clear();deckLine=13;wait=0;return;
        }
        if(mode!=Mode::Dock)return;
        if(scene.phase==Phase::AskCarla||scene.phase==Phase::AskOtis){
            if(!scene.lines.empty()){pages.clear();advance();}
            return;
        }
        auto before=scene.phase;scene.skip();
        if(before!=scene.phase){
            if(hullSteps)stopHull(effects);
            pages.clear();wait=0;started=false;
            change(before);
        }
    }
    void click(){
        // SC 119 espera al tema, la pausa de entrada y el rótulo final. Esc salta la escena.
        if(scene.phase==Phase::Title)return;
        if(scene.phase==Phase::Crossing&&(pages.empty()||scene.lines.front().key=="plan"))return;
        if(!pages.empty())pages.advance();
        else if(wait)wait=0;
    }
    void act(std::string_view key){
        if(key=="offers")player.facing=Right;
        if(key=="course")dealer.path={{158,121}};
        if(key=="elegant"){dealer.pos.y=131;dealer.pose=8;dealer.facing=player.facing=Back;}
        if(key=="moment"){splash=true;spray.tick=0;}
        if(key=="changedMind"){dealer.pos.y=121;dealer.pose=0;dealer.facing=Left;splash=false;}
        if(key=="sell"){player.facing=dealer.facing=Back;}
        if(key=="deal"){dealer.facing=Left;player.facing=Right;}
        if(key=="bye"){hull.pose=8;dealer.facing=Left;}
        if(key=="leaving")dealer.path={{80,121}};
        if(key=="manual"){dealer.path={{120,121}};player.facing=Left;}
        if(key=="gift"){player.pose=10;player.tick=0;}
        if(key=="stans"){player.pose=0;dealer.path={{128,121}};}
        if(key=="warranty"){dealer.path={{-25,121}};player.facing=Front;}
        if(key=="junk")master.facing=Back;
        if(key=="berth")master.facing=Right;
        if(key=="whereShip")player.facing=Right;
        if(key=="hard")player.facing=Front;
    }
    void debate(){
        static constexpr const char* text[]={"first","pleasure","journey","duties","kidding","list","joke",
            "rescue","think","ship","tired","decided","wow"};
        using enum Boarding::Speaker;
        constexpr Speaker role[]={Guybrush,Guybrush,Guybrush,Guybrush,Otis,Guybrush,Carla,
                                  Otis,Otis,Otis,Meathook,Carla,Guybrush};
        if(deckLine==13){mode=Mode::EnterCabin;return;}
        if(deckLine==5){manual=true;player.pose=6;}
        if(deckLine==8)player.pose=7;
        if(deckLine>=10){manual=false;player.pose=0;}
        if(deckLine==12){player.facing=Front;player.pose=5;}
        prisoner.pose=deckLine==1||deckLine==9||deckLine==10?7:deckLine==11?8:0;
        say(role[deckLine],text[deckLine]);++deckLine;
    }
    // Sala 83, LS 200 03B6–040D. Cada cesión ocupa tres pasos a 30 Hz.
    bool moveHull(audio::Effects& effects){
        ++hullSteps;
        if(hullSteps==3*3){
            hull.pose=7;hull.tick=0;
            effects.play(sounds::effect0015);
        }
        if(hullSteps==(3+9)*3){
            effects.stop(sounds::effect0015);
            effects.play(sounds::effect0016);
        }
        return hullSteps<(3+9+15)*3;
    }
    void step(audio::Effects& effects){
        if(scene.phase==Phase::Crossing)pennant.step();
        if(wait>0){--wait;return;}
        player.step();dealer.step();prisoner.step();master.step();sailor.step();hull.step();spray.step();
        pages.step();
        if(!pages.empty())return;
        if(mode==Mode::Debate){debate();return;}
        if(!player.path.empty()||!dealer.path.empty()||!prisoner.path.empty()||!master.path.empty()||!sailor.path.empty())return;
        if(started){
            if(hullSteps)stopHull(effects);
            advance();return;
        }
        if(!scene.lines.empty()){
            auto line=scene.lines.front();
            if(line.key=="deal"&&moveHull(effects))return;
            act(line.key);say(line.speaker,line.key);started=true;
        }else if(scene.options().empty())advance();
    }
    void draw(Screen& s)const{
        s.camera=0;
        auto& current=onDeck()?deck::scene:titleCard()?title::scene:scene.phase==Phase::Crossing?sea::scene:pier::scene;
        s.palette=current.colors;s.mask=current.mask;s.background(current.background,0);
        if(scene.phase==Phase::Title){
            if(!titleCard())s.pixels.fill(0xff000000);
            return;
        }
        if(scene.phase==Phase::Crossing){
            // EN 87 activa solo la capa 2 del traje 49 durante SC 119.
            pennant.render(s,0,255,false);
            if(!pages.empty())s.paragraph(narrationFont,pages.current().text,{20,20},300,narrationHeight);
            return;
        }
        auto speaking=[&](Speaker speaker){return !pages.empty()&&voice==speaker;};
        if(!onDeck()){
            hull.render(s,0,255,false);
            if(splash)spray.render(s,0,255,false);
            if(scene.phase==Phase::Handover)
                dealer.renderMode4(s,{{1,0},{11,0},{7,0}},0,255,false,speaking(Speaker::Stan));
        }else s.tile(deck::img263,{304,32},0);
        if(onDeck()||scene.phase>=Phase::OtisArrives)prisoner.render(s,0,255,false,speaking(Speaker::Otis));
        if(onDeck()||scene.phase>=Phase::CarlaArrives)master.render(s,0,255,false,speaking(Speaker::Carla));
        // EN 19 reinicia al actor 8 sin la sustitución de paleta de LS 200 del muelle.
        if(onDeck())sailor.render(s,0,255,false,speaking(Speaker::Meathook));
        else if(scene.phase>=Phase::MeathookArrives)
            sailor.renderMode4(s,{{7,0}},0,255,false,speaking(Speaker::Meathook));
        player.render(s,0,255,false,speaking(Speaker::Guybrush),manual?&pier::reader:nullptr);
        if(pages.empty())return;
        auto& actor=voice==Speaker::Stan?dealer:voice==Speaker::Otis?prisoner:voice==Speaker::Carla?master:
                    voice==Speaker::Meathook?sailor:player;
        int color=voice==Speaker::Stan?13:voice==Speaker::Otis?14:voice==Speaker::Carla?10:voice==Speaker::Meathook?12:15;
        s.speech(pages.current().text,actor.pos.x,actor.pos.y-55,color);
    }
};
}
