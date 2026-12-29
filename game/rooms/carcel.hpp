#pragma once
#include "engine/core/random.hpp"
#include "game/rooms/tienda.hpp"
#include "game/puzzles/grog.hpp"
#include "engine/animation/room_walk.hpp"
#include "engine/inventory/actions.hpp"

namespace lookout::jail {
struct Prison {
    bool fresh=false,met=false,named=false,asked=false,ate=false;
    bool explainedCrime=false,explainedFlowers=false,explainedPlot=false;
    bool toldEverything=false; // Bit 487. Una respuesta abreviada en la visita siguiente.
    bool exchanged=false,file=false,idol=false;
    grog::Mugs mugs;
    int pact=0; // 0 sin noticias, 1 nota leída, 2 promesa de embarcar
    bool hasLetter=false;
    enum class Escape {
        None, Rat, Approach, Hatch, Raise, Drink, Tip, Rust, Melt, Recover, Return, Recall,
        Open, Cross, Free, WalkOut, Thanks, Taunt, Laugh, Leave, Chase, Deal, WaitReturn,
        Name, Offer, Recruit, Think, StepBack, Hesitate, Turn, Distract, Trick, Run, Realize, Clever, LastTurn
    };
    Escape escape=Escape::None;
    bool offeredMug=false;
    static constexpr int frozenLine=12;
    void line(const std::string& key,bool player=false){
        // LS 202 suspende SC 156 después de anunciar el secuestro. Las
        // últimas frases de la fuga siguen en pantalla tras salir del pasillo.
        bool frozen=key=="what"||key=="note"||key=="kidnapped"||key=="anger"||key=="door"||
                    key=="return"||key=="clever"||key=="sarcasm"||key=="lawyer";
        for(auto& text:grog::lines.at(key))
            pages.say(player?Voice::Player:Voice::Other,text,0,0,frozen?frozenLine:0);
    }
    // LS 204–206. El repelente detiene el paseo solo durante la visita actual.
    bool repelled=false,turnPending=false;
    int waitRat=0;
    unsigned randomState=310204;
    // SC 1 fija seis unidades a 60 Hz por ciclo de guion.
    static constexpr int cycle=ScriptClock::cycles(1),hissStart=5*cycle,hissEnd=hissStart+15*cycle;
    static constexpr int wait60=ScriptClock::delay(60);
    WalkCycle heroWalk,otisWalk,ratWalk;
    RoomWalk sheriffWalk,otisExit,ratExit;
    static void turn(Actor& actor,WalkCycle& motion,Direction facing){
        // 244, 245 y 246 programan un giro. La frase puede comenzar en ese mismo ciclo.
        actor.path.clear();
        if(actor.facing==facing)motion={};
        else motion.redirect(actor,facing,true);
    }
    static void walk(Actor& actor,WalkCycle& motion){
        if(!actor.path.empty()&&(motion.turnTicks||(motion.phase&&actor.path.front()!=motion.leg.to)))
            motion.redirect(actor,-1,false);
        if(motion.turnTicks)motion.stepTo(actor,[]{return 255;},{8,2},[]{return 0;});
        else motion.step(actor);
    }
    int lightTick=0;
    ScriptRandom lightRandom;
    std::array<int,3> lights{};
    Prison(){startLights();}
    void startLights(){
        lightRandom={};lightTick=0;
        for(auto& light:lights)light=lightRandom(3);
    }
    void advanceLights(){
        if(++lightTick<cycle)return;
        lightTick=0;
        for(auto& light:lights){
            int next;
            do next=lightRandom(3);while(next==light);
            light=next;
        }
    }
    void writeLights(std::ostream& out)const{
        out<<" @TORCHES "<<lightTick;
        for(int frame:lights)out<<' '<<frame;
        out<<' '<<lightRandom.first<<' '<<lightRandom.second;
    }
    bool readLights(std::istream& in){
        if(!(in>>lightTick)||lightTick<0||lightTick>=cycle)return false;
        for(int& frame:lights)if(!(in>>frame)||frame<0||frame>2)return false;
        std::int64_t first,second;
        auto valid=[](std::int64_t word){return word>0&&word<=UINT32_MAX&&(word&0x7fffffff);};
        if(!(in>>first>>second)||!valid(first)||!valid(second))return false;
        lightRandom={std::uint32_t(first),std::uint32_t(second)};
        return true;
    }
    int randomBelow(int count){
        return isla::drawSeeded(randomState,count);
    }
    void resetRat(bool sprayed=false){
        repelled=sprayed;waitRat=0;turnPending=false;
        neighbour.pos={126,112};neighbour.path.clear();neighbour.facing=Left;
        neighbour.pose=neighbour.tick=0;
        neighbour.walkFrame=-1;
        ratWalk={};ratExit={};
    }
    Point ratSpeed()const{return {repelled?10:8,2};}
    void sendRat(Point to){
        neighbour.path.clear();
        neighbour.tick=0;neighbour.walkFrame=-1;
        ratWalk={};
        if(neighbour.pos!=to)neighbour.path.push_back(to);
    }
    void stepRat(){
        ratWalk.stepScaled(neighbour,[]{return 255;},true,ratSpeed(),[]{return 0;});
    }
    void repel(){
        if(repelled||mugs.ratFree){say("enoughSpray",true);return;}
        repelled=true;
        sendRat({126,112});
    }
    void patrol(){
        if(mugs.ratFree)return;
        stepRat();
        if(repelled||!neighbour.path.empty())return;
        if(waitRat&&--waitRat)return;
        if(turnPending)neighbour.facing=randomBelow(2)?Left:Right;
        else{
            constexpr int columns[]={126,150,166};
            sendRat({columns[randomBelow(3)],112});
        }
        turnPending=!turnPending;
        waitRat=ScriptClock::delay(25+randomBelow(126));
    }
    enum class Flight { Approach, Face, Raise, Hatch, Pour, Hiss, Melt, Out, Turn, Look, Run, Reaction, Gone };
    Flight flight=Flight::Gone;
    int elapsed=0,raiseAge=0;
    bool pouring()const{
        if(escape==Escape::Rat)return (flight==Flight::Face&&elapsed>=ScriptClock::delay(18))||
            (flight>=Flight::Raise&&flight<=Flight::Melt);
        return escape>=Escape::Hatch&&escape<=(offeredMug?Escape::Melt:Escape::Cross);
    }
    Actor pourActor(Point feet)const{
        // El traje 47 ya mira a la izquierda. Su segunda capa termina al corroer el cierre.
        bool rat=escape==Escape::Rat;
        int pose=rat?(flight==Flight::Face?3:flight<Flight::Pour?6:7):
                     escape==Escape::Hatch?3:escape<Escape::Rust?6:7;
        // La última celda de líquido sigue dibujada durante el ciclo de stopSound.
        int tick=elapsed/cycle;
        if(rat&&flight==Flight::Face)tick=0;
        if(rat&&pose==6)tick=raiseAge/cycle;
        if(!rat&&escape>=Escape::Drink&&escape<=Escape::Tip)tick=3;
        if(!rat&&escape==Escape::Melt)tick+=hissEnd/cycle;
        if(!rat&&escape>Escape::Melt)tick=21;
        return {pourCostume,feet,Left,{},tick*5,pose};
    }
    void drawPour(Screen& screen,const Actor& hero,int scale)const{
        auto pouring=pourActor(hero.pos);
        for(int frame:pouring.sampleLayers(pourCostume))
            if(frame>=0)screen.draw(pourCostume.atlas,pourCostume.cells.at(frame),hero.pos,false,scale,0,0);
    }
    // SC 67, 0308–04C5. SC 26 vuelve a cerrar la celda tras cruzar el umbral.
    void advanceRat(Actor& hero,audio::Effects& effects){
        using enum Flight;
        ++elapsed;
        walk(prisoner,otisWalk);
        if(heroWalk.turnTicks)walk(hero,heroWalk);
        if(flight>=Turn&&flight<=Run)ratExit.step(neighbour,scene);
        else if(flight<Turn)stepRat();
        if(flight==Raise||flight==Hatch)++raiseAge;
        switch(flight){
        case Approach:
            if(hero.pos!=Point{194,120}){
                if(hero.path.empty())hero.path={{194,120}};
                walk(hero,heroWalk);
                if(!hero.path.empty())break;
            }
            turn(hero,heroWalk,Left);elapsed=0;flight=Face;break;
        case Face:
            if(elapsed<ScriptClock::delay(18)+cycle)break;
            flight=Raise;elapsed=raiseAge=0;break;
        case Raise:
            // En 0337 y 033F las dos marchas empiezan juntas. Solo se espera a Otis.
            if(elapsed<cycle)break;
            if(elapsed==cycle){
                sendRat({126,112});
                prisoner.path.clear();
                if(!mugs.otisFree&&prisoner.pos!=Point{54,125})prisoner.path={{54,125}};
            }
            if(!prisoner.path.empty())break;
            turn(prisoner,otisWalk,Right);flight=Hatch;elapsed=0;break;
        case Hatch:
            if(elapsed<4*cycle)break;
            mugs.finishPour();flight=Pour;elapsed=0;break;
        case Pour:
            if(elapsed==hissStart){effects.play(sounds::effect0047);flight=Hiss;}
            break;
        case Hiss:
            if(elapsed==hissEnd){effects.stop(sounds::effect0047);flight=Melt;}
            break;
        case Melt:
            if(elapsed<hissEnd+wait60)break;
            effects.play(sounds::effect0002);flight=Out;
            sendRat({173,125});break;
        case Out:
            if(!neighbour.path.empty())break;
            turn(hero,heroWalk,Front);neighbour.facing=Right;
            // 03BC–03C3. Al quitar la clase 21, putActor vuelve a usar la escala de sala.
            ratExit.reset(neighbour,scene);ratExit.speed=ratSpeed();
            effects.play(sounds::effect0003);flight=Turn;elapsed=0;break;
        case Turn:
            if(elapsed==wait60){ratExit.go(neighbour,scene,neighbour.pos,Left);flight=Look;}
            break;
        case Look:
            if(elapsed==2*wait60){ratExit.go(neighbour,scene,approach413,Right);flight=Run;}
            break;
        case Run:
            if(ratExit.moving(neighbour))break;
            if(mugs.otisFree){flight=Gone;escape=Escape::None;break;}
            flight=Reaction;elapsed=0;break;
        case Reaction:
            if(elapsed<3*cycle)break;
            line("sarcasm");line("lawyer");flight=Gone;escape=Escape::None;break;
        case Gone:break;
        }
    }
    void pour(int mug,int target,Verb verb){
        if(target==418&&verb==Verb::Give)offeredMug=true;
        using enum grog::Result;
        switch(mugs.beginUnlock(mug,target)){
        case EmptyMug:line("empty",true);break;
        case Ruined:line("ruined",true);break;
        case FreedOtis:
            stage(Escape::Approach);
            prisoner.path={{54,125}};break;
        case FreedRat:
            escape=Escape::Rat;
            flight=Flight::Approach;elapsed=0;neighbour.path.clear();break;
        default:break;
        }
    }
    // SC 67 y LS 208. Los delay del juego usan 60 unidades/segundo.
    // El vertido y el sonido cuentan las cesiones en ciclos completos.
    void stage(Escape next){escape=next;elapsed=0;}
    void advanceEscape(Actor& hero,audio::Effects& effects){
        using enum Escape;
        ++elapsed;
        walk(hero,heroWalk);
        if(escape==Chase||escape==Run)otisExit.step(prisoner,scene);
        else walk(prisoner,otisWalk);
        bool waiting=!pages.empty();
        switch(escape){
        case Approach:
            if(hero.pos!=Point{98,127}){
                if(hero.path.empty())hero.path={{98,127}};
                break;
            }
            hero.facing=Left;
            if(prisoner.path.empty()){turn(prisoner,otisWalk,Right);stage(Hatch);}
            break;
        case Hatch:
            if(elapsed==cycle+2*ScriptClock::delay(18))stage(Raise);
            break;
        case Raise:
            if(elapsed==3*cycle){line("drink");stage(Drink);}
            break;
        case Drink:
            if(!waiting)stage(Tip);
            break;
        case Tip:
            if(elapsed<ScriptClock::delay(12))break;
            mugs.finishPour();
            line("darn");prisoner.path={{15,118}};stage(Rust);break;
        case Rust:
            if(elapsed==hissStart)effects.play(sounds::effect0047);
            if(elapsed==hissEnd){effects.stop(sounds::effect0047);stage(Melt);}
            break;
        case Melt:
            if(elapsed<ScriptClock::delay(offeredMug?30:120))break;
            if(offeredMug)line("oops",true);
            stage(Recover);break;
        case Recover:
            if(!waiting){prisoner.path={{54,125}};stage(Return);}
            break;
        case Return:
            if(prisoner.path.empty()){turn(prisoner,otisWalk,Right);line("usedTo");stage(Recall);}
            break;
        case Recall:
            if(!waiting){effects.play(sounds::effect0002);stage(Open);}
            break;
        case Open:
            if(elapsed==cycle){prisoner.path={{72,136}};stage(Cross);}
            break;
        case Cross:
            if(!prisoner.path.empty())break;
            hero.facing=Front;line("free");effects.play(sounds::effect0003);stage(Free);break;
        case Free:
            if(!waiting){prisoner.path={{150,136}};stage(WalkOut);}
            break;
        case WalkOut:
            if(elapsed==6*cycle)turn(hero,heroWalk,Right);
            if(prisoner.path.empty()){turn(prisoner,otisWalk,Left);line("thanks");stage(Thanks);}
            break;
        case Thanks:
            if(waiting)break;
            if(pact==2){prisoner.path={{200,136}};stage(Taunt);}
            else{
                if(!named&&!introducedBySheriff)line("name");
                stage(Name);
            }
            break;
        case Taunt:
            if(prisoner.path.empty()){turn(prisoner,otisWalk,Left);line("fool");stage(Laugh);}
            break;
        case Laugh:
            if(!waiting){turn(prisoner,otisWalk,Front);line("laugh");stage(Leave);}
            break;
        case Leave:
            if(waiting)break;
            otisExit.go(prisoner,scene,approach413,Right);
            hero.path={{hero.pos.x+30,127}};stage(Chase);break;
        case Chase:
            if(elapsed==cycle)line("but",true);
            if(!prisoner.path.empty()||!hero.path.empty()||!pages.empty())break;
            line("deal",true);stage(Deal);break;
        case Deal:
            if(!waiting)stage(WaitReturn);
            break;
        case WaitReturn:
            if(elapsed==wait60){turn(hero,heroWalk,Front);line("return",true);stage(None);}
            break;
        case Name:
            if(!waiting){line("offer");stage(Offer);}
            break;
        case Offer:
            if(elapsed==5*cycle)hero.path={{prisoner.pos.x-25,prisoner.pos.y}};
            if(elapsed<=5*cycle||!hero.path.empty()||waiting)break;
            line("crew",true);line("captive",true);stage(Recruit);break;
        case Recruit:
            if(!waiting)stage(Think);
            break;
        case Think:
            if(elapsed==wait60){line("see");stage(StepBack);}
            break;
        case StepBack:
            if(!waiting){prisoner.path={{hero.pos.x+45,hero.pos.y}};stage(Hesitate);}
            break;
        case Hesitate:
            if(prisoner.path.empty()){line("well");stage(Turn);}
            break;
        case Turn:
            if(!waiting){turn(prisoner,otisWalk,Left);stage(Distract);}
            break;
        case Distract:
            if(elapsed==2*cycle){line("pirate");line("distraction");stage(Trick);}
            break;
        case Trick:
            if(!waiting){turn(hero,heroWalk,Left);otisExit.go(prisoner,scene,approach413,Right);stage(Run);}
            break;
        case Run:
            if(prisoner.path.empty()){turn(hero,heroWalk,Right);stage(Realize);}
            break;
        case Realize:
            if(elapsed==wait60)turn(hero,heroWalk,Front);
            if(elapsed==wait60+cycle){line("trick",true);stage(Clever);}
            break;
        case Clever:
            if(!waiting){turn(hero,heroWalk,Right);stage(LastTurn);}
            break;
        case LastTurn:
            if(elapsed==cycle){line("clever",true);stage(None);}
            break;
        default:break;
        }
    }
    Dialogue pages;
    bool conversation=false,meal=false;
    enum class Inquiry { None, Innocence, Accusation };
    Inquiry inquiry=Inquiry::None;
    Actor prisoner{otis,{21,122},Left,{}};
    Actor neighbour{cellmate,{126,112},Left,{}};
    bool active()const{return escape!=Escape::None||conversation||!pages.empty();}
    const Hotspot* hit(Point p)const{
        for(int id:{418,416,417,413,414,415,925})
            for(auto& obj:scene.objects)if(obj.id==id&&obj.contains(p)){
                if(mugs.otisFree&&id==418)continue;
                if(id==418&&named){
                    static const Hotspot known=[](Hotspot h){h.name=lines.at("name").front();return h;}(obj);
                    return &known;
                }
                return &obj;
            }
        return nullptr;
    }
    void say(const std::string& key,bool player=false){
        // OC 418 y la primera intervención de LS 202. La espera del menú
        // y la respuesta elegida después de entregar la menta quedan libres.
        bool frozen=key=="victim"||key=="breath"||key=="disgust"||key=="rats"||
                    key=="fresh"||key=="rescue"||key=="thanks"||key=="promised"||key=="gift";
        for(auto& t:lines.at(key))pages.say(player?Voice::Player:Voice::Other,t,0,0,frozen?frozenLine:0);
    }
    // LS 202 y 209. La primera pregunta consume el tema aun si se pide un abogado.
    enum class Visit { None, Questions, Story, Enter, Interrupt, Approach, Answer, Retort,
                       Reply, Withdraw, Warning, Exit, Return, End };
    Visit visit=Visit::None;
    bool freezesScripts()const{
        // SC 67, 022F–0238. El final de la escena y la siguiente entrada
        // en secuencia se ejecutan sin ceder un ciclo a la ranura 2.
        if(escape!=Escape::None)return true;
        // La pregunta de LS 209 acaba antes del menú de cuatro respuestas.
        return !pages.empty()&&(visit==Visit::Answer||pages.current().cue==frozenLine);
    }
    // putActor proyecta (289,116) sobre el segmento de entrada antes de dibujar.
    Actor sheriff{estate::foyer::sheriff,walkTarget(scene.map,{289,116}).point,Left,{}};
    bool introducedBySheriff=false,askedSheriff=false,knownSheriff=false,hasRemover=false;
    int pause=0;
    bool visible()const{return visit>=Visit::Enter&&visit<=Visit::Exit;}
    const Area& sheriffArea()const{return scene.map.areas.at(sheriffWalk.area(sheriff,scene));}
    bool speaking()const{return !pages.empty()&&pages.current().cue==9;}
    Point speakerPosition(const Actor& hero)const{
        return pages.current().voice==Voice::Player?hero.pos:speaking()?sheriff.pos:prisoner.pos;
    }
    void fester(const std::string& key){
        for(auto& text:lines.at(key))pages.say(Voice::Other,text,0,0,9);
    }
    void story(){
        say("wicked");say("oldSheriff");visit=Visit::Story;
    }
    void answer(const std::string& key){
        if(key=="smellsOtis"){
            prisoner.path={{45,125}};visit=Visit::Retort;return;
        }
        fester(key=="innocentOtis"?"judge":key=="privateOtis"?"privacy":"law");
        if(key!="lateOtis")say("pardon",true);
        fester("illegal");visit=Visit::Reply;
    }
    void advanceVisit(Actor& hero,bool& metSheriff){
        using enum Visit;
        if(pause&&--pause)return;
        sheriffWalk.step(sheriff,scene);
        if(visit>=Approach&&visit<=Return)walk(prisoner,otisWalk);
        if(!pages.empty()||!sheriff.path.empty())return;
        switch(visit){
        case Story:
            introducedBySheriff=metSheriff=true;
            // LS 202 conserva las zonas del corredor y la tabla SA del actor 9.
            say("suspicious");pause=3*cycle;sheriffWalk.go(sheriff,scene,{262,120});visit=Enter;break;
        case Enter:
            sheriff.facing=Left;hero.facing=Right;
            fester("enoughOtis");say("surprised");visit=Interrupt;break;
        case Interrupt:
            prisoner.path={{15,118}};sheriffWalk.go(sheriff,scene,{hero.pos.x+50,hero.pos.y});
            visit=Approach;break;
        case Approach:
            fester("vagrant");visit=Answer;break;
        case Retort:
            if(!prisoner.path.empty())break;
            say("sarcastic");fester("citizens");say("pardon",true);fester("illegal");visit=Reply;break;
        case Reply:
            sheriffWalk.go(sheriff,scene,{262,120});visit=Withdraw;break;
        case Withdraw:
            sheriff.facing=Left;pause=2*cycle;visit=Warning;break;
        case Warning:
            fester("watching");visit=Exit;break;
        case Exit:
            if(sheriff.pos!=approach413){sheriffWalk.go(sheriff,scene,approach413,Right);break;}
            prisoner.path={{54,125}};visit=Return;break;
        case Return:
            if(!prisoner.path.empty())break;
            prisoner.facing=Right;pause=4*cycle;visit=End;break;
        case End:
            say("foolOtis");say("troubleOtis");conversation=false;visit=None;break;
        default:break;
        }
    }
    // LS 202, 00A0–0150. Se vuelve aquí después de cada tema cerrado.
    void resumeTopics(bool entered){
        if(!hasLetter&&(exchanged||!hasRemover||asked)&&(hasRemover||askedSheriff)&&named){
            if(ate&&explainedFlowers&&explainedPlot){
                say(toldEverything?"alreadyTold":"noMore");
                toldEverything=true;conversation=false;
                return;
            }
            if(entered)say("again");
        }
        toldEverything=false;
    }
    void begin(){
        conversation=true;
        if(!met){met=true;say("rescue");return;}
        if(pact==2){
            // 0098 → 17F8. Solo una nueva visita después de la promesa.
            conversation=false;
            say("needLawyer");
            pages.say(Voice::Other,lines.at("dissolveLock").front(),0,0,11);
            say("enoughTalk");
            return;
        }
        resumeTopics(true);
    }
    std::vector<std::string> options(bool spray)const{
        if(!conversation||!pages.empty())return {};
        if(visit==Visit::Questions)return {"festerWhat","festerWhy","festerJail","festerBye"};
        if(visit==Visit::Answer)return {"innocentOtis","smellsOtis","privateOtis","lateOtis"};
        if(visit!=Visit::None)return {};
        if(meal)return {"gross","roast"};
        if(inquiry==Inquiry::Innocence)return {"whyJail","doubt"};
        if(inquiry==Inquiry::Accusation){
            std::vector<std::string> topics{explainedFlowers?"repeatFlowers":"whichFlowers"};
            if(!explainedPlot)topics.push_back("whoFramed");
            topics.push_back(ate?"repeatFood":"prisonFood");
            return topics;
        }
        std::vector<std::string> out;
        if(!named)out.push_back("who");
        // LS 202, 01A0–030D. Tras la presentación se ofrece un tema pendiente cada vez.
        if(named&&!explainedCrime)out.push_back("crime");
        else if(!ate)out.push_back("food");
        else if(named&&!explainedFlowers)out.push_back("recallFlowers");
        else if(named&&!explainedPlot)out.push_back("suspect");
        if(!hasRemover&&!askedSheriff)out.push_back(knownSheriff?"mockSheriff":"askSheriff");
        if(hasLetter&&pact<2)out.push_back(pact?"enlist":"news");
        else if(!hasLetter&&!asked&&!exchanged)out.push_back(spray?"askFile":"help");
        out.push_back("leave");
        return out;
    }
    void select(int n,bool spray){
        auto list=options(spray);
        if(n<0||n>=int(list.size()))return;
        auto key=list[n];
        if(key=="news"){
            pact=1;line(key,true);line("what");line("note",true);line("kidnapped");line("anger");line("door");return;
        }
        if(key=="enlist"){pact=2;line(key,true);line("yes");line("until");conversation=false;return;}
        say(key,true);
        if(key=="askSheriff"||key=="mockSheriff"){
            askedSheriff=true;
            if(knownSheriff){say("dryReply");story();}
            else{say("warningFester");visit=Visit::Questions;}
            return;
        }
        if(visit==Visit::Questions){
            if(key=="festerBye"){say("cheapLawyer");visit=Visit::None;conversation=false;return;}
            if(key=="festerJail")say("denyFester");
            story();return;
        }
        if(visit==Visit::Answer){answer(key);return;}
        inquiry=Inquiry::None;
        if(key=="who"){named=true;ate=false;say("introduction");say("innocent");inquiry=Inquiry::Innocence;}
        if(key=="doubt")say("tooLong");
        if(key=="whyJail"||key=="crime"){
            explainedCrime=true;say(key=="whyJail"?"framed":"denyCrime");inquiry=Inquiry::Accusation;
        }
        if(key=="whichFlowers"||key=="repeatFlowers"||key=="recallFlowers"){
            explainedFlowers=true;
            if(key=="recallFlowers")say("becauseFlowers");
            say("flowerName");
        }
        if(key=="whoFramed"||key=="suspect"){explainedPlot=true;say("conspiracy");}
        if(key=="askFile"){asked=true;say("noFile");say("deal");conversation=false;return;}
        if(key=="help"){asked=true;say("free");say("vermin");say("trade");}
        if(key=="food"||key=="prisonFood"||key=="repeatFood"){
            ate=meal=true;say("menu");if(!exchanged)say("aunt");say("leftovers");
        }
        if(key=="gross"||key=="roast"){meal=false;say(key=="gross"?"asked":"tail");}
        if(key=="leave"){say("grateful");conversation=false;return;}
        if(!meal&&inquiry==Inquiry::None)resumeTopics(false);
    }
    void skip(){
        // El override de LS 208 empieza tras la presentación. SC 67 no lo instala.
        if(escape>=Escape::Offer&&escape<=Escape::LastTurn){
            prisoner.path.clear();pages.clear();stage(Escape::None);return;
        }
        if(!pages.empty())pages.clear();
        else if(visit==Visit::None){conversation=meal=false;inquiry=Inquiry::None;}
    }
    void interact(Verb verb,int item,store::Shop& shop){
        if(verb==Verb::Look){say("nervous",true);return;}
        if(verb==Verb::Give||verb==Verb::Use){
            // LS 203, 00BF. Otis acepta otro caramelo sin quedarse el paquete.
            if(item==409&&shop.mintBought){
                fresh=true;say("fresh");begin();
            }else if(item==889&&fresh&&!exchanged){
                exchanged=true;say("thanks");say(asked?"promised":"gift");
            }else if(item==893)say(file?"needFile":"hate",file);
            else {say("freedom");if(!fresh)say("mintHint");else if(asked&&!exchanged)say("ratHint");}
            if(!shop.mintUnlocked)say("smell",true);
        }else if(fresh)begin();
        else if(shop.mintUnlocked)say("refuse",true);
        else {say("victim");say("breath",true);say("disgust",true);say("rats");}
        shop.mintUnlocked=true;
    }
    void step(Actor& hero,bool& metSheriff,audio::Effects& effects){
        // LS 207 elige otra imagen en cada uno de los tres grupos de llamas.
        advanceLights();
        if(!pages.empty()){
            int center=std::clamp(speakerPosition(hero).x,80,240);
            pages.wrapCurrent(prologue::smallFont,Screen::fixedSpeechWidth(center));
        }
        pages.step();
        if(escape==Escape::Rat){advanceRat(hero,effects);return;}
        patrol();
        if(escape!=Escape::None){
            advanceEscape(hero,effects);return;
        }
        if(heroWalk.turnTicks){
            if(hero.path.empty())walk(hero,heroWalk);
            else heroWalk={};
        }
        if(mugs.otisFree)return;
        if(visit!=Visit::None)advanceVisit(hero,metSheriff);
        if(visit>=Visit::Approach&&visit<=Visit::Return)return;
        if(active()){
            if(prisoner.pos!=Point{54,125})prisoner.path={{54,125}};
            else {prisoner.path.clear();prisoner.facing=Right;}
        }else if(prisoner.path.empty())prisoner.path.push_back(prisoner.pos.x<50?Point{73,118}:Point{21,122});
        walk(prisoner,otisWalk);
    }
    bool ratOutside()const{
        return escape==Escape::Rat&&flight>=Flight::Out&&flight<=Flight::Run;
    }
    const Area& ratArea()const{return scene.map.areas.at(ratExit.area(neighbour,scene));}
    void drawRat(Screen& screen)const{
        bool running=!neighbour.path.empty()&&(repelled||flight==Flight::Run);
        bool inHall=flight>=Flight::Turn&&flight<=Flight::Run;
        int depth=inHall?ratArea().depth:int(flight!=Flight::Out);
        int scale=inHall?scene.actorScale(ratArea(),neighbour.pos.y):255;
        neighbour.render(screen,0,scale,depth,false,nullptr,running?6:0,0,
                          std::max(0,neighbour.walkFrame)*5);
    }
    bool outsideCell()const{
        return mugs.otisFree&&escape>=Escape::Open&&escape<Escape::Realize&&
            !(escape>=Escape::Chase&&escape<=Escape::WaitReturn&&prisoner.path.empty());
    }
    void drawFreed(Screen& screen)const{
        bool talking=!pages.empty()&&pages.current().voice==Voice::Other&&!speaking();
        // SC 67 quita la clase 21 en 01EF al cruzar la puerta. Las dos
        // despedidas se dirigen a 413 por la misma salida que el sheriff.
        if(escape==Escape::Run||escape==Escape::Chase){
            auto& area=scene.map.areas.at(otisExit.area(prisoner,scene));
            prisoner.render(screen,0,scene.actorScale(area,prisoner.pos.y),area.depth,talking);
        }else prisoner.render(screen,0,255,escape<=Escape::Cross,talking);
    }
    void draw(Screen& screen)const{
        const Bitmap flames[]={img424,img425,img426,img427,img428,img429,img430,img431,img432};
        for(int i=0;i<3;++i)screen.tile(flames[3*i+lights[i]],{96+96*i,72},0);
        if(visible()){
            auto& area=sheriffArea();
            sheriff.render(screen,0,scene.actorScale(area,sheriff.pos.y),area.depth,speaking());
        }
        bool talking=!pages.empty()&&pages.current().voice==Voice::Other&&!speaking();
        if(flight==Flight::Out){
            screen.tile(img415,{136,80},0);screen.tile(img423,{160,96},0);
        }else if(mugs.ratFree&&flight>=Flight::Melt)screen.tile(img422,{168,88},0);
        if(!mugs.ratFree||(escape==Escape::Rat&&flight<Flight::Out))drawRat(screen);
        if(mugs.otisFree){
            bool open=escape==Escape::Open||escape==Escape::Cross;
            if(open){
                screen.tile(img414,{32,72},0);
                if(escape==Escape::Cross)screen.tile(img421,{56,96},0);
            }else if(escape<=Escape::Rat||escape>=Escape::Melt)screen.tile(img420,{72,88},0);
            if(escape<=Escape::Rat||escape>=Escape::Open)return;
            if(escape<Escape::Hatch||escape>=Escape::Rust){
                prisoner.render(screen,0,255,escape<Escape::Open,talking);
                return;
            }
        }
        bool waitingForHatch=escape==Escape::Rat&&
            (flight<Flight::Hatch||(flight==Flight::Hatch&&elapsed<cycle));
        if(!active()||waitingForHatch||prisoner.pos!=Point{54,125}||(visit>=Visit::Approach&&visit<=Visit::Return)||
           (visit==Visit::End&&pause>3*cycle)){
            prisoner.render(screen,0,255,true,talking);
            return;
        }
        // LS 209, 05A4–05B5. Abre la mirilla un ciclo después de girar
        // y conserva la acción 10 durante tres ciclos antes de hablar.
        screen.tile(img419,{48,80},0);
        int pose=talking?12:13;
        int age=prisoner.tick/cycle;
        if(visit==Visit::End){pose=10;age=(3*cycle-pause)/cycle;}
        else if(escape==Escape::Hatch){pose=10;age=elapsed/cycle;}
        else if(escape==Escape::Rat){pose=10;age=flight==Flight::Hatch?elapsed/cycle-1:3;}
        else if(!pages.empty()&&pages.current().cue==11){
            int after=pages.current().initial-pages.current().duration-ScriptClock::delay(60);
            if(after>=0){pose=11;age=after/cycle;}
        }
        const auto& tracks=otis.actions.at(4*pose+Right);
        for(auto& layer:tracks){
            if(layer.frames.empty()||layer.layer<2)continue;
            int index=layer.loop?age%int(layer.frames.size()):std::min(age,int(layer.frames.size())-1);
            int frame=layer.frames[index];
            // La clase 21 de LS 201 mantiene todas las capas tras los barrotes.
            if(frame>=0)screen.draw(otis.atlas,otis.cells.at(frame),prisoner.pos,false,255,0,1);
        }
    }
    std::array<int,5> inventory(bool raided,const store::Shop& shop)const{
        return {raided?892:0,raided&&!idol?890:0,raided&&!idol?891:0,
                idol?884:exchanged?893:raided?889:0,shop.mintBought?409:0};
    }
    const std::u32string& title(int id)const{
        if(id==409)return lines.at("mint").front();
        if(id==893)return lines.at(file?"file":"cake").front();
        if(id==884)return lines.at("idol").front();
        return estate::foyer::script.at("items").at(id==892?0:id==890?1:id==891?2:3);
    }
};
}
