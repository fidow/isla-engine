#pragma once
#include "game/puzzles/receta.hpp"
#include "engine/dialogue/dialogue.hpp"
#include "engine/core/random.hpp"
#include <bitset>

namespace lookout::departure {
// OC 176. El orden de estas ocho entradas corresponde a los bits 427 a 434.
struct Stew {
    enum Ingredient { Ink, Barrel, Flag, Cereal, Wine, Mint, Chicken, Cinnamon };
    static constexpr int objects[]={88,105,251,182,108,409,391,904};
    static constexpr const char* reactions[]={"drop",nullptr,nullptr,"taste","enough","mint","discard","cinnamonSoup"};
    std::bitset<8> added;
    bool portion=false,seen=false,stirred=false,toolDiscarded=false;
    // OC 176, 0442. Estos objetos se pierden sin contar como ingredientes.
    static constexpr int optionalItems[]={721,729,683,670};
    unsigned discardedItems=0;
    bool keptMap=false;
    static constexpr unsigned discardBit(int id){
        for(int i=0;i<4;++i)if(optionalItems[i]==id)return 1u<<i;
        return 0;
    }
    bool discarded(int id)const{return (discardedItems&discardBit(id))!=0;}
    bool complete()const{return added.all();}
    int cameraLimit()const{return complete()?deck::scene.background.width-320:32;}
    const char* mix(int object,bool paper){
        if(complete())return "done";
        if(!paper)return "noRecipe";
        if(object<=0)return nullptr;
        stirred=true;
        for(int i=0;i<8;++i)if(objects[i]==object){
            if(i==Barrel){
                if(!portion)return nullptr;
                portion=false;
            }
            added.set(i);
            return reactions[i];
        }
        switch(object){
            // OC 176, 0442. Se pierde en el caldero sin contar como ingrediente.
            case 892:toolDiscarded=true;return nullptr;
            case 497:return "coins";
            case 800:return "compass";
            case 859:case 860:case 861:return "keepLeaflet";
            case 183:return "rejectPan";
            case 95:return "fibre";
            case 951:return "hot";
            case 449:keptMap=true;return "keepMap";
            default:discardedItems|=discardBit(object);return nullptr;
        }
    }
    const char* takePortion(){
        if(portion)return "enoughBarrel";
        portion=true;
        return added[Barrel]?"moreBarrel":"firstBarrel";
    }
    unsigned encode()const{return unsigned(added.to_ulong())+256*portion+512*seen+1024*stirred+2048*toolDiscarded+4096*keptMap+(discardedItems<<13);}
    bool restore(unsigned value,Location room,const Supplies& stock,bool ink,bool chicken,bool mint){
        if(value>131071)return false;
        keptMap=value&4096;
        discardedItems=value>>13;
        for(int id:optionalItems)if(discarded(id)&&(stock.burnt&stock.burnBit(id)))return false;
        added=value&255;portion=value&256;seen=value&512;stirred=value&1024;toolDiscarded=value&2048;
        if(!onShip(room))return value==0;
        if((added.any()||toolDiscarded||keptMap||discardedItems)&&!stirred)return false;
        if(stirred&&!stock.paper)return false;
        if((added[Ink]&&!ink)||(added[Chicken]&&!chicken)||(added[Mint]&&!mint)||
           (added[Flag]&&!stock.flag)||(added[Cereal]&&!stock.cereal)||(added[Wine]&&!stock.wine))return false;
        if(seen&&!complete())return false;
        return !complete()||seen||room==Location::Galley||room==Location::Passage||room==Location::Hold;
    }
};

inline void restingCrew(Screen& screen,int time){
    auto relax=[&](const Costume& costume,Point pos,int offset){
        int tick=(time+offset)%240;
        Actor{costume,pos,Front,{},tick,tick<30?6:3}.render(screen,0,255,false);
    };
    relax(departure::hammock,{155,120},0);
    relax(departure::resting,{199,119},80);
    relax(departure::sun,{231,118},160);
}

// SC 105, LS 201 y 202. El clic despierta al personaje incluso si se omite la narración.
struct PassageScene {
    enum Stage { Idle, Vapour, Dizzy, Sea, Days, Sleeping, Rising, Awake, Approach, Land };
    // SC 147 llena la paleta con un color y SC 105 cambia después la entrada cero.
    // El quinto fotograma recupera los 256 colores normales de la cocina.
    static constexpr auto vapourColors=[]{
        std::array<std::array<Color,256>,4> frames{};
        constexpr int fill[]={2,10,15,2},zero[]={0,2,10,0};
        for(int i=0;i<4;++i){
            frames[i].fill(galley::palette[fill[i]]);
            frames[i][0]=galley::palette[zero[i]];
        }
        return frames;
    }();
    bool reduceFlashes=false;
    Stage stage=Idle;
    int tick=0,nextSound=15;
    isla::ScriptRandom random;
    // SC 105 y LS 206 usan cutscene(1). El sueño queda bajo el control
    // de LS 201, que usa cutscene(2) solo desde el clic hasta la frase.
    bool hidesVerbs()const{return (stage>=Vapour&&stage<=Days)||stage==Approach||stage==Land;}
    bool waking()const{return stage==Rising||stage==Awake;}
    static constexpr int riseSteps=12*3, dressPause=10, deckPause=3;
    Dialogue text;
    bool busy()const{return stage!=Idle;}
    void say(const char* key){
        text.clear();
        for(auto& line:lines.at(key))text.say(Voice::Player,line);
    }
    void enter(Stage next){
        stage=next;tick=0;text.clear();
        switch(next){
            case Vapour:say("wowSoup");break;
            case Dizzy:say("dizzy");break;
            case Sea:case Days:break;
            case Sleeping:nextSound=15;break;
            case Awake:say("unwell");break;
            case Land:say("land");break;
            default:break;
        }
    }
    void start(Actor& hero){
        hero.walk(galley::scene.map,{197,136});
        enter(Vapour);
    }
    void sight(Actor& hero){
        hero.path.clear();
        enter(Approach);
    }
    void returnToGalley(Supplies& supplies){
        // SC 105, 023A. Volver a cargar la cocina reinicia LS 200.
        supplies.galleyTick=0;
        enter(Sleeping);
    }
    void advance(bool skip,Supplies& supplies){
        if(stage==Sleeping){enter(Rising);return;}
        if(skip&&stage>=Vapour&&stage<=Days){returnToGalley(supplies);return;}
        if(skip&&stage==Approach){enter(Land);return;}
        if(skip)text.clear();
        else if(stage!=Days&&!text.empty())text.advance();
    }
    void step(Actor& hero,Screen& s,Supplies& supplies){
        ++tick;text.step();
        switch(stage){
            case Vapour:
                hero.step();
                if(hero.path.empty()&&tick>=76){hero.facing=Front;enter(Dizzy);}
                break;
            case Dizzy:if(tick>=60)enter(Sea);break;
            case Sea:
                if(tick==30){
                    say("faint");
                    for(auto& line:lines.at("courseSoup"))text.say(Voice::Other,line);
                }else if(tick>30&&text.empty())enter(Days);
                break;
            case Days:
                if(tick==15)for(auto& line:lines.at("days"))text.say(Voice::Other,line,0,120);
                if(tick>=135)returnToGalley(supplies);
                break;
            case Sleeping:
                hero.path.clear();hero.pos=nearest(galley::scene.map,{197,136}).point;
                hero.facing=Front;
                if(tick==nextSound){
                    constexpr const char* sounds[]={"sleep1","sleep2","sleep3","sleep4","sleep5"};
                    say(sounds[random(5)]);
                    nextSound=0;
                }else if(!nextSound&&text.empty()){
                    // LS 202 espera al mensaje antes de sortear la pausa.
                    nextSound=tick+60+8*random(16);
                }
                break;
            case Rising:
                hero.path.clear();hero.pos=nearest(galley::scene.map,{197,136}).point;hero.facing=Front;
                if(tick>=riseSteps+dressPause)enter(Awake);
                break;
            case Approach:
                if(tick<deckPause)break;
                if(tick==deckPause)hero.walk(deck::scene.map,{326,121});
                hero.step();s.camera=std::min(s.camera+4,192);
                if(hero.path.empty()&&s.camera==192)enter(Land);
                break;
            case Land:
                hero.path.clear();hero.pos=nearest(deck::scene.map,{326,121}).point;hero.facing=Back;
                s.camera=192;
                if(text.empty())enter(Idle);
                break;
            case Awake:if(text.empty())enter(Idle);break;
            default:break;
        }
    }
    void draw(Screen& s,const Actor& hero,const Supplies& supplies)const{
        bool deckView=stage==Approach||stage==Land;
        auto& current=deckView?deck::scene:stage==Sea||stage==Days?sea::scene:galley::scene;
        if(!deckView)s.camera=0;
        const bool flash=stage==Vapour&&!reduceFlashes&&tick<int(vapourColors.size());
        s.palette=flash?vapourColors[tick].data():current.colors;
        s.mask=current.mask;s.background(current.background,0);
        if(stage==Sea||stage==Days){
            if(stage==Days)s.pixels.fill(0xff000000);
            if(!text.empty()){
                int left=stage==Sea&&text.current().voice==Voice::Player?10:20;
                s.paragraph(narrationFont,text.current().text,{left,20},320-left,narrationHeight);
            }
            return;
        }
        if(!deckView)supplies.draw(s,Location::Galley,tick);
        else restingCrew(s,tick);
        if(stage==Sleeping||(stage==Rising&&tick<riseSteps)){
            Actor actor{asleep,hero.pos,Front,{},stage==Sleeping?0:tick*2,stage==Sleeping?1:3};
            actor.render(s,0,255,false);
            if(!text.empty())s.label(text.current().text,{162,105},15);
            return;
        }
        hero.render(s,0,255,false,!text.empty());
        if(stage==Vapour||stage==Dizzy){
            constexpr int sizes[]={0,32,64,96,128,160,192,255};
            Actor{cloud,{198,89},Front,{},tick,6}.render(s,0,sizes[stage==Dizzy?7:std::min(tick,7)],false);
        }
        if(!text.empty())s.speech(text.current().text,hero.pos.x-s.camera,hero.pos.y-54,15);
        s.palette=current.colors;
    }
};
}
