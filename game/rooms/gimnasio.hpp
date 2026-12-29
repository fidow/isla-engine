#pragma once
#include <optional>
#include "game/cinematics/cartelas.hpp"
#include "game/rooms/isla.hpp"
#include "game/rooms/esgrima.hpp"
#include "game/objects/doblones.hpp"
#include "game/dialogues/duelos.hpp"
#include "engine/dialogue/dialogue.hpp"
#include "engine/animation/walk.hpp"

namespace lookout::gym {
struct Training {
    enum class Menu {Closed, Knocking, StepAside, Opening, Closing, Request, Resolve, Price, Sword, Enter, Farmer, Skewer, EndLesson, ReturnOutside, Done};
    Menu menu=Menu::Closed;
    bool doorOpen=false;
    int knockTick=0,doorTicks=0,choiceTicks=0;
    static constexpr Point aside{113,87};
    static constexpr int cycle=ScriptClock::cycles(1),turnSteps=2*cycle,openPause=ScriptClock::delay(30);
    isla::WalkCycle asideWalk;
    void closeDoor(){
        coach.facing=Back;
        doorTicks=0;
        menu=Menu::Closing;
    }
    bool firstVisit=false;
    bool knocked=false,challenged=false,persuaded=false,paid=false,trained=false;
    static constexpr int signRead=16;
    int topics=0,repetitions=0;
    bool refused=false,shownChicken=false,voiceVisible=false;
    Dialogue pages;
    Actor coach{smirk,{136,89},Left,{}};
    Actor pupil{student,{134,123},Left,{}};
    Actor device{machine,{194,123},Right,{}};
    duel::Record record;
    bool active()const{return menu!=Menu::Closed;}
    bool insideGym()const{return menu==Menu::Farmer||menu==Menu::Skewer||menu==Menu::EndLesson;}
    void speak(Voice voice,const std::u32string& text,int center,int pose,int duration=0,int cue=0,int cadence=1){
        pages.sayWrapped(voice,text,prologue::smallFont,Screen::fixedSpeechWidth(center),pose,duration,cue,cadence);
    }
    void say(Cue key,bool player=false,int pose=0){
        // SC 57 encola toda la lección antes de que los actores lleguen a su sitio.
        // La máquina ocupa el lugar del maestro tras el anuncio de 130B.
        int center=136;
        if(pose>=793)center=180;
        else if(pose==1)center=key==Cue::know||key==Cue::introduce?210:200;
        else if(insideGym()||pose==2)center=player?134:194;
        else if(player&&key!=Cue::knock&&key!=Cue::absent&&key!=Cue::feeling)
            center=nearest(scene.map,aside).point.x;
        for(const auto& text:lines.at(key)){
            if(pose==3)pages.say(Voice::Other,text,pose); // Cartelas de la fuente 4.
            else speak(player?Voice::Player:Voice::Other,text,center,pose);
        }
    }
    void begin(){
        using enum Cue;
        repetitions=0;refused=shownChicken=voiceVisible=false;choiceTicks=0;
        firstVisit=!knocked;
        knocked=true;knockTick=doorTicks=0;menu=Menu::Knocking;
        if(firstVisit)say(knock,true);
    }
    // LS 200. Cinco golpes con una pausa más corta después del tercero.
    static bool strikeAt(int t){
        return t==1||t==1+2*cycle||t==1+4*cycle||t==1+5*cycle||t==1+7*cycle;
    }
    void answerDoor(){
        using enum Cue;
        if(trained){say(absent,true);menu=Menu::Done;return;}
        say(firstVisit?worm:what);
        if(paid){say(back);say(show);menu=Menu::Sword;}
        else if(persuaded){say(back);say(offer);menu=Menu::Price;}
        else menu=challenged?Menu::Resolve:Menu::Request;
    }
    std::vector<Cue> options(int balance,bool hasSword,bool knowsMaster,bool hasChicken=false)const{
        using enum Cue;
        if(!pages.empty())return {};
        std::vector<Cue> items;
        switch(menu){
            case Menu::Request:
                items.push_back(knowsMaster?train:best);
                if(!(topics&1))items.push_back(cold);
                if(knowsMaster&&!(topics&2))items.push_back(where);
                if(!(topics&4))items.push_back(cigar);
                break;
            case Menu::Resolve:
                items={repetitions?insist:yes,right};
                if(voiceVisible)items.push_back(voice);
                break;
            case Menu::Price:
                if(balance>30)items.push_back(pay);
                items.push_back(free);items.push_back(wait);
                if(hasChicken)items.push_back(chicken);
                break;
            case Menu::Sword:
                items={hasSword?inspect:forgot,refuse};
                if(hasChicken&&!shownChicken)items.push_back(dead);
                break;
            case Menu::Farmer:items={really,mother,glue,thinking};break;
            case Menu::Skewer:items={reallyAgain,motherAgain,glueAgain,cowAgain};break;
            default:break;
        }
        return items;
    }
    std::optional<Cue> answerPending;
    void select(int n,const Purse& purse,bool hasSword,bool knowsMaster,bool hasChicken=false){
        using enum Cue;
        auto items=options(purse.balance,hasSword,knowsMaster,hasChicken);
        if(n<0||n>=int(items.size()))return;
        voiceVisible=false;
        answerPending=items[n];
        say(*answerPending,true);
        // SC 14, 00FE–0105. Esperar al final de la voz y dos cesiones.
        sequence(Deliver,2*cycle);
    }
    void deliver(Purse& purse){
        using enum Cue;
        auto key=*answerPending;
        answerPending.reset();
        choiceTicks=0;
        switch(key){
            case train:case best:
                if(key==best){say(except);say(everyone,true);}
                challenge();
                challenged=true;menu=Menu::Resolve;break;
            case cold:
                topics|=1;say(pardon);say(freezing,true);
                sequence(Wait,ScriptClock::delay(30));sequence(Turn,ScriptClock::delay(60));
                say(hmm);menu=Menu::Done;break;
            case where:topics|=2;say(forget);break;
            case cigar:topics|=4;say(health,true);say(extinguish);say(face);say(uh,true);say(idea);menu=Menu::Done;break;
            case yes:case insist:
                if(++repetitions<3){say(no);break;}
                persuaded=true;say(spirit);
                if(!(topics&signRead)){say(signQuestion);topics|=signRead;}
                say(offer);menu=Menu::Price;break;
            case right:menu=Menu::Done;break;
            case voice:say(force);menu=Menu::Done;break;
            case chicken:say(rubber);say(more);break;
            case dead:shownChicken=true;say(maybe);say(show);break;
            case free:say(wrong);say(more);break;
            case wait:say(coward);menu=Menu::Done;break;
            case pay:purse.change(0,30);paid=true;say(enough);say(show);menu=Menu::Sword;break;
            case inspect:say(good);say(start);menu=Menu::Enter;break;
            case forgot:say(suggest);menu=Menu::Done;break;
            case refuse:
                if(refused){say(choice);menu=Menu::Done;}
                else{refused=true;say(should);say(show);}
                break;
            case really:case mother:case glue:case thinking:
                sequence(Wait,ScriptClock::delay(60));say(work);
                sequence(Wait,ScriptClock::delay(60));say(cow);say(see);
                sequence(Wait,ScriptClock::delay(30));
                for(auto line:{another,imagine,skewer,answer})say(line);
                menu=Menu::Skewer;break;
            case reallyAgain:case motherAgain:case glueAgain:case cowAgain:
                if(key!=cowAgain)sequence(Wait,ScriptClock::delay(60));
                say(key==cowAgain?incorrect:trouble);
                for(auto line:{sigh,valid,duster}){sequence(Wait,ScriptClock::delay(30));say(line);}
                say(understand);say(practice);
                menu=Menu::EndLesson;break;
            default:break;
        }
    }
    // SC 57, 100F–14BC. Las acciones sincronizadas ocupan su lugar entre las réplicas.
    enum Action { Speech, WalkIn, Intro, DrawSword, Solo, Repeat, Reposition, Announce, Wait, Leave,
                  RollIn, Drill, Improving, LastHit, FaceHold, Deliver, Turn };
    Action action()const{return pages.empty()?Speech:Action(pages.current().cue);}
    Action current=Speech;
    // SC 2 y OC 592 liberan sus ranuras. SC 98 termina antes de la consulta de SC 57.
    static constexpr int exchangeSteps=6*cycle;
    int age=0;
    int exchangeAge()const{return action()==LastHit?age:age%exchangeSteps;}
    int exchangeTick()const{return 5*(exchangeAge()/cycle);}
    int afterLastHit=-1;
    bool paired=false;
    duel::Swordplay::Exchange move{};
    Dialogue orders;
    void sequence(Action a,int duration){pages.say(Voice::Other,U"",0,duration,a);}
    // SC 57, 0578–076A. La pose de cada página identifica la capa de la sala 76.
    int smokeTick=0;
    int portraitFrame()const{
        return !pages.empty()&&pages.current().pose>=793?pages.current().pose:0;
    }
    void challenge(){
        using enum Cue;
        smokeTick=0;
        auto hold=[&](int image){pages.say(Voice::Other,U"",image,cycle,FaceHold);};
        auto blink=[&](){for(int image:{794,795,794,793})hold(image);}; // LS 200
        hold(793);say(better,false,793);
        blink();say(you,false,793);
        hold(793);hold(796);say(laugh,false,796);
        hold(797);
        for(auto line:{carla,police,dancing})say(line,false,797);
        hold(793);blink();say(digress,false,793);say(guts,false,793);
    }
    void drawPortrait(Screen& screen,int frame)const{
        screen.camera=0;
        screen.palette=portrait::palette;screen.mask=portrait::foreground;
        screen.background(portrait::background,0);
        const Bitmap layers[]={portrait::img793,portrait::img794,portrait::img795,portrait::img796,portrait::img797};
        screen.tile(layers[frame-793],frame>=796?Point{168,32}:Point{176,48},0);
        // EN, 002C–004F. Las tres pistas del humo se repiten con períodos distintos.
        std::array<Byte,16> colors;
        std::copy_n(portrait::smokeSheet.colors,colors.size(),colors.begin());
        colors[2]=colors[9]=3;colors[3]=7;
        Point at=frame==796?Point{175,74}:frame==797?Point{174,86}:Point{172,78};
        Actor smoke{portrait::smoke,at,Front,{},smokeTick,6};
        smoke.renderActions(screen,0,255,0,portrait::smoke,0,colors.data());
        if(!pages.current().text.empty())screen.fixedSpeech(pages.current().text,180,10,10);
    }
    // SC 57, 101B–1047. El maestro llega tras ocho ciclos. Guybrush
    // continúa andando durante el primero de los dos ciclos de espera.
    isla::WalkCycle studentWalk,coachWalk;
    void finishEntrance(){
        pupil.path.clear();pupil.pos={134,123};pupil.walkFrame=-1;pupil.facing=Left;
        coach.path.clear();coach.pos={200,123};coach.walkFrame=-1;coach.facing=Left;
    }
    void lesson(){
        using enum Cue;
        current=Speech;orders.clear();paired=false;afterLastHit=-1;
        studentWalk={};coachWalk={};
        pupil.pos={67,123};pupil.facing=Right;pupil.path={{134,123}};
        coach.pos={140,123};coach.facing=Left;coach.path={{200,123}};
        sequence(WalkIn,10*cycle);
        for(auto& text:lines.at(louse))speak(Voice::Other,text,200,1,0,Intro);
        sequence(DrawSword,5*cycle);sequence(Solo,3*exchangeSteps);
        say(wow,false,1);say(waste,false,1);sequence(Repeat,2*exchangeSteps);
        say(yesCoach,false,1);sequence(Reposition,4*cycle);say(know,false,1);say(introduce,false,1);
        // SC 57, 130B. Sin dispositivo no avanzan las muestras del efecto 50.
        // Limitar la espera a sus 104 pasos a 30 Hz, como con la mezcla activa.
        speak(Voice::Other,lines.at(Cue::machine).front(),210,1,104,Announce);
        sequence(Wait,isla::ScriptClock::delay(30));
        for(auto& text:lines.at(question))speak(Voice::Player,text,134,1,0,Leave);
        sequence(Leave,1); // Esperar al maestro si la lectura es rápida.
        sequence(RollIn,1); // Esperar a que llegue la máquina.
        say(horror,true,2);say(attack,false,2);
        sequence(Drill,20*exchangeSteps);
        pages.say(Voice::Other,U"",3,cycle,Wait);
        say(hours,false,3);sequence(Wait,cycle);
        auto& betterLine=lines.at(improving).front();
        speak(Voice::Other,betterLine,194,2,0,Improving,exchangeSteps);
        pages.say(Voice::Other,U"",3,cycle,Wait);
        say(later,false,3);sequence(LastHit,exchangeSteps+cycle);
        say(learned,false,2);say(secret,false,2);
        sequence(Wait,ScriptClock::delay(60));
        for(auto line:{fighting,anyPirate,cut,timing,practiceNow,well,farmer})say(line,false,2);
    }
    bool striking()const{
        auto a=action();
        return a==Solo||a==Repeat||a==Drill||a==Improving||a==LastHit;
    }
    // SC 57, 1362. El traje 107 se desplaza a la izquierda sin reflejar
    // el dibujo (mirrorFlag). DC95 marca el sonido al avanzar hacia la celda siguiente.
    struct Roll {
        Costume suit{machine};
        std::vector<int> sounds;
        Roll(){
            // Al cambiar de dirección conserva las capas de la pose inicial.
            suit.actions[4+Front]=suit.actions.at(4+Right);
            suit.actions[4+Left]=suit.actions.at(4+Right);
            auto& walk=suit.actions.at(4*2+Left);
            for(auto& track:walk){
                if(track.layer!=7)continue;
                std::vector<int> cells;
                for(int frame:track.frames){
                    if(frame==-4)sounds.push_back(int(cells.size()));
                    else cells.push_back(frame);
                }
                track.frames=std::move(cells);
            }
        }
    };
    static const Roll& rolling(){
        static const Roll animation;
        return animation;
    }
    bool rollSound=false;
    int rollCell=-1;
    static constexpr int rollDelay=isla::ScriptClock::delay(60);
    isla::WalkCycle wheels;
    void rollStep(audio::Effects& effects){
        rollSound=false;rollCell=-1;
        if(current!=RollIn||age<rollDelay)return;
        if(age==rollDelay){
            wheels={};device.pos={400,123};device.path={{194,123}};
            device.facing=Right;device.tick=0;
        }
        const auto& roll=rolling();
        rollCell=6;
        if(device.facing!=Left||device.walkFrame<0)return;
        for(const auto& track:roll.suit.actions.at(4*2+Left)){
            if(track.layer!=7||track.frames.empty())continue;
            int frame=device.walkFrame%int(track.frames.size());
            rollCell=track.frames[frame];
            rollSound=wheels.phase%cycle==0&&std::find(roll.sounds.begin(),roll.sounds.end(),frame+1)!=roll.sounds.end();
            if(rollSound)effects.play(sounds::effect0023);
        }
    }
    void parkMachine(){
        device.pos={194,123};device.path.clear();device.facing=Right;
        device.walkFrame=-1;device.pausedLayers=0;device.tick=0;
    }
    void animateLesson(audio::Effects& effects){
        auto a=action();
        if(current==LastHit&&a!=current)afterLastHit=0;
        else if(afterLastHit>=0&&afterLastHit<3*cycle)++afterLastHit;
        if(a!=current){
            if(current==Announce)effects.stop(sounds::effect0050);
            if(current==RollIn){effects.stop(sounds::effect0023);parkMachine();}
            if(a==Reposition||a==Leave){
                coachWalk={};
                coach.path={{a==Reposition?210:400,123}};
            }
            orders.clear();current=a;age=0;
        }else ++age;
        if(a==RollIn)paired=true;
        if(a==Announce&&!age)effects.play(sounds::effect0050);
        rollStep(effects);
        if(!striking())return;
        auto& draw=record.scriptRandom;
        if(a==Drill){
            orders.step();
            if(orders.empty()){
                auto& calls=lines.at(Cue::drillOrders);
                orders.sayWrapped(Voice::Other,calls[draw(5)],prologue::smallFont,Screen::fixedSpeechWidth(device.pos.x));
            }
        }
        if(exchangeAge()==0){
            bool fixed=a==Repeat||a==LastHit||(a==Solo&&age==2*exchangeSteps);
            move=duel::Swordplay::exchange(fixed?3:1+draw(6),draw);
        }
        if(exchangeAge()<exchangeSteps&&age%cycle==0)duel::Swordplay::strike(effects,draw(4));
    }
    // SC 57, 1DC9–1DEA. Un ciclo con la puerta abierta y delay(30) a 60 Hz.
    static constexpr int outsidePause=isla::ScriptClock::delay(30);
    int outsideTicks=0;
    void waitForChoice(){
        // SC 57, 084E–0858. El tema se agota al ofrecerlo por primera vez.
        if(menu==Menu::Resolve&&!answerPending&&!(topics&8)){
            topics|=8;
            voiceVisible=true;
        }
        if(!choiceTicks){
            record.scriptRandom(2);
            choiceTicks=cycle;
        }
    }
    void advance(Actor& hero){
        using enum Cue;
        if(!pages.empty())return;
        // SC 57, 0345, 08BF, 0BB6, 0E3F, 18CA y 1B9E. Cada espera
        // sortea antes de ceder, aunque el valor no elija la respuesta.
        if(menu==Menu::Request||menu==Menu::Resolve||menu==Menu::Price||
           menu==Menu::Sword||menu==Menu::Farmer||menu==Menu::Skewer){
            waitForChoice();
        }else if(menu==Menu::Enter){
            menu=Menu::Farmer;
            lesson();
        }else if(menu==Menu::EndLesson){
            record.known.lesson();
            coach.pos=approach592;
            hero.path.clear();hero.pos=approach592;hero.facing=Front;
            hero.pose=hero.tick=0;
            menu=Menu::ReturnOutside;outsideTicks=0;
        }else if(menu==Menu::Done){
            if(trained)menu=Menu::Closed;
            else closeDoor();
        }
    }
    void step(Actor& hero,audio::Effects& effects,Purse& purse){
        if(choiceTicks>0)--choiceTicks;
        if(menu==Menu::ReturnOutside){
            if(++outsideTicks==cycle){
                doorOpen=false;
                effects.play(sounds::effect0003);
                trained=true;
            }
            if(outsideTicks>=cycle+outsidePause){
                say(Cue::feeling,true);
                menu=Menu::Done;
            }
            return;
        }
        if(menu==Menu::Knocking&&pages.empty()){
            ++knockTick;
            if(strikeAt(knockTick))effects.play(sounds::effect0049);
            if(knockTick>9*cycle){
                if(trained)answerDoor();
                else{
                    // SC 57, 007A. El destino queda al otro lado del borde del camino.
                    asideWalk={};hero.walk(scene.map,aside);
                    menu=Menu::StepAside;
                }
            }
            return;
        }
        if(menu==Menu::StepAside){
            if(!hero.path.empty()){
                asideWalk.stepScaled(hero,[&]{
                    return scene.actorScale(scene.map.areas.at(nearest(scene.map,hero.pos).area),hero.pos.y);
                });
                if(hero.path.empty())hero.facing=Right;
                return;
            }
            hero.facing=Right;
            if(++doorTicks==turnSteps){
                coach.facing=Front;coach.tick=0;
                menu=Menu::Opening;doorTicks=0;
                effects.play(sounds::effect0002);
            }
            return;
        }
        if(menu==Menu::Opening){
            coach.step();
            if(++doorTicks==openPause)coach.facing=Left;
            if(doorTicks==openPause+turnSteps)answerDoor();
            return;
        }
        if(menu==Menu::Closing){
            if(++doorTicks==turnSteps){
                doorOpen=false;
                effects.play(sounds::effect0003);
                menu=Menu::Closed;
            }
            return;
        }
        // Al adelantar la última frase con el ratón, iniciar la orden antes de mover.
        if(action()==Reposition&&current!=Reposition){animateLesson(effects);return;}
        if(action()==WalkIn){
            studentWalk.step(pupil);coachWalk.step(coach);
            if(coach.path.empty())coach.facing=Left;
            if(pages.current().duration==1)finishEntrance();
        }else{
            if(action()==Reposition||action()==Leave){
                coachWalk.step(coach);
                if(action()==Reposition&&coach.path.empty())coach.facing=Left;
            }else coach.step();
            pupil.step();
        }
        if(action()==RollIn&&!device.path.empty())wheels.step(device);
        else device.step();
        if(portraitFrame())++smokeTick;
        if(action()==Announce&&current==Announce&&!effects.playing(sounds::effect0050))pages.advance();
        else if(action()==RollIn){
            if(age>=rollDelay&&device.path.empty())pages.advance();
        }else if(action()!=Leave||!pages.current().text.empty())pages.step();
        if(action()==Leave&&pages.current().text.empty()&&coach.path.empty())pages.advance();
        if(action()==Turn)coach.facing=Front;
        if(answerPending){
            if(pages.empty())deliver(purse);
            else waitForChoice();
        }
        advance(hero);
        if(insideGym()||current!=Speech)animateLesson(effects);
    }
    void skip(Actor& hero,Purse& purse,audio::Effects* effects=nullptr){
        // SC 57, 1016–1D90. El salto de la clase incluye sus dos preguntas.
        // Las dos parejas se conceden en el mismo cierre que al responder.
        if(insideGym()){
            pages.clear();orders.clear();answerPending.reset();
            if(effects){effects->stop(sounds::effect0050);effects->stop(sounds::effect0023);}
            rollSound=false;rollCell=-1;current=Speech;
            finishEntrance();parkMachine();
            menu=Menu::EndLesson;
            advance(hero);
            return;
        }
        if(answerPending){
            pages.clear();
            deliver(purse);
            pages.clear();
            advance(hero);
            return;
        }
        if(menu==Menu::ReturnOutside||menu==Menu::Closing)return;
        // El override termina en 0744, justo antes de la última frase.
        if(int frame=portraitFrame();frame&&pages.remainingPages()>int(lines.at(Cue::guts).size())){
            pages.clear();say(Cue::guts,false,frame);return;
        }
        if(menu==Menu::Knocking||menu==Menu::StepAside||menu==Menu::Opening){
            if(!trained){
                hero.path.clear();hero.walkFrame=-1;hero.pos=nearest(scene.map,aside).point;
                hero.facing=Right;hero.pose=0;coach.facing=Left;
            }
            pages.clear();answerDoor();
        }
        if(!pages.empty()){pages.clear();advance(hero);}
        else closeDoor();
    }
    void draw(Screen& screen,const Actor& hero){
        if(int frame=portraitFrame()){drawPortrait(screen,frame);return;}
        bool talking=!pages.empty()&&!pages.current().text.empty(),player=talking&&pages.current().voice==Voice::Player;
        int pose=pages.empty()?0:pages.current().pose;
        if(pose==3){screen.pixels.fill(0xff000000);screen.palette=inside::palette;drawNarration(screen,pages.current().text,{10,10},15);return;}
        if(insideGym()){
            screen.palette=inside::palette;screen.mask=inside::foreground;
            screen.background(inside::background,0);
            actorPair(screen,hero,pose,player,talking);
        }else{
            screen.palette=palette;screen.mask=foreground;screen.background(background,0);
            Actor visitor=hero;
            if(menu==Menu::ReturnOutside){
                if(outsideTicks<cycle)screen.tile(door,{120,56},0);
            }else if(!trained&&menu!=Menu::Knocking&&menu!=Menu::StepAside){
                screen.tile(door,{120,56},0);
                // El puro del traje 22 avanza una celda por ciclo de guion.
                auto doorway=coach;
                doorway.tick=5*(coach.tick/cycle);
                if(menu!=Menu::Opening&&menu!=Menu::Closing)
                    doorway.pose=talking&&!player?4:5;
                doorway.render(screen,0,127,false);
            }
            if(menu==Menu::Knocking&&knockTick){
                visitor.pose=strikeAt(knockTick)||strikeAt(knockTick-1)||strikeAt(knockTick-2)?10:3;
                visitor.tick=0;
            }
            visitor.render(screen,0,127,false,player);
        }
        if(action()==Drill&&!orders.empty())screen.actorSpeech(orders.current().text,device.pos,10);
        else if(talking){
            Point feet=player?(insideGym()?pupil.pos:hero.pos):insideGym()&&paired?device.pos:coach.pos;
            screen.actorSpeech(pages.current().text,feet,player?15:10);
        }
    }
    void actorPair(Screen& screen,const Actor& hero,int pose,bool player,bool talking){
        auto a=action();
        Actor studentFrame=pupil;
        Actor tutor=coach;
        if(afterLastHit>=0){
            // SC 57, 14BC. La acción 16 termina al séptimo cuadro. La
            // parada 15 sigue moviendo dos capas durante la primera frase.
            // Hablar y callar solo sustituyen parte de esas dos posturas.
            int voice=talking?(pages.current().initial-pages.current().duration)/cycle:0;
            int frame=7+afterLastHit/cycle;
            std::array<Actor::ActionSample,3> playerPose={{
                {move.feet,0,6},{move.blade,0,6},{player?4:5,0,voice}
            }};
            std::array<Actor::ActionSample,4> devicePose={{
                {move.opponent,0,frame},{move.parry,0,frame},{4,0,voice},{5,0,0}
            }};
            auto samples=std::span<const Actor::ActionSample>(devicePose);
            if(talking&&!player)samples=samples.first(3);
            studentFrame.renderActions(screen,0,255,0,pupil.costume,0,nullptr,false,0,0,{},true,-1,playerPose);
            device.renderActions(screen,0,255,0,device.costume,0,nullptr,false,0,0,{},true,-1,samples);
            return;
        }
        if(a==DrawSword){studentFrame.pose=12;studentFrame.tick=5*(age/cycle);}
        if(striking()){
            studentFrame.pose=move.feet;studentFrame.tick=exchangeTick();
        }
        if(a==WalkIn||a==Intro)studentFrame.facing=Right;
        studentFrame.render(screen,0,255,false,player,a==WalkIn||a==Intro?&hero.costume:nullptr,striking()?move.blade:0);
        if(paired||pose==2||a==Drill||a==LastHit||a==RollIn){
            Actor machineFrame=device;
            if(a==RollIn){
                if(age<rollDelay)return;
                machineFrame.render(screen,0,255,false,false,&rolling().suit);
                return;
            }
            if(striking()){machineFrame.pose=move.opponent;machineFrame.tick=exchangeTick();}
            machineFrame.render(screen,0,255,false,false,nullptr,striking()?move.parry:0);
        }else{
            tutor.render(screen,0,255,false,talking&&!player);
        }
    }
};
}
