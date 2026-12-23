#pragma once
#include "game/dialogues/taberna.hpp"
#include "game/dialogues/apellido.hpp"
#include "game/dialogues/espera.hpp"
#include "engine/core/script_clock.hpp"
#include "engine/inventory/actions.hpp"
#include "game/rooms/isla.hpp"
#include "game/cinematics/fauna.hpp"
#include "engine/graphics/room_reveal.hpp"
#include "engine/graphics/camera.hpp"
#include "game/cinematics/aire.hpp"
#include "engine/animation/walk.hpp"
#include "game/cinematics/paseantes.hpp"

namespace lookout::pier {
// Sala 33, LS 201. Solo se limita el encuadre al volver de la sala 83.
struct DockCamera {
    int entry=0;
    bool contains(int x)const{
        return (entry==308&&x>=160&&x<=308)||(entry==566&&x>=566&&x<=726);
    }
    void follow(isla::FollowCamera& camera,int& left,int x,int width){
        if(!contains(x))entry=0;
        camera.stepWithin(left,x,entry==566?552:0,entry==308?0:width-320);
    }
    int target(int x,int normal){
        if(!contains(x)){entry=0;return normal;}
        // RoomScroll expresa el centro, Screen guarda el borde izquierdo.
        return entry==308?0:std::clamp(normal,552,688);
    }
};
// SC 140. Las partituras AD 117 y 118 se usan también durante el epílogo.
struct PierMusic {
    // SC 140, 0003. Solo consulta el final tras una cesión de guion.
    static constexpr int poll=isla::ScriptClock::cycles(1);
    static constexpr int loopAt=(endingMusic.length*30+endingMusic.rate*poll-1)/(endingMusic.rate*poll)*poll;
    int tick=-1;
    void step(){if(tick>=0&&tick<loopAt)++tick;}
    const audio::Score* score()const{
        if(tick<0)return nullptr;
        return tick<loopAt?&endingMusic:&creditsMusic;
    }
};
struct Fall {
    PierMusic theme;
    RoomReveal reveal;
    void enterCloseup(){
        // EN 83, 0023. La salida es directa y la próxima entrada se disuelve.
        reveal.next=RoomReveal::Style::Dissolve;
    }
    void leaveCloseup(ScriptRandom& random){
        // La entrada se elige antes de EX 83. EX vuelve a la entrada directa
        // para la siguiente sala sin anular la que acaba de seleccionarse.
        reveal.begin(random);
        reveal.next=RoomReveal::Style::Direct;
    }
    Fauna fauna;
    Passers passers;
    void checkMusic(){
        if(theme.tick<0&&!pages.empty()&&pages.current().cue==140)theme.tick=0;
    }
    enum class Phase {Idle, Approach, Door, Excuse, Reply, Threat, Throw, Farewell, Tied, Drowned,
                      Lift, Sword, Ladder, ToLadder, ToRung, Climb, Emerge, Reunion, Sailing, News, Ask, Oath, Pier, Exit};
    using enum Phase;
    Phase phase=Idle;
    enum class ThreatBeat { Arrival, Trouble, TurnRight, Plans, TurnLeft, Goodbye, Pause };
    ThreatBeat beat=ThreatBeat::Arrival;
    enum class OathBeat { Letter, Farewell, Walk, Promise };
    OathBeat oathBeat=OathBeat::Letter;
    ReplyWait wait;
    bool armed=false,abducted=false,fromWater=false,hasLetter=false;
    int ticks=0,air=0,exitX=0;
    Dialogue pages;
    Actor sheriff{estate::foyer::sheriff,{89,94},Front,{}};
    RoomWalk approachWalk;
    bool turning=false;
    Actor player{guybrush,{100,105},Left,{}};
    int ropeTarget=128;
    bool takingIdol=false;
    WalkCycle diveWalk;
    void swimTo(Point goal){
        player.path={goal};
        diveWalk.redirect(player,-1,false,{4,2});
    }
    // LS 201 y 204. La cuerda sigue el sentido de la marcha hasta que
    // se alcanza la coordenada pedida, incluso si queda fuera del área.
    Actor rope()const{
        int offset=player.pos.x-128;
        if(ropeTarget<player.pos.x&&player.facing==Left)offset-=6;
        if(ropeTarget>player.pos.x&&player.facing==Right)offset+=6;
        return {sea::rope,{128,129},offset<0?Left:Right,{},0,std::min(8,1+std::abs(offset)/7)};
    }
    static constexpr const char* lastVerbs[]={"float","swell","rot","fish","see","hint"};
    static constexpr Point lastOrigin(int i){return {2+66*(i/3),153+9*(i%3)};}
    int lastChoice=0,choiceTicks=0;
    static int lastHit(Point p){
        for(int i=0;i<6;++i){
            auto at=lastOrigin(i);
            if(p.y<at.y||p.y>=at.y+9||p.x<at.x)continue;
            int right=at.x;
            for(auto ch:lines.at(lastVerbs[i]).front()){
                auto glyph=font.glyphs.find(ch);
                if(glyph!=font.glyphs.end())right+=glyph->second.w;
            }
            if(p.x<right)return i;
        }
        return -1;
    }
    Actor lady{governor::elaine,{345,121},Left,{}};
    Actor lookout{watchman,{-25,121},Right,{}};
    static constexpr const char* excuses[]={"safe","friends","blocking","leave"};
    static constexpr const char* questions[]={"asleep","destination","why","crew"};
    bool active()const{return phase!=Idle;}
    bool underwater()const{return phase>=Tied&&phase<=Climb;}
    bool inside()const{return phase>=Approach&&phase<=Reply;}
    void hallLine(Voice voice,std::u32string_view text){
        // A422 sustituye por CR los espacios del ajuste de línea. El contador
        // ignora esos caracteres tanto en la elección como en su respuesta.
        int x=voice==Voice::Player?player.pos.x:sheriff.pos.x;
        auto width=Screen::fixedSpeechWidth(std::clamp(x,80,240));
        std::u32string formatted;
        for(const auto& row:Screen::speechLines(font,text,width)){
            if(!formatted.empty())formatted+=U'\n';
            formatted+=row;
        }
        pages.say(voice,std::move(formatted));
    }
    void say(const char* key,bool ego=false){
        std::string_view id=key;
        int cue=id=="ohGovernor"?140:0;
        for(const auto& line:lines.at(key)){
            if(inside())hallLine(ego?Voice::Player:Voice::Other,line);
            else pages.say(ego?Voice::Player:Voice::Other,line,0,0,cue);
            cue=0;
        }
    }
    void start(const Town& town,bool sword,const Actor& hero){
        passers.seed=town.seed;
        armed=sword;phase=Approach;ticks=0;
        player.pos=hero.pos;player.facing=hero.facing;
        approachWalk.reset(player,estate::foyer::broken);
        player.tick=player.pose=0;
    }
    void approachSheriff(ScriptRandom& draw){
        // LS 217, 002E–003B. Dos cesiones del guion y un paseo antes de SC 141.
        if(ticks<2*ReplyWait::cycle)return;
        if(ticks==2*ReplyWait::cycle){
            approachWalk.go(player,estate::foyer::broken,{100,105});
            return;
        }
        approachWalk.step(player,estate::foyer::broken);
        if(approachWalk.moving(player))return;
        phase=Door;ticks=0;player.facing=Back;
        auto name=mistakenName(draw);
        for(auto text:lines.at("where")){
            insertSurname(text,U"{texto_30}",name);
            hallLine(Voice::Other,text);
        }
    }
    std::vector<std::u32string> options()const{
        std::vector<std::u32string> result;
        if(phase==Excuse||phase==Ask)
            for(int i=0;i<4;++i)result.push_back(lines.at(phase==Ask?questions[i]:excuses[i]).front());
        return result;
    }
    void choose(int i){
        if(i<0||i>3)return;
        if(phase==Excuse){
            phase=Reply;say(excuses[i],true);
            say(i==0?"depth":i==1?"happy":"dip");
            if(armed)say("surrender");
            turning=false;
        }else if(phase==Ask){
            phase=Oath;oathBeat=OathBeat::Letter;say(questions[i],true);
            if(i==0)say("guard");
            if(i==3)say("difficult");
            for(auto key:{"hideout","luck","forgot","note","take"})say(key);
        }
    }
    void next(ScriptRandom& draw){
        pages.clear();ticks=0;
        switch(phase){
        case Door:phase=Excuse;wait.open(draw);break;
        case Excuse:case Reply:
            enterCloseup();phase=Threat;beat=ThreatBeat::Arrival;
            player.path.clear();player.pos={136,121};player.facing=Left;
            sheriff.path.clear();sheriff.pos={176,121};sheriff.facing=Left;
            sheriff.pose=player.pose=sheriff.tick=player.tick=0;
            break;
        case Threat:
            phase=Throw;player.tick=sheriff.tick=0;
            sheriff.facing=Left;sheriff.pose=6;
            break;
        case Throw:
            phase=Farewell;sheriff.pose=0;sheriff.tick=0;say("lucky");break;
        case Farewell:
            // SC 62, 024A, restablece ambos efectos antes de seguir al actor.
            reveal={};sheriff.path.clear();sheriff.pose=player.pose=0;
            fauna.start();phase=Tied;player.pos={150,130};player.facing=Front;player.tick=0;break;
        case Oath:hasLetter=true;[[fallthrough]];
        case Reunion:phase=Pier;player.path.clear();player.pos={abducted?160:185,121};player.facing=Front;break;
        case Sailing:case News:
            phase=Ask;wait.open(draw);player.path.clear();lookout.path.clear();
            player.pos={100,121};player.facing=Left;lookout.pos={60,121};lookout.facing=Right;
            break;
        default:break;
        }
    }
    void oathStep(ScriptRandom& draw){
        if(!lookout.path.empty()||!player.path.empty())return;
        switch(oathBeat){
        case OathBeat::Letter:
            // LS 203, 059D–05A6. El vigía sale antes del posible juramento.
            lookout.path={{-25,121}};oathBeat=OathBeat::Farewell;return;
        case OathBeat::Farewell:
            if(!fromWater){next(draw);return;}
            // 05AD–05BB. SC 140 se inicia al andar y la frase espera la llegada.
            player.path={{160,121}};theme.tick=0;oathBeat=OathBeat::Walk;return;
        case OathBeat::Walk:
            for(auto key:{"risk","love","realize","vow"})say(key,true);
            oathBeat=OathBeat::Promise;return;
        case OathBeat::Promise:next(draw);return;
        }
    }
    // SC 62, 0046–01A5. Cada espera empieza al terminar el mensaje anterior.
    void threatStep(ScriptRandom& draw){
        switch(beat){
        case ThreatBeat::Arrival:
            if(ticks<ScriptClock::delay(120))return;
            say("end");say("trouble");beat=ThreatBeat::Trouble;break;
        case ThreatBeat::Trouble:
            sheriff.facing=Right;beat=ThreatBeat::TurnRight;break;
        case ThreatBeat::TurnRight:
            if(ticks<ScriptClock::cycles(2))return;
            say("plans");beat=ThreatBeat::Plans;break;
        case ThreatBeat::Plans:
            sheriff.facing=Left;beat=ThreatBeat::TurnLeft;break;
        case ThreatBeat::TurnLeft:
            if(ticks<ScriptClock::cycles(1))return;
            say("interfere");say("goodbye");beat=ThreatBeat::Goodbye;break;
        case ThreatBeat::Goodbye:
            beat=ThreatBeat::Pause;break;
        case ThreatBeat::Pause:
            if(ticks<ScriptClock::cycles(5))return;
            next(draw);break;
        }
        ticks=0;
    }
    bool idolRemoved()const{return phase>Lift||(phase==Lift&&ticks>=3);}
    static constexpr int swordDelay=ScriptClock::delay(30);
    bool swordRemoved()const{return !armed||phase>Ladder||(phase==Ladder&&ticks>=swordDelay);}
    void skip(ScriptRandom& draw){
        if(phase==Tied){pages.clear();return;}
        if(phase>=Lift&&phase<=Emerge){
            if(phase==Ladder&&!pages.empty()){pages.clear();ticks=0;}
            return;
        }
        if(phase==Ask||phase==Drowned)return;
        // LS 203, 070D–071E. Solo la variante 5 salta directamente al bucle.
        if(phase==Oath&&fromWater)theme.tick=PierMusic::loopAt;
        // LS 217, 032C. Saltar antes de SC 141 omite la llamada y las excusas.
        if(phase==Approach||phase==Door)phase=Reply;
        // SC 62, 01A6 y 0224. La primera omisión conserva el lanzamiento.
        else if(phase==Throw)phase=Farewell;
        next(draw);
    }
    void kidnapping(bool wet,bool east=false){
        enterCloseup();
        fromWater=wet;abducted=true;
        phase=Sailing;ticks=0;
        player.pos={wet?245:east?345:-25,121};
        player.path={{70,121}};
        lookout.pos={-25,121};lookout.path.clear();
    }
    void surface(tavern::Memory& memory){
        ticks=player.tick=player.pose=0;
        player.facing=Left;
        memory.acquire(tavern::Trial::Idol);
        if(memory.allTrials())kidnapping(true);
        else{
            enterCloseup();
            player.pos={245,121};player.path={{160,121}};
            phase=Reunion;lady.path={{212,121}};
            for(auto key:{"easy","pants","leaders","alive","governor","speak","finish","rescue","me","like",
                          "odd","citizen","nobody","care","cared","ohGovernor","ohThreepwood","ohElaine",
                          "ohGuybrush","sweet","sugar","lovely","handsome","kiss","no","what","here",
                          "ashamed","feelings","promise","lied","house","ok","trials","but","hurry"}){
                std::string_view k=key;
                bool other=false;
                for(auto role:{"alive","speak","rescue","odd","cared","ohThreepwood","ohGuybrush","sugar",
                               "handsome","no","here","feelings","promise","lied","ok","trials"})
                    if(k==role)other=true;
                say(key,!other);
            }
        }
    }
    const Hotspot* hit(Point p)const{
        auto obj=sea::scene.find(p);
        return obj&&obj->id==950&&!armed?nullptr:obj;
    }
    void click(Point p,bool secondary,Actions& actions){
        if(phase==Drowned){
            if(!Air::panel(ticks))return;
            int pressed=lastHit(p);
            lastChoice=std::max(0,pressed);
            choiceTicks=pressed<0?0:ScriptClock::delay(60);
            return;
        }
        if(!pages.empty()){pages.advance();checkMusic();return;}
        if(phase==Pier){
            if(p.y>143)return;
            if(p.x<16||p.x>=304){phase=Exit;exitX=p.x<16?308:566;player.path={{p.x<16?-25:345,121}};}
            else player.path={{p.x,121}};
            return;
        }
        if(phase!=Tied)return;
        int button=Actions::hit(p);
        if(button>=0){actions.selected=verbs[button].verb;return;}
        if(p.y>=144)return;
        auto obj=hit(p);
        auto verb=actions.selected;
        // LS 204 usa getActorX para el objeto. Con la zona 0 cerrada
        // su punto de acceso se proyecta en la única franja transitable.
        if(obj)ropeTarget=std::clamp(obj->approach.x,74,184);
        else if(verb==Verb::Walk)ropeTarget=p.x;
        actions.selected=Verb::Walk;
        takingIdol=false;
        if(obj){
            if(secondary)verb=obj->id==586?Verb::Take:Verb::Look;
            if(obj->id==586&&verb==Verb::Take){
                // SC 2 espera al actor antes de ejecutar OC 586. El clic aún se puede cancelar.
                swimTo({137,128});takingIdol=true;return;
            }
            if(obj->id==585){say("tied",true);return;}
            if(verb==Verb::Look){say(("look"+std::to_string(obj->id)).c_str(),true);return;}
            p=obj->approach;
        }
        swimTo({std::clamp(p.x,74,184),128});
    }
    void step(tavern::Memory& memory,ScriptRandom& random){
        if(underwater()){fauna.step();passers.step();}
        if(choiceTicks&&!--choiceTicks)lastChoice=0;
        // LS 203 espera la llegada y la última frase antes de contar las pausas.
        if(phase==Ladder&&!pages.empty())ticks=0;
        else ++ticks;
        if(phase==Approach){approachSheriff(random);return;}
        if(phase==Excuse||phase==Ask)wait.step(random);
        if(underwater())diveWalk.stepScaled(player,[]{return 255;},true,{4,2},[]{return 0;});
        else player.step(phase>=Emerge?8:4,2);
        sheriff.step();lady.step();lookout.step();
        pages.step();
        checkMusic();
        if(phase==Tied){
            if(takingIdol&&player.path.empty()){
                // LS 203, 0002–001F. Ahora se detienen el aire, la visita y la cuerda.
                takingIdol=false;
                passers.interrupt();
                phase=Lift;ticks=player.tick=0;player.facing=Front;return;
            }
            ++air;
            if(air==Air::warning)say("air",true);
            if(air>=Air::expired){pages.clear();phase=Drowned;takingIdol=false;player.path.clear();ticks=0;}
            return;
        }
        // LS 203 solo espera al texto de la espada. El aviso de falta de aire puede seguir en pantalla.
        if(!pages.empty()&&(phase<Lift||phase>Emerge||phase==Ladder))return;
        switch(phase){
        case Reply:
            // LS 217, 031B–032A. Tras entregar la espada, Guybrush se
            // vuelve hacia la pantalla y espera dos ciclos antes de hablar.
            if(!turning){turning=true;player.facing=Front;ticks=0;}
            else if(ticks==ScriptClock::cycles(2))say("oops",true);
            else if(ticks>ScriptClock::cycles(2))next(random);
            break;
        case Door:case Reunion:case News:next(random);break;
        case Oath:oathStep(random);break;
        case Threat:threatStep(random);break;
        case Throw:
            if(ticks==ScriptClock::cycles(4)){player.pose=6;player.tick=0;}
            if(ticks>=ScriptClock::cycles(4+25))next(random);
            break;
        case Farewell:
            if(sheriff.pos.x==345)next(random);
            else if(sheriff.path.empty()){
                sheriff.path={{345,121}};sheriff.facing=Right;sheriff.tick=0;
            }
            break;
        case Lift:
            if(ticks>=27){
                phase=armed?Sword:ToLadder;
                swimTo({armed?252:292,128});
                ticks=player.tick=0;
            }
            break;
        case Sword:
            if(player.path.empty()){say("replace",true);phase=Ladder;ticks=0;}
            break;
        case Ladder:
            if(ticks>=2*swordDelay){phase=ToLadder;swimTo({292,128});ticks=player.tick=0;}
            break;
        case ToLadder:
            if(player.path.empty()){phase=ToRung;swimTo({297,128});}
            break;
        case ToRung:
            if(player.path.empty()){
                phase=Climb;player.facing=Back;ticks=player.tick=0;
            }
            break;
        case Sailing:
            if(ticks>=92&&player.path.empty()){
                phase=News;player.path={{100,121}};lookout.path={{60,121}};
                say("noise",true);say("confused",true);say("watch");say("kidnapped");say("who",true);
                say("ship");if(fromWater)say("alone");say("gone");
            }
            break;
        case Climb:
            if(ticks>=24){
                phase=Emerge;player.pos={242,152};player.facing=Left;ticks=player.tick=0;
            }
            break;
        case Emerge:if(ticks>=12)surface(memory);break;
        case Exit:if(player.path.empty()){leaveCloseup(random);phase=Idle;}break;
        default:break;
        }
    }
    ActorOrder waterOrder()const{
        auto order=fauna.drawingOrder();
        order.add(1,player.pos.y);
        if(passers.present()){order.add(6,passers.a.actor.pos.y);order.add(7,passers.b.actor.pos.y);}
        // El actor 11 se ordena por los pies, antes de aplicar la elevación 15.
        if(phase==Tied||phase==Drowned)order.add(11,144);
        return order;
    }
    void drawWater(Screen& screen,bool speaking)const{
        fauna.surface(screen);
        waterOrder().each([&](int actor){
            if(actor==6)passers.a.draw(screen);
            else if(actor==7)passers.b.draw(screen);
            else if(actor==11)rope().render(screen,0,255,false);
            else if(actor!=1)fauna.drawActor(screen,actor);
            else{
                auto diver=player;
                if(phase==Lift){diver.pose=8;diver.tick=5*(ticks/3);}
                if(phase==Climb){
                    // LS 200 usa los desplazamientos del traje 35 sin sonido de pasos.
                    diver.pose=6;
                    shore::Pole{}.climbFrame(diver,ticks/3);
                    diver.render(screen,0,255,false,false,&shore::ladder);
                }else Air::draw(screen,diver,air,ticks,speaking);
            }
        });
        passers.drawText(screen);
    }
    void draw(Screen& screen,const Actions& actions)const{
        screen.camera=0;
        auto& current=inside()?estate::foyer::broken:underwater()?sea::scene:scene;
        screen.palette=current.colors;screen.mask=current.mask;
        screen.background(current.background,0);
        bool speaking=!pages.empty(),ego=speaking&&pages.current().voice==Voice::Player;
        auto pos=player.pos;
        int color=15;
        if(inside()||phase==Threat||phase==Throw||phase==Farewell){
            if(inside()){
                screen.tile(estate::foyer::img633,{72,48},0);
                const auto& zone=current.map.areas.at(approachWalk.area(player,current));
                const auto& stairs=current.map.areas.at(walkTarget(current.map,sheriff.pos).area);
                sheriff.render(screen,0,current.actorScale(stairs,sheriff.pos.y),stairs.depth,speaking&&!ego);
                player.render(screen,0,current.actorScale(zone,player.pos.y),zone.depth,ego);
            }else if(phase!=Farewell){
                player.render(screen,0,255,false,false,&bound);
            }
            if(!inside())sheriff.render(screen,0,255,false,speaking&&!ego);
            if(!ego){pos=sheriff.pos;color=12;}
        }else if(underwater()){
            if(idolRemoved())screen.tile(sea::cover586,{120,112},0);
            if(swordRemoved())screen.tile(sea::cover950,{256,96},0);
            drawWater(screen,ego);
            if(phase==Tied)actions.draw(screen,hit(actions.cursor));
            if(phase==Drowned&&Air::panel(ticks)){
                int hover=lastHit(actions.cursor);
                for(int i=0;i<6;++i)
                    screen.label(lines.at(lastVerbs[i]).front(),lastOrigin(i),hover==i?14:lastChoice==i?11:2);
                const auto& title=lines.at(lastVerbs[lastChoice]).front();
                screen.label(title,{(320-screen.textWidth(title))/2,144},11);
                if(lastChoice==5&&choiceTicks)screen.speech(lines.at("phone").front(),160,80,15);
            }
        }else if(phase==Emerge){
            Actor swimmer{emerging,player.pos,Left,{},5*(ticks/3),6};
            swimmer.render(screen,0,255,false);
        }else{
            if(phase==Sailing&&ticks<=90){
                Actor boat{ghostShip,{75-ticks,58},Front,{},ticks,6};
                boat.render(screen,0,255-ticks,false);
            }
            player.render(screen,0,255,false,ego);
            if(phase!=Pier&&phase!=Exit){
                const auto& guest=abducted?lookout:lady;
                guest.render(screen,0,255,false,speaking&&!ego);
                if(!ego){pos=guest.pos;color=abducted?7:13;}
            }else if(phase==Pier){
                screen.label(U"Ir a muelle",{122,150},11);
            }
        }
        if(speaking&&inside())screen.actorSpeech(pages.current().text,pos,color);
        else if(speaking)screen.speech(pages.current().text,pos.x,pos.y-48,color);
    }
};
}
