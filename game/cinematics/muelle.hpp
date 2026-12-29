#pragma once
#include "game/dialogues/taberna.hpp"
#include "game/dialogues/apellido.hpp"
#include "game/dialogues/espera.hpp"
#include "game/dialogues/respuestas.hpp"
#include "engine/core/script_clock.hpp"
#include "engine/inventory/actions.hpp"
#include "game/rooms/isla.hpp"
#include "game/cinematics/fauna.hpp"
#include "game/cinematics/borde_agua.hpp"
#include "engine/graphics/room_reveal.hpp"
#include "engine/graphics/camera.hpp"
#include "game/cinematics/aire.hpp"
#include "engine/animation/walk.hpp"
#include "game/cinematics/paseantes.hpp"
#include <utility>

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
    static constexpr int maxTick=1000000000;
    void step(){if(tick>=0&&tick<maxTick)++tick;}
    static long long offset(int elapsed){
        if(elapsed<0)return -1;
        // El silencio de arranque solo sucede una vez en cada partitura.
        // Synth conserva la fase del bucle a partir del tiempo absoluto.
        return 1LL*(elapsed<loopAt?elapsed:elapsed-loopAt)*(audio::sampleRate/30);
    }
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
    WaterMargin margin;
    // La carga y la disolución de LF 42 consumen 40–41 unidades antes
    // del siguiente turno. En 0412 solo se descuentan 15 de los retardos
    // de LS 205 y LS 209. Ambos son múltiplos de seis y vencen bajo cero.
    static constexpr int firstInterval=15;
    static constexpr int entryCredit=ScriptClock::cycles((firstInterval-1)/ScriptClock::normal);
    void checkMusic(){
        if(theme.tick<0&&!pages.empty()&&pages.current().cue==140)theme.tick=0;
    }
    enum class Phase {Idle, Approach, Door, Excuse, Reply, Threat, Throw, Farewell, Tied, Drowned,
                      Lift, Sword, Ladder, ToLadder, ToRung, Climb, Emerge, Reunion, Sailing, News, Ask, Guard, Oath, Pier, Exit};
    using enum Phase;
    Phase phase=Idle;
    enum class ThreatBeat { Arrival, Trouble, TurnRight, Plans, TurnLeft, Goodbye, Pause };
    ThreatBeat beat=ThreatBeat::Arrival;
    enum class OathBeat { Hideout, Luck, Forgot, Note, Take, Letter, Farewell, Walk, Promise };
    enum class NewsBeat { Noise, Approach, Confused, Watch, Who, Ship, Gone };
    NewsBeat newsBeat=NewsBeat::Noise;
    bool askedGuard=false,fishInPants=false;
    WalkCycle walkPlayer,walkLady,walkGuard;
    int reunionLine=0,pause=0;
    bool prepared=false;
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
    int diveObject=0,sourceObject=0,diveWait=0;
    Verb diveVerb=Verb::Walk;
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
    Actor lady{governor::elaine,{-25,121},Right,{}};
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
        pages.sayWrapped(voice,std::u32string(text),prologue::smallFont,width);
    }
    void say(const char* key,bool ego=false){
        const auto& guest=phase==Reunion?lady:phase>=News?lookout:sheriff;
        int x=std::clamp((ego?player:guest).pos.x,80,240);
        int cue=std::string_view(key)=="ohGovernor"?140:0;
        for(const auto& line:lines.at(key)){
            pages.sayWrapped(ego?Voice::Player:Voice::Other,line,prologue::smallFont,
                             Screen::fixedSpeechWidth(x),0,0,cue);
            cue=0;
        }
        checkMusic();
    }
    void start(const Town&,bool sword,const Actor& hero,int excuse=0){
        fishInPants=excuse==4;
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
            for(int i=phase==Ask&&askedGuard?1:0;i<4;++i)
                result.push_back(lines.at(phase==Ask?questions[i]:excuses[i]).front());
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
            // LS 203, 03CC–0409. El verbo 120 se retira al volver al menú.
            if(askedGuard&&++i>=4)return;
            say(questions[i],true);
            if(i==0){phase=Guard;askedGuard=true;say("guard");return;}
            phase=Oath;oathBeat=OathBeat::Hideout;
            if(i==3)say("difficult");
            say("hideout");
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
            sheriff.path.clear();sheriff.pose=player.pose=0;
            // SC 62 pide Y=130. Al cargar la sala 42 se proyecta en la caja 1.
            // EN 42 sortea el primer recorrido antes de disolver la pantalla.
            fauna.start(draw);
            leaveCloseup(draw);
            air=entryCredit;
            passers.wait-=entryCredit;
            phase=Tied;player.pos={150,128};player.facing=Front;player.tick=0;
            resetMargin();
            break;
        case Oath:hasLetter=true;[[fallthrough]];
        case Reunion:phase=Pier;player.path.clear();player.pos={abducted?160:185,121};player.facing=Front;break;
        case Guard:phase=Ask;wait.open(draw);break;
        case Sailing:case News:
            phase=Ask;wait.open(draw);player.path.clear();lookout.path.clear();
            player.pos={100,121};player.facing=Left;lookout.pos={60,121};lookout.facing=Right;
            break;
        default:break;
        }
    }
    void oathStep(ScriptRandom& draw){
        if(!lookout.path.empty()||!player.path.empty())return;
        if(pause&&--pause)return;
        switch(oathBeat){
        case OathBeat::Hideout:
            lookout.facing=Left;pause=ScriptClock::cycles(2);oathBeat=OathBeat::Luck;return;
        case OathBeat::Luck:
            say("luck");oathBeat=OathBeat::Forgot;return;
        case OathBeat::Forgot:
            if(lookout.pos.x!=40){lookout.walk(scene.map,{40,121});return;}
            if(lookout.facing!=Right){lookout.facing=Right;pause=ScriptClock::cycles(2);return;}
            say("forgot");oathBeat=OathBeat::Note;return;
        case OathBeat::Note:
            if(lookout.pos.x!=player.pos.x-20){lookout.walk(scene.map,{player.pos.x-20,121});return;}
            say("note");oathBeat=OathBeat::Take;return;
        case OathBeat::Take:
            if(player.pose!=10){player.pose=10;player.tick=0;pause=ScriptClock::cycles(2);return;}
            player.pose=0;say("take");oathBeat=OathBeat::Letter;return;
        case OathBeat::Letter:
            // LS 203, 059D–05A6. El vigía sale antes del posible juramento.
            lookout.walk(scene.map,{-25,121});oathBeat=OathBeat::Farewell;return;
        case OathBeat::Farewell:
            if(!fromWater){next(draw);return;}
            // 05AD–05BB. SC 140 se inicia al andar y la frase espera la llegada.
            player.walk(scene.map,{160,121});theme.tick=0;oathBeat=OathBeat::Walk;return;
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
        if(phase==Tied){
            if(!pages.empty())player.tick=0;
            pages.clear();return;
        }
        if(phase>=Lift&&phase<=Emerge){
            if(phase==Ladder&&!pages.empty()){pages.clear();ticks=0;}
            return;
        }
        if(phase==Ask||phase==Drowned)return;
        if(phase==Oath)player.pose=0;
        // LS 203, 070D–071E. Solo la variante 5 salta directamente al bucle.
        if(phase==Oath&&fromWater&&theme.tick<PierMusic::loopAt)theme.tick=PierMusic::loopAt;
        // LS 217, 032C. Saltar antes de SC 141 omite la llamada y las excusas.
        if(phase==Approach||phase==Door)phase=Reply;
        // SC 62, 01A6 y 0224. La primera omisión conserva el lanzamiento.
        else if(phase==Throw)phase=Farewell;
        next(draw);
    }
    void kidnapping(bool wet,bool east=false){
        enterCloseup();
        fromWater=wet;abducted=true;
        phase=Sailing;ticks=pause=0;askedGuard=false;
        player.pos={wet?245:east?345:-25,121};
        player.walk(scene.map,{70,121});
        lookout.pos={-25,121};lookout.path.clear();
        walkPlayer={};walkGuard={};
    }
    void surface(tavern::Memory& memory){
        ticks=player.tick=player.pose=0;
        player.facing=Left;
        memory.acquire(tavern::Trial::Idol);
        if(memory.allTrials())kidnapping(true);
        else{
            enterCloseup();
            player.pos={245,121};player.path.clear();player.facing=Front;
            lady.pos={-25,121};lady.path.clear();lady.facing=Right;
            phase=Reunion;reunionLine=0;prepared=false;
            walkPlayer={};walkLady={};
        }
    }
    // LS 201. Tras 00A9 se escucha una sola de las dos frases. Los ocho
    // acercamientos 040C–04D4 usan la distancia al otro actor, no una X fija.
    struct MeetingLine {
        const char* text;
        bool ego;
        int distance,cycles;
    };
    static constexpr MeetingLine meeting[]={
        {"easy",true,0,2},{"leaders",true,0,1},{"alive",false,0,0},{"governor",true,0,0},
        {"speak",false,0,0},{"finish",true,0,0},{"rescue",false,0,0},{"me",true,0,0},{"like",true,0,0},
        {"odd",false,0,0},{"citizen",true,0,0},{"nobody",true,0,0},{"care",true,0,2},{"cared",false,0,4},
        {"ohGovernor",true,250,0},{"ohThreepwood",false,230,0},{"ohElaine",true,200,0},
        {"ohGuybrush",false,165,0},{"sweet",true,125,0},{"sugar",false,80,0},{"lovely",true,30,0},
        {"handsome",false,20,0},{"kiss",true,0,2},{"no",false,0,2},{"what",true,0,0},
        {"here",false,0,2},{"ashamed",true,0,0},{"feelings",false,0,0},{"promise",false,0,0},
        {"lied",false,0,0},{"house",true,0,0},{"ok",false,0,0},{"trials",false,0,2},
        {"but",true,0,0},{"hurry",true,0,1}
    };
    void reunionStep(ScriptRandom& draw){
        if(reunionLine==2&&ticks==ScriptClock::cycles(3))lady.walk(scene.map,{20,121});
        if(reunionLine==3&&ticks==ScriptClock::cycles(1))player.facing=Left;
        if(!pages.empty()||(reunionLine==2&&ticks<ScriptClock::cycles(3)))return;
        if(reunionLine==int(std::size(meeting))){next(draw);return;}
        const auto& line=meeting[reunionLine];
        std::string_view key=line.text;
        if(!prepared){
            prepared=true;pause=ScriptClock::cycles(line.cycles);
            if(line.distance){
                if(line.ego)player.walk(scene.map,{lady.pos.x+line.distance,121});
                else lady.walk(scene.map,{player.pos.x-line.distance,121});
            }else if(key=="leaders"||key=="nobody")player.facing=Right;
            else if(key=="care")lady.walk(scene.map,{lady.pos.x+20,121});
            else if(key=="no")lady.facing=Left;
            else if(key=="here")lady.facing=Right;
            else if(key=="trials")lady.walk(scene.map,{200,121});
            else if(key=="but"){
                player.walk(scene.map,{player.pos.x+15,121});
                lady.walk(scene.map,{345,121});
            }
        }
        if(!player.path.empty()||(key!="but"&&!lady.path.empty()))return;
        if(key=="care")player.facing=Left;
        if(key=="trials"){player.facing=Right;lady.facing=Left;}
        if(key=="hurry")player.facing=Front;
        if(pause){--pause;return;}
        say(key=="leaders"&&fishInPants?"pants":line.text,line.ego);
        ++reunionLine;prepared=false;ticks=0;
    }
    // LS 202 resta un punto de X y escala por cada cesión del guion.
    static constexpr int boatCycles=91;
    void newsStep(ScriptRandom& draw){
        if(newsBeat==NewsBeat::Watch&&ticks==ScriptClock::cycles(1))player.facing=Left;
        if(!pages.empty())return;
        switch(newsBeat){
        case NewsBeat::Noise:
            player.walk(scene.map,{100,121});lookout.walk(scene.map,{60,121});
            newsBeat=NewsBeat::Approach;return;
        case NewsBeat::Approach:
            if(!player.path.empty())return;
            say("confused",true);newsBeat=NewsBeat::Confused;return;
        case NewsBeat::Confused:
            if(!lookout.path.empty())return;
            say("watch");say("kidnapped");ticks=0;newsBeat=NewsBeat::Watch;return;
        case NewsBeat::Watch:
            player.walk(scene.map,{90,121});say("who",true);newsBeat=NewsBeat::Who;return;
        case NewsBeat::Who:
            say("ship");if(fromWater)say("alone");newsBeat=NewsBeat::Ship;return;
        case NewsBeat::Ship:
            if(lookout.facing!=Back){lookout.facing=Back;ticks=0;return;}
            if(ticks<ScriptClock::cycles(1))return;
            say("gone");newsBeat=NewsBeat::Gone;return;
        case NewsBeat::Gone:
            lookout.facing=Right;phase=Ask;wait.open(draw);return;
        }
    }
    const Hotspot* hit(Point p)const{
        auto obj=sea::scene.find(p);
        return obj&&obj->id==950&&!armed?nullptr:obj;
    }
    int speechObject=0;
    Verb speechVerb=Verb::Walk;
    void waterReply(int id,Verb verb){
        speechObject=id;
        speechVerb=verb;
        pages.clear();
        if(!id)say("air",true);
        else if(id==585&&verb==Verb::Walk)say("tied",true);
        else if((id==586||id>=944)&&verb==Verb::Look)
            say(("look"+std::to_string(id)).c_str(),true);
        else if(id>=944)refusal(pages,"reach");
        else refusal(pages,verb);
    }
    void replyInWater(){
        waterReply(std::exchange(diveObject,0),diveVerb);
        if(!pages.empty())passers.playerSpoke();
    }
    void click(Point p,bool secondary,Actions& actions){
        if(phase==Drowned){
            if(!Air::panel(ticks))return;
            int pressed=lastHit(p);
            lastChoice=std::max(0,pressed);
            choiceTicks=pressed<0?0:ScriptClock::delay(60);
            return;
        }
        if(phase!=Tied&&!pages.empty()){pages.advance();checkMusic();return;}
        if(phase==Pier){
            if(p.y>143)return;
            if(p.x<16||p.x>=304){phase=Exit;exitX=p.x<16?308:566;player.path={{p.x<16?-25:345,121}};}
            else player.path={{p.x,121}};
            return;
        }
        if(phase!=Tied)return;
        int button=Actions::hit(p);
        if(button>=0){sourceObject=0;actions.selected=verbs[button].verb;return;}
        if(p.y>=144)return;
        auto obj=hit(p);
        auto verb=actions.selected;
        // LS 204 usa getActorX para el objeto. Con la zona 0 cerrada
        // su punto de acceso se proyecta en la única franja transitable.
        if(obj)ropeTarget=std::clamp(obj->approach.x,74,184);
        else if(verb==Verb::Walk)ropeTarget=p.x;
        if(secondary&&obj){sourceObject=0;verb=obj->id==586?Verb::Take:obj->id==585?Verb::Walk:Verb::Look;}
        if(!obj&&verb!=Verb::Walk)return;
        // SC 8. Solo el ídolo tiene la clase 130 («con»).
        if(obj&&!sourceObject&&(verb==Verb::Give||(verb==Verb::Use&&obj->id==586))){
            sourceObject=obj->id;
            return;
        }
        if(sourceObject&&obj&&obj->id==sourceObject)return;
        actions.selected=Verb::Walk;
        if(sourceObject){
            for(const auto& item:sea::scene.objects)if(item.id==sourceObject)obj=&item;
            sourceObject=0;
        }
        diveVerb=verb;
        diveObject=obj?obj->id:0;
        takingIdol=diveObject==586&&verb==Verb::Take;
        Point goal{obj?std::clamp(obj->approach.x,74,184):std::clamp(p.x,74,184),128};
        // SC 2, 026B. Usar dos objetos sin dueño termina sin desplazamiento.
        if(diveObject==586&&verb==Verb::Use)goal=player.pos;
        diveWait=0;
        if(goal==player.pos){
            player.path.clear();
            if(diveObject)diveWait=ScriptClock::cycles(1);
        }else swimTo(goal);
    }
    void step(tavern::Memory& memory,ScriptRandom& random){
        const bool wasSilent=pages.empty();
        if(underwater()){
            fauna.step(random);
            // LS 203 puede cancelar LS 209 en su último ciclo o decidir
            // la vuelta de LS 210 antes del primer paso de los paseantes.
            if(phase==Tied&&takingIdol&&diveWait==1)passers.interrupt();
            else passers.step(random,!pages.empty());
            if(fauna.frame%ScriptClock::cycles(1)==0)updateMargin();
            if(!passers.words.empty())pages.clear();
        }
        if(choiceTicks&&!--choiceTicks)lastChoice=0;
        // LS 203 espera la llegada y la última frase antes de contar las pausas.
        if(phase==Ladder&&!pages.empty())ticks=0;
        else ++ticks;
        if(phase==Approach){approachSheriff(random);return;}
        if(phase==Excuse||phase==Ask)wait.step(random);
        if(underwater()){
            // LS 205 detiene al actor antes de B81C durante el último ciclo.
            if(phase!=Tied||air+1<Air::expired)
                diveWalk.stepScaled(player,[]{return 255;},true,{4,2},[]{return 0;});
        }
        else if(phase>=Reunion&&phase<=Oath)walkPlayer.step(player);
        else player.step(phase>=Emerge?8:4,2);
        if(phase==Farewell)walkGuard.step(sheriff);
        else sheriff.step();
        if(phase==Reunion)walkLady.step(lady);
        if(phase>=Sailing&&phase<=Oath)walkGuard.step(lookout);
        pages.step();
        checkMusic();
        if(phase==Tied){
            // La marcha sigue a las ranuras. SC 2 reanuda WaitForActor
            // en el turno siguiente, aún antes de que venza LS 205.
            if(diveObject&&player.path.empty()){
                if(!diveWait)diveWait=ScriptClock::cycles(1);
                else if(!--diveWait){
                    if(takingIdol){
                        takingIdol=false;diveObject=0;
                        phase=Lift;ticks=player.tick=0;player.facing=Front;return;
                    }
                    replyInWater();
                }
            }
            ++air;
            // LS 205 reemplaza incluso una descripción de objeto en curso.
            if(air==Air::warning)waterReply(0,Verb::Walk);
            // LS 205 y A2CC lanzan las acciones 4 y 5 al comenzar y terminar
            // el aviso. Ambas reinician las tres capas de la cabeza y el aire.
            if(wasSilent!=pages.empty()||air==Air::warning)player.tick=0;
            if(air>=Air::expired){pages.clear();phase=Drowned;takingIdol=false;diveObject=sourceObject=0;player.path.clear();ticks=0;}
            return;
        }
        if(phase==Reunion){reunionStep(random);return;}
        if(phase==News){newsStep(random);return;}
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
        case Door:case Guard:next(random);break;
        case Oath:oathStep(random);break;
        case Threat:threatStep(random);break;
        case Throw:
            if(ticks==ScriptClock::cycles(4)){player.pose=6;player.tick=0;}
            if(ticks>=ScriptClock::cycles(4+25))next(random);
            break;
        case Farewell:
            if(sheriff.pos.x==345)next(random);
            else if(sheriff.path.empty()){
                sheriff.walk(scene.map,{345,121});sheriff.tick=0;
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
            if(ticks>=ScriptClock::cycles(boatCycles+3)&&player.path.empty()){
                phase=News;newsBeat=NewsBeat::Noise;player.facing=Front;say("noise",true);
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
    void resetMargin(){
        margin={};
        updateMargin();
    }
    void updateMargin(){
        margin.begin();
        waterOrder().each([&](int actor){
            if(actor<3||actor>7)return;
            if(actor==6||actor==7){
                auto& w=actor==6?passers.a:passers.b;
                auto colors=passerPalette(w.actor,w.variant,w.shirt,w.trousers,w.hair);
                margin.costume(w.actor,w.actor.costume,w.variant*5,colors.data(),1);
            }else fauna.fishCells(actor,[&](auto atlas,auto cell,Point origin,bool flip){
                margin.cell(atlas,cell,origin,flip,0);
            });
            margin.actor(actor);
        });
        margin.end();
    }
    void drawWater(Screen& screen,bool speaking)const{
        fauna.surface(screen);
        waterOrder().each([&](int actor){
            if(actor==6)passers.a.draw(screen);
            else if(actor==7)passers.b.draw(screen);
            // EN 42 asigna clase 149 a la cuerda. El ídolo cubre el nudo.
            else if(actor==11)rope().render(screen,0,255,1);
            else if(actor!=1)fauna.drawActor(screen,actor);
            else{
                auto diver=player;
                // Las capas 10 a 12 del traje 38 avanzan al ritmo de los guiones.
                diver.tick=5*(player.tick/ScriptClock::cycles(1));
                if(phase==Lift){diver.pose=8;diver.tick=5*(ticks/3);}
                if(phase==Climb){
                    // LS 200 usa los desplazamientos del traje 35 sin sonido de pasos.
                    diver.pose=6;
                    shore::Pole{}.climbFrame(diver,ticks/3);
                    diver.render(screen,0,255,false,false,&shore::ladder);
                }else Air::draw(screen,diver,air,ticks,speaking);
            }
        });
        margin.draw(screen);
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
            if(phase==Tied){
                auto panel=actions;
                if(sourceObject){
                    for(const auto& obj:sea::scene.objects)if(obj.id==sourceObject)panel.firstItem=obj.name;
                    panel.sourceObject=sourceObject;
                    panel.link=actions.selected==Verb::Give?U"a":U"con";
                }
                panel.draw(screen,hit(actions.cursor));
            }
            if(phase==Drowned&&Air::panel(ticks)){
                int hover=lastHit(actions.cursor);
                for(int i=0;i<6;++i)
                    screen.label(lines.at(lastVerbs[i]).front(),lastOrigin(i),hover==i?14:lastChoice==i?11:2);
                const auto& title=lines.at(lastVerbs[lastChoice]).front();
                screen.label(title,{(320-screen.textWidth(title))/2,144},11);
                if(lastChoice==5&&choiceTicks)screen.fixedSpeech(lines.at("phone").front(),160,70,15);
            }
        }else if(phase==Emerge){
            Actor swimmer{emerging,player.pos,Left,{},5*(ticks/3),6};
            swimmer.render(screen,0,255,false);
        }else{
            if(phase==Sailing&&ticks<ScriptClock::cycles(boatCycles+1)){
                int cycle=ticks/ScriptClock::cycles(1);
                Actor boat{ghostShip,{75-cycle,58},Front,{},ticks,6};
                boat.render(screen,0,255-std::max(0,cycle-1),false);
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
        if(speaking)screen.actorSpeech(pages.current().text,pos,color);
    }
};
}
