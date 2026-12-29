#pragma once
#include "game/puzzles/receta.hpp"
#include "engine/dialogue/dialogue.hpp"
#include "engine/core/random.hpp"
#include "engine/animation/room_walk.hpp"
#include "engine/graphics/camera.hpp"
#include "engine/graphics/room_reveal.hpp"
#include <bitset>

namespace lookout::departure {
// OC 176. El orden de estas ocho entradas corresponde a los bits 427 a 434.
struct Stew {
    enum Ingredient { Ink, Barrel, Flag, Cereal, Wine, Mint, Chicken, Cinnamon };
    static constexpr int objects[]={88,105,251,182,108,409,391,904};
    static constexpr const char* reactions[]={"drop",nullptr,nullptr,"taste","enough","mint","discard","cinnamonSoup"};
    std::bitset<8> added;
    bool portion=false,seen=false,stirred=false,toolDiscarded=false;
    // SC 2, 0382. El actor llega antes de que OC 176 cambie el propietario.
    int reach=0;
    bool quietReturn=false; // OC 184 ya cortó el tema y aún no hemos subido a cubierta.
    // OC 176, 0442. Estos objetos se pierden sin contar como ingredientes.
    static constexpr int optionalItems[]={721,729,683,670,80,81,91,92,175,940};
    unsigned discardedItems=0;
    bool keptMap=false;
    static constexpr unsigned discardBit(int id){
        for(unsigned i=0;i<std::size(optionalItems);++i)if(optionalItems[i]==id)return 1u<<i;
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
    // Los descartes antiguos ocupan 13–16 y la vuelta a la cocina el 17.
    // Solo se activa la extensión al perder uno de los otros seis objetos.
    static constexpr unsigned extended=1u<<24;
    unsigned encode()const{
        unsigned extra=discardedItems>>4;
        return unsigned(added.to_ulong())+256*portion+512*seen+1024*stirred+2048*toolDiscarded+
            4096*keptMap+((discardedItems&15)<<13)+(unsigned(quietReturn)<<17)+
            (extra?extended|(extra<<18):0);
    }
    bool restore(unsigned value,Location room,const Supplies& stock,bool ink,bool chicken,bool mint){
        unsigned extra=(value>>18)&63;
        if(value>=2*extended||bool(value&extended)!=bool(extra))return false;
        keptMap=value&4096;
        discardedItems=((value>>13)&15)|(extra<<4);
        quietReturn=value&(1u<<17);
        for(int id:optionalItems)if(discarded(id)&&(stock.burnt&stock.burnBit(id)))return false;
        added=value&255;portion=value&256;seen=value&512;stirred=value&1024;toolDiscarded=value&2048;
        if(!onShip(room))return value==0;
        if((added.any()||toolDiscarded||keptMap||discardedItems)&&!stirred)return false;
        if(stirred&&!stock.paper)return false;
        if((added[Ink]&&!ink)||(added[Chicken]&&!chicken)||(added[Mint]&&!mint)||
           (added[Flag]&&!stock.flag)||(added[Cereal]&&!stock.cereal)||(added[Wine]&&!stock.wine))return false;
        if(seen&&!complete())return false;
        if(quietReturn&&(room!=Location::Galley||!complete()||seen))return false;
        return !complete()||seen||room==Location::Galley||room==Location::Passage||room==Location::Hold;
    }
};

inline void restingCrew(Screen& screen){
    // LS 206 abre una escena de modo 1 y congela la demora de LS 205.
    Actor{hammock,{155,120},Front}.render(screen,0,255,0);
    Actor{resting,{199,119},Front}.render(screen,0,255,0);
    Actor{sun,{231,118},Front}.render(screen,0,255,0);
}

// SC 105, LS 201 y 202. El clic despierta al personaje incluso si se omite la narración.
struct PassageScene {
    enum Stage { Idle, Vapour, Dizzy, Sea, Days, Sleeping, Rising, Awake, Approach, Land, Ladder };
    using Clock=isla::ScriptClock;
    static constexpr int cycle=Clock::cycles(1);
    // SC 105 consulta el efecto 28 una vez por ciclo. En AD termina
    // en la actualización 358. Según la fase, el guion lo detecta en
    // el ciclo 30 o 31. A 30 Hz el 31 ya supera las 133429 muestras.
    static constexpr int startMusic=Clock::cycles(31)+Clock::delay(30);
    static constexpr int startDizzy=startMusic+Clock::delay(120);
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
    int tick=0,nextSound=Clock::delay(30);
    isla::RoomWalk motion;
    isla::ScriptRandom random;
    // SC 105 y LS 206 usan cutscene(1). El sueño queda bajo el control
    // de LS 201, que usa cutscene(2) solo desde el clic hasta la frase.
    bool hidesVerbs()const{return (stage>=Vapour&&stage<=Days)||stage==Approach||stage==Land;}
    bool waking()const{return stage==Rising||stage==Awake;}
    static constexpr int riseSteps=Clock::cycles(12), dressPause=Clock::delay(20), deckPause=cycle;
    Dialogue text;
    bool busy()const{return stage!=Idle;}
    void say(const char* key){
        text.clear();
        // LS 202 imprime en una posición fija. LS 206 habla desde
        // (326,121) con la cámara desplazada 192 píxeles.
        int center=stage==Sleeping?162:stage==Land?326-192:197;
        for(auto& line:lines.at(key))
            text.sayWrapped(Voice::Player,line,prologue::smallFont,Screen::fixedSpeechWidth(center));
    }
    void enter(Stage next){
        stage=next;tick=0;text.clear();
        switch(next){
            case Vapour:say("wowSoup");break;
            case Dizzy:say("dizzy");break;
            case Sea:case Days:break;
            case Sleeping:nextSound=Clock::delay(30);break;
            case Awake:say("unwell");break;
            case Land:say("land");break;
            default:break;
        }
    }
    void start(Actor& hero){
        motion.reset(hero,galley::scene);
        motion.go(hero,galley::scene,{197,136});
        enter(Vapour);
    }
    void sight(Actor& hero){
        hero.facing=Back;
        motion.reset(hero,deck::scene);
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
                motion.step(hero,galley::scene);
                if(!motion.moving(hero)&&tick>=Clock::cycles(8))hero.facing=Back;
                if(!motion.moving(hero)&&tick>=startDizzy){hero.facing=Front;enter(Dizzy);}
                break;
            case Dizzy:if(tick>=Clock::delay(120)+isla::RoomIris::ticks)enter(Sea);break;
            case Sea:
                if(tick==Clock::delay(60)){
                    auto caption=[&](Voice voice,const char* key,int width){
                        for(auto& line:lines.at(key)){
                            auto wrapped=Screen::paragraphText(narrationFont,line,width);
                            int count=int(wrapped.size()-std::count(wrapped.begin(),wrapped.end(),U'\n'));
                            text.say(voice,line,0,isla::TextSpeed::ticks(count)+cycle);
                        }
                    };
                    caption(Voice::Player,"faint",300);
                    caption(Voice::Other,"courseSoup",280);
                }else if(tick>Clock::delay(60)&&text.empty())enter(Days);
                break;
            case Days:
                if(tick==Clock::delay(30))for(auto& line:lines.at("days"))text.say(Voice::Other,line,0,Clock::delay(240));
                if(tick>=Clock::delay(30)+Clock::delay(240))returnToGalley(supplies);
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
                    nextSound=tick+cycle+Clock::delay(120+16*random(16));
                }
                break;
            case Rising:
                hero.path.clear();hero.pos=nearest(galley::scene.map,{197,136}).point;hero.facing=Front;
                if(tick>=riseSteps+dressPause)enter(Awake);
                break;
            case Approach:
                if(tick%cycle)break;
                if(tick==deckPause)motion.go(hero,deck::scene,{326,121});
                isla::FollowCamera::pan(s.camera,192,tick-deckPause);
                // LS 206 ordena la marcha al final de la cesión. El primer
                // paso y la primera franja de cámara se ven en el mismo ciclo.
                if(!motion.moving(hero))enter(Land);
                else for(int i=0;i<cycle;++i)motion.step(hero,deck::scene);
                break;
            case Land:
                hero.path.clear();hero.walkFrame=-1;hero.pos=nearest(deck::scene.map,{326,121}).point;hero.facing=Right;
                s.camera=192;
                if(text.empty())enter(Idle);
                break;
            case Awake:if(text.empty())enter(Idle);break;
            case Ladder:
                // OC 184 devuelve la pose de reposo tras una cesión.
                if(tick==cycle){hero.pose=0;enter(Idle);}
                break;
            default:break;
        }
    }
    void draw(Screen& s,const Actor& hero,const Supplies& supplies)const{
        bool deckView=stage==Approach||stage==Land;
        auto& current=deckView?deck::scene:stage==Sea||stage==Days?sea::scene:galley::scene;
        if(!deckView)s.camera=0;
        const bool flash=stage==Vapour&&!reduceFlashes&&tick/cycle<int(vapourColors.size());
        s.palette=flash?vapourColors[tick/cycle].data():current.colors;
        s.mask=current.mask;s.background(current.background,0);
        if(stage==Sea||stage==Days){
            if(stage==Days)s.pixels.fill(0xff000000);
            if(!text.empty()&&(stage==Days||text.current().duration>cycle)){
                int left=stage==Sea&&text.current().voice==Voice::Player?10:20;
                s.paragraph(narrationFont,text.current().text,{left,20},320-left,narrationHeight);
            }
            return;
        }
        if(!deckView)supplies.draw(s,Location::Galley,tick);
        else restingCrew(s);
        int zone=deckView||stage==Vapour?motion.area(hero,current):nearest(current.map,hero.pos).area;
        const auto& area=current.map.areas.at(zone);
        if(stage==Sleeping||(stage==Rising&&tick<riseSteps)){
            Actor actor{asleep,hero.pos,Front,{},stage==Sleeping?0:5*(tick/cycle),stage==Sleeping?1:3};
            actor.render(s,0,255,area.depth);
            if(!text.empty())s.fixedSpeech(text.current().text,162,105,15);
            return;
        }
        hero.render(s,0,current.actorScale(area,hero.pos.y),area.depth,!text.empty());
        if(stage==Vapour||stage==Dizzy){
            constexpr int sizes[]={0,32,64,96,128,160,192,255};
            int age=(stage==Dizzy?startDizzy+std::min(tick,Clock::delay(120)-1):tick)/cycle;
            Actor{cloud,{198,89},Front,{},5*age,6}.render(s,0,sizes[std::min(age,7)],false);
        }
        if(!text.empty())s.actorSpeech(text.current().text,hero.pos,15);
        if(stage==Dizzy&&tick>=Clock::delay(120))
            isla::RoomIris::cover(s,144,tick-Clock::delay(120));
        s.palette=current.colors;
    }
};
}
