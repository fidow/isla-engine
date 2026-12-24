#pragma once
#include "game/cinematics/zarpar.hpp"
#include "engine/core/random.hpp"
#include "engine/animation/walk.hpp"
#include "engine/graphics/room_reveal.hpp"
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
    // LS 200 076A y 09FB. El resultado se descarta, pero avanza el estado.
    isla::ScriptRandom menuRandom;
    int menuSteps=0;
    // SC 14 conserva Local[1] hasta terminar la voz y ceder dos ciclos.
    bool choicePending=false;
    int answerDelay=0;
    void pollMenu(){
        menuRandom(2);
        menuSteps=3;
    }
    enum class Farewell { Idle, BriefLines, Leaving, Return, Manual, Receive, Gift, Approach, Shout, Exit, Warranty };
    Farewell farewell=Farewell::Idle;
    int elapsed=0;
    bool otisEntering=false;
    int turnToOtis=0;
    bool carlaEntering=false,hookEntering=false;
    int crewSteps=0,crewPause=0;
    void enterCarla(){
        if(carlaEntering)return;
        carlaEntering=true;
        master.walk(pier::scene.map,{118,121});
    }
    void enterMeathook(){
        if(hookEntering)return;
        hookEntering=true;
        sailor.walk(pier::scene.map,{93,121});
    }
    int greeting=0,presentation=0,speechX=160;
    Actor player{guybrush,{0,121},Right,{}};
    Actor dealer{shipyard::seller,{168,121},Left,{}};
    Actor prisoner{jail::otis,{345,121},Left,{}};
    Actor master{duel::carla::resident,{-25,120},Right,{}};
    Actor sailor{hook::owner,{-25,121},Right,{}};
    Actor hull{ship,{155,63},Front,{},0,6};
    Actor pennant{ship,{156,108},Left,{},0,9};
    Actor spray{effect,{155,6},Front,{},0,6};
    // LS 200 asigna la clase 150 a Stan, que camina directamente entre destinos.
    isla::WalkCycle playerWalk,dealerWalk,prisonerWalk,masterWalk,sailorWalk;
    Dialogue pages;
    Speaker voice=Speaker::Guybrush;
    int wait=0,deckLine=0,hullSteps=0;
    int debatePause=0,preparedLine=-1;
    bool started=false,splash=false,manual=false;
    bool active()const{return mode!=Mode::Idle;}
    static int titleSteps(){return (voyageTitleMusic.length*30+voyageTitleMusic.rate-1)/voyageTitleMusic.rate;}
    bool titleCard()const{return mode==Mode::Dock&&scene.phase==Phase::Title&&wait<=titleSteps();}
    bool closingPier()const{return scene.phase==Phase::Title&&wait>ScriptClock::delay(60)+titleSteps();}
    bool onDeck()const{return mode==Mode::Debate;}
    void begin(){
        scene.start();mode=Mode::Dock;wait=ScriptClock::delay(120);
    }
    Actor& speakerActor(Speaker who){
        if(who==Speaker::Stan)return dealer;
        if(who==Speaker::Otis)return prisoner;
        if(who==Speaker::Carla)return master;
        if(who==Speaker::Meathook)return sailor;
        return player;
    }
    void endGesture(){
        if(mode!=Mode::Dock||voice==Speaker::Narrator)return;
        auto& current=speakerActor(voice).gesture;
        if(current.action==4)current.start(false);
    }
    void say(Speaker who,std::string_view key){
        endGesture();
        if(mode==Mode::Dock&&who!=Speaker::Narrator){
            auto& actor=speakerActor(who);
            // Si la orden se da al iniciar el recorrido, el primer dibujo llega
            // en el mismo ciclo de marcha que el comienzo de la frase.
            actor.gesture.start(true,!actor.path.empty());
        }
        voice=who;
        bool atPier=mode==Mode::Dock&&scene.phase!=Phase::Crossing;
        if(atPier)speechX=who==Speaker::Narrator?160:std::clamp(speakerActor(who).pos.x,80,240);
        for(auto& text:lines.at(std::string(key))){
            if(onDeck()){
                auto span=Screen::fixedSpeechWidth(speakerActor(who).pos.x);
                pages.sayWrapped(who==Speaker::Guybrush?Voice::Player:Voice::Other,
                                 text,prologue::smallFont,span);
                continue;
            }
            int duration=0;
            if(scene.phase==Phase::Crossing){
                // SC 119. La primera cartela espera al mensaje. El segundo
                // texto usa keepText y una demora independiente de la lectura.
                auto wrapped=Screen::paragraphText(narrationFont,text,280);
                int count=int(wrapped.size()-std::count(wrapped.begin(),wrapped.end(),U'\n'));
                duration=key=="plan"?ScriptClock::delay(480):TextSpeed::ticks(count)+ScriptClock::cycles(1);
            }
            Voice actor=who==Speaker::Guybrush?Voice::Player:Voice::Other;
            if(atPier)pages.sayWrapped(actor,text,prologue::smallFont,Screen::fixedSpeechWidth(speechX));
            else pages.say(actor,text,0,duration);
        }
    }
    std::vector<std::u32string> options()const{
        std::vector<std::u32string> result;
        for(auto key:scene.options())result.push_back(lines.at(std::string(key)).front());
        return result;
    }
    void choose(int index){
        if(!scene.choose(index))return;
        started=false;choicePending=true;answerDelay=0;
    }
    // Solo la rama de salto de LS 200 coloca a Otis en 169 y fuerza la pose 8.
    void restoreSkippedDock(){
        prisoner.pos={169,121};prisoner.facing=Left;
        player.facing=Right;hull.pose=8;hull.tick=0;
    }
    void change(Phase before){
        using enum Boarding::Phase;
        if(scene.phase==before)return;
        switch(scene.phase){
            case OtisArrives:
                dealer.pos.x=-30;dealer.path.clear();player.facing=Back;break;
            case AskOtis:
                farewell=Farewell::Idle;otisEntering=false;prisoner.path.clear();prisoner.facing=Left;
                player.pose=0;player.pos={143,121};player.path.clear();
                dealer.pos.x=-30;dealer.path.clear();splash=false;
                if(scene.lines.empty())restoreSkippedDock();
                break;
            case CarlaArrives:enterCarla();break;
            case AskCarla:break;
            case MeathookArrives:enterMeathook();break;
            case Crew:sailor.facing=Right;break;
            case Title:
                master.path.clear();sailor.path.clear();
                crewPause=crewSteps=0;
                wait=isla::RoomIris::ticks+ScriptClock::delay(60)+titleSteps();break;
            case Crossing:pennant.tick=0;wait=ScriptClock::delay(180);break;
            case Deck:
                for(auto actor:{&player,&dealer,&prisoner,&master,&sailor})actor->gesture={};
                mode=Mode::Debate;wait=0;
                deckLine=0;preparedLine=-1;debatePause=ScriptClock::cycles(3);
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
        if(!scene.options().empty())pollMenu();
        if(before==Phase::Handover&&!scene.lines.empty()){
            auto key=scene.lines.front().key;
            if(key=="course")dealer.path={{158,121}};
            if(key=="moment"||key=="changedMind")presentation=0;
        }
        if(before==Phase::AskOtis&&scene.lines.empty()){
            player.facing=Right;turnToOtis=0;
        }
        change(before);
    }
    void stopHull(audio::Effects& effects){
        effects.stop(sounds::effect0015);
        effects.stop(sounds::effect0016);
        hullSteps=0;
    }
    void skip(audio::Effects& effects){
        if(mode==Mode::Debate){
            // LS 200, 03A7. El salto converge en la última reacción de Guybrush.
            pages.clear();
            if(deckLine<12){deckLine=12;manual=false;debatePause=0;}
            return;
        }
        if(mode!=Mode::Dock||scene.protectedReply())return;
        if(choicePending&&scene.phase==Phase::CarlaReply)return;
        endGesture();
        if(scene.phase==Phase::AskCarla||scene.phase==Phase::AskOtis){
            if(!scene.lines.empty()){
                if(scene.phase==Phase::AskOtis)restoreSkippedDock();
                else if(!master.path.empty()&&scene.lines.front().key=="pay")return;
                pages.clear();advance();
            }
            return;
        }
        auto before=scene.phase;scene.skip();
        if(before!=scene.phase){
            choicePending=false;answerDelay=0;
            if(!scene.options().empty())pollMenu();
            if(hullSteps)stopHull(effects);
            pages.clear();wait=0;started=false;
            change(before);
        }
    }
    void click(){
        // SC 119 espera al tema, la pausa de entrada y el rótulo final. Esc salta la escena.
        if(scene.phase==Phase::Title)return;
        if(scene.phase==Phase::Crossing&&(pages.empty()||scene.lines.front().key=="plan"))return;
        if(!pages.empty()){
            pages.advance();
            if(pages.empty())endGesture();
        }else if(wait&&scene.phase!=Phase::Handover)wait=0;
    }
    void act(std::string_view key){
        if(key=="offers")player.facing=Right;
        // El desplazamiento vertical de diez píxeles se compensa con la elevación.
        if(key=="elegant"){dealer.pose=8;dealer.tick=0;dealer.facing=player.facing=Back;}
        if(key=="changedMind"){dealer.pos.y=121;dealer.pose=0;dealer.facing=Left;splash=false;}
        if(key=="sell"){player.facing=dealer.facing=Back;}
        if(key=="deal"){dealer.facing=Left;player.facing=Right;}
        if(key=="otis")turnToOtis=3;
        if(key=="whereShip")player.facing=Right;
        if(key=="whereCrew")player.facing=Left;
    }
    // LS 200 07A2–0C21. Las entradas y los giros no esperan siempre al texto.
    void stepCrew(){
        using enum Boarding::Phase;
        if(crewPause>0&&--crewPause>0)return;
        if(started){
            auto key=scene.lines.front().key;
            ++crewSteps;
            if(key=="pay"){
                if(crewSteps<3)return;
                player.facing=Left;
            }else if(key=="junk"){
                if(crewSteps<9)return;
                prisoner.facing=player.facing=Back;
            }else if(key=="berth"){
                if(crewSteps<3)return;
                player.facing=prisoner.facing=Left;
                enterMeathook();
            }else if(key=="boy"){
                if(crewSteps<3)return;
                master.facing=player.facing=prisoner.facing=Left;
            }
            if(!pages.empty()||(key=="money"&&!master.path.empty()))return;
            advance();
            if(key=="luggage"){master.facing=Right;crewPause=6;return;}
            if(key=="whereCrew"){player.facing=Front;crewPause=3;return;}
            if(scene.phase==Title)return;
        }
        // Guybrush pregunta por el dinero aunque Carla aún esté en camino.
        if(scene.phase==CarlaArrives)advance();
        if(scene.phase==MeathookArrives){
            if(!sailor.path.empty())return;
            advance();
        }
        if(scene.lines.empty())return;
        auto [who,key]=scene.lines.front();
        if(key=="pay"&&!master.path.empty())return;
        if(key=="junk")master.facing=Back;
        if(key=="berth")master.facing=Right;
        act(key);say(who,key);started=true;crewSteps=0;
        if(key=="help"||key=="opportunity")enterCarla();
    }
    void debate(){
        static constexpr const char* text[]={"first","pleasure","journey","duties","kidding","list","joke",
            "rescue","think","ship","tired","decided","wow"};
        using enum Boarding::Speaker;
        constexpr Speaker role[]={Guybrush,Guybrush,Guybrush,Guybrush,Otis,Guybrush,Carla,
                                  Otis,Otis,Otis,Meathook,Carla,Guybrush};
        // Las cesiones entre frases pertenecen a los gestos. Avanzar una
        // página no debe consumir la espera del guion que viene después.
        if(preparedLine!=deckLine){
            preparedLine=deckLine;
            if(deckLine==5){
                manual=true;player.pose=6;player.tick=0;
                debatePause=ScriptClock::cycles(20);
            }else if(deckLine==9){
                prisoner.pose=8;prisoner.tick=0;
                debatePause=ScriptClock::cycles(12);
            }else if(deckLine==12){
                prisoner.pose=6;prisoner.tick=0;
                player.facing=Front;player.pose=5;
                debatePause=ScriptClock::cycles(1);
            }else if(deckLine==13)debatePause=ScriptClock::delay(60);
            if(debatePause)return;
        }
        if(deckLine==13){mode=Mode::EnterCabin;return;}
        if(deckLine==8){player.pose=7;player.tick=0;}
        if(deckLine>=10){manual=false;player.pose=0;}
        if(deckLine==12){player.facing=Front;player.pose=5;}
        if(deckLine==1||deckLine==9||deckLine==10)prisoner.pose=7;
        if(deckLine==6||deckLine==11)prisoner.pose=8;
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
    void startBeat(Farewell next){
        farewell=next;
        elapsed=0;
    }
    void nextLine(Farewell next){
        pages.clear();
        advance();
        const auto& line=scene.lines.front();
        say(line.speaker,line.key);
        startBeat(next);
    }
    // LS 200 040F–0594. Solo las esperas explícitas dependen del fin de la frase.
    void stepFarewell(){
        using enum Farewell;
        ++elapsed;
        switch(farewell){
            case BriefLines:{
                auto key=scene.lines.front().key;
                int cycles=key=="bye"?5:4;
                if(elapsed==cycles*3)nextLine(key=="enjoy"?Leaving:BriefLines);
                break;
            }
            case Leaving:
                if(pages.empty()){dealer.path={{80,121}};startBeat(Return);}
                break;
            case Return:
                if(elapsed==7*3)player.facing=Left;
                if(elapsed>=7*3&&dealer.path.empty()){
                    dealer.path={{120,121}};
                    nextLine(Manual);
                }
                break;
            case Manual:
                if(pages.empty()&&dealer.path.empty()){
                    player.pose=10;player.tick=0;
                    startBeat(Receive);
                }
                break;
            case Receive:
                if(elapsed==ScriptClock::delay(30)){player.pose=0;nextLine(Gift);}
                break;
            case Gift:
                if(pages.empty()){
                    dealer.path={{player.pos.x-15,121}};
                    startBeat(Approach);
                }
                break;
            case Approach:
                if(dealer.path.empty())nextLine(Shout);
                break;
            case Shout:
                if(pages.empty()){dealer.path={{-25,121}};startBeat(Exit);}
                break;
            case Exit:
                if(elapsed%3==0&&dealer.pos.x<20){
                    player.facing=Front;
                    nextLine(Warranty);
                }
                break;
            case Warranty:
                if(elapsed==5*3){
                    otisEntering=true;
                    prisoner.walk(pier::scene.map,{168,121});
                }
                if(otisEntering&&pages.empty()){
                    startBeat(Idle);
                    advance();
                }
                break;
            case Idle:break;
        }
    }
    void step(audio::Effects& effects){
        if(scene.phase==Phase::Crossing)++pennant.tick;
        if(wait>0){
            --wait;
            if(wait==0&&scene.phase==Phase::Handover)player.walk(pier::scene.map,{143,121});
            if(wait||scene.phase!=Phase::Crossing)return;
        }
        playerWalk.step(player);dealerWalk.step(dealer);prisonerWalk.step(prisoner);
        masterWalk.step(master);sailorWalk.step(sailor);
        hull.step();spray.step();
        if(turnToOtis>0&&--turnToOtis==0)player.facing=Right;
        pages.step();
        if(pages.empty())endGesture();
        if(choicePending&&started&&pages.empty()){
            if(!answerDelay)answerDelay=ScriptClock::cycles(2);
            else if(!--answerDelay)choicePending=false;
        }
        if((choicePending||!scene.options().empty())&&--menuSteps<=0)pollMenu();
        if(choicePending&&answerDelay)return;
        if(farewell!=Farewell::Idle){stepFarewell();return;}
        if(scene.phase>=Phase::OtisReply&&scene.phase<=Phase::Crew){stepCrew();return;}
        if(!pages.empty())return;
        if(mode==Mode::Debate){
            if(debatePause){
                --debatePause;
                if(deckLine==9&&debatePause==ScriptClock::cycles(6)){prisoner.pose=7;prisoner.tick=0;}
                if(debatePause)return;
            }
            debate();return;
        }
        // LS 200 00EA–012F. Stan saluda antes de que Guybrush termine de andar.
        if(scene.phase==Phase::Handover&&!started&&!scene.lines.empty()&&scene.lines.front().key=="welcome"){
            if(dealer.pos.x-player.pos.x>=100)return;
            if(!greeting){dealer.facing=Left;greeting=3;return;}
            if(--greeting)return;
            say(Speaker::Stan,"welcome");started=true;return;
        }
        if(!player.path.empty()||!dealer.path.empty()||!prisoner.path.empty()||!master.path.empty()||!sailor.path.empty())return;
        if(started){
            if(hullSteps){
                stopHull(effects);
                nextLine(Farewell::BriefLines);
                return;
            }
            advance();
            if(scene.phase==Phase::Crossing&&!scene.lines.empty()){
                auto line=scene.lines.front();
                say(line.speaker,line.key);started=true;
            }
            return;
        }
        if(!scene.lines.empty()){
            auto line=scene.lines.front();
            // LS 200 02BE–030B. El efecto se retira antes del comentario.
            if(line.key=="moment"){
                ++presentation;
                if(presentation==ScriptClock::delay(180)){splash=true;spray.tick=0;}
                if(presentation<ScriptClock::delay(180)+ScriptClock::delay(120))return;
                splash=false;
            }
            if(line.key=="changedMind"&&++presentation<ScriptClock::delay(60))return;
            if(line.key=="deal"&&moveHull(effects))return;
            act(line.key);say(line.speaker,line.key);started=true;
        }else if(scene.options().empty())advance();
    }
    void draw(Screen& s)const{
        s.camera=0;
        auto& current=onDeck()?deck::scene:titleCard()?title::scene:scene.phase==Phase::Crossing?sea::scene:pier::scene;
        s.palette=current.colors;s.mask=current.mask;s.background(current.background,0);
        if(scene.phase==Phase::Title&&!closingPier()){
            if(!titleCard())s.pixels.fill(0xff000000);
            return;
        }
        if(scene.phase==Phase::Crossing){
            // EN 87 activa solo la capa 2 del traje 49 durante SC 119.
            auto flag=pennant;
            flag.tick=5*(pennant.tick/ScriptClock::cycles(1));
            flag.render(s,0,255,false);
            if(!pages.empty()&&(scene.lines.front().key=="plan"||pages.current().duration>ScriptClock::cycles(1)))
                s.paragraph(narrationFont,pages.current().text,{20,20},300,narrationHeight);
            return;
        }
        auto speaking=[&](Speaker speaker){return !pages.empty()&&voice==speaker;};
        if(!onDeck()){
            hull.render(s,0,255,false);
            if(splash)spray.render(s,0,255,false);
            if(scene.phase==Phase::Handover)
                dealer.renderMode4(s,{{1,0},{11,0},{7,0}},0,255,false,speaking(Speaker::Stan));
        }else s.tile(deck::img263,{304,32},0);
        if(otisEntering||onDeck()||scene.phase>=Phase::OtisArrives)prisoner.render(s,0,255,false,speaking(Speaker::Otis));
        if(carlaEntering||onDeck()||scene.phase>=Phase::CarlaArrives)master.render(s,0,255,false,speaking(Speaker::Carla));
        // EN 19 reinicia al actor 8 sin la sustitución de paleta de LS 200 del muelle.
        if(onDeck())sailor.render(s,0,255,false,speaking(Speaker::Meathook));
        else if(hookEntering||scene.phase>=Phase::MeathookArrives)
            sailor.renderMode4(s,{{7,0}},0,255,false,speaking(Speaker::Meathook));
        if(onDeck()&&manual)
            player.render(s,0,255,false,speaking(Speaker::Guybrush),&pier::reader,
                          player.pose,0,Actor::OverlayTime::script(player.tick));
        else player.render(s,0,255,false,speaking(Speaker::Guybrush),manual?&pier::reader:nullptr);
        if(closingPier()){
            // LS 200, 0C57 y SC 119, 0005 cierran la vista anterior.
            int elapsed=isla::RoomIris::ticks+ScriptClock::delay(60)+titleSteps()-wait;
            isla::RoomIris::cover(s,144,elapsed);
            return;
        }
        if(pages.empty())return;
        if(voice==Speaker::Narrator){
            s.fixedSpeech(pages.current().text,160,8,13);
            return;
        }
        auto& actor=voice==Speaker::Stan?dealer:voice==Speaker::Otis?prisoner:voice==Speaker::Carla?master:
                    voice==Speaker::Meathook?sailor:player;
        int color=voice==Speaker::Stan?13:voice==Speaker::Otis?14:voice==Speaker::Carla?10:voice==Speaker::Meathook?12:15;
        if(onDeck())s.actorSpeech(pages.current().text,actor.pos,color);
        else s.fixedSpeech(pages.current().text,speechX,actor.pos.y-80,color);
    }
};
}
