#pragma once
#include "game/rooms/mirador.hpp"
#include "game/objects/puerta.hpp"
#include "game/objects/ordenes.hpp"
#include "game/rooms/luciernagas.hpp"
#include "game/rooms/meathook.hpp"
#include "game/rooms/circo.hpp"
#include "game/rooms/visita.hpp"
#include "game/rooms/astillero.hpp"
#include "game/rooms/puente.hpp"
#include "game/rooms/gimnasio.hpp"
#include "game/rooms/carla.hpp"
#include "game/cinematics/despacho.hpp"
#include "game/cinematics/idolo.hpp"
#include "game/cinematics/gobernadora.hpp"
#include "game/cinematics/tesoro.hpp"
#include "game/dialogues/vendedor.hpp"
#include "game/dialogues/mesas.hpp"
#include "game/cinematics/barco.hpp"
#include "game/dialogues/vigia.hpp"
#include "game/objects/doblones.hpp"
#include "engine/inventory/actions.hpp"
#include "engine/inventory/order.hpp"
#include <istream>
#include <ostream>

#include "game/cinematics/muelle.hpp"
#include "game/cinematics/viaje.hpp"
#include "game/puzzles/sopa.hpp"
#include "game/cinematics/canon.hpp"
#include "game/puzzles/tripulacion.hpp"
#include "game/cinematics/playa.hpp"
#include "game/objects/inventario_isla.hpp"
#include "game/cinematics/callejon.hpp"
#include "game/dialogues/reserva.hpp"
#include "game/dialogues/cocinero.hpp"
#include "game/rooms/arco.hpp"
#include "game/rooms/marcha_muelle.hpp"
#include "game/rooms/transeunte_muelle.hpp"
#include "game/dialogues/piratas.hpp"
namespace lookout {
class Coast : public Mirador {
#ifdef ISLA_RECORRIDO_VGA
    friend struct InspectorRecorridoVga;
#endif
    static constexpr int watchmanId=498, stairs=494, path=496, cliff=435, arch=436, door=437, poster=438;
    // LS 200 de la sala 38 oculta al vigía mientras espera en el muelle.
    bool watchmanPresent()const{return !barTalk.memory.allTrials()||plunge.hasLetter;}
    bool haveCrew()const{return carla.recruited||prison.mugs.otisFree||house.recruited;}
    BranchDialogue* conversation(){
        if(location==Location::Shipyard&&yard.busy())return &yard;
        if(location==Location::Fortune&&voodoo.active())return &voodoo;
        if(location==Location::House&&house.busy())return &house;
        return nullptr;
    }
    void selectTopic(int index){
        if(location==Location::Fortune)voodoo.choose(index);
        else if(location==Location::Shipyard)yard.choose(index,hero,shop,purse);
        else house.choose(index);
    }
    const Room& room()const{
        if(location==Location::Cabin&&supplies.moved)return departure::cabinWithChest();
        if(location==Location::Shore&&pole.far)return shore::farSide;
        if(location==Location::Foyer&&estateState.raided)return estate::foyer::broken;
        if(location==Location::Bridge&&!toll.paid)return bridge::closed;
        if(location==Location::Mansion&&!estateState.asleep)return estate::guarded;
        return *findRoom(int(location),forest);
    }
    bool knowsMaster()const{return barTalk.memory.trials[0]!=tavern::Progress::Unknown;}
    void selectEast(int index){
        if(toll.active())toll.select(index,purse.balance,food);
        else training.select(index,purse,shop.blade.paid,knowsMaster(),voodoo.chicken);
    }
    void enterBridge(bool east){
        toll.enter(toll.paid?0:town.random(4));
        if(east&&toll.paid)arrive(Location::Bridge,bridge::approach636,bridge::approach636);
        else arrive(Location::Bridge,bridge::approach635,{78,136});
    }
    void clearSentence(){
        forwardedOrders.cancel();
        actions.issued.clear();
        pending=nullptr;
        shipTargetFirst=false;
        pendingAction=actions.selected=Verb::Walk;
        food.selected=food.usingItem=-1;
        usingSpade=spadeSelected=false;
    }
    void arrive(Location dest,Point start,Point end,int entry=0){
        const auto beforeEntry=hero.pos;
        screen.resetLights();
        // SC 7 conserva la sala lógica, incluso si comparte fondo con el destino.
        previousRoom=location;
        if(dest==Location::Deck)mutiny.enterDeck();
        if(!townHeadRoom(dest))initialHead=false;
        else if(previousRoom==Location::Island)initialHead=true;
        if(location==Location::Mansion)estateState.leaveYard();
        if(dest==Location::Mansion){
            estateState.yardVisited=true;
            if(!estateState.asleep)estateState.restartDogs();
        }
        if(previousRoom==Location::Bar&&dest!=previousRoom)service.crossing=false;
        if(location==Location::Gym&&dest!=location)training.doorOpen=false;
        if(location==Location::Bridge)toll.leave();
        if(location==Location::Island)road.leaveMap();
        if(location==Location::Shore||dest==Location::Shore)cablePalette.stop();
        if(location==Location::Shipyard)yard.lights.stop();
        if(woods::contains(int(dest)))fireflies.enter(training.record.scriptRandom);
        if(dest==Location::Master)housePath.discovered=true;
        else if(visitAtHouse.phase==store::Visit::Leaving)visitAtHouse.phase=store::Visit::Idle;
        if(dest==Location::Store||dest==Location::Master)trail.music=false;
        dockCamera.entry=0;
        if(dest!=Location::Dock)plunge.theme={};
        if(dest!=location&&town.traffic.started())town.traffic.reset();
        if(dest==Location::Street){
            town.resetCall();town.ratHover=false;town.ratScan=0;
            town.citizen.tick=town.gang.tick=town.rodent.tick=0;
        }
        if(dest==Location::Bar){town.diners={};town.pirates.tick=town.pirates.pose=town.leadersAt=0;}
        if(dest==Location::Bar&&previousRoom!=Location::Kitchen){
            if(barTalk.memory.allTrials())service.reset(0,0);
            else service.start(town);
        }else if(dest==Location::Bar&&!barTalk.memory.allTrials()){
            service.resume(town);
        }
        if(dest==Location::Jail){prison.resetRat();prison.startLights();}
        if(dest==Location::EarlyChurch){
            churchVisited=true;
            auto& lights=landing.atlas.wedding.lights;
            lights={};
            lights.step(training.record.scriptRandom);
        }
        if(location==Location::Deck&&dest!=location){
            // EX 19 detiene el sonido 30. Al terminar el guion local no se
            // ejecuta la rama de LS 251 que consume la carga y retira la mecha.
            effects.stop(sounds::effect0030);
            supplies.leaveDeck();
        }
        if(dest==Location::Galley)supplies.galleyTick=0;
        if(dest==Location::Hold)supplies.enterHold();
        if(location==Location::Kitchen&&dest!=location){
            food.enter();
            effects.stop(sounds::effect0067);
            effects.stop(sounds::effect0070);
        }
        if(dest==Location::Kitchen){
            food.enter();service.open=true;
            kitchenBubbles(); // EN 41, 002A inicia LS 201 en este ciclo.
        }
        if(location==Location::Street)voodoo.streetClose=0;
        if(location==Location::Fortune&&dest==Location::Street)voodoo.leave();
        if(dest==Location::Fortune)voodoo.enter(previousRoom==Location::Street,training.record.scriptRandom);
        location=dest;
        carla.inside=false;
        // SC 6 restablece la orden, sin borrar el objeto de entrada de la sala nueva.
        clearSentence();
        entryObject=entry;
        missingRoom=0;
        if(dest==Location::Lookout){
            fire.tick=0;
            // 7BBA–7C13. La entrada mira en sentido opuesto al objeto.
            for(const auto& object:room().objects)if(object.id==entry){
                start=object.approach;
                hero.facing=Direction(object.facing^1);
                break;
            }
            hero.pos=walkTarget(walkmap,start).point;
            resetLookoutPath();
            walkTo(end);
        }else if(woods::contains(int(dest))){
            for(const auto& object:room().objects)if(object.id==entryObject){
                forestPath.enter(hero,room(),object);
                break;
            }
        }else if(dest==Location::Clearing){
            hero.pos=walkTarget(room().map,start).point;
            circusPath.reset(hero);
            circusPath.go(hero,end);
        }else if(dest==Location::Island&&entry){
            housePath.enter(hero,island::Landmark(entry));
        }else if(dest==Location::Island){
            hero.pos=nearest(room().map,start).point;
            housePath.path.reset(hero,room());
            if(start!=end)housePath.path.go(hero,room(),end);
        }else if(dest==Location::Dock){
            hero.pos=walkTarget(room().map,start).point;
            dockPath.reset(hero,room());
            dockPath.go(hero,room(),end);
        }else if(dest==Location::Street){
            hero.pos=walkTarget(room().map,start).point;
            town.path.reset(hero,room());
            town.path.go(hero,room(),end);
        }else if(dest==Location::HighStreet){
            hero.pos=walkTarget(room().map,start).point;
            highArch.enter(hero.pos.x,screen);
            highArch.path.reset(hero,room());
            highArch.path.go(hero,room(),end);
        }else if(dest==Location::Bar){
            // 7BBA obtiene el acceso de la puerta y BA26 vuelve a fijar
            // los pies en el suelo. EN 28 ya cerró la zona 10 en 00A3.
            const auto entrance=walkTarget(room().map,start);
            hero.pos=walkTarget(room().map,entrance.point,entrance.area).point;
            service.player.reset(hero,room());
            if(start!=end)service.player.go(hero,room(),end);
        }else{
            hero.walkFrame=-1;
            hero.pos=nearest(room().map,start).point;
            hero.walk(room().map,end);
        }
        screen.camera=std::clamp(hero.pos.x-160,0,room().background.width-320);
        followCamera={};
        if(followsHero())screen.camera=followCamera.initial(hero.pos.x,room().background.width);
        if(dest==Location::Clearing){
            flags=clearing::Flags{};
            clearingCamera=clearing::cameraTarget(hero.pos.x,screen.camera);
        }
        if(dest==Location::Alley)encounter.enter(hero);
        if(dest==Location::HighStreet){encounter.call={};screen.camera=highArch.camera(hero.pos.x);}
        if(dest==Location::Deck&&stew.complete()&&!stew.seen){
            stew.seen=true;
            screen.camera=0;
            crossing.sight(hero);
        }
        if(dest==Location::Foyer&&prison.idol&&meeting.excuse<0){hero.path.clear();encounter.met=true;meeting.start(barTalk.memory);}
        if(dest==Location::Shipyard)shipyardDiscovered=true;
        // EN 85 inicia LS 202 antes de situar a Guybrush en el objeto de
        // entrada. Al salir del bosque su punto temporal es (274,107).
        if(dest==Location::Island)enterRoad(walkTarget(island::walkmap,beforeEntry).point);
    }
    void toMap(Point point){arrive(Location::Island,point,point);}
    void toMap(island::Landmark entry){arrive(Location::Island,{},{},entry);}
    void enterForest(int dest,int entry){
        forest.eastBank=dest==207&&int(location)==212;
        for(auto& obj:forest.get(dest).room->objects)if(obj.id==entry){
            arrive(Location(dest),obj.approach,obj.approach,entry);
            return;
        }
        missingRoom=dest;
    }
    void narrate(woods::Line id){
        const auto& lines=woods::lines.at(id);
        if(woods::contains(int(location))&&lines.size()==1)
            talk.pages.sayInterruptible(Voice::Player,lines.front());
        else for(const auto& page:lines)message(page);
    }
    // OC 660. Las tres impresiones dirigidas al actor 252 esperan una
    // pulsación. Durante la espera, la sala conserva el último fotograma.
    static constexpr int rootCue=660,diskCue=661;
    bool rootSequence()const{
        return int(location)==204&&!talk.pages.empty()&&
               (talk.pages.current().cue==rootCue||talk.pages.current().cue==diskCue);
    }
    bool diskPrompt()const{return rootSequence()&&talk.pages.current().cue==diskCue;}
    void inspectRoot(){
        using enum woods::Line;
        if(forest.rootSeen){narrate(ordinary);return;}
        forest.rootSeen=true;
        auto say=[&](woods::Line id,int pose=0,int cue=rootCue){
            for(const auto& row:woods::lines.at(id))talk.pages.say(Voice::Player,row,pose,0,cue);
        };
        auto wait=[&](int steps,int pose=11){talk.pages.say(Voice::Player,U"",pose,steps,rootCue);};
        say(root);
        wait(ScriptClock::cycles(4)+ScriptClock::delay(30));
        say(tunnel,11);say(enter,11);
        wait(ScriptClock::delay(30));
        for(auto id:{disk22,disk36,disk114})say(id,11,diskCue);
        wait(ScriptClock::delay(30));wait(ScriptClock::cycles(1),0);
        say(pity);
    }
    bool returningInWoods=false;
    // LS 205 mueve el cartel y detiene la rotación. LS 203/204 ven su
    // terminación en el siguiente ciclo, cambian el puente y restauran el tema.
    static constexpr int signShift=ScriptClock::delay(30);
    static constexpr int signSpin=signShift+ScriptClock::cycles(1);
    static constexpr int signStop=signSpin+ScriptClock::delay(80);
    static constexpr int signBridge=signStop+ScriptClock::cycles(1);
    static constexpr int signEnd=signBridge+ScriptClock::delay(30);
    void turnSign(){
        signTicks=signEnd;
        effects.stop(sounds::effect0035);
        effects.stop(sounds::effect0036);
        effects.stop(sounds::effect0037);
        effects.play(sounds::effect0035);
    }
    void forestAction(int id,Verb verb){
        using enum woods::Line;
        int here=int(location);
        if(verb==Verb::Walk){
            if(id==719&&haveCrew()&&!hideoutSeen){
                hideoutSeen=true;location=Location::Ship;showHideout=true;return;
            }
            if(id==727||id==719){
                toMap(island::Fork);
                housePath.begin(hero,id==719?island::HousePath::FromHouse:island::HousePath::FromTreasure);
                return;
            }
            if(!woods::contains(here))return;
            for(const auto& exit:forest.get(here).exits)if(exit.id==id){
                if(here==215&&id!=668){
                    if(!vendor.owns&&!forest.explored&&!(id==666&&trail.room())){
                        // OC 669 llama a LS 200 para volver a la parte visible.
                        if(id==669){
                            returningInWoods=true;
                            forestPath.go(hero,room(),{20,110});
                        }else{hero.facing=Front;narrate(needMap);}
                        return;
                    }
                    forest.explored=true;
                }
                if(exit.destination==85)toMap(island::Fork);
                else if(exit.destination==64){
                    arrive(Location::Treasure,treasure::approach727,treasure::approach727,exit.entry);
                    hero.facing=Front; // 7BBA, frente al acceso 727 que mira al fondo.
                }else if(exit.destination==61)arrive(Location::Master,master::approach719,exit.walk,exit.entry);
                else enterForest(exit.destination,exit.entry);
                return;
            }
        }
        // OC 662 solo atiende 4, 6, 7 y 8 además de Mirar.
        if(id==662&&(verb==Verb::Push||verb==Verb::Pull||verb==Verb::Use||verb==Verb::TurnOn)){
            turnSign();
        }else if(id==659&&verb==Verb::Take){
            if(here!=215)narrate(flowers);
            else if(forest.petal)narrate(already);
            else forest.petal=true;
        }else if(id==726&&verb==Verb::Use)narrate(shovel);
        else if(verb==Verb::Look)switch(id){
            case 656:narrate(camp);break;
            case 657:narrate(plant);break;
            case 658:narrate(bones);break;
            case 659:narrate(here==215?yellow:red);break;
            case 660:inspectRoot();break;
            case 662:narrate(danger);break;
            case 663:narrate(roots);break;
            case 724:narrate(legend);narrate(reminder);break;
            case 725:narrate(plaque);break;
            case 726:narrate(cross);break;
            default:if(location==Location::Treasure)reject(verb);break;
        }else if(woods::contains(here)||location==Location::Treasure)reject(verb);
    }
    void visit(int id){
        switch(id){
        case island::Town:if(!interceptDock(false))arrive(Location::Dock,dock::approach435,{307,133});break;
        case island::Lookout:arrive(Location::Lookout,approach496,{228,141},path);break;
        case island::Circus:arrive(Location::Clearing,clearing::approach623,{430,130});break;
        case island::Island:case island::Coast:
            arrive(Location::Shore,shore::approach597,{22,134});break;
        case island::Bridge:enterBridge(hero.pos.x>=170);break;
        case island::Lights:
            arrive(Location::Shipyard,shipyard::approach679,{53,121});
            yard.enter(hero,barTalk.memory.allTrials(),purse,voodoo.chicken);break;
        case island::House:
            if(!toll.paid)enterBridge(false);
            else{
                // OC 593. Al salir del mapa se fija el pie de la puerta, sin marcha.
                arrive(Location::Gym,gym::approach593,gym::approach593,593);
                hero.facing=Back;
            }
            break;
        case island::HiddenTrail:housePath.begin(hero,island::HousePath::ToHouse);break;
        case island::Fork:enterForest(218,668);break;
        }
    }
    bool inIntro()const{return location==Location::Lookout&&!freeWalk&&!openingScene.done();}
    void selectVerb(Verb verb){
        actions.issued.clear();
        spadeSelected=false;
        food.selected=-1;
        actions.selected=verb;
    }
    // SC 2 comprueba la máscara completa antes de resolver el verbo 9.
    bool darkLook(Verb verb){
        if(screen.lights!=0||verb!=Verb::Look)return false;
        clearSentence();
        landing.selectedItem=landing.gap.selected=0;
        refusal(onIsland()?landing.text:talk.pages,"dark");
        return true;
    }
    void reject(Verb verb,bool bird=false){
        if(verb==Verb::Walk)return;
        if(bird)refusal(talk.pages,"parrot");
        else refusal(talk.pages,verb);
        clearSentence();
    }
    void respond(const char* key,Voice voice=Voice::Player){
        for(const auto& page:replies::lines.at(key))talk.pages.say(voice,page);
    }
    void message(std::u32string text){talk.pages.say(Voice::Player,std::move(text));}
    const char* posterText()const{
        // OC 438 da prioridad a las noticias sobre Elaine y después a la prueba del ídolo.
        if(plunge.hasLetter||heardAbduction)return "posterRescue";
        const auto& memory=barTalk.memory;
        if(memory.trials.at(int(tavern::Trial::Idol))>=tavern::Progress::Acquired)return "posterLove";
        if(!memory.knowsRejection)return "posterElection";
        return memory.heardChuck||training.trained?"posterChuck":"posterPirate";
    }
    void enterDock(){
        arrive(Location::Dock,dock::approach435,{346,133});
        // La entrada ya avanzó un ciclo antes de mostrar la sala. LS 202
        // fija 12/4 después, sin cambiar el vector del tramo hasta X=21.
        hero.facing=Right; // opuesta a la orientación de 435
        dockPath.speed={8,2};
        for(int i=0;i<isla::ScriptClock::cycles(1);++i)dockPath.RoomWalk::step(hero,room());
    }
    bool aboard()const{return departure::onShip(location);}
    void narrateShip(const char* key){
        for(auto& text:departure::lines.at(key))
            talk.pages.sayWrapped(Voice::Player,text,prologue::smallFont,screen.actorSpeechWidth(hero.pos));
    }
    // OC 176 y la entrada Usar de OC 267 terminan sin WaitForMessage.
    void shipRemark(const char* key){
        talk.pages.sayInterruptible(Voice::Player,departure::lines.at(key).front());
        talk.pages.wrapCurrent(prologue::smallFont,screen.actorSpeechWidth(hero.pos));
    }
    void inspectHoldRope(){
        for(auto text:departure::lines.at("holdRopeLook")){
            auto pos=text.find(U"{objeto}");
            if(pos!=text.npos)text.replace(pos,8,departure::lines.at("holdRopeName").at(supplies.cuts));
            message(text);
        }
    }
    void enterCabin(){
        arrive(Location::Cabin,departure::cabin::approach90,{160,140});
    }
    void setSail(){
        supplies.holdRandom=voyage.menuRandom;
        voyage.mode=departure::Voyage::Mode::Idle;
        shop.spade.held=shop.blade.held=estateState.vase=prison.idol=false;
        if(food.place[Kitchen::Meat]==Kitchen::Bag)food.place[Kitchen::Meat]=Kitchen::Consumed;
        prison.mugs.leaveBehind();
        enterCabin();
        cargoList=townList;
        cargoScroll=cargoList?std::min(townScroll,lastOffset(int(packedCargo().size()))):0;
        townList=false;townScroll=0;
        // EN 7 coloca al protagonista sobre OC 90 y LS 200 cede dos
        // veces. Al volver por la puerta desde cubierta no se ejecuta LS 200.
        auto door=walkTarget(room().map,departure::cabin::approach90);
        hero.pos=walkTarget(room().map,door.point,door.area).point;
        hero.facing=Back;hero.pose=5;hero.tick=0;
        cabin.entry.reset(hero,room());
        cabin.age=0;cabin.arrival=true;
    }
    bool lostRemark()const{
        return location==Location::Cabin&&!talk.pages.empty()&&talk.pages.current().cue==200;
    }
    void stepCabinEntry(){
        // El control ya está disponible en la segunda cesión. Si se
        // redirige la marcha, WaitForActor espera el nuevo destino.
        constexpr int cycle=ScriptClock::cycles(1);
        ++cabin.age;
        if(lostRemark())talk.pages.step();
        if(cabin.age<=cycle)return;
        if(cabin.age==cycle+1&&!cabin.redirected)cabin.entry.go(hero,room(),{160,140});
        if(cabin.entry.moving(hero)){
            cabin.entry.step(hero,room());
            return;
        }
        if(cabin.age%cycle)return;
        if(pending){
            // SC 2 conserva el gesto 10 antes de abrir o recoger.
            if(cabin.reach){
                if((cabin.reach-=cycle)>0)return;
                hero.pose=0;
            }else if(pendingAction==Verb::Open||pendingAction==Verb::Close||pendingAction==Verb::Take){
                hero.pose=10;hero.tick=0;
                cabin.reach=ScriptClock::delay(20);
                return;
            }
            auto target=pending;
            pending=nullptr;
            interact(*target,pendingAction);
        }
        cabin.redirected=false;
        if(!cabin.arrival)return;
        cabin.arrival=false;
        if(location!=Location::Cabin)return;
        // animateCostume(246) y printEgo sin WaitForMessage. La última
        // cesión mantiene la línea mientras termina el gesto de hablar.
        hero.facing=isla::WalkCycle::turnToward(hero.facing,Front);
        if(hero.facing!=Front)cabin.turn=cycle;
        auto& line=departure::lines.at("lost").front();
        talk.pages.clear();
        talk.pages.sayInterruptible(Voice::Player,line,0,200,isla::TextSpeed::ticks(int(line.size()))+cycle);
    }
    void useCereal(){
        if(supplies.prize)narrateShip("full");
        else supplies.eat();
    }
    void visitShip(Location dest,Point pos){
        // OC 111 entra por la puerta. EN de la cocina solo precarga el 115.
        // El regreso de SC 105 durante la receta no pasa por esta puerta.
        stew.quietReturn=dest==Location::Galley&&stew.complete()&&!stew.seen;
        arrive(dest,pos,pos);
    }
    bool burned(int id)const{return (supplies.burnt&supplies.burnBit(id))!=0;}
    bool looseSupply(int id)const{
        return (location==Location::Hold&&id==108&&!supplies.wine)||
               (location==Location::Galley&&id==951&&!supplies.flame);
    }
    bool shipTarget(int id)const{
        return (location==Location::Galley&&id==176)||(location==Location::Deck&&(id==260||id==264));
    }
    bool lostCargo(int id)const{return burned(id)||stew.discarded(id);}
    bool carriesRecipe()const{return supplies.paper&&!lostCargo(91);}
    void fireAction(Verb verb,int item){
        if(verb==Verb::Look){narrateShip("fireLook");return;}
        if(verb!=Verb::Use||item<=0){narrateShip("fireHot");return;}
        if(int bit=supplies.burnBit(item)){
            if(item==449&&stew.keptMap)narrateShip("burnMap");
            if(item==683)narrateShip("burnAll");
            supplies.burnt|=bit;
            supplies.flame=true;
            cabin.page=5;
        }else narrateShip(item==182?"burnFood":item==105?"burnSelf":item==95?"burnLater":
                         item==951?"alreadyBurning":"fireWontLight");
    }
    void lightFuse(){
        if(!supplies.fuse||supplies.burning)return;
        supplies.fusePose=0;supplies.burning=1;
        effects.play(sounds::effect0030);
    }
    void clearFuse(){
        effects.stop(sounds::effect0030);
        supplies.fuse=false;supplies.burning=supplies.fusePose=0;
    }
    // OC 265. La boquilla comprueba primero si ya se ha avistado tierra.
    void enterCannon(){
        if(!supplies.burning)narrateShip("cannonDanger");
        else if(!stew.seen)narrateShip("cannonAtSea");
        else if(!supplies.loaded){clearFuse();narrateShip("cannonMisfire");}
        else if(!supplies.pan)narrateShip("cannonNoPan");
        else{
            clearSentence();
            crossing.motion.reset(hero,room());
            crossing.motion.go(hero,room(),departure::deck::approach265);
            supplies.launch=-1;
        }
    }
    void usePan(){
        if(location!=Location::Deck){narrateShip("wearPan");return;}
        if(!supplies.burning&&supplies.fuse&&supplies.flame&&supplies.loaded)lightFuse();
        if(supplies.burning)enterCannon();
        else narrateShip("wearPan");
    }
    void cannonAction(int id,Verb verb,int item,bool targetFirst){
        using enum Verb;
        if(id==260){
            if(!supplies.fuse)return;
            if(verb==Take)clearFuse();
            else if(verb==Use&&item==951&&supplies.flame)lightFuse();
            else if(verb==Use)refusal(talk.pages,verb);
        }else if(id==264){
            if(verb==Look)narrateShip(supplies.fuse?"cannonNeedFire":"cannonNeedFuse");
            if(verb!=Use)return;
            // OC 95 llama a LS 250. En sentido inverso decide OC 264.
            if(!targetFirst&&item==95&&supplies.holdRope&&!supplies.burning){
                supplies.rigging=departure::CannonTiming::cycle;
                hero.pose=10;hero.tick=0;
                supplies.fuse=true;supplies.fusePose=0;
                supplies.cuts=std::min(5,supplies.cuts+1);
            }else if(item==105)narrateShip("cannonPowder");
            else if(item>0)narrateShip("cannonWrong");
            else if(supplies.fuse)lightFuse();
            else narrateShip("cannonNoFuse");
        }else if(verb==Look&&!supplies.burning)narrateShip("cannonDeja");
        else if(verb==Use||verb==Look){
            if(item==105&&stew.portion){
                supplies.loading=3*departure::CannonTiming::cycle;
                hero.facing=Back;hero.pose=12;hero.tick=0;
            }else if(item>0)narrateShip("cannonWrong");
            else enterCannon();
        }
    }
    void beginFlight(){
        clearFuse();
        supplies.launch=0;supplies.loaded=false;
        cabin.page=0;
        talk.pages.clear();
        arrive(Location::Beach,{344,105},{344,105});
        landing.enter(departure::Landing::Flight);
        landedBag=true;
        islandList=cargoList;
        islandScroll=islandList?std::min(cargoScroll,lastOffset(int(islandEntries().size()))):0;
    }
    bool stepCannon(){
        using T=departure::CannonTiming;
        auto& s=supplies;
        s.resumeFuse();
        if(s.blast&&++s.blast>T::smoke)s.blast=0;
        // LS 251 avanza en paralelo con la carga y la entrada del pasajero.
        if(s.burning&&++s.burning==T::timeout+1){
            bool charged=s.loaded;
            s.loaded=false;
            if(!charged||!s.launch)clearFuse();
            if(charged&&!s.launch){
                s.blast=1;
                effects.play(sounds::effect0029);
            }
        }
        if(s.preparingCannon()){
            ++hero.tick;
            if(s.rigging&&!--s.rigging)hero.pose=hero.tick=0;
            if(s.loading&&!--s.loading){
                auto before=shipPickups();
                s.loaded=true;stew.portion=false;
                updateCargo(before);
                hero.pose=hero.tick=0;
            }
            return true;
        }
        if(s.launch){
            if(s.launch<0){
                // SC 104, 0014–0022. Las dos esperas son consecutivas.
                // La marcha y la panorámica empiezan en el mismo ciclo.
                int elapsed=-s.launch-1;
                bool settled=isla::FollowCamera::pan(screen.camera,192,elapsed);
                if(settled&&!crossing.motion.moving(hero)){
                    s.launch=1;hero.facing=Front;
                }else{
                    crossing.motion.step(hero,room());
                    --s.launch;
                }
            }else if(++s.launch==T::report+1){
                effects.play(sounds::effect0029);
            }else if(s.launch>T::flight)beginFlight();
            return true;
        }
        return false;
    }
    // OC 670 rechaza el caldero. En el orden inverso es OC 176 quien recibe el pétalo.
    bool shipTargetFirst=false;
    void shipAction(int id,Verb verb){
        auto before=shipPickups();
        applyShipAction(id,verb);
        updateCargo(before);
    }
    void applyShipAction(int id,Verb verb){
        using enum Verb;
        const bool targetFirst=shipTargetFirst;
        const bool usingPot=targetFirst&&id==176;
        shipTargetFirst=false;
        if(location==Location::Galley&&verb==Use&&food.usingItem==670&&!usingPot){
            food.usingItem=-1;
            refusal(talk.pages,Verb::Use);return;
        }
        // OC 88 y 108 reenvían Usar al objeto de la sala. Al no tener
        // entrada propia o devolverse mutuamente la orden, SC 2 llama a SC 3.
        if(verb==Use&&(food.usingItem==88||food.usingItem==108)){
            if(id==95&&!supplies.holdRope){supplies.holdRope=true;cabin.page=4;}
            if(id==951){food.usingItem=-1;narrateShip("refuseBurn");return;}
            if(id!=176&&id!=179&&id!=264&&id!=265&&id!=267){
                food.usingItem=-1;
                if(id!=81&&id!=165&&id!=183){refusal(talk.pages,Verb::Use);return;}
            }
        }
        if(id==179||id==260||id==264||id==265){
            int item=food.usingItem;food.usingItem=-1;
            if(id==179){if(verb!=Walk)fireAction(verb,item);}
            else cannonAction(id,verb,item,targetFirst);
            return;
        }
        if(id==176){
            if(verb==Look)shipRemark(stew.stirred?"dirty":"pot");
            if(verb==Use){
                bool before=stew.complete();
                auto item=food.usingItem;
                bool valid=!before&&supplies.paper&&
                    std::find(std::begin(departure::Stew::objects),std::end(departure::Stew::objects),item)!=std::end(departure::Stew::objects);
                if(auto reply=stew.mix(item,supplies.paper))shipRemark(reply);
                if(valid||(!before&&supplies.paper&&(item==892||stew.discarded(item)))){
                    effects.play(sounds::effect0031);
                    if(cabin.page==5&&!extraCargo())cabin.page=2;
                }
                food.usingItem=-1;
                if(!before&&stew.complete()){
                    effects.stop(sounds::effect0031);
                    effects.play(sounds::effect0028);
                    talk.pages.clear();
                    clearSentence();
                    crossing.start(hero);
                }
            }
            return;
        }
        if(verb==Use&&food.usingItem==175&&supplies.prize){
            if(id==85)setDoor(supplies.cupboard,true);
            else if(supplies.identified)narrateShip("wrongKey");
            food.usingItem=-1;
            return;
        }
        switch(id){
            case 94:
                if(verb==Look)narrateShip("barrels");
                if(verb==Take||verb==Open){narrateShip(stew.takePortion());cabin.page=4;}
                break;
            case 268:
                if(verb==Look||verb==Walk)narrateShip(verb==Look?"bargain":"far");
                break;
            case 267:
                if(verb==Talk){
                    hero.facing=Right;
                    mutiny.talk(stew.seen,talk.pages,training.record.scriptRandom);
                }else if(verb==Look)mutiny.inspect(talk.pages,false);
                else if(verb==Push||verb==Pull){
                    mutiny.inspect(talk.pages,true);
                }else if(verb==Use){
                    shipRemark(food.usingItem==95?"crewRope":food.usingItem>0?"crewUse":"crewAlone");
                    food.usingItem=-1;
                }
                break;
            case 262:if(verb==Walk)visitShip(Location::Passage,departure::passage::approach109);break;
            case 109:if(verb==Walk)visitShip(Location::Deck,departure::deck::approach262);break;
            case 110:if(verb==Walk)visitShip(Location::Hold,departure::hold::approach93);break;
            case 93:if(verb==Walk)visitShip(Location::Passage,departure::passage::approach110);break;
            case 111:if(verb==Walk)visitShip(Location::Galley,departure::galley::approach184);break;
            case 184:
                if(verb==Walk){hero.pose=12;crossing.enter(departure::PassageScene::Ladder);}
                break;
            case 266:
                if(verb==Walk)visitShip(Location::Mast,departure::mast::approach250);
                if(verb==Take)narrateShip("tied");
                break;
            case 250:
                if(verb==Look)narrateShip("balloon");
                else visitShip(Location::Deck,departure::deck::approach266);
                break;
            case 251:
                if(verb==Look)narrateShip("flag");
                if(verb==Take){supplies.flag=true;cabin.page=4;}
                break;
            case 112:if(verb==Look||verb==Open)narrateShip(verb==Look?"sick":"shut");break;
            case 96:
                if(verb==Open||verb==Close)setDoor(supplies.locker,verb==Open);
                if(verb==Look){
                    narrateShip(!supplies.locker?"oldChest":supplies.wine?"noWine":"wine");
                    if(supplies.locker){supplies.wine=true;cabin.page=4;}
                }
                break;
            case 95:
                if(verb==Look)inspectHoldRope();
                if(verb==Take){supplies.holdRope=true;cabin.page=4;}
                break;
            case 108:
                if(verb==Look||verb==Open||verb==Close)
                    narrateShip(verb==Open?"wineOpen":verb==Close?"wineClose":"wineLook");
                else if(verb!=Walk)refusal(talk.pages,verb);
                break;
            case 951:
                if(verb==Look)narrateShip("burningMassLook");
                else if(verb!=Walk)refusal(talk.pages,verb);
                break;
            case 98:
                if(verb==Open||verb==Look)narrateShip(verb==Open?"emptyBarrelsOpen":"emptyBarrelsLook");
                break;
            case 106:
                if(verb==Open||verb==Look)narrateShip(verb==Open?"rustedChestsOpen":"rustedChestsLook");
                break;
            case 97:case 107:
                if(verb==Look||verb==Open)narrateShip(id==97?(verb==Open?"rustLocked":"rusty"):(verb==Open?"blackLocked":"blackChest"));
                break;
            case 181:if(verb==Open||verb==Close)setDoor(supplies.pantry,verb==Open);break;
            case 182:case 969:
                if(verb==Look)narrateShip("cereal");
                if(verb==Take||verb==Open){
                    cabin.page=3;
                    if(verb==Open)useCereal();
                    else supplies.cereal=true;
                }
                break;
            case 183:
                if(verb==Take){supplies.pan=true;cabin.page=4;}
                if(verb==Look||verb==Use)narrateShip(verb==Look?"saucepan":"wearPan");
                break;
            case 87:
                if(verb==Look)narrateShip("metal");
                if(verb==Take||verb==Open)supplies.startCarrying(hero);
                break;
            case 83:
                if(verb==Open||verb==Close)supplies.open=verb==Open;
                if(verb==Take)narrateShip("heavy");
                if(verb==Look){
                    if(!supplies.open)narrateShip("moved");
                    else if(supplies.paper)narrateShip("noLoot");
                    else{
                        supplies.paper=true;cabin.page=3;
                        supplies.chestDelay=ScriptClock::cycles(1)+supplies.chestGesture;
                        narrateShip("paper");
                    }
                }
                break;
            case 81:
                if(verb==Take)cabin.pen=true;
                else if(verb==Look||verb==Use)narrateShip(verb==Look?"pen":"write");
                break;
            case 88:if(verb==Take)cabin.ink=true;break;
            case 82:
                if(verb==Open||verb==Close)cabin.chest=verb==Open;
                if(verb==Look)narrateShip(cabin.chest?"chestEmpty":"chest");
                break;
            case 85:
                if(verb==Look)narrateShip("cupboard");
                if(verb==Open)narrateShip(supplies.cupboard?"already":"locked");
                if(verb==Close)setDoor(supplies.cupboard,false);
                break;
            case 89:
                if(verb==Open||verb==Close)cabin.drawer=verb==Open;
                if(verb==Look){
                    narrateShip(!cabin.drawer?"drawer":cabin.book?"empty":"book");
                    if(cabin.drawer)cabin.book=true;
                }
                break;
            case 90:
                if(verb==Walk||verb==Open){
                    cabin.door=true;
                    arrive(Location::Deck,departure::deck::approach261,departure::deck::approach261);
                }
                break;
            case 261:
                if(verb==Open||verb==Close)setDoor(cabin.door,verb==Open);
                if(verb==Walk&&cabin.door)enterCabin();
                break;
            case 165:if(verb==Look||verb==Use)narrateShip(verb==Look?"sheets":"rest");break;
        }
    }
    // SC 104 retira parte del equipaje al terminar el viaje. Conservar
    // el historial de la receta en el guardado, sin ofrecer esos objetos.
    static constexpr int fruitPage=7, luggagePage=8;
    // LS 210 entrega el objeto 892. SC 104 lo conserva al desembarcar.
    bool hasStapleRemover()const{return estateState.raided&&!stew.toolDiscarded;}
    bool hasToolPage()const{return hasStapleRemover()||landing.atlas.hasFortItems();}
    const std::u32string& stapleReply(bool secondary)const{
        return estate::foyer::script.at(!secondary&&actions.selected==Verb::Use?"toolUse":"toolLook").front();
    }
    bool hasLuggage()const{return cabin.ink||(shop.mintBought&&!landing.mintsGiven)||treasureShirt();}
    int lastIslandPage()const{return hasLuggage()?luggagePage:hasToolPage()?6:lastGearPage();}
    int lastGearPage()const{return landing.atlas.magnet.tools?5:landing.atlas.tribe.guide?4:landing.atlas.tribe.items()?3:landing.gear()?2:1;}
    struct CargoEntry { int page,row,id; std::u32string name; };
    std::array<std::u32string,5> islandBag()const{return islandBag(cabin.page);}
    std::array<std::u32string,5> islandBag(int page)const{
        if(weddingRoom(location)){
            const auto& finale=landing.atlas.wedding.finale;
            std::array<std::u32string,5> labels{};
            int i=0;
            for(auto& slot:finale.inventory(screen,purse))labels[i++]=std::move(slot.name);
            return labels;
        }
        if(page==luggagePage)return {cabin.ink?U"tinta":U"",shop.mintBought&&!landing.mintsGiven?U"pastillas de menta":U"",
                                      treasureShirt()?U"camiseta del tesoro":U"",U"",U""};
        if(page==fruitPage){
            std::array<std::u32string,5> items{};
            for(int i=0;i<5;++i)if(landing.heldFruit()&(1u<<i))
                items[i]=departure::GroveVisit::bananas[i]<298?U"plátano (playa)":U"plátano (aldea)";
            return items;
        }
        if(page==6){
            const auto& atlas=landing.atlas;
            return {atlas.hasOptic()?departure::lines.at(atlas.optic==departure::Atlas::Lens?"lensName":"opticName").front():U"",
                    atlas.powder?U"puñado de pólvora":U"",atlas.cannonball?U"bala de cañón":U"",hasStapleRemover()?prison.title(892):U"",U""};
        }
        if(page==5)return {U"herramientas fantasma",landing.atlas.home.bottle?U"botella m\u00e1gica de seltz":landing.atlas.cargo.root?U"ra\u00edz vud\u00fa":U"",U"",U"",U""};
        if(page==4)return {landing.atlas.navigatorTalk.worn?U"collar en Guybrush":U"collar en navegante",landing.atlas.cargo.feather?U"pluma fantasma":U"",landing.atlas.cargo.jug?U"jarra de grog":U"",landing.atlas.magnet.key?U"llave fantasma":U"",landing.atlas.magnet.grease?U"masa de manteca":U""};
        if(page==3)return {landing.atlas.tribe.skull?U"calavera":U"",landing.atlas.tribe.picker?U"recoge-plátanos":U"",landing.atlas.tribe.idol?U"mini-ídolo":U"",landing.atlas.tribe.key?U"llave de Cabeza de Mono":U"",landing.atlas.tribe.guide?U"cabeza de navegante":U""};
        if(page==2)return {(landing.gap.held&1)?U"cuerda":U"",(landing.gap.held&2)?U"cuerda":U"",
                                landing.gap.oars?U"remos":U"",landing.atlas.title(),landing.atlas.rockName()};
        if(!page)return {landing.fruitName(),yard.compass?U"brújula magnética":U"",
            yard.card&&!lostCargo(683)?U"tarjeta de visita":U"",!lostCargo(721)&&carla.hasShirt(barTalk.memory)?U"camiseta":U"",
            plunge.hasLetter&&!lostCargo(940)?pier::lines.at("letter").front():U""};
        return {departure::leaflets[0].label,(landing.atlas.tribe.guide||landing.atlas.tribe.phase==departure::VillageVisit::GivingGuide)?U"":departure::navigationLeaflet.label,departure::leaflets[2].label,
                !lostCargo(80)&&cabin.book?U"libro polvoriento":U"",purse.name()};
    }
    // La fila seleccionada depende del puzle. El equipo del navegante se
    // resalta aparte porque llevarlo puesto no inicia una orden.
    bool flintSelection()const{
        int id=landing.selectedItem;
        return (landing.atlas.notes&16)&&actions.selected==Verb::Use&&
               (id==163||(id==800&&location==Location::River));
    }
    static constexpr int islandIds[][5]={{273,800,683,721,940},{859,860,861,80,497},{582,842,253,292,163},
                                        {317,321,738,277,311},{312,780,762,759,775},{749,783},{843,845,846,892},{273,274,275,298,299},{88,409,729}};
    int islandSelection()const{
        if(actions.selected!=Verb::Give&&actions.selected!=Verb::Use)return -1;
        if(weddingRoom(location))return landing.selectedItem==783?int(purse.balance>0):landing.selectedItem==497?0:-1;
        if(location==Location::Grove&&landing.visit.offer!=departure::GroveVisit::None)
            return landing.visit.offeredRow;
        if(cabin.page==2&&location==Location::Crack&&landing.gap.selected)
            return landing.gap.selected==1?0:1;
        if(!landing.selectedItem)return -1;
        if(location==Location::CaptainRoom&&landing.selectedItem==759)return -1;
        if(cabin.page>=0&&cabin.page<=luggagePage)
            for(int row=0;row<5;++row)if(islandIds[cabin.page][row]==landing.selectedItem)return row;
        return -1;
    }
    Actions islandActions(const std::array<std::u32string,5>& bag,int row)const{
        auto panel=actions;
        auto p=panel.cursor;
        const auto& finale=landing.atlas.wedding.finale;
        if(finale.active()){
            panel.selected=finale.verb;
            if(finale.stage==departure::Finale::Ready)for(auto& slot:inventorySlots()){
                if(slot.id==finale.selected){
                    panel.firstItem=slot.name;
                    panel.link=panel.selected==Verb::Give?U"a":U"con";
                }else if(slot.contains(p)){
                    panel.inventoryTarget=slot.name;
                    panel.inventoryId=slot.id;
                }
            }
            if(finale.selected==907&&!finale.beer){
                panel.firstItem=U"cerveza de raíz";panel.sourceObject=907;
                panel.link=panel.selected==Verb::Give?U"a":U"con";
            }
            return panel;
        }
        if(weddingRoom(location)||(islandList&&islandInventory())){
            int selected=weddingRoom(location)?landing.selectedItem:islandSelectedId();
            for(auto& slot:inventorySlots())if(slot.contains(p)&&slot.id!=selected){
                panel.inventoryTarget=slot.name;
                panel.inventoryId=slot.id;
            }
        }else if(p.x>=157&&p.x<320&&p.y>=153&&p.y<198){
            int hover=(p.y-153)/9;
            if(hover!=row&&!bag[hover].empty()){
                panel.inventoryTarget=bag[hover];
                if(cabin.page==fruitPage)panel.inventoryId=departure::GroveVisit::bananas[hover];
                else if(cabin.page>=0&&cabin.page<=luggagePage&&cabin.page!=fruitPage)panel.inventoryId=islandIds[cabin.page][hover];
            }
        }
        int id=landing.selectedItem;
        if(row>=0){
            panel.firstItem=bag[row];
            if(location==Location::Crack&&landing.gap.selected)id=row==0?582:842;
        }else if(id==88&&panel.selected==Verb::Use){
            panel.firstItem=U"tinta";
        }else if(flintSelection()){
            panel.firstItem=id==163?landing.atlas.rockName():U"brújula magnética";
        }else if(location==Location::CaptainRoom&&id==759&&panel.selected==Verb::Use){
            // La llave aún cuelga en la pared. El segundo objeto se busca en la bolsa.
            for(auto& obj:departure::captainRoom::scene.objects)if(obj.id==759)panel.firstItem=obj.name;
            panel.sourceObject=759;
        }else if(location==Location::Grove&&landing.visit.offer==departure::GroveVisit::Scenery&&panel.selected==Verb::Give){
            panel.sourceObject=landing.visit.offeredDoor;
            for(auto& obj:departure::grove::scene.objects)if(obj.id==panel.sourceObject)panel.firstItem=obj.name;
        }else if(location==Location::Pond&&id==583&&panel.selected==Verb::Give){
            for(auto& obj:departure::pond::scene.objects)if(obj.id==583)panel.firstItem=obj.name;
            panel.sourceObject=583;
        }
        if(!panel.firstItem.empty()){
            if(panel.selected==Verb::Give)panel.link=U"a";
            else if(flintSelection()||id==843||id==845)panel.link=U"con";
            else if(id==800&&location==Location::CaptainRoom&&!landing.atlas.magnet.key)panel.link=U"con";
            else if(auto it=useLinks.find(id);it!=useLinks.end())panel.link=it->second;
        }
        panel.allowed=[this,second=!panel.firstItem.empty()](int id){return commandTarget(id,second);};
        panel.suggest=[this](int id){return suggestedVerb(id);};
        return panel;
    }
    void readIslandLeaflet(int row){
        landing.selectedItem=landing.gap.selected=0;
        for(auto& page:departure::lines.at(departure::leaflets[row].title))
            landing.text.say(Voice::Player,page);
        actions.selected=Verb::Walk;
    }
    template<class Item>
    void addCardCopies(std::vector<Item>& entries)const{
        if(!yard.card||yard.cardSlots()<2)return;
        auto found=std::find_if(entries.begin(),entries.end(),[](auto& e){return e.id==683;});
        // La chimenea o la olla pueden haber consumido todas las tarjetas.
        if(found==entries.end())return;
        const auto first=*found;
        entries.insert(entries.end(),yard.cardSlots()-1,first);
    }
    std::vector<CargoEntry> islandEntries()const{
        std::vector<CargoEntry> entries;
        auto append=[&](int page){
            auto names=islandBag(page);
            for(int i=0;i<5;++i){
                if(names[i].empty()||(!page&&!i))continue;
                int id=page==fruitPage?departure::GroveVisit::bananas[i]:islandIds[page][i];
                entries.push_back({page,i,id,std::move(names[i])});
            }
        };
        append(fruitPage);
        for(int page=0;page<=lastGearPage();++page)append(page);
        if(hasToolPage())append(6);
        if(hasLuggage())append(luggagePage);
        addCardCopies(entries);
        if(landedBag){
            // SC 104 quita solo los objetos descartados. Los supervivientes
            // conservan el orden del barco, incluso al cambiar de capítulo.
            auto first=entries.begin();
            for(auto& slot:packedCargo()){
                auto pos=std::find_if(first,entries.end(),[&](auto& e){return e.id==slot.id;});
                if(pos==entries.end())continue;
                std::rotate(first,pos,pos+1);
                ++first;
            }
        }
        islandOrder.arrange(entries);
        return entries;
    }
    departure::IslandOrder islandOrder;
    // La cartera tiene un puesto reservado desde EN 38. El dueño 13
    // de la olla y el 14 de las mentas conservan los puestos temporalmente.
    InventoryOrder townOrder;
    std::array<int,5> townLoot()const{
        auto items=prison.inventory(estateState.raided,shop);
        // LS 217 quita 884 en el vestíbulo. LS 203 de 42 recoge 586,
        // que se entrega a los piratas en LS 220, 1566.
        if(items[3]==884){
            auto stage=barTalk.memory.trials[int(tavern::Trial::Idol)];
            if(stage==tavern::Progress::Acquired)items[3]=586;
            if(stage==tavern::Progress::Accepted)items[3]=0;
        }
        return items;
    }
    struct TownSnapshot {
        std::array<int,26> ids;
        int extraCards;
        bool operator==(const TownSnapshot&)const=default;
    };
    TownSnapshot townSnapshot()const{
        auto kitchenItem=[&](int i,int id){
            return food.place[i]==Kitchen::Bag||food.place[i]==Kitchen::Stew?id:0;
        };
        auto mug=[&](int id){return prison.mugs.state(id)==grog::State::Bar?0:id;};
        auto loot=townLoot();
        return {{
            kitchenItem(Kitchen::Meat,331),kitchenItem(Kitchen::Pan,333),kitchenItem(Kitchen::Fish,378),
            carla.hasShirt(barTalk.memory)?721:0,vendor.owns?449:0,forest.petal?670:0,
            shop.spade.held?410:0,shop.blade.held?402:0,excavation.complete?729:0,
            voodoo.chicken?391:0,estateState.vase?630:0,shop.hasCredit()?411:0,
            pirates.minutes?472:0,shop.mintBought?409:0,
            // LS 210 del vestíbulo entrega los cuatro objetos en este orden.
            loot[0],loot[1],loot[2],loot[3],plunge.hasLetter?940:0,
            mug(373),mug(374),mug(375),mug(376),mug(377),
            yard.cardSlots()?683:0,yard.compass?800:0
        },std::max(0,yard.cardSlots()-1)};
    }
    static std::vector<int> townIds(const TownSnapshot& snapshot){
        std::vector<int> ids;
        for(int id:snapshot.ids)if(id)ids.push_back(id);
        ids.insert(ids.end(),snapshot.extraCards,683);
        return ids;
    }
    std::vector<int> carriedTownIds()const{
        if(!aboard()&&!onIsland())return townIds(townSnapshot());
        std::vector<int> ids;
        for(auto& entry:manifestEntries()){
            switch(entry.id){
            case 391:case 721:case 729:case 670:case 892:case 940:case 409:
            case 800:case 683:case 449:ids.push_back(entry.id);break;
            }
        }
        return ids;
    }
    template<class Event>
    void trackTownItems(Event event){
        auto before=townSnapshot();
        bool hadCard=yard.card;
        event();
        if(aboard()||onIsland())return;
        auto after=townSnapshot();
        if(before==after)return;
        // OC 329 consume el primer 683, incluso si hay otros tras la brújula.
        if(hadCard&&!yard.card)townOrder.removeFirst(683);
        bool picked=townOrder.update(townIds(before),townIds(after));
        if(townList){
            int count=int(townEntries().size());
            townScroll=picked?lastOffset(count):offset(count);
        }
    }
    void orderFromTown(std::vector<CargoEntry>& entries)const{
        if(townOrder.acquired().empty())return;
        // LS 200 del muelle da los tres folletos después del equipo de tierra.
        townOrder.arrange(entries);
        auto last=entries.end();
        for(int id:{859,860,861}){
            auto pos=std::find_if(entries.begin(),last,[&](auto& e){return e.id==id;});
            if(pos!=last)std::rotate(pos,pos+1,last);
        }
    }
    // Los primeros planos cambian la sala visible sin cambiar la ubicación
    // del jugador. Selección 8180 en SC 49, 88–90, 100, 101, 116 y 137.
    int portraitRoom()const{
        if(location==Location::Bar&&barTalk.portrait()){
            if(barTalk.guest==tavern::Guest::Mancomb)return 79;
            if(barTalk.guest==tavern::Guest::Estevan)return 81;
            return 82;
        }
        if(location==Location::House&&house.phase==hook::House::Phase::CloseUp)return 50;
        if(meeting.phase==governor::Meeting::Portrait)return 23;
        auto& tribe=landing.atlas.tribe;
        if(landing.atlas.navigatorTalk.portrait
           ||(tribe.phase==departure::VillageVisit::GivingGuide&&tribe.delivery.closeUp()))return 86;
        return 0;
    }
    template<class Event>
    void trackInventory(Event event){
        auto origin=location;
        trackItems(event);
        if(origin!=location){
            screen.resetLights();
            // SC 6 y 7 también se ejecutan al pasar directamente a otra escena.
            // Las llegadas con puerta por arrive ya conservaron su objeto de acceso.
            if(onIsland()||location==Location::Ship||location==Location::Chapter||location==Location::Tent){
                previousRoom=origin;
                entryObject=0;
                clearSentence();
                landing.order=Verb::Walk;
                landing.selectedItem=landing.gap.selected=0;
            }
        }
        int portrait=portraitRoom();
        if(portrait!=activePortrait){
            activePortrait=portrait;
            portraitReveal.next=portrait?isla::RoomReveal::Style::Dissolve:isla::RoomReveal::Style::Direct;
            portraitReveal.begin(training.record.scriptRandom);
        }
    }
    template<class Event>
    void trackItems(Event event){
        if(!onIsland()&&!aboard()){trackTownItems(event);return;}
        if(!onIsland()||weddingRoom(location)){event();return;}
        using Order=departure::IslandOrder;
        auto before=Order::snapshot(landing);
        bool key=landing.atlas.tribe.key,notes=landing.atlas.notes!=0;
        event();
        if(!onIsland()||weddingRoom(location))return;
        auto after=Order::snapshot(landing);
        if(before==after&&key==landing.atlas.tribe.key&&notes==(landing.atlas.notes!=0))return;
        bool picked=islandOrder.history.update(Order::owned(before),Order::owned(after));
        if(islandList){
            int count=int(islandEntries().size());
            islandScroll=picked?lastOffset(count):offset(count);
        }
    }
    bool islandInventory()const{
        return onIsland()&&!weddingRoom(location)&&!mapRegion(location);
    }
    void scrollIsland(int delta){
        int count=int(islandEntries().size());
        islandList=true;
        islandScroll=std::clamp(offset(count)+delta,0,lastOffset(count));
    }
    void chooseIsland(int index,bool secondary){
        if(!secondary&&actions.selected==Verb::Walk)return;
        auto entries=islandEntries();
        int at=offset(int(entries.size()))+index;
        if(index<0||index>=cargoRows||at>=int(entries.size()))return;
        auto& item=entries[at];
        cabin.page=item.page;
        inspectIslandRow(item.row,secondary);
    }
    bool islandListKey(char code){
        if(!islandInventory()||landing.text.blocksInput()||
           (landing.controlsBusy()&&!landing.atlas.tribe.offering()))return false;
        if(code=='q'||code=='a'){scrollIsland(code=='q'?-1:1);return true;}
        if(islandList&&code>='1'&&code<='6'){chooseIsland(code-'1',false);return true;}
        return false;
    }
    int islandSelectedId()const{
        int row=islandSelection();
        if(row<0)return 0;
        if(cabin.page==fruitPage)return departure::GroveVisit::bananas[row];
        return islandIds[cabin.page][row];
    }
    void inspectIsland(Point p,bool secondary=false){
        if(weddingRoom(location)){
            if(!secondary)for(auto& slot:inventorySlots())if(slot.contains(p)){
                landing.atlas.wedding.finale.inspect(slot.id,landing.text,purse,actions.selected,landing.selectedItem);
                break;
            }
            return;
        }
        if(!islandList&&p.x>=0&&p.x<63&&p.y>=189){
            islandList=true;islandScroll=0;
            return;
        }
        if(islandList){
            if(int delta=arrowAt(p,int(islandEntries().size())))scrollIsland(delta);
            else if(int row=pointedRow(p);row>=0)chooseIsland(row,secondary);
            return;
        }
        if(p.x>=63&&p.x<150&&p.y>=189){
            if(!flintSelection()&&landing.selectedItem!=88&&!(location==Location::CaptainRoom&&landing.selectedItem==759))
                landing.selectedItem=0;
            landing.gap.selected=0;
            if(cabin.page==fruitPage||cabin.page==lastIslandPage())cabin.page=0;
            else if(cabin.page>=lastGearPage()){
                cabin.page=hasToolPage()&&cabin.page<6?6:luggagePage;
            }
            else ++cabin.page;
            return;
        }
        if(p.x<157||p.y<153||p.y>=198)return;
        inspectIslandRow((p.y-153)/9,secondary);
    }
    void inspectIslandRow(int row,bool secondary){
        if(islandBag()[row].empty())return;
        if(darkLook(secondary?Verb::Look:actions.selected))return;
        if(!secondary&&landing.atlas.tribe.offering()){
            if(actions.selected==Verb::Walk)return;
            if(actions.selected==Verb::Give){
                landing.selectedItem=islandIds[cabin.page][row];
                return;
            }
        }
        // OC 846 sin segundo objeto llega a SC 3. La piedra 163 sí
        // pide un segundo objeto y admite la bala como percutor.
        if(!secondary&&actions.selected==Verb::Use&&cabin.page==6&&row==2&&!landing.selectedItem){
            actions.selected=Verb::Walk;
            refusal(landing.text,"other");
            return;
        }
        if(!secondary&&actions.selected==Verb::Give&&!landing.atlas.tribe.offering()&&
           ((location==Location::Village&&(landing.atlas.tribe.hostsPresent()||landing.atlas.tribe.herman()))||
              departure::HermanVisit::here(location))){
            landing.selectedItem=islandIds[cabin.page][row];landing.gap.selected=0;
            return;
        }
        if(!secondary&&actions.selected==Verb::Use&&landing.selectedItem==88&&
           cabin.page>=0&&cabin.page<=luggagePage){
            int target=islandIds[cabin.page][row];
            landing.selectedItem=landing.gap.selected=0;
            if(target==88){actions.selected=Verb::Walk;return;}
            // OC 721 usa la clase 130 únicamente dentro de la cocina.
            if(target==721){
                for(const auto& t:duel::carla::lines.at("care"))landing.text.say(Voice::Player,t);
                actions.selected=Verb::Walk;return;
            }
            // OC 88 ya ha completado la orden. La brújula responde incluso
            // donde usarla sola permite elegir un segundo objeto.
            if(target==800){
                for(const auto& t:shipyard::lines.at("compassIsland"))landing.text.say(Voice::Player,t);
                actions.selected=Verb::Walk;return;
            }
            if(target!=729&&target!=892&&target!=311&&target!=312&&
               target!=859&&target!=860&&target!=861){
                landing.useInk(target,hero,location,true);
                actions.selected=Verb::Walk;return;
            }
        }
        if(!secondary&&actions.selected==Verb::Use&&landing.selectedItem==843
           &&landing.atlas.optic==departure::Atlas::Lens&&cabin.page==6&&row!=0){
            landing.atlas.useLens(location,islandIds[cabin.page][row],hero,landing.text);
            landing.selectedItem=landing.gap.selected=0;
            actions.selected=Verb::Walk;
            return;
        }
        if(!secondary&&actions.selected==Verb::Use&&(location==Location::Plaza||location==Location::Sanctuary)
           &&!(cabin.page==3&&row==4)&&cabin.page>=0&&cabin.page<=luggagePage&&cabin.page!=fruitPage&&islandIds[cabin.page][row]){
            landing.selectedItem=islandIds[cabin.page][row];
            return;
        }
        if(!secondary&&actions.selected==Verb::Use&&(landing.atlas.notes&16)&&!landing.atlas.tribe.offering()){
            auto& atlas=landing.atlas;
            const bool rock=cabin.page==2&&row==4;
            const bool compass=cabin.page==0&&row==1;
            const int first=landing.selectedItem;
            if(first==163||(rock&&first)){
                int other=first;
                if(first==163){
                    constexpr int tools[]={843,845,846,892,0};
                    other=compass?800:cabin.page==6?tools[row]:0;
                }
                atlas.water.strike(hero,location,other,atlas.optic==departure::Atlas::Spyglass,landing.text);
                landing.selectedItem=landing.gap.selected=0;
                actions.selected=Verb::Walk;
                return;
            }
            if(rock||(compass&&location==Location::River)){
                landing.selectedItem=rock?163:800;
                landing.gap.selected=0;
                return;
            }
        }
        if(cabin.page==6){
            auto& atlas=landing.atlas;
            auto verb=secondary||actions.selected==Verb::Walk?Verb::Look:actions.selected;
            if(row==3)landing.text.say(Voice::Player,stapleReply(secondary));
            actions.selected=Verb::Walk;
            landing.selectedItem=landing.gap.selected=0;
            if(row==3)return;
            if(verb==Verb::Use&&(row||atlas.optic==departure::Atlas::Lens)){
                actions.selected=Verb::Use;
                landing.selectedItem=row==1?845:row==2?846:843;
                return;
            }
            if(row){
                if(verb==Verb::Look)departure::CrackPuzzle::say(landing.text,row==1?"fortPowderLook":"fortBallLook");
                return;
            }
            atlas.examineOptic(location,verb,hero,landing.text);
            return;
        }
        if(cabin.page==1&&row<3&&secondary&&!landing.atlas.tribe.offering()){
            readIslandLeaflet(row);
            return;
        }
        bool fruitItem=cabin.page==fruitPage||(!cabin.page&&!row);
        if(fruitItem&&!secondary&&actions.selected==Verb::Walk&&!cabin.page&&landing.fruit()>1){
            cabin.page=fruitPage;
            return;
        }
        if(location==Location::Grove&&actions.selected==Verb::Give&&!secondary){
            unsigned held=landing.heldFruit();
            landing.visit.offeredRow=row;
            landing.visit.offeredFruit=cabin.page==fruitPage?(1u<<row):(held&-held);
            landing.visit.offer=fruitItem?departure::GroveVisit::Fruit:departure::GroveVisit::Other;
            return;
        }
        if(fruitItem){
            landing.say("beach273");
            actions.selected=Verb::Walk;
            return;
        }
        if(!cabin.page&&row==1&&location==Location::CaptainRoom&&actions.selected==Verb::Use&&!landing.atlas.magnet.key){
            if(landing.selectedItem==759){
                landing.selectedItem=landing.pending=0;
                landing.atlas.magnet.useCompass(hero);
                actions.selected=Verb::Walk;
            }else landing.selectedItem=800;
            return;
        }
        if(cabin.page==luggagePage){
            bool use=!secondary&&actions.selected==Verb::Use;
            if((row==0&&use)||(row==1&&!secondary&&actions.selected==Verb::Give)){
                landing.gap.selected=0;
                landing.selectedItem=islandIds[luggagePage][row];return;
            }
            if(row==0)refusal(landing.text,Verb::Look);
            if(row==1)for(auto& t:store::lines.at(use?store::Cue::refreshing:store::Cue::mintLabel))
                landing.text.say(Voice::Player,t);
            if(row==2)for(auto& t:dig::lines.at(use?dig::Cue::tooSmall:dig::Cue::inscription))
                landing.text.say(Voice::Player,t);
            actions.selected=Verb::Walk;landing.selectedItem=0;return;
        }
        if(cabin.page==5){
            if(row==0&&location==Location::Hull&&actions.selected==Verb::Use){landing.selectedItem=749;return;}
            landing.atlas.tribe.say(landing.text,row?"brig783":"brig749",0,row?int(landing.atlas.home.bottle):1);
            actions.selected=Verb::Walk;return;
        }
        if(cabin.page==4){
            if(row==4&&location==Location::GhostDeck&&actions.selected==Verb::Use){landing.selectedItem=775;return;}
            if(row==2&&location==Location::Cellar&&(actions.selected==Verb::Use||actions.selected==Verb::Give)){
                landing.selectedItem=762;return;
            }
            if(row==3&&location==Location::Hull&&actions.selected==Verb::Use){
                landing.selectedItem=759;return;
            }
            if(row>=3){
                landing.atlas.tribe.say(landing.text,row==3?"captainRoom759":"ratCellar775",0,row==3?1:0);
                actions.selected=Verb::Walk;return;
            }
            if(row==1||row==2){
                if(row==1&&actions.selected==Verb::Use&&location==Location::Bunks){
                    landing.selectedItem=780;return;
                }
                landing.atlas.tribe.say(landing.text,row==1?"hullFeather":"crewJug",0,row==1?1:2);
                actions.selected=Verb::Walk;return;
            }
            auto& nav=landing.atlas.navigatorTalk;
            if(aboardGhost(location)&&actions.selected!=Verb::Look)
                nav.say(landing.text,"neck01AB",Voice::Player);
            else if(nav.interact(landing.text,location,actions.selected,landing.atlas.caves.equipped))
                landing.atlas.ghosts.wear(hero,location,nav.worn,landing.text);
            actions.selected=Verb::Walk;return;
        }
        if(cabin.page==3){
            if(row==4){
                if(!secondary&&actions.selected==Verb::Talk){
                    landing.atlas.navigatorTalk.begin(landing.text,location);
                    actions.selected=Verb::Walk;return;
                }
                auto& caves=landing.atlas.caves;
                auto verb=secondary?Verb::Look:actions.selected;
                // SC 4, 0339 y 03D5. Ir a no ejecuta una acción sobre la casilla.
                // Dar espera al destinatario. Solo OC 311 puede iniciar SC 107.
                if(verb==Verb::Walk)return;
                if(verb==Verb::Give){
                    landing.selectedItem=311;landing.gap.selected=0;
                    return;
                }
                if(verb==Verb::Take||verb==Verb::TurnOn||verb==Verb::TurnOff)refusal(landing.text,verb);
                else if(verb==Verb::Push||verb==Verb::Pull)departure::CrackPuzzle::say(landing.text,"navigatorPush");
                else if(verb==Verb::Open&&caves.equipped)departure::CrackPuzzle::say(landing.text,"navigatorOpen");
                else if((verb==Verb::Open||verb==Verb::Use)&&!caves.equipped&&
                        (location==Location::Crack||aboardGhost(location))){
                    // EN 18 y SC 69. Los trajes 79 y 51 impiden iniciar SC 107.
                    departure::CrackPuzzle::say(landing.text,"navigatorUnavailable");
                }else if(aboardGhost(location)||(verb==Verb::Close&&!caves.equipped)){
                    actions.selected=Verb::Walk;return;
                }
                else if(verb==Verb::Look&&!caves.equipped&&location!=Location::Maze)
                    landing.atlas.navigatorTalk.examine();
                else if(verb==Verb::Use||verb==Verb::Open||verb==Verb::Close||
                        (verb==Verb::Look&&!caves.equipped&&location==Location::Maze)){
                    auto& nav=landing.atlas.navigatorTalk;
                    if(!caves.equipped&&nav.worn&&
                            !(location==Location::Cliff&&caves.restricted(hero.pos))){
                        nav.worn=false;
                        if(!nav.collarExplained)nav.collarExplained=caves.collarWarning=true;
                    }
                    caves.useGuide(location,hero,landing.text);
                }
                else landing.atlas.tribe.say(landing.text,"mazeDirections",0,
                    location==Location::Maze?caves.indication(hero.pos,caves.walking(hero)):
                    location==Location::Cliff&&landing.atlas.cargo.root?Left:Right);
                actions.selected=Verb::Walk;return;
            }
            if(row==1&&actions.selected==Verb::Give&&location==Location::Village){
                landing.selectedItem=321;return;
            }
            if(row==3)landing.atlas.tribe.say(landing.text,"villageKey");
            else if(row==2)landing.atlas.tribe.say(landing.text,"villageIdol");
            else landing.atlas.tribe.say(landing.text,row?"hutPicker":"hutSkull",0,row?4:0);
            actions.selected=Verb::Walk;return;
        }
        if(cabin.page==2){
            if(actions.selected==Verb::Use&&row<2&&location==Location::Crack){
                landing.gap.selected=1<<row;return;
            }
            if(actions.selected==Verb::Use&&row==2&&location==Location::Beach){
                landing.selectedItem=253;return;
            }
            if(row==4)landing.atlas.water.examine(landing.text);
            else if(row==3)landing.atlas.reread(landing.text);
            else landing.say(row==0?"crack582":row==1?"crack842":"crack253");
            actions.selected=Verb::Walk;return;
        }
        auto say=[&](auto& pages){for(auto& t:pages)landing.text.say(Voice::Player,t);};
        if(!cabin.page){
            if(row==1||row==2){
                bool use=!secondary&&actions.selected==Verb::Use;
                auto key=row==2?"readCard":use?"compassIsland":"readCompass";
                say(shipyard::lines.at(key));
                landing.selectedItem=0;
            }
            if(row==3)say(duel::carla::lines.at("read"));
            if(row==4)for(auto key:{"address","warning","signature"})say(pier::lines.at(key));
        }else if(row<3){readIslandLeaflet(row);return;}
        else if(row==3)for(auto key:{"intro","directions","march12","march17","march23","april2","april3",
                              "april4","hope","april5","end"})landing.say(key);
        else landing.text.say(Voice::Player,purse.look());
        actions.selected=Verb::Walk;
    }
    // Si aún queda un pétalo, conservar los dos objetos sin desplazar el resto.
    bool carriedPetal()const{return forest.petal&&!lostCargo(670);}
    bool extraCargo()const{return hasStapleRemover()&&carriedPetal();}
    bool treasureShirt()const{return excavation.complete&&!lostCargo(729);}
    // EN y EX de la sala 14 cambian la preposición según la sala actual.
    static bool galleyUse(int id){return id==409||id==449||id==721||id==729;}
    int cargoId(int row)const{return cargoId(cabin.page,row);}
    int cargoId(int page,int row)const{
        if(page==5)return row==0&&extraCargo()?892:row==1&&supplies.flame?951:row==2&&treasureShirt()?729:0;
        if(page==2&&row==2)return carriedPetal()?670:hasStapleRemover()?892:0;
        static constexpr int ids[][5]={{departure::leaflets[0].id,departure::navigationLeaflet.id,departure::leaflets[2].id,80,92},{81,88,800,683,449},{391,721,0,940,497},
                                      {182,175,91,904,409},{183,251,108,105,95}};
        return ids[page][row];
    }
    std::array<std::u32string,5> cargo()const{
        auto items=manifest(cabin.page);
        for(int i=0;i<5;++i)if(lostCargo(cargoId(i)))items[i].clear();
        return items;
    }
    std::array<std::u32string,5> manifest(int page)const{
        if(page==5)return {extraCargo()?prison.title(892):U"",supplies.flame?departure::lines.at("burningMassName").front():U"",treasureShirt()?U"camiseta del tesoro":U"",U"",U""};
        if(!page)return {departure::leaflets[0].label,departure::navigationLeaflet.label,departure::leaflets[2].label,
                              cabin.book?U"libro polvoriento":U"",cabin.bookmark?U"marcapágina":U""};
        if(page==1)return {cabin.pen?U"pluma":U"",cabin.ink?U"tinta":U"",yard.compass?U"brújula magnética":U"",
                                yard.card?U"tarjeta de visita":U"",vendor.owns?U"mapa":U""};
        if(page==3)return {supplies.cereal?U"cereal":U"",
            supplies.prize?departure::lines.at(supplies.identified?"keyName":"prize").front():U"",
            supplies.paper?U"trozo de papel":U"",supplies.hasCinnamon()?U"palos de canela":U"",shop.mintBought?U"pastillas de menta":U""};
        if(page==4)return {supplies.pan?U"cacerola":U"",supplies.flag&&!stew.added[departure::Stew::Flag]?U"Bandera Pirata":U"",
                              supplies.wine?U"buen vino":U"",stew.portion?U"pólvora":U"",
                              supplies.holdRope?departure::lines.at("holdRopeName").at(supplies.cuts):U""};
        return {voodoo.chicken&&!stew.added[departure::Stew::Chicken]?U"pollo de goma":U"",carla.hasShirt(barTalk.memory)?U"camiseta":U"",
                carriedPetal()?U"pétalo":hasStapleRemover()?prison.title(892):U"",pier::lines.at("letter").front(),purse.balance?purse.name():U""};
    }
    // SC 9. La lista conserva la referencia al objeto aunque cambie la fila visible.

    InventoryOrder cargoOrder;
    // Solo se registran recogidas a bordo. Los objetos que ya estaban en
    // el barco al cargar una partida antigua mantienen su orden de página.
    std::vector<int> shipPickups()const{
        std::vector<int> ids;
        for(auto& item:manifestEntries()){
            switch(item.id){
            case 80:case 92:case 81:case 88:case 182:case 91:case 904:
            case 183:case 251:case 108:case 105:case 95:case 951:
                ids.push_back(item.id);
            }
        }
        return ids;
    }
    void updateCargo(const std::vector<int>& before){
        bool picked=cargoOrder.update(before,shipPickups());
        if(cargoList){
            int count=int(manifestEntries().size());
            cargoScroll=picked?lastOffset(count):offset(count);
        }
    }
    std::vector<CargoEntry> manifestEntries()const{
        std::vector<CargoEntry> entries;
        for(int page=0;page<6;++page){
            auto items=manifest(page);
            for(int i=0;i<5;++i){
                int id=cargoId(page,i);
                if(!items[i].empty()&&!lostCargo(id))entries.push_back({page,i,id,std::move(items[i])});
            }
        }
        addCardCopies(entries);
        return entries;
    }
    std::vector<CargoEntry> packedCargo()const{
        auto entries=manifestEntries();
        orderFromTown(entries);
        cargoOrder.arrange(entries);
        // OC 182 reserva el puesto de 175 al recoger la caja. Al abrirla
        // cambia el propietario del premio, sin añadirlo al final.
        if(supplies.prize){
            auto prize=std::find_if(entries.begin(),entries.end(),[](auto& e){return e.id==175;});
            auto box=std::find_if(entries.begin(),entries.end(),[](auto& e){return e.id==182;});
            if(prize<box&&box!=entries.end())std::rotate(prize,prize+1,box+1);
        }
        return entries;
    }
    static constexpr int cargoRows=6;
    static int lastOffset(int count){return std::max(0,count-cargoRows);}
    int offset(int count)const{return std::clamp(onIsland()?islandScroll:aboard()?cargoScroll:townScroll,0,lastOffset(count));}
    void scrollCargo(int delta){
        int count=int(packedCargo().size());
        cargoList=true;
        cargoScroll=std::clamp(offset(count)+delta,0,lastOffset(count));
    }
    int arrowAt(Point p,int count)const{
        if(p.x<149||p.x>=165||p.y<153||p.y>=200)return 0;
        if(p.y>=176&&offset(count)<lastOffset(count))return 1;
        return p.y<177&&offset(count)>0?-1:0;
    }
    void drawInventoryList(const std::vector<InventorySlot>& slots,int count,int selected,bool cave=false){
        auto arrow=[&](int direction,int y,std::u32string_view glyphs){
            bool hover=arrowAt(actions.cursor,count)==direction;
            int color=cave?(hover?6:12):(hover?9:1);
            for(int i=0;i<3;++i)screen.label(glyphs.substr(2*i,2),{149,y+8*i},color);
        };
        if(offset(count)>0)arrow(-1,153,U"\x01\x02\x05\x06\x07\x08");
        if(offset(count)<lastOffset(count))arrow(1,176,U"\x09\x0a\x05\x06\x03\x04");
        for(const auto& slot:slots){
            auto name=std::u32string_view(slot.name);
            while(!name.empty()&&screen.textWidth(name)>144)name.remove_suffix(1);
            bool active=slot.contains(actions.cursor)||selected==slot.id||
                        (slot.id==311&&landing.atlas.caves.equipped);
            int highlight=location==Location::Shore?cablePalette.highlight():13;
            screen.label(name,slot.origin,cave?(active?12:4):(active?highlight:5));
        }
    }
    void chooseCargo(int index,bool secondary){
        if(!secondary&&actions.selected==Verb::Walk)return;
        auto items=packedCargo();
        int at=offset(int(items.size()))+index;
        if(index<0||index>=cargoRows||at>=int(items.size()))return;
        const auto& entry=items[at];
        cabin.page=entry.page;
        useCargoRow(entry.row,secondary);
    }
    void readCargo(Point p,bool secondary){
        if(!cargoList&&p.x>=0&&p.x<63&&p.y>=189){
            cargoList=true;
            cargoScroll=0;
            return;
        }
        if(cargoList){
            if(int delta=arrowAt(p,int(packedCargo().size())))scrollCargo(delta);
            else if(int row=pointedRow(p);row>=0)chooseCargo(row,secondary);
            return;
        }
        if(p.x>=63&&p.x<150&&p.y>=189){
            cabin.page=(cabin.page+1)%((extraCargo()||supplies.flame||treasureShirt())?6:5);
            if(!shipTarget(food.selected)&&food.selected!=88&&food.selected!=108)selectVerb(Verb::Walk);
        }
        if(p.x<157||p.y<153||p.y>=198)return;
        int row=(p.y-153)/9;
        useCargoRow(row,secondary);
    }
    void useCargoRow(int row,bool secondary){
        if(!screen.lights&&!cargo()[row].empty()&&darkLook(secondary?Verb::Look:actions.selected))return;
        auto before=shipPickups();
        applyCargoRow(row,secondary);
        updateCargo(before);
    }
    bool offeringDocument()const{
        return actions.selected==Verb::Give&&(food.selected==449||food.selected==91);
    }
    // OC 449 declara 90 -> Mirar. OC 91 solo admite Usar y Mirar.
    // Con Hablar a, SC 4 conserva el verbo incluso con el botón derecho.
    bool documentOrder(int id,bool secondary){
        if(offeringDocument()){
            if(id==food.selected)clearSentence();
            else reject(Verb::Give);
            return true;
        }
        if(id!=449&&id!=91)return false;
        auto verb=actions.selected;
        if(secondary&&id==449&&verb!=Verb::Talk)verb=Verb::Look;
        if(verb==Verb::Look||verb==Verb::Use)return false;
        if(verb==Verb::Walk&&!cargoList&&!townList)return false;
        if(verb==Verb::Give)food.selected=id;
        else reject(verb);
        return true;
    }
    void applyCargoRow(int row,bool secondary){
        if(cargo()[row].empty())return;
        if(documentOrder(cargoId(row),secondary))return;
        if(!secondary&&actions.selected==Verb::Use&&food.selected==951&&looseSupply(951)){
            clearSentence();narrateShip("refuseBurn");return;
        }
        if(!secondary&&actions.selected==Verb::Use&&(food.selected==88||food.selected==108)){
            int target=cargoId(row);
            if(target==80||target==88||target==92||target==95||target==105||target==108||
               target==182||target==251||target==497||target==670||target==683||target==904){
                if(food.selected!=target)refusal(talk.pages,Verb::Use);
                clearSentence();return;
            }
        }
        // SC 2 despacha al primer objeto. Usar la cacerola con el
        // quitagrapas ejecuta OC 176, en el orden inverso responde OC 892.
        if(shipTarget(food.selected)){
            int first=food.selected;
            selectVerb(Verb::Walk);
            if(!secondary){
                int item=cargoId(row);
                for(const auto& obj:room().objects)if(obj.id==first){
                    shipTargetFirst=true;
                    pending=&obj;pendingAction=Verb::Use;food.usingItem=item;
                    hero.walk(room().map,obj.approach);
                    return;
                }
            }
        }
        if(cargoId(row)==892){
            message(stapleReply(secondary));
            food.selected=-1;actions.selected=Verb::Walk;
            return;
        }
        int object=cargoId(row);
        bool usingItem=!secondary&&actions.selected==Verb::Use;
        if(galleyUse(object)){
            if(usingItem&&location==Location::Galley){food.selected=object;return;}
            food.selected=-1;
            if(object==449){clearSentence();vendor.inspect(location,hero);}
            if(object==409)readLabel(usingItem?store::Cue::refreshing:store::Cue::mintLabel);
            if(object==721)for(const auto& t:duel::carla::lines.at(usingItem?"care":"read"))message(t);
            if(object==729)for(const auto& t:dig::lines.at(usingItem?dig::Cue::tooSmall:dig::Cue::inscription))message(t);
            actions.selected=Verb::Walk;return;
        }
        if(usingItem&&object==800){
            food.selected=-1;actions.selected=Verb::Walk;
            // OC 872 asigna Var[276] = 3 al zarpar. La brújula ya
            // apunta a Mêlée durante la travesía, antes del desembarco.
            message(shipyard::lines.at("compassIsland").front());return;
        }
        if(usingItem){
            switch(object){
                // SC 8 no asigna preposición al papel ni al marcapágina.
                // El papel abre LF 84 y el marcapágina carece de verbo 8.
                case 92:reject(Verb::Use);return;
                case 951:case 80:case 81:case 683:case 670:
                case 95:case 88:case 105:case 251:case 182:case 108:case 391:case 904:
                case 497:case 175:
                    food.selected=object;return;
            }
        }
        food.selected=-1;
        if(cabin.page==5&&row==1)narrateShip("burningMassLook");
        if(cabin.page==3){
            if(row==0){
                if(actions.selected==Verb::Open&&!secondary)useCereal();
                else narrateShip("cereal");
            }
            if(row==1){
                narrateShip(supplies.identified?"smallKey":"identify");supplies.identified=true;
            }
            if(row==2){
                clearSentence();
                supplies.reading=true;
                supplies.recipeBlack=isla::ScriptClock::cycles(1);
            }
        }else if(cabin.page==4){
            if(row==0){if(actions.selected==Verb::Use&&!secondary)usePan();else narrateShip("saucepan");}
            if(row==1)narrateShip("flag");
            if(row==3&&(secondary||actions.selected==Verb::Look))narrateShip("powderLook");
            if(row==4&&(secondary||actions.selected==Verb::Look||actions.selected==Verb::Walk))inspectHoldRope();
            if(row==2){
                auto verb=secondary?Verb::Look:actions.selected;
                if(verb==Verb::Open)narrateShip("wineOpen");
                else if(verb==Verb::Close)narrateShip("wineClose");
                else if(verb==Verb::Look||verb==Verb::Walk)narrateShip("wineLook");
            }
        }else if(cabin.page==0){
            if(row==3){
                cabin.bookmark=true;
                for(auto key:{"intro","directions","march12","march17","march23","april2","april3",
                              "april4","hope","april5","end"})narrateShip(key);
            }else narrateShip(row<3?departure::leaflets[row].title:"bookmark");
        }else if(cabin.page==1){
            if(!row)narrateShip(!secondary&&actions.selected==Verb::Use?"write":"pen");
            if(row==2||row==3)for(auto& t:shipyard::lines.at(row==2?"readCompass":"readCard"))message(t);
        }else if(cabin.page==2){
            if(row==0)for(auto& t:fortune::lines.at("inspect"))message(t);
            if(row==2)narrate(woods::Line::petal);
            if(row==3)for(auto key:{"address","warning","signature"})for(auto& t:pier::lines.at(key))talk.pages.say(Voice::Player,t,940);
            if(row==4)message(purse.look());
        }
        actions.selected=Verb::Walk;
    }
    bool interceptDock(bool east){
        auto dest=departure::destination(barTalk.memory.allTrials(),plunge.hasLetter,yard.bought(),
                                         prison.mugs.otisFree,carla.recruited,house.recruited);
        if(dest==departure::Destination::Town)return false;
        pending=nullptr;hero.path.clear();actions.selected=Verb::Walk;
        if(dest==departure::Destination::Boarding)voyage.begin();
        else plunge.kidnapping(false,east);
        return true;
    }
    void descend(){
        if(interceptDock(false))return;
        if(chapterShown)enterDock();
        else {
            chapterShown=true;
            // La partida VGA utiliza las seis filas desde el primer capítulo.
            // Las partidas antiguas sin @MELEELIST conservan la disposición guardada.
            townList=true;
            location=Location::Chapter;
            chapterTicks=chapterDuration();
        }
    }
    void enterLookout(){
        arrive(Location::Lookout,approach494,{244,106},stairs);
        guard.facing=Left;
    }
    const Hotspot* hit(Point p)const{
        if(location==Location::Island)return island::landmark(p,housePath.discovered||carla.met);
        if(p.x<0||p.x>=320||p.y<0||p.y>=144)return nullptr;
        if(location==Location::Deck&&stew.seen){
            for(auto& obj:room().objects)
                if(obj.id==268&&obj.contains({p.x+screen.camera,p.y}))return &obj;
        }
        if(aboard())return supplies.hit(room(),{p.x+screen.camera,p.y},cabin.pen,cabin.ink);
        if(location==Location::Bridge){
            auto obj=bridge::scene.find(p);
            if(!obj&&!toll.paid&&p.x>=132&&p.y<=119)return bridge::scene.find({130,95});
            if(obj&&obj->id==637&&toll.paid)return nullptr;
            return obj;
        }
        if(location==Location::GymInside)return gym::inside::scene.find(p);
        if(location==Location::Gym){
            for(auto& obj:gym::scene.objects)if(obj.id!=939&&obj.contains(p))return &obj;
            return nullptr;
        }
        if(location==Location::Shipyard)return yard.hit({p.x+screen.camera,p.y},yard.compass);
        if(location==Location::Jail)return prison.hit(p);
        if(location==Location::Store)return shop.hit(p);
        if(location==Location::Fortune)return voodoo.hit({p.x+screen.camera,p.y});
        if(location==Location::House)return house.hit({p.x+screen.camera,p.y});
        if(location==Location::Shore)return shore::hit(p,pole.far);
        if(location==Location::Kitchen)return food.hit(p);
        if(location==Location::HighStreet&&(estateState.yardVisited||estateState.asleep))
            for(const auto& obj:high::scene.objects)
                if(obj.id==968&&obj.contains({p.x+screen.camera,p.y}))return &obj;
        if(location==Location::Street||location==Location::Bar){
            Point world{p.x+screen.camera,p.y};
            if(location==Location::Bar&&barTalk.memory.allTrials())
                for(auto& obj:bar::scene.objects)if(prison.mugs.available(obj.id,true)&&obj.contains(world))return &obj;
            return town.hit(location,world,barTalk.memory.allTrials());
        }
        if(location==Location::Mansion)return estateState.hit(p);
        if(location==Location::Foyer)return estateState.foyerHit({p.x+screen.camera,p.y},prison.idol);
        auto target=room().find({p.x+screen.camera,p.y});
        if(location==Location::Lookout&&target&&target->id==watchmanId&&!watchmanPresent())return nullptr;
        if(location==Location::Alley&&target&&target->id==935)return nullptr;
        if(location==Location::EarlyChurch&&target&&target->id!=819&&target->id!=820)return nullptr;
        if(location==Location::Master&&(carla.inside||carla.recruited)&&target&&target->id==720)return nullptr;
        return target;
    }
    void backFromBar(){
        arrive(Location::Dock,dock::approach437,dock::approach437);
        hero.facing=Front;
    }
    void kitchenBubbles(){
        if(food.bubble(training.record.scriptRandom))effects.play(sounds::effect0067);
    }
    // LS 215 tarda 60 unidades a 60 Hz. SC 65 comienza al terminar el vertido.
    void pourBarrel(int container){
        pourTarget=container;
        pourTicks=ScriptClock::delay(60);
        hero.pose=11;
        // stopScript(201) pausa las repeticiones. La burbuja ya iniciada
        // termina en su propio grupo mientras suena el vertido en el otro.
        effects.play(sounds::effect0048);
    }
    void finishPour(){
        effects.stop(sounds::effect0048);
        food.bubbleDelay=0;
        kitchenBubbles();
        hero.pose=0;
        if(pourTarget==630){
            estateState.vase=false;
            estateState.vaseGone=true;
            mugMessage("shattered");
        }else{
            bool warn=!prison.mugs.warned;
            if(prison.mugs.fill(pourTarget)==grog::Result::Filled&&warn)mugMessage("warning");
        }
        pourTarget=0;
    }
    void mugMessage(const char* key){
        for(auto& t:grog::lines.at(key))message(t);
    }
    void selectMug(int id,bool inspect){
        auto& mugs=prison.mugs;
        if(mugs.state(id)==grog::State::Bar)return;
        if(inspect)mugMessage(mugs.state(id)==grog::State::Empty?"fragile":"beer");
        else if(grog::Mugs::isMug(food.selected)){
            using enum grog::Result;
            switch(mugs.transfer(food.selected,id)){
            case EmptyPair:mugMessage("bothEmpty");break;
            case CannotPour:mugMessage("cannotPour");break;
            case CannotReceive:mugMessage("cannotReceive");break;
            default:break;
            }
        }else{
            food.selected=id;
            if(actions.selected!=Verb::Give)actions.selected=Verb::Use;
            return;
        }
        food.selected=-1;actions.selected=Verb::Walk;
    }
    void examine(int item){
        for(const auto& page:Kitchen::description(item))message(page);
    }
    bool kitchenAction(int id,Verb verb){
        using enum Verb;
        int item=Kitchen::item(id),held=food.usingItem;
        food.usingItem=-1;
        if(id==894){
            if(verb==Open||verb==Close){setDoor(service.open,verb==Open);return true;}
            if(verb==Walk){
                if(service.open){
                    arrive(Location::Bar,bar::approach323,bar::approach323);
                    hero.facing=Left;
                    service.open=true;
                }
                return true;
            }
        }
        if(id==324&&(verb==Use||verb==Open)){setDoor(food.outside,true);return true;}
        if(item>=0){
            if(verb==Look){examine(item);return true;}
            if(verb==Take){
                if(item==Kitchen::Fish&&!food.air)respond("kitchenBird");
                else food.place[item]=Kitchen::Bag;
                return true;
            }
        }
        if(id==380&&verb==Use&&held==630&&estateState.vase){
            pourBarrel(630);
            return true;
        }
        if(id==380&&verb==Use&&grog::Mugs::isMug(held)){
            if(prison.mugs.active())mugMessage("enough");
            else if(prison.mugs.state(held)!=grog::State::Bar)pourBarrel(held);
            return true;
        }
        if(id==380&&verb==Look){mugMessage("barrel");return true;}
        if(id==380&&held==Kitchen::Pan){mugMessage("tooMuch");return true;}
        if(id==901){
            int content=food.contents();
            if(verb==Look){
                respond(content<0?"kitchenBoil":content==Kitchen::Meat?"kitchenMeatStew":"kitchenFishStew");
                return true;
            }
            if(verb==Take&&content>=0){
                food.place[content]=Kitchen::Bag;
                food.cooked[content]=true;
                estateState.topping&=~(content==Kitchen::Meat?estate::Estate::meatLabel:estate::Estate::fishLabel);
                if(food.spicy){
                    if(content==Kitchen::Meat)estateState.seasoned=true;
                    else estateState.fishSeasoned=true;
                }
                respond("kitchenGrab");
                return true;
            }
            if(verb==Take||verb==Push||verb==Pull){respond("kitchenBoil");return true;}
            if(verb==TurnOn||verb==TurnOff){
                respond(verb==TurnOn?"kitchenOn":"kitchenOff");
                return true;
            }
            if(verb==Use&&held==estate::Estate::petal&&forest.petal){
                forest.petal=false;
                food.spicy=true;
                respond("kitchenLeaf");
                return true;
            }
            if(verb==Use&&(held==Kitchen::Meat||held==Kitchen::Fish)&&food.place[held]==Kitchen::Bag){
                if(content>=0)respond("kitchenMix");
                else food.place[held]=Kitchen::Stew;
                return true;
            }
            if(verb==Use&&held>=0){respond("kitchenReject");return true;}
        }
        return false;
    }
    // OC 402 y OC 410 permiten seguir andando al leer la inscripción
    // del inventario. La frase conserva su posición hasta mover la cámara.
    Point labelAt{};
    static bool gearLabel(const Page& page){
        return page.interruptible&&(page.cue==402||page.cue==410);
    }
    void readGear(store::Cue key){
        labelAt=hero.pos;
        const int id=key==store::Cue::swordLabel?402:410;
        for(const auto& text:store::lines.at(key)){
            talk.pages.sayInterruptible(Voice::Player,text,0,id);
            talk.pages.wrapCurrent(prologue::smallFont,screen.actorSpeechWidth(labelAt));
        }
    }
    void readLabel(store::Cue key){
        for(const auto& text:store::lines.at(key))message(text);
    }
    // Dar conserva el verbo hasta que se elija el destinatario. Los índices
    // de los alimentos son locales al inventario y se usan como tales.
    bool selectTownGift(Point p){
        if(p.y<153||p.y>=198)return false;
        int row=(p.y-153)/9;
        if(p.x<63&&row==4){
            if(estateState.showLoot&&shop.hasCredit())food.selected=411;
            else if(!estateState.showLoot&&voodoo.chicken)food.selected=391;
            else if(estateState.vase)food.selected=630;
            else return false;
            return true;
        }
        if(p.x<157)return false;
        int item=-1;
        if(estateState.showLoot){
            if(showStan||showMugs)return false;
            if(row==0&&p.x>=258&&pirates.minutes)return false;
            if(row==1&&plunge.hasLetter)item=940;
            else if(int id=townLoot()[row])item=id;
        }else if(p.x>=255){
            if(row==0&&vendor.owns)item=449;
            if(row==1&&forest.petal)item=estate::Estate::petal;
            if(row==2&&shop.spade.held)item=410;
            if(row==3&&shop.blade.held)item=402;
            if(row==4&&excavation.complete)item=729;
        }else{
            if(row==0&&purse.balance>0)item=497;
            if(row>=1&&row<=3&&food.place[row-1]==Kitchen::Bag)item=row-1;
            if(row==4&&carla.hasShirt(barTalk.memory))item=721;
        }
        if(item<0)return false;
        food.selected=item;
        return true;
    }
    void shopAction(int id,Verb action){
        using enum Verb;
        if(id==442&&action==Walk){
            arrive(Location::Street,street::approach459,street::approach459);
            town.enter(hero,true);
            return;
        }
        if(id==446||id==401){
            if(action==Open||action==Close){
                if(id==401){
                    if(shop.open!=(action==Open))shop.door.begin(hero,action==Open);
                }else setDoor(shop.open,action==Open);
                return;
            }
            else if(action!=Walk){reject(action);return;}
            if(action!=Walk||!shop.open)return;
            if(id==446){
                shop.visit(trail.room()!=0,training.record.scriptRandom);
                // La puerta 401 sitúa a Guybrush en (80,126), mirando al
                // interior. EN 30 no añade otra orden de marcha.
                arrive(Location::Store,store::approach401,store::approach401,401);
                hero.facing=Right;
            }
            else if(shop.owes()){
                bool travelling=shop.away&&trail.room()!=0;
                if(travelling)trail.stop();
                prepareShopTopics();
                shop.collect(hero,travelling);
            }
            else arrive(Location::HighStreet,high::approach446,{675,131});
            return;
        }
        if(location==Location::HighStreet){
            if(action==Walk&&(id==444||id==445)){
                if(id==445&&barTalk.memory.allTrials()){
                    hero.facing=Left;
                    reservation.begin();
                }else{
                    highArch.cross(hero,id==445);
                    followCamera={};
                    if(highArch.west)town.traffic.reset();
                }
                return;
            }
            if(id==447){
                if(action==Open||action==Close)setDoor(churchOpen,action==Open);
                else if(action==Walk&&churchOpen)arrive(Location::EarlyChurch,departure::church::approach819,{145,142});
                else reject(action);
                return;
            }
            if(action==Walk)switch(id){
                case 968:case 440:arrive(Location::Mansion,estate::approach474,{283,136});break;
                case 441:arrive(Location::Alley,alley::approach433,alley::approach433);break;
                case 443:arrive(Location::Jail,jail::approach413,{262,120});break;
            }else reject(action);
            return;
        }
        if(id==408&&(action==Talk||action==Give)){
            prepareShopTopics();
            if(action==Talk)shop.begin();
            else shop.offerItem(food.usingItem);
            food.usingItem=-1;
            return;
        }
        if(id==404){
            if(action==Look)readLabel(store::Cue::handleLabel);
            if(action==Push||action==Pull||action==Use){
                bool turn=shop.away&&shop.safe.has_value();
                shop.handle(action);
                if(turn){
                    effects.stop(sounds::effect0007);
                    if(shop.turns!="-")effects.play(sounds::effect0007);
                    else effects.play(shop.menu==store::Shop::Menu::OpenSafe?sounds::effect0006:sounds::effect0005);
                }
            }
            return;
        }
        if(id==403&&(action==Open||action==Close||action==Push||action==Pull||action==Use)){
            readLabel(action==Close?store::Cue::closed:store::Cue::locked);return;
        }
        if(id==412&&action==Look)readLabel(store::Cue::ring);
        if(id==932&&(action==Push||action==Use||action==Take))ringBell();
        if(action==Take){
            if(id==410)shop.spade.held=true;
            if(id==402)shop.blade.held=true;
        }
        if(action==Look)switch(id){
            case 410:readLabel(store::Cue::shovelLabel);break;
            case 402:readLabel(store::Cue::swordLabel);break;
            case 403:readLabel(store::Cue::safeLabel);break;
            case 408:shop.say(store::Cue::ugly,true);shop.say(store::Cue::mother);shop.menu=store::Shop::Menu::Done;break;
        }
    }
    void estateAction(int id,Verb action){
        using enum Verb;
        auto& yard=estateState;
        auto say=[&](const char* key){for(auto& page:estate::lines.at(key))message(page);};
        if(id==474&&action==Walk)arrive(Location::HighStreet,high::approach440,{113,62});
        if(id==475){
            int item=food.usingItem;
            food.usingItem=-1;
            if(action==Look)say(yard.asleep?"sleeping":"blocked");
            else if(action==Talk){
                if(yard.asleep)say("quiet");
                else yard.start(estate::Estate::Phase::Bark);
            }else if(action==Give||action==Use){
                if(yard.asleep)say("letSleep");
                else if(item==Kitchen::Meat&&food.place[item]==Kitchen::Bag){
                    hero.facing=Left;
                    yard.start(estate::Estate::Phase::Feed);
                }else say(item==Kitchen::Fish?"fish":item==estate::Estate::petal?"petal":"other");
            }else if(action==Walk&&!yard.asleep)say("keepAway");
        }
        if(id==633&&prison.idol&&barTalk.memory.trials[1]<tavern::Progress::Acquired
           &&(action==Open||(action==Walk&&yard.open))){
            setDoor(yard.open,true);
            plunge.start(town,shop.blade.held,hero,meeting.excuse);
            return;
        }
        if(id==473||id==633){
            if(action==Open||action==Close)setDoor(yard.open,action==Open);
            if(action==Walk&&yard.open){
                // OC 473, 0048 y OC 633, 006E. El destino (-1,-1) deja
                // los pies en el acceso, de espaldas a la puerta de llegada.
                auto at=id==473?estate::foyer::approach633:estate::approach473;
                arrive(id==473?Location::Foyer:Location::Mansion,at,at,id==473?633:473);
                hero.facing=id==473?Front:Left;
            }
        }
        if(id==886){
            if(action!=Walk&&action!=Use)return;
            if(prison.file)theft.start();
            else if(!prison.idol)message(estate::foyer::script.at("file").front());
            // OC 886, 006F. Tras el segundo robo ya no se poseen ni 893 ni 890.
            else if(action==Walk)say("refuseHole");
            return;
        }
        if(id==887){
            if(action==Push||action==Pull||action==Use||action==Look||action==Walk)say("brokenWindow");
            return;
        }
        if(id==632||id==634){
            bool& open=id==632?yard.study:yard.upstairs;
            // SC 25, 0010. La puerta superior recupera la clase 6 al
            // terminar LS 214. El despacho la adquiere durante LS 210.
            if(action==Open&&!open&&(id==634||yard.raided)){
                if(id==634&&yard.raided&&!prison.idol)message(jail::lines.at("sheriff").front());
                else respond("lockedDoor");
                return;
            }
            if(action==Open||action==Close)open=action==Open;
            if(id==632&&open&&action==Walk)office.start();
        }
        if(id==630&&action==Take)yard.vase=true;
        if(action==Look){
            if(id==630)say("vase");
            if(id==631)say("books");
            if(id==162)say(barTalk.memory.dogStory?"dogPainting":"hatPainting");
        }
    }
    void fortuneMessage(const char* key){
        for(const auto& page:fortune::lines.at(key))message(page);
    }
    // SC 31 se evalúa al alcanzar la puerta. El cocinero puede haberla
    // abierto mientras Guybrush se acercaba.
    Verb useDoor(int id)const{
        switch(id){
            case 322:return doorAction(doorOpen);
            case 323:case 894:return doorAction(service.open);
            case 381:case 452:return doorAction(town.shopOpen);
            case 401:case 446:return doorAction(shop.open);
            case 447:return doorAction(churchOpen);
            case 473:case 633:return doorAction(estateState.open);
            case 632:return doorAction(estateState.study);
            case 634:return doorAction(estateState.upstairs);
            case 592:return training.doorOpen?Verb::Close:Verb::Open; // SC 57 llama a la puerta.
            default:return Verb::Use;
        }
    }
    void interact(const Hotspot& object,Verb verb){
        if(verb==Verb::Use&&food.usingItem<0&&!usingSpade)verb=useDoor(object.id);
        using enum Verb;
        // SC 2 omite la aproximación si se subió por ese poste (clase 8).
        // En el mirador la orden de marcha ya ha resuelto la orientación.
        if(location!=Location::Lookout&&!(location==Location::Shore&&pole.phase==shore::Pole::Phase::Perched&&
             (object.id==598||object.id==599)))hero.facing=Direction(object.facing);
        if(location==Location::EarlyChurch){
            if(object.id==819||object.id==820)arrive(Location::HighStreet,high::approach447,high::approach447);
            return;
        }
        if(location==Location::Alley){
            if(object.id==433&&verb==Walk)arrive(Location::HighStreet,high::approach441,high::approach441);
            else if((object.id==434||object.id==953)&&verb==Look){
                for(auto& line:alley::lines.at(object.id==434?"poster0031":"sign0027"))message(line);
            }else reject(verb);
            return;
        }
        if(aboard()){shipAction(object.id,verb);return;}
        if(location==Location::Fortune){
            if(object.id==381){
                if(verb==Open||verb==Close){
                    if(town.shopOpen!=(verb==Open))voodoo.door.begin(hero,verb==Open);
                }
                else if(verb==Walk&&town.shopOpen)arrive(Location::Street,street::approach452,street::approach452);
            }else if(object.id==396){
                voodoo.inside=true;voodoo.start(barTalk.memory.allTrials(),haveCrew());
            }else voodoo.interact(object.id,verb);
            return;
        }
        if(location==Location::Shipyard){
            if(object.id==679){toMap(island::Lights);return;}
            if(yard.passage(object.id)){yard.enterPassage(object.id);return;}
            if(verb==Look&&object.id>=672&&object.id<=678){
                static constexpr const char* names[]={"blue","small","viking","seaMonkey","wreck","plain","luxury"};
                auto label=std::string(yard.bought()?"after_":"before_")+names[object.id-672];
                for(auto& text:shipyard::lines.at(label))message(text);
            }
            if(object.id==671){
                int item=food.usingItem;
                food.usingItem=-1;
                if(verb==Push||verb==Pull||(verb==Use&&item==497&&purse.balance>0)){
                    if(verb==Use)purse.change(0,1);
                    yard.rattle=0;
                    return;
                }
                if(verb==Use){yard.waitCoins=true;return;}
                auto response=verb==Open?"machineOpen":verb==TurnOn?"machineOn":verb==TurnOff?"machineOff":
                              verb==Look?"machine":nullptr;
                if(response)for(const auto& text:shipyard::lines.at(response))message(text);
                return;
            }
            if(object.id==800&&(verb==Look||verb==Use)){
                for(auto& text:shipyard::lines.at(verb==Look?"readCompass":"compassHere"))message(text);
                return;
            }
            if(verb==Look&&object.id==712){
                auto key=yard.bought()?"vacation":"away";
                for(auto& text:shipyard::lines.at(key))message(text);
            }
            return;
        }
        if(location==Location::House){
            if(object.id==477){
                if(verb==Open||verb==Close)setDoor(pole.doorOpen,verb==Open);
                if(verb==Walk&&pole.doorOpen)leaveHouse();
            }else house.interact(object.id,verb,hero);
            return;
        }
        if(location==Location::Jail){
            if((object.id==413||object.id==925)&&verb==Walk){
                if(prison.mugs.otisFree&&!hideoutSeen){
                    hideoutSeen=showHideout=fromJail=true;location=Location::Ship;
                }else arrive(Location::HighStreet,high::approach443,high::approach443);
            }else if(grog::Mugs::isMug(food.usingItem)&&(verb==Give||verb==Use)){
                prison.pour(food.usingItem,object.id,verb);
            }else if(food.usingItem==889&&estateState.raided&&!prison.exchanged&&(verb==Use||verb==Give)&&object.id>=414&&object.id<=417){
                if(object.id==415)prison.repel();
                else message(jail::lines.at("cannotUnlock").front());
            }else if(object.id==414&&food.usingItem==893&&prison.file&&verb==Use){
                message(jail::lines.at("wasteFile").front());
            }else if(object.id==418){
                prison.hasLetter=plunge.hasLetter;
                prison.hasRemover=estateState.raided;
                prison.knownSheriff=encounter.met;
                prison.interact(verb,food.usingItem,shop);
                if(!estateState.raided&&prison.fresh)estateState.showLoot=false;
            }else if(object.id>=414&&object.id<=417){
                bool welded=(object.id==415||object.id==417)?prison.mugs.ratFree:prison.mugs.otisFree;
                message(jail::lines.at(welded?"welded":"locked").front());
            }
            food.usingItem=-1;return;
        }
        if(location==Location::Mansion||location==Location::Foyer){estateAction(object.id,verb);return;}
        if(location==Location::Master&&object.id==720){
            if(verb==Walk||verb==Talk||verb==Use){
                hero.facing=Left;
                carla.begin(shop.blade.paid,training.trained,carla.hasShirt(barTalk.memory),plunge.hasLetter);
            }else if(verb==Give){
                if(food.usingItem==940&&plunge.hasLetter)carla.recruit(true);
                else message(duel::carla::lines.at("reject").front());
                food.usingItem=-1;
            }else for(auto& text:duel::carla::lines.at(verb==Look?"meditating":"badIdea"))message(text);
            return;
        }
        if(location==Location::Bridge){
            if(object.id==635&&verb==Walk)toMap({166,131});
            else if(object.id==636&&toll.paid&&verb==Walk)toMap({171,135});
            else if(!toll.paid&&(object.id==637||object.id==636)){
                // LS 202 conserva Usar para el repelente. Dar sigue siendo
                // un intento de pago, igual que Usar con el resto de objetos.
                if(verb==Give&&food.usingItem==637)return;
                if(verb==Use&&food.usingItem==889)toll.useRepellent();
                else if(verb==Use||(verb==Give&&food.usingItem>=0))toll.give(food.usingItem,food);
                else toll.begin();
            }else reject(verb);
            return;
        }
        if(location==Location::GymInside){
            if(object.id==713){
                if(verb==Open||verb==Close)setDoor(training.doorOpen,verb==Open);
                else if(verb==Walk&&training.doorOpen)
                    arrive(Location::Gym,gym::approach592,gym::approach592);
            }
            return;
        }
        if(location==Location::Gym){
            if((object.id==593||object.id==595)&&verb==Walk)toMap(island::House);
            else if(object.id==594&&verb==Look){
                training.topics|=gym::Training::signRead;
                for(auto& text:gym::lines.at(gym::Cue::sign))message(text);
            }else if(object.id==592&&verb==Open){
                // El protagonista mira la puerta durante el aviso y los golpes.
                // LS 200 lo vuelve a orientar al apartarse.
                training.begin();
            }else reject(verb);
            return;
        }
        if(location==Location::Store||location==Location::HighStreet){shopAction(object.id,verb);return;}
        if(object.id==726&&verb==Use&&usingSpade&&shop.spade.paid){
            if(excavation.complete)narrate(woods::Line::twice);
            else excavation.begin(screen);
            return;
        }
        if(woods::contains(int(location))||location==Location::Treasure||location==Location::Master){
            forestAction(object.id,verb);return;
        }
        if(location==Location::Kitchen&&kitchenAction(object.id,verb))return;
        if(location==Location::Island){visit(object.id);return;}
        if(object.id==path){toMap(island::Lookout);return;}
        if(object.id==623&&verb==Walk){toMap(island::Circus);return;}
        if(object.id==621){
            if(verb==Look){message(circus::script.at(circus::Cue::tentLook).front());return;}
            if(verb==Walk){
                if(show.paid)message(circus::script.at(circus::Cue::tentPaid).front());
                else{
                    location=Location::Tent;
                    show.start(hero,screen);
                    food.selected=food.usingItem=-1;
                    actions.selected=Walk;
                }
                return;
            }
        }
        if(object.id==597){
            cablePalette.stop();
            if(haveCrew()&&!hideoutSeen){
                hideoutSeen=showHideout=fromShore=true;location=Location::Ship;
            }else toMap(island::Coast);
            return;
        }
        if(object.id==596||(object.id==606&&verb!=Look)){
            if(verb==Open||verb==Close)setDoor(pole.doorOpen,verb==Open);
            if(verb==Walk&&pole.doorOpen){
                // SC 25 abre 596 y 477 a la vez. EN 37 no las cierra.
                arrive(Location::House,hook::approach477,hook::approach477);
                house.enter(hero,plunge.hasLetter);
                house.animate(training.record.scriptRandom);
            }
            return;
        }
        if(object.id==606&&verb==Look){fortuneMessage("shoreHouse");return;}
        if(object.id==600&&verb==Look){fortuneMessage("shoreSign");return;}
        if(object.id==598||object.id==599){
            // LS 203 permite llegar por el cable sin haber subido al 598.
            // En ese caso SC 2 no alcanza la base desde la caja 9.
            if(object.id==598&&pole.phase==shore::Pole::Phase::Perched&&!pole.climbedFar){
                hero.facing=Right;
                shipRemark("mazeTooFar");
                clearSentence();
                return;
            }
            if(verb==Look){
                if(object.id==599&&pole.phase==shore::Pole::Phase::Perched)hero.facing=Right;
                fortuneMessage("shorePole");return;
            }
            if(verb==Use||verb==Walk){pole.start(hero,pole.phase==shore::Pole::Phase::Ground);return;}
        }
        if(object.id>=602&&object.id<=605){
            if(verb!=Use)hero.facing=pole.far?Front:Back;
            if(verb==Walk)return;
            if(verb==Use&&food.usingItem==391&&voodoo.chicken){
                food.usingItem=-1;
                if(pole.phase==shore::Pole::Phase::Perched)pole.attach(hero);
                else pole.start(hero,true,true);
                return;
            }
            if(verb==Look){fortuneMessage("shoreCable1");return;}
            if(verb==Use){fortuneMessage("shoreCable0");return;}
        }
        if(object.id==watchmanId){
            if(verb==Talk){talk.begin(barTalk.memory.allTrials());return;}
            if(verb==Look){respond("lookoutSleep");return;}
        }
        if(object.id==stairs){descend();return;}
        if(object.id==cliff&&verb==Walk){enterLookout();return;}
        if(object.id==322&&verb==Walk){
            if(doorOpen){
                if(town.shipSeen)backFromBar();
                else {town.shipSeen=true;location=Location::Ship;}
            }
            return;
        }
        if(object.id==door||object.id==322){
            if(verb==Open){setDoor(doorOpen,true);return;}
            if(verb==Close){setDoor(doorOpen,false);return;}
            if(verb==Walk&&!doorOpen)return;
        }
        if(object.id==poster&&verb==Look){
            for(const auto& text:pier::lines.at(posterText()))message(text);
            return;
        }
        if(object.id==door&&doorOpen&&verb==Walk){
            arrive(Location::Bar,bar::approach322,bar::approach322);
            hero.facing=Right;
            return;
        }
        if(object.id==arch&&verb==Walk){
            arrive(Location::Street,street::approach458,street::approach458);
            town.enter(hero);
            return;
        }
        if(location==Location::Bar&&barTalk.memory.allTrials()){
            if(grog::Mugs::isMug(object.id)){
                if(verb==Take){prison.mugs.take(object.id,true);showStan=false;showMugs=estateState.showLoot=true;}
                if(verb==Look)mugMessage("fragile");
                return;
            }
            if(object.id==332){
                if(verb==Talk||verb==Look)cookTalk.begin();
                return;
            }
        }
        if(location==Location::Bar&&verb==Give&&food.usingItem>=0&&(object.id==332||object.id==350)){
            barTalk.offer(object.id==332?tavern::Guest::Leaders:tavern::Guest::Dog,originalItem(food.usingItem));
            food.usingItem=-1;updateBarPose();return;
        }
        if((verb==Talk||verb==Look)&&location==Location::Bar){
            using enum tavern::Guest;
            switch(object.id){
            case 332:barTalk.begin(Leaders,town);return;
            case 350:barTalk.begin(Dog,town);return;
            case 341:
                if(barTalk.memory.finishedMancomb)respond("barMancomb");
                else barTalk.begin(Mancomb,town);
                return;
            case 344:
                if(barTalk.memory.heardPitch)respond("barVendor");
                else barTalk.begin(Vendor,town);
                return;
            case 347:
                if(barTalk.memory.finishedEstevan){
                    respond("barEstevan");
                }else{
                    if(training.trained)barTalk.memory.heardChuck=true;
                    barTalk.begin(Estevan,town);
                }
                return;
            default:break;
            }
        }
        if(verb==Talk&&object.id==448){vendor.begin();return;}
        if(verb==Talk&&object.id==460){
            pirates.ratGone=town.ratCount>=5;
            pirates.begin(vendor.met,vendor.owns,heardAbduction||plunge.hasLetter);
            return;
        }
        if(object.id==461&&food.usingItem==889&&(verb==Use||verb==Give)){
            food.usingItem=-1;
            hero.facing=Front;
            warnRat(5);
            return;
        }
        if(location==Location::Street){
            if(object.id==458&&verb==Walk){town.access.begin(StreetAccess::ExitArch,hero);return;}
            if(object.id==459&&verb==Walk){town.access.begin(StreetAccess::ExitSteps,hero);return;}
            if(object.id==452){
                if(verb==Open||verb==Close){setDoor(town.shopOpen,verb==Open);return;}
                if(verb==Walk){if(town.shopOpen){
                    arrive(Location::Fortune,fortune::approach381,fortune::approach381);
                    hero.path.clear();
                }return;}
            }
            if(object.id>=453&&object.id<=456&&(verb==Open||verb==Use)){
                town.through(object.id);return;
            }
            if(object.id==451&&verb==Look){
                respond("streetSign");
                return;
            }
            if(object.id==457&&verb==Look){
                hero.facing=hero.pos.x<257?Back:Left;
                town.checkedClock=true;
                if(!town.clockVisits)fortuneMessage("streetClock0");
                else if(town.clockVisits==1)fortuneMessage("streetClock1");
                else{
                    fortuneMessage("streetClock2");
                    if(!town.random(6))fortuneMessage("streetClock3");
                }
                return;
            }
            if((object.id==448||object.id==460)&&verb==Look){
                replyAt=object.id==448?town.citizen.pos:town.gang.pos;
                replyColor=object.id==448?12:13;
                respond("streetStare",Voice::Other);
                return;
            }
        }
        if(location==Location::Bar){
            if(object.id==323&&(verb==Open||verb==Close||verb==Walk)){
                if(barTalk.memory.allTrials()||service.behind()){
                    if(verb==Walk&&service.open)service.enterKitchen(hero);
                    else if(verb!=Walk)setDoor(service.open,verb==Open);
                }else if(service.phase||verb==Open){
                    service.warn(hero.pos);
                    if(!service.phase)setDoor(service.open,true);
                }
                return;
            }
            if(object.id==329&&verb==Look){respond("barCozy");return;}
            if(object.id==329&&verb==Use){
                if(food.usingItem==683&&yard.card){
                    food.usingItem=-1;yard.cardFire=-1;
                    message(shipyard::lines.at("burnCard").front());
                }else respond("barUse");
                return;
            }
            if(verb==Talk||verb==Look){
                if(object.id==353||object.id==368){respond("barSleep");return;}
                if(object.id==356){
                    respond(verb==Talk?"barTalk":"barListen");return;
                }
                if(object.id==365){respond("barBusy");return;}
            }
        }
        reject(verb);
    }
    std::vector<Choice> choices()const{
        if(pirates.active())return layoutChoices(screen,pirates.options(),145,8,320);
        if(cookTalk.active())return cookTalk.choices(screen);
        if(reservation.active())return layoutChoices(screen,reservation.options());
        if(mutiny.choosing)return layoutChoices(screen,mutiny.options(carriesRecipe()),145,8,320);
        std::vector<std::u32string> labels;
        if(location==Location::Fortune&&voodoo.active())return layoutChoices(screen,voodoo.options());
        if(location==Location::Shipyard&&yard.busy())return layoutChoices(screen,yard.options(),145,8,320);
        if(location==Location::House&&house.busy())return layoutChoices(screen,house.options(),145,8,320);
        if(voyage.active())return layoutChoices(screen,voyage.options());
        if(plunge.active())return layoutChoices(screen,plunge.options());
        if(meeting.active())return layoutChoices(screen,meeting.options());
        if(prison.active())for(auto key:prison.options(estateState.raided&&!prison.exchanged))labels.push_back((grog::lines.contains(key)?grog::lines:jail::lines).at(key).front());
        else if(toll.active()){
            for(auto key:toll.options(purse.balance,food))labels.push_back(toll.title(key,purse.balance));
            return layoutChoices(screen,labels,145,8,320);
        }else if(training.active()){
            for(auto key:training.options(purse.balance,shop.blade.paid,knowsMaster(),voodoo.chicken))
                labels.push_back(gym::lines.at(key).front());
            return layoutChoices(screen,labels,145,8,320);
        }
        else if(shop.active()){
            for(auto key:shop.options(purse))labels.push_back(store::lines.at(key).front());
            return layoutChoices(screen,labels,145,8,320);
        }
        else if(vendor.active())for(auto key:vendor.options(purse))labels.push_back(merchant::lines.at(key).front());
        else if(location==Location::Tent){
            // SC 32 y LS 207. Las teclas numéricas se asignan sin imprimir prefijos.
            for(auto cue:show.options())labels.push_back(circus::script.at(cue).front());
            return layoutChoices(screen,labels,145,8,320);
        }
        else if(barTalk.active()){
            for(auto key:barTalk.options())labels.push_back(tavern::script.at(key).front());
            return layoutChoices(screen,labels,145,8,320);
        }
        else for(auto key:talk.options())labels.push_back(phrases.at(key).front());
        return layoutChoices(screen,labels);
    }
    // La fila de órdenes y el inventario comparten nombres y zonas de selección.
    using Slot=InventorySlot;
    using Slots=std::vector<Slot>;
    Slots townPage(bool loot,bool mugs,bool stan)const{
        Slots slots;
        auto add=[&](int id,std::u32string name,int row,int x=157,int end=320){
            if(!name.empty())slots.push_back({id,std::move(name),{x,153+row*9},end});
        };
        if(shop.hasCredit()&&loot)add(411,U"nota",4,3,63);
        else if(voodoo.chicken&&!loot)add(391,U"pollo",4,3,63);
        else if(estateState.vase)add(630,U"jarrón",4,3,63);
        if(!loot){
            if(purse.balance>0)add(497,purse.name(),0,157,255);
            for(int i=0;i<3;++i)if(food.place[i]==Kitchen::Bag)
                add(i,estateState.title(food,i),i+1,157,255);
            if(carla.hasShirt(barTalk.memory))add(721,U"camiseta Carla",4,157,255);
            if(vendor.owns)add(449,U"mapa",0,261);
            if(forest.petal)add(estate::Estate::petal,U"pétalo",1,261);
            if(shop.spade.held)add(410,U"pala",2,261);
            if(shop.blade.held)add(402,U"espada",3,261);
            if(excavation.complete)add(729,U"camiseta",4,261);
        }else if(stan){
            add(800,U"brújula magnética",0);
            if(yard.card)add(683,U"tarjeta de visita",1);
        }else if(mugs){
            constexpr const char* names[]={"","mug","full","melting","dying","scrap"};
            for(int i=0;i<5;++i){
                auto state=prison.mugs.state(373+i);
                if(state!=grog::State::Bar)add(373+i,grog::lines.at(names[int(state)]).front(),i);
            }
        }else{
            if(pirates.minutes)add(-3,U"actas",0,261);
            auto items=townLoot();
            for(int i=0;i<5;++i){
                if(i==1&&plunge.hasLetter)add(940,pier::lines.at("letter").front(),1);
                else if(items[i]==586)add(586,U"ídolo fabuloso",i);
                else if(items[i])add(items[i],prison.title(items[i]),i,157,i==0&&pirates.minutes?258:320);
            }
        }
        return slots;
    }
    enum class TownPage { Main, Loot, Mugs, Stan };
    struct TownEntry { int id; Slot slot; TownPage page; };
    bool townInventory()const{
        return !aboard()&&!onIsland()&&(location!=Location::Tent||show.inventory())&&location!=Location::Island&&
               location!=Location::Ship&&location!=Location::Chapter&&
               !(location==Location::House&&house.birdPanel());
    }
    std::vector<TownEntry> townEntries()const{
        std::vector<TownEntry> entries;
        auto append=[&](TownPage page,bool side){
            for(auto& slot:townPage(page!=TownPage::Main,page==TownPage::Mugs,page==TownPage::Stan)){
                if((slot.origin.x<63)!=side)continue;
                if(std::none_of(entries.begin(),entries.end(),[&](auto& e){return e.slot.id==slot.id;}))
                    entries.push_back({slot.id==-3?472:originalItem(slot.id),std::move(slot),page});
            }
        };
        append(TownPage::Main,false);
        append(TownPage::Main,true);
        append(TownPage::Loot,true);
        append(TownPage::Loot,false);
        if(barTalk.memory.allTrials())append(TownPage::Mugs,false);
        if(yard.compass)append(TownPage::Stan,false);
        addCardCopies(entries);
        townOrder.arrange(entries);
        return entries;
    }
    void scrollTown(int delta){
        int count=int(townEntries().size());
        townList=true;
        townScroll=std::clamp(offset(count)+delta,0,lastOffset(count));
    }
    void chooseTown(int index,bool secondary){
        if(!secondary&&actions.selected==Verb::Walk)return;
        auto entries=townEntries();
        int at=offset(int(entries.size()))+index;
        if(index<0||index>=cargoRows||at>=int(entries.size()))return;
        auto& item=entries[at];
        estateState.showLoot=item.page!=TownPage::Main;
        showMugs=item.page==TownPage::Mugs;
        showStan=item.page==TownPage::Stan;
        useTownItem(item.slot.origin,secondary);
    }
    bool townListClick(Point p,bool secondary){
        if(!townInventory())return false;
        if(!townList&&p.y>=189&&p.y<200&&p.x>=119&&p.x<149){
            townList=true;
            townScroll=0;
            return true;
        }
        if(!townList||p.y<152||p.x<149)return false;
        if(int delta=arrowAt(p,int(townEntries().size())))scrollTown(delta);
        else if(int row=pointedRow(p);row>=0)chooseTown(row,secondary);
        return true;
    }
    OrderHistory forwardedOrders;
    Point plaqueApproach(Point p)const{
        // La placa está en el borde oblicuo de la zona 3. La orden y
        // el comienzo de la marcha proyectan (435,103) a 433 y luego a 432.
        auto target=walkTarget(room().map,p);
        return walkTarget(room().map,target.point,target.area).point;
    }
    bool sceneItem(int id)const{
        return (location==Location::Treasure&&id>=724&&id<=727)
            ||(location==Location::Gym&&id>=592&&id<=595)
            ||(location==Location::Bridge&&(id==635||id==637));
    }
    void useTownItem(Point p,bool secondary){
        forwardedOrders.cancel();
        const int first=originalItem(selectedItem());
        if(!secondary&&sceneItem(first)){
            for(const auto& item:townPage(estateState.showLoot,showMugs,showStan)){
                if(!item.contains(p))continue;
                for(const auto& object:room().objects)if(object.id==first){
                    actions.issued=commandTitle();
                    pending=&object;
                    pendingAction=actions.selected;
                    usingSpade=pendingAction==Verb::Use&&item.id==410;
                    food.usingItem=pendingAction==Verb::Give?first:item.id;
                    food.selected=-1;spadeSelected=false;
                    actions.selected=Verb::Walk;
                    auto goal=object.approach;
                    if(first==725)goal=plaqueApproach(goal);
                    hero.walk(room().map,goal);
                    return;
                }
            }
            return;
        }
        const bool combine=!secondary&&actions.selected==Verb::Use&&OrderHistory::forwardsUse(first);
        if(!screen.lights||combine||offeringDocument()){
            for(const auto& item:townPage(estateState.showLoot,showMugs,showStan)){
                if(!item.contains(p))continue;
                if(!screen.lights&&darkLook(secondary?Verb::Look:actions.selected))return;
                const int second=originalItem(item.id);
                if(offeringDocument()&&documentOrder(second,secondary))return;
                if(combine&&forwardedOrders.mutualUse(first,second)){
                    if(!forwardedOrders.forwarding())reject(Verb::Use);
                    return;
                }
            }
        }
        spadeSelected=false;
        if((location==Location::Store||location==Location::Bar)&&!secondary&&actions.selected==Verb::Give&&selectTownGift(p))return;
        else if(shop.hasCredit()&&estateState.showLoot&&p.x<63&&p.y>=189){
            if(!secondary&&actions.selected==Verb::Give)food.selected=411;
            else{readLabel(store::Cue::creditLabel);food.selected=-1;actions.selected=Verb::Walk;}
        }
        else if(voodoo.chicken&&!estateState.showLoot&&p.x<63&&p.y>=189){
            if(secondary||actions.selected==Verb::Look){
                voodoo.identified=true;
                for(auto& text:fortune::lines.at("inspect"))message(text);
                food.selected=-1;actions.selected=Verb::Walk;
            }else{food.selected=391;actions.selected=Verb::Use;}
        }
        else if(turnItemPage(p))return;
        else if(estateState.showLoot&&p.x>=155){
            constexpr const char* names[]={"toolLook","manualLook","lipsLook","sprayLook"};
            if(p.y<153||p.y>=198)return;
            int row=(p.y-153)/9;
            if(showStan){
                if(row>1||(row==1&&!yard.card))return;
                bool use=!secondary&&actions.selected==Verb::Use;
                if(row==1&&use){food.selected=683;return;}
                auto key=row?"readCard":use?"compassHere":"readCompass";
                for(auto& text:shipyard::lines.at(key))message(text);
                food.selected=-1;actions.selected=Verb::Walk;return;
            }
            if(showMugs){selectMug(373+row,secondary||actions.selected==Verb::Look);return;}
            if(row==1&&plunge.hasLetter){
                if(actions.selected==Verb::Give&&!secondary){food.selected=940;return;}
                for(auto key:{"address","warning","signature"})
                    for(auto& text:pier::lines.at(key))talk.pages.say(Voice::Player,text,940);
                hero.tick=0;food.selected=-1;actions.selected=Verb::Walk;
                return;
            }
            if(row==0&&p.x>=258&&pirates.minutes){
                mugMessage(food.selected==890?"minutes0054":"minutes0020");
                food.selected=-1;actions.selected=Verb::Walk;return;
            }
            int id=townLoot()[row];
            if(id==890&&actions.selected==Verb::Use&&!secondary){food.selected=id;return;}
            if(!id)return;
            if(id==889&&location==Location::Bridge&&!secondary&&actions.selected==Verb::Use){
                food.selected=id;return;
            }
            if(id==409&&(secondary||actions.selected==Verb::Use)){
                readLabel(secondary?store::Cue::mintLabel:store::Cue::refreshing);
                actions.selected=Verb::Walk;food.selected=-1;return;
            }
            if((id==409||id==889)&&actions.selected!=Verb::Look){
                food.selected=id;actions.selected=Verb::Give;return;
            }
            if(id==893){
                if(prison.file&&actions.selected==Verb::Use&&!secondary){food.selected=id;return;}
                if(!prison.file&&actions.selected!=Verb::Look){
                    prison.file=true;message(jail::lines.at("found").front());
                }else message(jail::lines.at(prison.file?"metal":"heavy").front());
            }else if(id==409||id==884)message(jail::lines.at(id==409?"label":"pretty").front());
            else if(id==586)message(pier::lines.at("look586").front());
            else if(id==892)message(stapleReply(secondary));
            else message(estate::foyer::script.at(names[row]).front());
            actions.selected=Verb::Walk;food.selected=-1;
        }
        else if(p.x<63&&p.y>=189&&estateState.vase){
            if(!secondary&&actions.selected==Verb::Use){food.selected=630;return;}
            for(auto& text:estate::lines.at("vase"))message(text);
            actions.selected=Verb::Walk;food.selected=-1;
        }
        else if(p.x>=157&&p.x<255&&p.y>=189&&p.y<198&&carla.hasShirt(barTalk.memory)){
            for(auto& text:duel::carla::lines.at(actions.selected==Verb::Use?"care":"read"))message(text);
            actions.selected=Verb::Walk;food.selected=-1;
        }
        else if(p.x>=255&&p.y>=171&&p.y<180&&shop.spade.held){
            food.selected=-1;
            if(secondary||actions.selected==Verb::Look){
                readGear(store::Cue::shovelLabel);actions.selected=Verb::Walk;
            }else{spadeSelected=true;actions.selected=Verb::Use;}
        }else if(p.x>=255&&p.y>=180&&p.y<189&&shop.blade.held){
            readGear(store::Cue::swordLabel);actions.selected=Verb::Walk;
        }else if(p.x>=255&&p.y>=189&&p.y<198&&excavation.complete){
            for(auto key:{dig::Cue::inscription,dig::Cue::tooSmall})
                for(auto& text:dig::lines.at(key))message(text);
            actions.selected=Verb::Walk;
        }
        else if(forest.petal&&p.x>=255&&p.y>=162&&p.y<171){
            if(secondary||actions.selected==Verb::Look){
                narrate(woods::Line::petal);
                actions.selected=Verb::Walk;food.selected=-1;
            }else if(estateState.combine(estate::Estate::petal,food,forest))actions.selected=Verb::Walk;
            else{food.selected=estate::Estate::petal;actions.selected=Verb::Use;}
        }
        else if(p.x>=157&&p.y>=162&&p.y<189){
            int item=(p.y-162)/9;
            if(food.place[item]==Kitchen::Bag){
                if(secondary||actions.selected==Verb::Look){
                    examine(item);food.selected=-1;actions.selected=Verb::Walk;
                }else if(estateState.combine(item,food,forest))actions.selected=Verb::Walk;
                else{
                    food.selected=item;
                    if(location!=Location::Bridge||actions.selected!=Verb::Give)actions.selected=Verb::Use;
                }
            }
        }
        else if(vendor.owns&&p.x>=255&&p.y>=153&&p.y<162){
            if(!documentOrder(449,secondary)&&!pending&&hero.path.empty()){
                clearSentence();vendor.inspect(location,hero);
            }
        }
        else if(purse.balance>0&&p.x>=157&&p.y>=153&&p.y<162){
            if(secondary||actions.selected==Verb::Look)message(purse.look());
            else if(actions.selected==Verb::Use)food.selected=497;
            else if(location==Location::Bridge){food.selected=497;actions.selected=Verb::Give;}
            else if(location==Location::Shipyard){food.selected=497;actions.selected=Verb::Use;}
        }
    }
    bool hasItemPages()const{
        return pirates.minutes||yard.compass||shop.hasCredit()||estateState.raided
            ||(voodoo.chicken&&estateState.vase)||shop.mintBought;
    }
    bool turnItemPage(Point p){
        if(townList||p.x<63||p.x>=150||p.y<189||p.y>=200||!hasItemPages())return false;
        if(estateState.showLoot&&!showStan&&!showMugs&&barTalk.memory.allTrials())showMugs=true;
        else if(estateState.showLoot&&!showStan&&yard.compass){showStan=true;showMugs=false;}
        else{showStan=showMugs=false;estateState.showLoot=!estateState.showLoot;}
        selectVerb(Verb::Walk);
        return true;
    }
public:
    void writeCargo(std::ostream& out)const{
        const auto& order=cargoOrder.acquired();
        if(!aboard()||(!cargoList&&order.empty()))return;
        out<<" @CARGO "<<(cargoList?offset(int(packedCargo().size())):-1)<<' '<<order.size();
        for(int id:order)out<<' '<<id;
    }
    bool readCargoOrder(std::istream& in){
        std::string tag;
        int position,count;
        auto owned=shipPickups();
        if(!(in>>tag>>position>>count)||tag!="@CARGO"||position< -1||
           position>lastOffset(int(manifestEntries().size()))||count<0||
           count>int(owned.size())||(!count&&position<0))return false;
        std::vector<int> acquired(count);
        for(auto& id:acquired)if(!(in>>id))return false;
        if(!cargoOrder.restore(acquired,owned))return false;
        cargoList=position>=0;
        cargoScroll=std::max(0,position);
        return true;
    }
    bool landedBag=false;
    void writeLuggage(std::ostream& out)const{
        if(weddingRoom(location))return;
        if(landedBag){
            // Solo el libro y la tinta de las recogidas de a bordo sobreviven al vuelo.
            auto ids=cargoOrder.acquired();
            std::erase_if(ids,[](int id){return id!=80&&id!=88;});
            out<<" @LANDEDBAG "<<ids.size();
            for(int id:ids)out<<' '<<id;
        }
        if(landing.mintsGiven)out<<" @MINTGIFT";
    }
    bool restoreLuggage(const std::vector<int>& ids){
        if(landing.mintsGiven&&(!shop.mintBought||!landing.atlas.tribe.accepted))return false;
        return ids.empty()||cargoOrder.restore(ids,shipPickups());
    }
    void writeIslandOrder(std::ostream& out)const{
        if(weddingRoom(location))return;
        const auto& ids=islandOrder.history.acquired();
        if(ids.empty())return;
        out<<" @ISLANDORDER "<<ids.size();
        for(int id:ids)out<<' '<<id;
    }
    bool restoreIslandOrder(const std::vector<int>& ids){
        using Order=departure::IslandOrder;
        return islandOrder.history.restore(ids,Order::owned(Order::snapshot(landing)));
    }
    bool islandList=false;
    int islandScroll=0;
    int islandOffset()const{return offset(int(islandEntries().size()));}
    bool cargoList=false;
    int cargoScroll=0;
    void writeTownOrder(std::ostream& out)const{
        if(townOrder.acquired().empty()||weddingRoom(location))return;
        auto ids=townOrder.acquired();
        auto owned=carriedTownIds();
        std::erase_if(ids,[&](int id){return std::find(owned.begin(),owned.end(),id)==owned.end();});
        if(ids.empty())return;
        out<<" @MELEEORDER "<<ids.size();
        for(int id:ids)out<<' '<<id;
    }
    bool restoreTownOrder(std::vector<int> ids){
        // Las partidas anteriores conservaban el identificador de vestíbulo.
        if(prison.idol&&!aboard()&&!onIsland()){
            if(std::count(ids.begin(),ids.end(),884)>1)return false;
            if(townLoot()[3]==586)std::replace(ids.begin(),ids.end(),884,586);
            else if(!townLoot()[3])std::erase(ids,884);
        }
        return !weddingRoom(location)&&townOrder.restore(ids,carriedTownIds());
    }
    bool townList=false;
    int townScroll=0;
    int townOffset()const{return std::clamp(townScroll,0,lastOffset(int(townEntries().size())));}
    // La última columna clicable incluye el avance de la última letra.
    Slot listRow(int id,std::u32string name,int row)const{
        int end=176+std::min(144,screen.textWidth(name));
        return {id,std::move(name),{176,152+8*row},end,8};
    }
    int pointedRow(Point p)const{
        if(p.x<176||p.y<152||p.y>=200)return -1;
        const auto visible=inventorySlots();
        int row=(p.y-152)/8;
        return row<int(visible.size())&&visible[row].contains(p)?row:-1;
    }
    Slots inventorySlots()const{
        const auto& finale=landing.atlas.wedding.finale;
        if(weddingRoom(location))return finale.inventory(screen,purse);
        if(townList&&townInventory()){
            auto entries=townEntries();
            Slots visible;
            int count=int(entries.size()),start=offset(count);
            for(int i=0;i<cargoRows&&start+i<count;++i){
                auto& slot=entries[start+i].slot;
                visible.push_back(listRow(slot.id,std::move(slot.name),i));
            }
            return visible;
        }
        Slots slots;
        auto add=[&](int id,std::u32string name,int row,int x=157,int end=320){
            if(!name.empty())slots.push_back({id,std::move(name),{x,153+row*9},end});
        };
        if((islandList&&islandInventory())||(aboard()&&cargoList)){
            auto entries=onIsland()?islandEntries():packedCargo();
            int count=int(entries.size()),start=offset(count);
            for(int i=0;i<cargoRows&&start+i<count;++i){
                auto& item=entries[start+i];
                slots.push_back(listRow(item.id,std::move(item.name),i));
            }
            return slots;
        }
        if(aboard()){
            auto items=cargo();
            for(int i=0;i<5;++i)add(cargoId(i),items[i],i);
            return slots;
        }
        return townPage(estateState.showLoot,showMugs,showStan);
    }
private:
    int selectedItem()const{return spadeSelected?410:food.selected;}
    static int originalItem(int id){
        constexpr int kitchenIds[]={331,333,378};
        return id>=0&&id<3?kitchenIds[id]:id;
    }
    std::u32string commandTitle(const Slots& slots,std::optional<Verb>* hint=nullptr)const{
        const Slot *first=nullptr,*hover=nullptr;
        for(auto& slot:slots){
            if(slot.id==selectedItem())first=&slot;
            if(slot.contains(actions.cursor))hover=&slot;
        }
        Slot hidden{};
        if(!first&&townList&&townInventory()&&selectedItem()>=0){
            for(auto& entry:townEntries())if(entry.slot.id==selectedItem()){
                hidden=std::move(entry.slot);first=&hidden;break;
            }
        }
        if(!first&&aboard()&&cargoList&&selectedItem()>0){
            for(auto& item:packedCargo())if(item.id==selectedItem()){
                hidden.id=item.id;hidden.name=std::move(item.name);first=&hidden;break;
            }
        }
        if(location==Location::Tent&&show.inventory()&&first&&actions.selected==Verb::Give){
            Point world{actions.cursor.x+screen.camera,actions.cursor.y};
            return actions.sentence(show.brotherAt(world)?U"Fettucini Brothers":U"",first->name,U"a");
        }
        auto target=hit(actions.cursor);
        std::u32string_view name;
        if(target&&commandTarget(target->id,first!=nullptr)){
            name=target->name;
            if(hint)*hint=suggestedVerb(target->id);
        }else if(hover){
            int id=aboard()?hover->id:originalItem(hover->id);
            if(commandTarget(id,first!=nullptr)){
                if(hint)*hint=suggestedVerb(id);
                if(hover!=first&&actions.selected!=Verb::Walk)name=hover->name;
            }
        }
        if(sceneItem(food.selected)){
            for(const auto& obj:room().objects)if(obj.id==food.selected)
                return actions.sentence(hover?name:std::u32string_view{},obj.name,
                                        actions.selected==Verb::Give?U"a":U"con");
        }
        if(shipTarget(food.selected)){
            for(const auto& obj:room().objects)if(obj.id==food.selected)
                return actions.sentence(hover?name:std::u32string_view{},obj.name,U"con");
        }
        if(looseSupply(food.selected)){
            for(const auto& obj:room().objects)if(obj.id==food.selected)
                return actions.sentence(target==&obj?std::u32string_view{}:name,obj.name,U"con");
        }
        if(!first)return actions.sentence(name);
        std::u32string_view link;
        if(actions.selected==Verb::Give)link=U"a";
        else if(actions.selected==Verb::Use){
            int id=aboard()?first->id:originalItem(first->id);
            if(location==Location::Galley&&galleyUse(id))link=U"con";
            else if(aboard()&&(id==951||id==95||id==105||id==904||id==80||id==81))link=U"con";
            else if(auto it=useLinks.find(id);it!=useLinks.end())link=it->second;
            if(forwardedOrders.forwarding()){
                const int other=forwardedOrders.first==id?forwardedOrders.second:forwardedOrders.first;
                for(const auto& entry:townEntries())if(entry.id==other)
                    return actions.sentence(entry.slot.name,first->name,link);
            }
        }
        return actions.sentence(name,first->name,link);
    }
    void drawPanel(){
        // SC 18 en modo 3 retira también el inventario durante el disparo.
        if(supplies.launch)return;
        const auto layout=choices();
        if(!layout.empty()){
            auto start=std::max(0,layout.front().y-1);
            std::fill(screen.pixels.begin()+320*start,screen.pixels.end(),0xff000000);
            for(const auto& item:layout){
                int y=item.y;
                bool scriptMenu=barTalk.active()||pirates.active()||location==Location::Tent||training.active()||toll.active()||cookTalk.active()||mutiny.choosing||shop.active()||
                                (location==Location::Shipyard&&yard.busy())||(location==Location::House&&house.busy());
                bool selected=scriptMenu?item.overText(screen,actions.cursor):item.contains(actions.cursor.y);
                int color=selected?14:scriptMenu?2:11;
                if(!scriptMenu)screen.label(std::u32string(1,U'1'+item.index),{1,y},color);
                for(const auto& row:item.rows){
                    if(location==Location::Tent&&show.phase==circus::Phase::Answer)
                        screen.paragraph(prologue::dizzyFont,row,{0,y},320,prologue::dizzyHeight,color,false);
                    else screen.label(row,{scriptMenu?0:13,y},color);
                    y+=item.rowHeight;
                }
            }
        }else if(!pirates.active()&&!ratBusy()&&!cookTalk.active()&&!reservation.active()&&!conversation()&&!plunge.active()&&!meeting.active()&&!prison.active()&&!training.active()&&!toll.active()&&!shop.active()&&(!vendor.active()||vendor.mapMoving()||vendor.holdingMap)&&!talk.active()&&!barTalk.active()&&(location!=Location::Tent||show.inventory())){
            auto slots=inventorySlots();
            if(location==Location::House&&house.birdPanel())
                house.birdActions(screen,actions,hit(actions.cursor));
            else{
                std::optional<Verb> hint;
                auto title=commandTitle(slots,&hint);
                actions.drawCommand(screen,title,{},hint);
            }
            if(townInventory()){
                if(townList){
                    drawInventoryList(slots,int(townEntries().size()),selectedItem());
                    return;
                }
                screen.label(U"Lista",{119,189},14);
            }
            if(aboard()){
                if(!cargoList)screen.label(U"Lista",{2,189},14);
                if(cargoList){drawInventoryList(slots,int(packedCargo().size()),selectedItem());return;}
            }
            for(auto& slot:slots)screen.label(slot.name,slot.origin,selectedItem()==slot.id?14:11);
            if(aboard()){
                screen.label(U"Objetos >",{63,189},14);
                return;
            }
            if(hasItemPages())screen.label(!estateState.showLoot?U"Objetos >":showStan?U"< Volver":barTalk.memory.allTrials()&&!showMugs?U"Jarras >":yard.compass?U"Stan >":U"< Volver",{63,189},14);
            if(missingRoom){
                auto id=std::to_string(missingRoom);
                screen.label(U"Sala "+std::u32string(id.begin(),id.end())+U" pendiente",{155,182},8);
            }
        }
    }
public:
    // SC 23 consulta la entrada 90 del objeto cada vez que cambia el destino.
    // Aquí se consulta al dibujar, de modo que también reacciona al abrir una puerta.
    std::optional<Verb> suggestedVerb(int id)const{
        using enum Verb;
        switch(id){
            case 437:return doorAction(doorOpen);
            case 322:case 323:case 894:case 381:case 452:case 401:case 447:
            case 473:case 633:case 632:case 634:case 592:return useDoor(id);
            case 713:if(!training.doorOpen)return Open;return {};
            case 446:if(!shop.open)return Open;return {};
            case 332:if((cookTalk.memory&12)!=12)return Talk;return {};
            case 404:return shop.safe&&shop.safe->suggested()==store::CreditPuzzle::Turn::Push?Push:Pull;
            case 596:case 606:return doorAction(pole.doorOpen);
            case 477:if(!pole.doorOpen)return Open;return {};
            case 486:if(!house.birdPanel())return Open;return {};
            case 82:return doorAction(cabin.chest);
            case 83:return doorAction(supplies.open);
            case 85:return doorAction(supplies.cupboard);
            case 89:return doorAction(cabin.drawer);
            case 96:return doorAction(supplies.locker);
            case 181:return doorAction(supplies.pantry);
            case 261:return doorAction(cabin.door);
            case 248:case 249:return landing.atlas.art.preferred(id);
            case 303:case 314:
                return landing.atlas.tribe.prefer(id);
            case 750:case 801:return doorAction(landing.atlas.ghosts.open);
            case 784:return doorAction(landing.atlas.magnet.hatch);
            case 803:return doorAction(landing.atlas.ghosts.rightOpen);
        }
        if(auto it=objectHints.find(id);it!=objectHints.end())return it->second;
        return {};
    }
    bool commandTarget(int id,bool second)const{
        if(actions.selected==Verb::Talk){
            if(id==332&&(cookTalk.memory&12)==12)return false;
            return talkTargets.contains(id)||id==7;
        }
        if(actions.selected==Verb::Give&&second){
            // EN 28, 0047. El cocinero conserva OC 332, sin la clase de entrega.
            if(id==332&&barTalk.memory.allTrials())return false;
            return giftTargets.contains(id)||id==7||(id==2&&location==Location::Grove);
        }
        return true;
    }
    Actions islandActions()const{return islandActions(islandBag(),islandSelection());}
    std::u32string commandTitle()const{return commandTitle(inventorySlots());}
    long long musicOffset()const{
        if(plunge.active()||location==Location::Dock)return pier::PierMusic::offset(plunge.theme.tick);
        if(location!=Location::LastYard)return -1;
        auto& f=landing.atlas.wedding.finale;
        if(music()==&shipMusic)return -1;
        return pier::PierMusic::offset(f.musicTick);
    }
    const audio::Score* music()const{
        if(trail.music&&(location==Location::HighStreet||location==Location::Street||location==Location::Dock||
             location==Location::Lookout||location==Location::Island||woods::contains(int(location))))return signTicks?nullptr:&trailMusic;
        if(plunge.active()||location==Location::Dock)return plunge.theme.score();
        // SC 128 activa el bit 453. EN 34 pide el tema ya en la calle alta
        // y EN 78 lo conserva si aún está sonando al entrar en la iglesia.
        if(location==Location::EarlyChurch||location==Location::ReturnHigh||location==Location::Church)return &churchMusic;
        if(location==Location::Altar||location==Location::LastYard){
            auto& f=landing.atlas.wedding.finale;
            if(f.stage>=departure::Finale::Offer||(f.stage==departure::Finale::Portrait&&f.musicTick>=0)){
                if(f.stage==departure::Finale::Complete)return &shipMusic;
                if(f.stage==departure::Finale::Credits&&f.card>=int(departure::cards.size())-4)return &shipMusic;
                return f.musicTick<pier::PierMusic::loopAt?&endingMusic:&creditsMusic;
            }
            return f.stage>departure::Finale::Spray||(f.stage==departure::Finale::Spray&&f.tick>=departure::Finale::sprayHit)?nullptr:&shipMusic;
        }
        if(landing.atlas.home.phase==departure::RootReturn::PartFour)return &returnMusic;
        // EN de 12 y 65 consultan el tema antes de solicitarlo. Al pasar
        // a 69 o 39 se conserva la misma partitura y su punto de lectura.
        if(mapRegion(location)||location==Location::Grove||location==Location::Plaza||
           location==Location::Sanctuary)return &jungleMusic;
        if(location==Location::HellHall||location==Location::Maze)return &mysteryMusic;
        if(location==Location::Hull&&landing.atlas.cargo.fanfare)return &crateMusic;
        if(location==Location::GhostDeck)return landing.atlas.ghosts.quiet()?nullptr:&ghostMusic;
        if(location==Location::Beach)return landing.stage==departure::Landing::Title?&landingMusic:nullptr;
        if(voyage.active()){
            if(voyage.titleCard())return &voyageTitleMusic;
            return voyage.onDeck()?&crewMusic:nullptr;
        }
        if(woods::contains(int(location))){
            // LS 205 elige Var[86] si Var[93] no estaba sonando, incluso
            // durante SC 64. La entrada normal espera al fin del seguimiento.
            bool crossed=forest.ravineOpen&&(trail.crossing||trail.room()==61);
            return signTicks||(trail.room()&&!crossed)?nullptr:&forestMusic;
        }
        if(location==Location::Fortune&&!voodoo.musicDelay)return &mysteryMusic;
        // SC 105 espera al efecto 28 y a delay(30). OC 184 corta el tema al salir.
        if(location==Location::Galley&&stew.complete()&&!stew.seen&&!stew.quietReturn&&
           (crossing.stage!=departure::PassageScene::Vapour||crossing.tick>=departure::PassageScene::startMusic))return &mysteryMusic;
        // LS 200 no detiene la pieza al entrar al camarote. Dejar que termine una vez.
        if(aboard()&&crewThemeStarted)return &crewMusic;
        if(location==Location::Tent&&show.music)return &circusMusic;
        if(location==Location::Bar&&!barTalk.memory.allTrials()&&!barTalk.quiet)return &barMusic;
        // SC 118 inicia el tema en negro, SC 117 al cargar el río.
        if(location==Location::Ship&&(showHideout||interlude.turn>=1))return &shipMusic;
        if(location==Location::Chapter)return &chapterMusic;
        if(location==Location::Island&&!road.active())return &islandMusic;
        if(location==Location::Lookout&&inIntro()&&openingStarted)return &openingMusic;
        return nullptr;
    }
    fortune::Shop voodoo;
    hook::House house;
    bool fromShore=false;
    Town town;
    ship::Interlude interlude;
    ship::Hideout hideout;
    Actor seated{bar::seated,{428,125},Front,{}};
    bool showMugs=false,showStan=false,fromJail=false;
    bool hideoutSeen=false,showHideout=false;
    void finishShip(){
        if(showHideout){
            showHideout=false;
            if(fromJail){fromJail=false;arrive(Location::HighStreet,high::approach443,high::approach443);}
            else if(fromShore){fromShore=false;toMap(island::Coast);}
            else toMap(island::Fork);
        }
        else backFromBar();
    }
    Point replyAt{};
    int replyColor=7;
    Kitchen food;
    estate::Estate estateState;
    estate::Office office;
    jail::Prison prison;
    estate::Theft theft;
    governor::Meeting meeting;
    pier::Fall plunge;
    pier::DockCamera dockCamera;
    DockWalk dockPath;
    DockPasser dockPasser;
    bool canPreviewDock()const{
        return location==Location::Dock&&!dockPasser.active()&&!pending&&hero.path.empty()
            &&talk.pages.empty()&&!plunge.active()&&!readingDocument();
    }
    void previewDock(bool fromBar){
        if(!canPreviewDock())return;
        dockPasser.previousCamera=screen.camera;
        screen.camera=std::max(0,room().background.width-320);
        dockPasser.start(room(),fromBar,doorOpen);
        if(dockPasser.phase==DockPasser::Opening)setDoor(doorOpen,true);
    }
    departure::Voyage voyage;
    bool crewThemeStarted=false;
    departure::Supplies supplies;
    departure::Landing landing;
    bool onIsland()const{return islandLocation(location);}
    departure::Stew stew;
    departure::PassageScene crossing;
    departure::Mutiny mutiny;
    struct CabinState {
        bool drawer=false,book=false,bookmark=false,pen=false,ink=false,chest=false,door=false;
        bool arrival=false,redirected=false;
        int age=0,turn=0,reach=0;
        isla::RoomWalk entry;
        bool locked()const{return reach||turn||(arrival&&age<ScriptClock::cycles(1));}
        int page=0;
    } cabin;
    void finishOffice(){
        office.finish(estateState,hero,screen,effects);
        for(auto& text:estate::foyer::script.at("exit"))message(text);
    }
    circus::Show show;
    merchant::Seller vendor;
    Service service;
    woods::State forest;
    woods::Path forestPath;
    woods::Fireflies fireflies;
    store::Shop shop;
    shipyard::Yard yard;
    bridge::Toll toll;
    gym::Training training;
    // SC 57 carga el interior en 100F y recupera el exterior en 1DC9.
    void syncLessonRoom(){
        if(training.insideGym()){
            if(location==Location::Gym)arrive(Location::GymInside,training.pupil.pos,training.pupil.pos);
            hero.pos=training.pupil.pos;
            hero.facing=training.action()==gym::Training::Intro?Right:training.pupil.facing;
        }else if(location==Location::GymInside&&training.menu==gym::Training::Menu::ReturnOutside){
            arrive(Location::Gym,gym::approach592,gym::approach592);
            hero.facing=Front;
            training.doorOpen=true;
        }
    }
    void previewGym(){
        food.outside=toll.paid=true;
        food.place[Kitchen::Fish]=Kitchen::Consumed;
        training.doorOpen=false;
        arrive(Location::GymInside,{134,123},{134,123});
    }
    duel::Encounter road;
    void enterRoad(std::optional<Point> initial={}){
        // Las partidas antiguas permitían encontrar a tres piratas tras la clase.
        if(!road.visits&&training.trained)road.visits=3;
        road.enter(initial.value_or(hero.pos),training.trained,training.record,barTalk.memory.allTrials()||trail.room()!=0);
    }
    void finishRoad(){
        if(road.active())return;
        if(road.loan){purse.change(2,0);road.loan=false;}
        // SC 111 vuelve a cargar la sala 85 en la posición anterior al encuentro.
        enterRoad();
    }
    duel::carla::Visit carla;
    dig::Excavation excavation;
    isla::FollowCamera followCamera;
    bool followsIsland()const{
        return location==Location::GhostDeck||location==Location::Hull||
            location==Location::HellHall||location==Location::ReturnStreet||
            location==Location::River||location==Location::Summit||
            location==Location::Plaza||location==Location::Sanctuary||
            (location==Location::Village&&!landing.atlas.tribe.busy()&&!landing.atlas.home.active())||
            (location==Location::Beach&&landing.stage==departure::Landing::Free);
    }
    bool followsHero()const{
        return location==Location::Dock||location==Location::Alley||location==Location::Treasure
            ||location==Location::Street||location==Location::HighStreet
            ||(location==Location::Shipyard&&yard.bought()&&!yard.busy()&&!yard.waitCoins&&!yard.shaking())
            ||followsIsland();
    }
    bool spadeSelected=false,usingSpade=false;
    audio::Effects effects;
    int signTicks=0;
    // SC 25 y 26. La misma puerta puede tener dos objetos en salas distintas.
    void setDoor(bool& state,bool open){
        if(state==open)return;
        state=open;
        effects.play(open?sounds::effect0002:sounds::effect0003);
    }
    void leaveHouse(){
        effects.stop(sounds::effect0004);
        // EN 48 espera dos ciclos antes de cerrar las dos caras de la puerta.
        pole.phase=shore::Pole::Phase::Returning;pole.tick=0;
        arrive(Location::Shore,shore::approach596,shore::approach596);
    }
    store::Trail trail;
    store::Visit visitAtHouse;
    island::HousePath housePath;
    void prepareShopTopics(){
        shop.masterKnown=knowsMaster();
        shop.hasRepellent=townLoot()[3]==889;
        shop.needsRepellent=prison.asked&&!prison.exchanged;
    }
    void ringBell(){
        trail.stop();
        effects.play(sounds::effect0021);
        prepareShopTopics();
        shop.bell();
    }
    void shopStep(){
        int previous=shop.display;
        bool wasAway=shop.away;
        if(!shop.pages.empty()){
            auto at=shop.pages.current().voice==Voice::Player?hero.pos:shop.owner.pos;
            shop.pages.wrapCurrent(screen.voiceFont,screen.actorSpeechWidth(at));
        }
        shop.step(purse);
        if(shop.menu==store::Shop::Menu::Browse&&shop.pages.empty())
            shop.farewell(training.record.scriptRandom(5));
        if(shop.menu==store::Shop::Menu::Collect){
            shop.customerWalk.step(hero,store::scene);
            shop.collectionStep(hero);
        }else if(shop.menu==store::Shop::Menu::Restock)shop.restockStep(hero);
        if(!wasAway&&shop.away&&!carla.recruited)trail.start();
        if(shop.display!=previous)effects.play(sounds::effect0007);
    }
    Location location=Location::Lookout;
    Location previousRoom{};
    int entryObject=0;
    // Al abandonar el mapa se vuelve a vestir el traje 1. La primera
    // conversación sustituye la orden inicial de la cabeza por la acción 5.
    bool initialHead=false;
    static constexpr bool townHeadRoom(Location where){
        return where==Location::Lookout||where==Location::Dock||where==Location::Bar||
               where==Location::Kitchen||where==Location::Street||where==Location::HighStreet||
               where==Location::Store||where==Location::Clearing;
    }
    bool playerVoice(bool hasText)const{
        return (!pirates.pages.empty()&&pirates.pages.current().voice==Voice::Player)||
               (!cookTalk.pages.empty()&&cookTalk.pages.current().voice==Voice::Player)||
               (!reservation.pages.empty()&&reservation.pages.current().voice==Voice::Player)||
               (hasText&&talk.pages.current().voice==Voice::Player)||
               (!barTalk.pages.empty()&&barTalk.pages.current().voice==Voice::Player);
    }
    Conversation talk;
    tavern::Session barTalk;
    Actions actions;
    Purse purse;
    bool doorOpen=false, chapterShown=false, heardAbduction=false;
    bool circusDiscovered=false,shipyardDiscovered=false;
    clearing::Flags flags;
    clearing::Trail circusPath;
    int clearingCamera=0;
    shore::Pole pole;
    shore::CablePalette cablePalette;
    StreetPirates pirates;
    Dialogue ratPages;
    bool ratBusy()const{return town.ratAge>=0;}
    void askPirates(int index){
        bool owned=pirates.minutes;
        pirates.choose(index);
        if(!owned&&pirates.minutes)purse.change(std::min(2,32767-purse.balance),0);
    }
    void warnRat(int count){
        town.startRat(count);
        auto say=[&](const char* key,int cue){
            for(const auto& text:grog::lines.at(key))
                ratPages.sayWrapped(Voice::Other,text,prologue::smallFont,Screen::fixedSpeechWidth(110),6,0,cue);
        };
        constexpr const char* warnings[]={"rat0028","rat0067","rat00AF","rat0106","rat0196"};
        // 0159 y 0174–0182 preceden al último aviso.
        if(count==5)ratPages.say(Voice::Other,U"",0,ScriptClock::cycles(11));
        say(warnings[count-1],count);
        if(count==4)say("rat012D",6);
    }
    bool streetConversation(){
        if(!ratBusy())++town.rodent.tick;
        Point cursor{actions.cursor.x+screen.camera,actions.cursor.y};
        if(pirates.active()){
            pirates.step(training.record.scriptRandom);
            return true;
        }
        if(ratBusy()){
            ratPages.step();
            town.reactRat(hero,ratPages.empty());
            return true;
        }
        if(!town.ratScan||!--town.ratScan){
            town.ratScan=ScriptClock::cycles(1);
            if(!town.onRat(cursor))town.ratHover=false;
            else if(!town.ratHover&&!vendor.active()&&!town.busy()&&talk.pages.empty()&&!pending
                    &&food.selected!=889&&hero.pos.y>110&&std::abs(hero.pos.x-town.rodent.pos.x)<100
                    &&std::abs(hero.pos.y-town.rodent.pos.y)<100){
                warnRat(town.ratCount+1);
                return true;
            }
        }
        return false;
    }
    alley::Encounter encounter;
    HighArch highArch;
    int activePortrait=0;
    isla::RoomReveal portraitReveal;
    int pourTicks=0,pourTarget=0;
    CookTalk cookTalk;
    void updateCook(bool skipping=false){
        auto& rng=training.record.scriptRandom;
        const bool hasGrog=prison.mugs.active()!=0;
        if(skipping)cookTalk.skip(rng,hasGrog,hero.facing);
        else cookTalk.step(rng,hasGrog,hero.facing);
        if(cookTalk.learnedRaid)reservation.memory|=Reservation::Asked;
        if(cookTalk.memory&CookTalk::News)heardAbduction=true;
    }
    Reservation reservation;
    void finishReservation(){
        if(!reservation.active())highArch.path.go(hero,high::scene,{479,111});
    }
    bool churchOpen=false,churchVisited=false;
    int missingRoom=0,chapterTicks=0;
    const Hotspot* pending=nullptr;
    Verb pendingAction=Verb::Walk;
    void key(char code){
        trackInventory([&]{handleKey(code);});
        if(actions.selected!=Verb::Walk||house.birdVerb>=0)actions.issued.clear();
    }
    bool readingDocument()const{return supplies.reading||vendor.viewing||vendor.mapMoving();}
    void advanceVendor(bool skipping=false){
        if(skipping)vendor.skip();
        else if(readingDocument())vendor.stepMap();
        else{
            if(!vendor.pages.empty()){
                auto at=vendor.pages.current().voice==Voice::Player?hero.pos:town.citizen.pos;
                vendor.pages.wrapCurrent(screen.voiceFont,screen.actorSpeechWidth(at));
            }
            vendor.step();
        }
        // La carga del mapa de baile (SC 120, 01F8) ejecuta EX de 34.
        if(vendor.viewing&&location==Location::HighStreet)trail.music=false;
    }
    void closeDocument(){
        if(vendor.mapMoving())return;
        if(vendor.viewing)vendor.closeMap();
        supplies.reading=false;supplies.recipeBlack=0;
    }
    void handleKey(char code){
        if(returningInWoods)return;
        if(diskPrompt()){talk.pages.advance();return;}
        if(mutiny.staging()||supplies.chestDelay||stew.reach)return;
        if(dockPasser.active())return;
        if(crossing.busy())return;
        // SC 63 delega el teclado a SC 4. Las teclas del inventario
        // no son clics en el documento ni en el panel oculto.
        if(readingDocument())return;
        if(shop.door.active()||(location==Location::Fortune&&voodoo.locked()))return;
        if(location==Location::Bar&&service.blocking())return;
        if(supplies.launch||supplies.preparingCannon())return;
        if(housePath.moving()||visitAtHouse.blocking())return;
        if(yard.locked())return;
        if(location==Location::House&&house.birdPanel()){
            auto slot=house.birdKeys.find(code);
            if(slot!=std::string_view::npos){
                house.birdVerb=int(slot);food.selected=-1;actions.selected=Verb::Walk;
            }
            return;
        }
        if(ratBusy())return;
        if(pirates.active()){
            if(code>='1'&&code<='9')askPirates(code-'1');
            return;
        }
        if(pourTicks)return;
        if(cookTalk.active()){
            if(code>='1'&&code<='5')cookTalk.choose(code-'1');
            return;
        }
        if(highArch.moving)return;
        if(reservation.active()){
            if(code>='1'&&code<='3')reservation.choose(code-'1');
            return;
        }
        if(inIntro()&&code=='v'){exploreLookout();return;}
        if(landing.atlas.shot.busy()||landing.atlas.water.busy()||landing.atlas.fortBusy()||landing.atlas.art.busy()||landing.atlas.telescope.busy())return;
        if(mutiny.choosing){
            if(code>='1'&&code<='9')mutiny.choose(code-'1',carriesRecipe(),talk.pages);
            return;
        }
        if(encounter.busy()){
            if(code>='1'&&code<='3')encounter.choose(code-'1');
            return;
        }
        if(onIsland()){
            if(landing.beforeReply())return;
            auto& visitor=landing.atlas.visitor;
            if(visitor.busy()){
                if(visitor.talk.active&&code>='1'&&code<='9')visitor.talk.choose(code-'1',landing.text);
                return;
            }
            auto& finale=landing.atlas.wedding.finale;
            if(finale.active()){finale.key(code,landing.text,screen,purse);return;}
            if(landing.atlas.wedding.phase!=departure::Wedding::Free){
                if(code>='1'&&code<='4')landing.atlas.wedding.choose(code-'1',landing.text);
                return;
            }
            if(landing.atlas.home.active()){
                if(code>='1'&&code<='4')landing.atlas.home.choose(code-'1',landing.text);
                return;
            }
            if(landing.atlas.magnet.busy())return;
            if(landing.atlas.ghosts.busy()){
                if(code>='1'&&code<='4')landing.atlas.ghosts.choose(code-'1',landing.text);
                return;
            }
            if(landing.atlas.caves.handlingGuide())return;
            if(landing.atlas.navigatorTalk.portrait){
                if(code>='1'&&code<='4')landing.atlas.navigatorTalk.choose(code-'1',landing.text);
                return;
            }
            if(weddingRoom(location)&&(code=='1'||code=='2')&&!landing.controlsBusy()){
                inspectIsland({176,152+8*(code-'1')});
                return;
            }
            if(islandListKey(code))return;
            if(landing.atlas.tribe.busy()&&!landing.atlas.tribe.offering()){
                if(code>='1'&&code<='4')landing.atlas.tribe.choose(code-'1',landing.text);
                return;
            }
            if(!landing.atlas.gate.busy()&&!landing.atlas.peak.busy()&&!landing.gap.busy()&&!landing.visit.locked()&&!landing.text.blocksInput())for(auto& b:verbs)if(b.key==code){
                landing.gap.selected=0;
                landing.selectedItem=0;landing.visit.offer=departure::GroveVisit::None;actions.selected=b.verb;
            }
            return;
        }
        if(voyage.active()){if(code>='1'&&code<='4')voyage.choose(code-'1');return;}
        if(cabin.locked()||supplies.carryingBox)return;
        if(supplies.chewing){supplies.chewing=1;return;}
        if(conversation()){if(code>='1'&&code<='9')selectTopic(code-'1');return;}
        if(plunge.active()){
            if(code>='1'&&code<='4')plunge.choose(code-'1');
            if(plunge.phase==pier::Fall::Tied)for(auto& btn:verbs)if(btn.key==code)actions.selected=btn.verb;
            return;
        }
        if(meeting.active()){
            if(code>='1'&&code<='5')meeting.choose(code-'1');
            return;
        }
        if(theft.active()||office.active())return;
        if(prison.active()){
            if(code>='1'&&code<='9')prison.select(code-'1',estateState.raided&&!prison.exchanged);
            return;
        }
        if(estateState.active()){
            if(estateState.phase!=estate::Estate::Phase::Notice)return;
            estateState.skip(food);
        }
        if(carla.active()){
            if(carla.phase==duel::carla::Visit::Phase::Duel)carla.battle.key(code,training.record);
            else if(code>='1'&&code<='6')carla.choose(code-'1',training.record);
            return;
        }
        if(road.active()){
            road.key(code,training.record);
            return;
        }
        if(toll.active()||training.active()){
            if(code>='1'&&code<='9')selectEast(code-'1');
            return;
        }
        if(excavation.active())return;
        if(shop.active()){
            if(code>='1'&&code<='9')shop.select(code-'1',purse);
            return;
        }
        const bool listKey=code=='q'||code=='a'||(code>='1'&&code<='6');
        if(!townList||!listKey)spadeSelected=false;
        if(vendor.active()){
            if(code>='1'&&code<='9')vendor.select(code-'1',purse);
            return;
        }
        if(location==Location::Tent){
            if(show.inventory()&&(code=='q'||code=='a'))scrollTown(code=='q'?-1:1);
            else if(show.inventory()&&townList&&code>='1'&&code<='6'){
                if(code-'1'<int(inventorySlots().size()))click({176,156+8*(code-'1')});
            }else if(code>='1'&&code<='9')show.select(code-'1');
            else if(show.inventory())for(auto& btn:verbs)if(btn.key==code){selectVerb(btn.verb);}
            return;
        }
        if(barTalk.active()){
            if(code>='1'&&code<='9')barTalk.select(code-'1');
            return;
        }
        if(town.busy()||location==Location::Ship)return;
        if(inIntro()||location==Location::Chapter||location==Location::Island||pole.moving()||talk.pages.blocksInput())return;
        if(talk.active()){
            if(code>='1'&&code<='9')talk.select(code-'1',training.record.scriptRandom);
        }else if(aboard()&&(code=='q'||code=='a'))scrollCargo(code=='q'?-1:1);
        else if(aboard()&&cargoList&&code>='1'&&code<='6')chooseCargo(code-'1',false);
        else if(townInventory()&&(code=='q'||code=='a'))scrollTown(code=='q'?-1:1);
        else if(townList&&townInventory()&&code>='1'&&code<='6')chooseTown(code-'1',false);
        else for(auto& btn:verbs)if(btn.key==code){selectVerb(btn.verb);}
    }
    int barCameraGoal()const{
        if(barTalk.active()&&barTalk.guest==tavern::Guest::Dog&&barTalk.dogPan)return 80;
        return hero.pos.x<320?0:320;
    }
    void panBar(){
        // LS 201 consulta X antes del paso del actor. El primer avance
        // corresponde al ciclo posterior al cruce de X=320.
        const int target=barCameraGoal();
        if(screen.camera==target){followCamera.wait=0;return;}
        if(++followCamera.wait<isla::FollowCamera::period)return;
        followCamera.wait=0;
        constexpr int strip=isla::FollowCamera::strip;
        screen.camera+=std::clamp(target-screen.camera,-strip,strip);
    }
    void tickTown(){
        town.tick(location,screen.camera,barCameraGoal(),barTalk.memory.allTrials());
    }
    void updateBarPose(){
        town.leadersPose(barTalk.guest==tavern::Guest::Leaders&&!barTalk.pages.empty()?barTalk.pages.current().pose:0);
        if(!barTalk.active())screen.camera=hero.pos.x<320?0:320;
    }
    unsigned openingButtons=0;
    void skip(){openingButtons=0;trackInventory([&]{handleSkip();});}
    void handleSkip(){
        if(returningInWoods)return;
        if(diskPrompt()){talk.pages.advance();return;}
        if(stew.reach)return;
        forwardedOrders.cancel();
        if(mutiny.staging()||supplies.chestDelay){talk.pages.advance();return;}
        if(dockPasser.active())return;
        if(readingDocument()){closeDocument();return;}
        if(shop.door.active()||(location==Location::Fortune&&voodoo.locked()))return;
        if(location==Location::Bar&&service.blocking()){talk.pages.clear();return;}
        if(supplies.preparingCannon())return;
        if(supplies.launch){beginFlight();return;}
        if(housePath.moving())return;
        if(visitAtHouse.blocking()){visitAtHouse.skip();return;}
        if(pole.moving())return;
        if(ratBusy()){ratPages.clear();return;}
        if(pirates.active()){pirates.skip();return;}
        if(pourTicks)return;
        if(highArch.moving)return;
        if(cookTalk.active()){updateCook(true);return;}
        if(reservation.active()){reservation.skip();finishReservation();return;}
        if(landing.atlas.telescope.busy()){landing.atlas.telescope.skip(hero,landing.text);return;}
        if(mutiny.choosing){mutiny.cancel();talk.pages.clear();return;}
        if(encounter.busy()){encounter.skip(hero);return;}
        if(onIsland()){
            auto& home=landing.atlas.home;
            if(home.active()){
                home.skip(hero,location,landing.text);
                if(home.bottle)cabin.page=5;
                if(location==Location::ReturnDock){landing.atlas.caves.progress=0;landing.selectedItem=0;}
            }else if(weddingRoom(location))landing.atlas.wedding.skip(hero,landing.text);
            else if(location==Location::Hut&&landing.atlas.tribe.returningTool())
                landing.atlas.tribe.putBackTool(hero,landing.text);
            else if(landing.atlas.tribe.phase==departure::VillageVisit::GivingGuide)
                landing.atlas.tribe.delivery.skip(hero,landing.text);
            else landing.skip(hero);
            return;
        }
        if(crossing.busy()){advancePassage(true);return;}
        if(voyage.active()){voyage.skip(effects);return;}
        if(cabin.arrival||cabin.reach||lostRemark()||supplies.carryingBox)return;
        if(supplies.chewing){supplies.chewing=1;return;}
        if(conversation()){
            if(location==Location::Shipyard)yard.skip(hero,screen);
            else if(location==Location::House)house.skip();
            else voodoo.skip();
            return;
        }
        if(plunge.active()){plunge.skip(training.record.scriptRandom);return;}
        if(meeting.active()){meeting.skip(hero,screen);return;}
        if(theft.active()){
            if(theft.index<estate::Theft::windowIndex)theft.window(prison,estateState,screen,effects);
            else {theft.land(hero,screen,effects);encounter.met=true;meeting.start(barTalk.memory);}
            return;
        }
        if(location==Location::House)house.birdVerb=-1;
        if(prison.active()){prison.skip();return;}
        if(office.active()){finishOffice();return;}
        if(estateState.active()){estateState.skip(food);return;}
        if(carla.active()){carla.skip(training.record,barTalk.memory);return;}
        if(road.active()){road.skip(training.record);finishRoad();return;}
        if(toll.active()){toll.skip();return;}
        if(training.active()){training.skip(hero,purse,&effects);syncLessonRoom();return;}
        spadeSelected=false;
        if(excavation.active()){
            excavation.skip(screen,effects);
            return;
        }
        if(shop.active()){shop.skip(hero,purse);return;}
        if(vendor.active()){advanceVendor(true);return;}
        if(location==Location::Tent){show.skip();return;}
        if(barTalk.active()){
            barTalk.skip();
            updateBarPose();
            return;
        }
        if(town.busy())return;
        if(location==Location::Ship){
            if(showHideout&&hideout.skipRiverCard())return;
            finishShip();return;
        }
        if(inIntro()){openingSkipped=true;exploreLookout();descend();return;}
        if(location==Location::Chapter){enterDock();return;}
        if(talk.active())talk.cancel();
        else talk.pages.clear();
        selectVerb(Verb::Walk);
        food.usingItem=-1;
        pending=nullptr;
    }
    void click(Point p,bool secondary=false){
        // No interpretar el clic con la cámara de LF 35. El teclado sigue activo.
        if(location==Location::ReturnHigh&&landing.atlas.wedding.awaitingHighView&&p.x>=0)return;
        // LS 203 y LS 200. Las pulsaciones de un mismo ciclo se acumulan.
        // Intro y un solo botón dejan avanzar el mensaje a su propio ritmo.
        if(inIntro()||location==Location::Chapter){
            if(p.x>=0&&p.y>=0)openingButtons|=secondary?2u:1u;
            if(openingButtons==3)skip();
            return;
        }
        actions.issued.clear();
        trackInventory([&]{handleClick(p,secondary);});
        if(!pending&&!landing.pending)actions.issued.clear();
    }
    // LS 200 de la carpa delega Mirar en SC 4 y SC 2. La conversación
    // continúa en la carpa, que dibuja sus propias páginas durante la entrega.
    bool inspectInTent(int id){
        auto say=[&](const std::u32string& page){
            show.lines.sayWrapped(Voice::Player,page,prologue::smallFont,screen.actorSpeechWidth(hero.pos),1,0,-1);
        };
        auto read=[&](const auto& pages){for(const auto& page:pages)say(page);};
        switch(id){
            case -3:read(grog::lines.at("minutes0020"));break; // OC 472
            case 391:voodoo.identified=true;read(fortune::lines.at("inspect"));break;
            case 402:read(store::lines.at(store::Cue::swordLabel));break;
            case 410:read(store::lines.at(store::Cue::shovelLabel));break;
            case 411:read(store::lines.at(store::Cue::creditLabel));break;
            case 497:show.comment(hero,screen,purse.look());break;
            case 630:read(estate::lines.at("vase"));break;
            case estate::Estate::petal:show.comment(hero,screen,woods::lines.at(woods::Line::petal).front());break;
            case 721:read(duel::carla::lines.at("read"));break;
            case 729:read(dig::lines.at(dig::Cue::inscription));break;
            default:return false;
        }
        food.usingItem=-1;
        selectVerb(Verb::Walk);
        return true;
    }
    void handleClick(Point p,bool secondary){
        if(returningInWoods)return;
        if(diskPrompt()){talk.pages.advance();return;}
        if(stew.reach)return;
        if(mutiny.staging()||supplies.chestDelay){talk.pages.advance();return;}
        if(dockPasser.active())return;
        if(readingDocument()){closeDocument();return;}
        if(shop.door.active()||(location==Location::Fortune&&voodoo.locked()))return;
        if(location==Location::Bar&&service.blocking()){talk.pages.advance();return;}
        if(supplies.launch||supplies.preparingCannon())return;
        if(housePath.moving())return;
        if(visitAtHouse.blocking()){
            if(secondary)visitAtHouse.skip();else visitAtHouse.pages.advance();
            return;
        }
        if(yard.locked())return;
        if(ratBusy()){ratPages.advance();return;}
        if(pirates.active()){
            if(secondary){pirates.skip();return;}
            if(!pirates.pages.empty())pirates.pages.advance();
            else for(const auto& item:choices())if(item.overText(screen,p)){askPirates(item.index);break;}
            return;
        }
        if(pourTicks)return;
        if(cookTalk.active()){
            if(secondary){skip();return;}
            if(!cookTalk.pages.empty())cookTalk.advance();
            else for(const auto& item:choices())if(item.overText(screen,p)){cookTalk.choose(item.index);break;}
            return;
        }
        if(highArch.moving)return;
        if(reservation.active()){
            if(secondary){skip();return;}
            if(!reservation.pages.empty())reservation.pages.advance();
            else for(const auto& item:choices())if(item.contains(p.y)){reservation.choose(item.index);break;}
            return;
        }
        if(mutiny.choosing){
            if(p.y<144)mutiny.choose(0,carriesRecipe(),talk.pages,true);
            else for(const auto& item:choices())if(item.overText(screen,p)){
                mutiny.choose(item.index,carriesRecipe(),talk.pages);
                break;
            }
            return;
        }
        if(encounter.busy()){
            if(secondary)encounter.skip(hero);
            else if(!encounter.text.empty())encounter.text.advance();
            else for(auto& option:layoutChoices(screen,encounter.options()))
                if(option.contains(p.y)){encounter.choose(option.index);break;}
            return;
        }
        if(onIsland()){
            if(landing.beforeReply())return;
            auto& tribe=landing.atlas.tribe;
            auto& nav=landing.atlas.navigatorTalk;
            if(landing.text.empty()&&actions.selected==Verb::Give&&landing.selectedItem&&!secondary){
                if(landing.atlas.visitor.pointedAt(p,screen)){
                    landing.offerHerman(hero,location);actions.selected=Verb::Walk;return;
                }
                // SC 94 retira la clase 133 antes de devolver el control.
                // SC 4 deja la orden Dar abierta si ya no hay destinatario.
                if(p.y<144&&departure::HermanVisit::here(location)&&!landing.controlsBusy())return;
            }
            if(landing.text.empty()&&landing.atlas.visitor.click(p,screen,hero,location,landing.text,tribe))return;
            auto& home=landing.atlas.home;
            if(home.active()){
                if(!landing.text.empty()&&(!home.chatter()||p.y<144))landing.text.advance();
                // LS 204, 0797. Tras conocer el destino, un clic en la escena elige el verbo 123.
                else if(p.y<144&&home.phase==departure::RootReturn::Wedding&&home.church)home.choose(0,landing.text);
                else for(auto& c:layoutChoices(screen,home.options(),145,8,320))
                    if(c.overText(screen,p)){home.choose(c.index,landing.text);break;}
                return;
            }
            auto& wedding=landing.atlas.wedding;
            if(wedding.finale.active()){wedding.finale.click(p,secondary,screen,landing.text,purse);return;}
            if(wedding.phase!=departure::Wedding::Free){
                if(!landing.text.empty())landing.text.advance();
                else for(auto& c:wedding.choices(screen))
                    if(wedding.overChoice(c,screen,p)){wedding.choose(c.index,landing.text);break;}
                return;
            }
            if(landing.atlas.ghosts.phase==departure::GhostVisit::Excuse){
                for(auto& c:layoutChoices(screen,departure::GhostVisit::options(),145,8,320))
                    if(c.overText(screen,p)){landing.atlas.ghosts.choose(c.index,landing.text);break;}
                return;
            }
            if(nav.examining){nav.closeView();return;}
            if(landing.atlas.caves.handlingGuide()){
                if(!landing.text.empty())landing.text.advance();
                return;
            }
            if(nav.portrait){
                if(!landing.text.empty())nav.advance(landing.text);
                else nav.choose(nav.optionAt(p.y),landing.text);
                return;
            }
            if(tribe.offering()&&landing.text.empty()){
                // LS 206 solo remite a SC 4 la orden Dar con un objeto.
                // La selección de la mochila todavía no ofrece el objeto.
                if(int button=Actions::hit(p);button>=0){
                    actions.selected=verbs[button].verb;
                    landing.selectedItem=0;
                }else if(p.y>=(islandList?152:153))inspectIsland(p,secondary);
                else if(p.y<144&&actions.selected==Verb::Give){
                    if(landing.selectedItem&&tribe.waitingGroup({p.x+screen.camera,p.y})){
                        tribe.offer(landing.selectedItem,landing.text,[&](int count){return landing.atlas.caves.pick(count);});
                        actions.selected=Verb::Walk;
                        landing.selectedItem=0;
                        if(cabin.page==3&&!tribe.items())cabin.page=0;
                    }
                }else if(p.y<144&&!tribe.warned){
                    tribe.warned=true;tribe.say(landing.text,"villageBlock",5);
                }
                return;
            }
            if(tribe.choosing()&&landing.text.empty()){
                for(auto& c:layoutChoices(screen,tribe.options()))
                    if(c.contains(p.y))landing.atlas.tribe.choose(c.index,landing.text);
                return;
            }
            if(!mapRegion(location)&&!landing.controlsBusy()&&
               (((islandList||weddingRoom(location))&&p.y>=152&&p.x>=149)||
                (p.y>=153&&Actions::hit(p)<0)))inspectIsland(p,secondary);
            else if(p.y<144&&p.x>=0&&p.y>=0&&!secondary&&!mapRegion(location)&&!landing.controlsBusy()&&darkLook(actions.selected))return;
            else if(p.y<144&&!mapRegion(location)&&!landing.controlsBusy()){
                auto phrase=islandActions();
                landing.click(p,secondary,hero,actions,screen.camera,location);
                if(landing.pending){
                    phrase.selected=landing.order;
                    if(auto current=findRoom(int(location))){
                        for(auto& obj:current->objects)if(obj.id==landing.pending){
                            actions.issued=phrase.sentence(obj.name,phrase.firstItem,phrase.link);
                            break;
                        }
                    }
                }
            }else landing.click(p,secondary,hero,actions,screen.camera,location);
            return;
        }
        if(crossing.busy()){advancePassage(secondary);return;}
        if(cabin.locked()||supplies.carryingBox)return;
        if(supplies.chewing){supplies.chewing=1;return;}
        if(voyage.active()){
            if(secondary){voyage.skip(effects);return;}
            for(const auto& item:choices())if(item.contains(p.y)){voyage.choose(item.index);return;}
            voyage.click();return;
        }
        if(auto dialog=conversation()){
            if(secondary){skip();return;}
            if(dialog->speaking()){
                if(dialog!=&voodoo||voodoo.effect()==fortune::Shop::None)dialog->pages.advance();
                return;
            }
            for(const auto& item:choices()){
                bool hit=dialog==&voodoo?item.contains(p.y):item.overText(screen,p);
                if(hit){selectTopic(item.index);return;}
            }
            return;
        }
        if(plunge.active()){
            for(const auto& item:choices())if(item.contains(p.y)){plunge.choose(item.index);return;}
            plunge.click(p,secondary,actions);return;
        }
        if(meeting.active()){
            if(secondary){skip();return;}
            if(!meeting.pages.empty()){meeting.pages.advance();return;}
            for(const auto& item:choices())if(item.contains(p.y)){meeting.choose(item.index);return;}
            return;
        }
        if(theft.active()){if(secondary)skip();return;}
        if(prison.active()){
            if(!prison.pages.empty()){prison.pages.advance();return;}
            if(secondary){prison.skip();return;}
            for(const auto& item:choices())if(item.contains(p.y)){prison.select(item.index,estateState.raided&&!prison.exchanged);return;}
            return;
        }
        if(office.active()){if(secondary)finishOffice();return;}
        if(estateState.active()){
            if(estateState.phase!=estate::Estate::Phase::Notice){
                if(secondary)estateState.skip(food);
                return;
            }
            estateState.skip(food);
        }
        if(carla.active()){
            if(secondary)skip();
            else carla.click(p,screen,training.record,barTalk.memory);
            return;
        }
        if(road.active()){
            if(secondary)road.skip(training.record);
            else road.click(p,screen,training.record);
            finishRoad();
            return;
        }
        if(signTicks)return;
        if(toll.active()||training.active()){
            if(secondary){skip();return;}
            auto& pages=toll.active()?toll.pages:training.pages;
            if(!pages.empty()){
                if(training.active()&&training.action()!=gym::Training::Speech&&training.action()!=gym::Training::Intro)return;
                if(toll.active())toll.advancePage();
                else pages.advance();
                if(training.active()){training.advance(hero);syncLessonRoom();}
                return;
            }
            for(const auto& item:choices())if(item.overText(screen,p)){selectEast(item.index);return;}
            return;
        }
        if(excavation.active()){excavation.pages.advance();return;}
        if(shop.active()){
            if(!shop.pages.empty()){shop.pages.advance();shopStep();return;}
            if(secondary){shop.skip(hero,purse);return;}
            for(const auto& item:choices())if(item.overText(screen,p)){shop.select(item.index,purse);return;}
            return;
        }
        if(vendor.active()){
            if(!vendor.pages.empty()){vendor.pages.advance();advanceVendor();return;}
            if(secondary){advanceVendor(true);return;}
            for(const auto& item:choices())if(item.contains(p.y)){vendor.select(item.index,purse);return;}
            return;
        }
        if(location==Location::Tent){
            actions.cursor=p;
            for(auto& c:choices())if(c.overText(screen,p)){show.select(c.index);return;}
            if(show.inventory()&&townList){
                if(int delta=arrowAt(p,int(townEntries().size()))){scrollTown(delta);return;}
            }else if(show.inventory()&&turnItemPage(p))return;
            const auto slots=inventorySlots();
            if(show.inventory())for(const auto& item:slots)if(item.contains(p)){
                if(secondary||actions.selected==Verb::Look){
                    if(inspectInTent(item.id))return;
                }else if(actions.selected==Verb::Use){
                    // SC 4 y SC 8 conservan la selección de las clases 129 a 131.
                    // Con segundo objeto, LS 200 no ofrece la cacerola.
                    if(food.selected!=-1){
                        if(food.selected!=item.id&&!estateState.combine(item.id,food,forest))
                            show.comment(hero,screen,replies::lines.at("other").front());
                        food.usingItem=-1;
                        selectVerb(Verb::Walk);
                        return;
                    }
                    if(item.id==391||item.id==497||item.id==estate::Estate::petal||
                         item.id==Kitchen::Meat||item.id==Kitchen::Fish){
                        food.selected=item.id;
                        return;
                    }
                }
                break;
            }
            show.click(p,screen,actions,food,hero,secondary,slots);
            return;
        }
        if(barTalk.active()){
            if(!barTalk.pages.empty()){barTalk.advance();updateBarPose();return;}
            if(secondary){barTalk.close();updateBarPose();return;}
            for(const auto& item:choices())if(item.overText(screen,p)){barTalk.select(item.index);return;}
            return;
        }
        if(town.busy())return;
        if(location==Location::Ship){(showHideout?hideout.remaining:interlude.remaining)=0;return;}
        // LS 200 espera a AD 104. Solo Escape interrumpe la cartela.
        if(talk.pages.blocksInput()){talk.advance(training.record.scriptRandom);return;}
        if(talk.active()){
            if(secondary){talk.cancel();return;}
            for(const auto& c:choices())if(c.contains(p.y)){talk.select(c.index,training.record.scriptRandom);return;}
            return;
        }
        if(p.x<0||p.x>=320||p.y<0||p.y>=200)return;
        if(pole.moving())return;
        actions.cursor=p;
        missingRoom=0;
        if(location==Location::Island){
            road.following=road.hit(p);
            if(road.following>=0){
                pending=nullptr;
                housePath.path.go(hero,room(),road.walkers[road.following].actor.pos);
                return;
            }
            pending=hit(p);
            auto goal=pending?pending->approach:p;
            if(pending&&pending->id==island::Bridge&&hero.pos.x>=133)goal={170,134};
            housePath.path.go(hero,room(),goal);
            pendingAction=Verb::Walk;
            return;
        }
        if(p.y>=144){
            if(townListClick(p,secondary))return;
            if(townList&&townInventory()&&p.x>=63&&p.x<149&&p.y>=189)return;
            const bool bird=location==Location::House&&house.birdPanel();
            int index=actions.hit(p,bird?house.birdWidths:Actions::verbWidths);
            if(index<0&&p.x<149&&p.y<189)return;
            if(aboard()||bird)spadeSelected=false;
            if(aboard()&&cargoList&&p.x>=149){readCargo(p,secondary);return;}
            if(bird){
                house.birdVerb=index;food.selected=-1;actions.selected=Verb::Walk;
                if(index>=0)return;
            }
            if(index>=0)selectVerb(verbs[index].verb);
            else if(aboard()){readCargo(p,secondary);return;}
            else useTownItem(p,secondary);
            return;
        }
        forwardedOrders.cancel();
        pending=hit(p);
        if(pending&&!secondary&&(sceneItem(pending->id)||(location==Location::Bridge&&pending->id==636))){
            // En el camino cortado no se puede ofrecer el arenque a la
            // salida. Hay que apuntar al duende. Conservar la orden inicial.
            if((actions.selected==Verb::Talk&&pending->id!=637)||
               (pending->id==636&&!toll.paid&&(actions.selected==Verb::Give||actions.selected==Verb::Use))){
                pending=nullptr;return;
            }
            // SC 4 admite los dos órdenes para Usar X con pala. Dar
            // también espera el segundo objeto antes de acercarse.
            if(sceneItem(pending->id)&&selectedItem()==-1&&
               (actions.selected==Verb::Give||(actions.selected==Verb::Use&&pending->id==726))){
                food.selected=pending->id;pending=nullptr;return;
            }
        }
        // En LF 58 Dar sin objeto y Hablar conservan la selección, sin caminar.
        if(woods::contains(int(location))&&pending&&!secondary&&
           (actions.selected==Verb::Talk||(actions.selected==Verb::Give&&selectedItem()==-1))){
            pending=nullptr;return;
        }
        // LS 206 reenvía también el fondo vacío. SC 4 deja la orden a
        // medias, incluso si LS 205 ya está bajando al protagonista.
        if(!pending&&pole.phase==shore::Pole::Phase::Perched&&actions.selected!=Verb::Walk){
            if(pole.needsDescent(0,p.y))pole.start(hero,false);
            return;
        }
        if(pending&&!secondary&&actions.selected==Verb::Give&&selectedItem()!=-1&&
           pending->id==332&&!commandTarget(pending->id,true)){
            // Sin destinatario SC 4 conserva el primer objeto y espera otro clic.
            pending=nullptr;
            return;
        }
        if(!secondary&&offeringDocument()&&(!pending||!commandTarget(pending->id,true))){
            pending=nullptr;return;
        }
        if(pending&&!secondary)actions.issued=commandTitle();
        shipTargetFirst=false;
        if(location==Location::Bar&&!barTalk.memory.allTrials()){
            if(pending&&pending->id==323)service.waitBehindCurtain();
            else service.resume(town);
        }
        if(!secondary&&actions.selected==Verb::Use&&pending){
            // SC 4 espera el segundo objeto. SC 2 rechaza dos objetos de
            // la sala en 0272 salvo que primero ordene una recogida en 0258.
            if((looseSupply(pending->id)||shipTarget(pending->id))&&food.selected<0){
                food.selected=pending->id;pending=nullptr;hero.path.clear();return;
            }
            if((looseSupply(food.selected)&&pending->id!=95)||shipTarget(food.selected)){
                if(pending->id!=food.selected)reject(Verb::Use);
                pending=nullptr;return;
            }
        }
        if(shipTarget(food.selected))food.selected=-1;
        food.usingItem=food.selected;
        food.selected=-1;
        pendingAction=actions.selected;
        usingSpade=spadeSelected;
        spadeSelected=false;
        if(pending&&secondary){
            if(aboard()){
                switch(pending->id){
                    case 267:pendingAction=Verb::Talk;break;
                    case 83:pendingAction=supplies.open?Verb::Close:Verb::Open;break;
                    case 85:pendingAction=supplies.cupboard?Verb::Close:Verb::Open;break;
                    case 87:pendingAction=Verb::Take;break;
                    case 96:pendingAction=supplies.locker?Verb::Close:Verb::Open;break;
                    case 181:pendingAction=supplies.pantry?Verb::Close:Verb::Open;break;
                    case 93:case 109:case 110:case 111:case 184:case 250:case 262:case 266:pendingAction=Verb::Walk;break;
                    case 89:pendingAction=cabin.drawer?Verb::Close:Verb::Open;break;
                    case 82:pendingAction=cabin.chest?Verb::Close:Verb::Open;break;
                    case 261:pendingAction=cabin.door?Verb::Close:Verb::Open;break;
                    case 90:pendingAction=Verb::Walk;break;
                    default:pendingAction=Verb::Look;
                }
            }else if(location==Location::Shipyard)pendingAction=(pending->id==679||yard.passage(pending->id))?Verb::Walk:pending->id==671?Verb::Use:Verb::Look;
            else if(pending->id==447)pendingAction=churchOpen?Verb::Close:Verb::Open;
            else if(pending->id==381)pendingAction=town.shopOpen?Verb::Close:Verb::Open;
            else if(pending->id==596||pending->id==606)pendingAction=pole.doorOpen?Verb::Close:Verb::Open;
            else if(pending->id==477)pendingAction=pole.doorOpen?Verb::Walk:Verb::Open;
            else if(pending->id==486)pendingAction=house.phase==hook::House::Phase::Bird?Verb::Use:Verb::Open;
            else if(pending->id==396)pendingAction=Verb::Talk;
            else if(location==Location::Fortune)pendingAction=Verb::Look;
            else if(pending->id>=602&&pending->id<=605)pendingAction=food.usingItem==391?Verb::Use:Verb::Look;
            else if(grog::Mugs::isMug(pending->id))pendingAction=Verb::Take;
            else if(food.usingItem==889&&(pending->id==461||(pending->id>=414&&pending->id<=417)))pendingAction=Verb::Use;
            else if(food.usingItem==630&&pending->id==380)pendingAction=Verb::Use;
            else if(grog::Mugs::isMug(food.usingItem)&&(pending->id==380||(pending->id>=414&&pending->id<=418)))pendingAction=Verb::Use;
            else if(pending->id==418||pending->id==720)pendingAction=food.usingItem>0?Verb::Give:Verb::Talk;
            else if(pending->id==473||pending->id==633)pendingAction=estateState.open?Verb::Close:Verb::Open;
            else if(pending->id==632)pendingAction=estateState.study?Verb::Close:Verb::Open;
            else if(pending->id==634)pendingAction=estateState.upstairs?Verb::Close:Verb::Open;
            else if(pending->id==475||pending->id==630||pending->id==631||pending->id==162)pendingAction=Verb::Look;
            else if(pending->id==637)pendingAction=Verb::Talk;
            else if(pending->id==713)pendingAction=training.doorOpen?Verb::Walk:Verb::Open;
            else if(pending->id==592)pendingAction=useDoor(592);
            else if(pending->id==594)pendingAction=Verb::Look;
            else if(pending->id==446||pending->id==401)pendingAction=shop.open?Verb::Close:Verb::Open;
            else if(pending->id==404||pending->id==932)pendingAction=Verb::Use;
            else if(pending->id==412||pending->id==402||pending->id==403||pending->id==410)pendingAction=Verb::Look;
            else if(pending->id==332&&(cookTalk.memory&12)==12)pendingAction=Verb::Walk;
            else if(pending->id==408||pending->id==watchmanId||pending->id==448||pending->id==460||pending->id==332||
               (pending->id>=341&&pending->id<=368))pendingAction=Verb::Talk;
            else if((pending->id>=656&&pending->id<=663)||(pending->id>=724&&pending->id<=726))pendingAction=Verb::Look;
            else if(pending->id==434||pending->id==953||pending->id==poster||pending->id==600||pending->id==621)pendingAction=Verb::Look;
            else if(pending->id==451||pending->id==457||pending->id==329)pendingAction=Verb::Look;
            else if(pending->id==452)pendingAction=town.shopOpen?Verb::Close:Verb::Open;
            else if(pending->id==323||pending->id==894)pendingAction=service.open?Verb::Close:Verb::Open;
            else if(pending->id==324||(pending->id>=453&&pending->id<=456))pendingAction=Verb::Open;
            else if(location==Location::Kitchen)pendingAction=Verb::Look;
            else if(pending->id==door||pending->id==322)pendingAction=doorOpen?Verb::Close:Verb::Open;
            else pendingAction=Verb::Walk;
        }
        // Clase 24. Los cuatro accesos de LF 58 reenvían la orden a Ir a.
        if(woods::contains(int(location))&&pending&&pending->id>=666&&pending->id<=669&&food.usingItem<0&&!usingSpade)
            pendingAction=Verb::Walk;
        if(pending&&darkLook(pendingAction))return;
        if(pending&&secondary){
            Actions phrase;
            phrase.selected=pendingAction;
            actions.issued=phrase.sentence(pending->name);
        }
        if(pending&&pending->id==486&&house.birdPanel()){
            int choice=secondary?0:house.birdVerb;
            if(choice>=0)actions.issued=hook::lines.at("birdVerbs").at(choice)+U" "+pending->name;
        }
        if(location==Location::HighStreet)trail.order(pending?pending->id:0,pendingAction);
        actions.selected=Verb::Walk;
        if(location==Location::House){
            bool birdOrder=house.birdPanel()&&house.birdVerb>=0&&!secondary;
            house.birdVerb=-1;
            if(birdOrder&&pending&&pending->id!=486){
                hero.path.clear();
                reject(Verb::Use,true);
                return;
            }
            if(birdOrder)pendingAction=Verb::Use;
            if(pending&&pending->id==488){
                pending=nullptr;food.usingItem=-1;
                if(pendingAction==Verb::Walk){
                    hero.walk(room().map,{450,113});
                    house.escape(screen.camera);
                }
                return;
            }
        }
        if(location==Location::Shore&&pending&&pending->id==603&&pendingAction==Verb::Walk){
            pending=nullptr;hero.path.clear();return;
        }
        if(pole.phase==shore::Pole::Phase::Perched){
            if(pole.needsDescent(pending?pending->id:0,p.y)){
                pole.start(hero,false);
                if(pending||pendingAction==Verb::Walk)pole.afterDescent=p;
            }else if(pending){
                const auto target=pending;
                pending=nullptr;
                interact(*target,pendingAction);
            }
            return;
        }
        if(pending&&pending->id==328&&pendingAction!=Verb::Walk){
            pending=nullptr;hero.path.clear();return;
        }
        if(pending&&(pending->id==328||pending->id==334)&&pendingAction==Verb::Walk){
            pending=nullptr;service.go(hero,{hero.pos.x<320?330:310,137});return;
        }
        if(pending&&pending->id==457&&pendingAction==Verb::Look){
            hero.path.clear();interact(*pending,pendingAction);pending=nullptr;return;
        }
        if(pending&&pending->id==600){interact(*pending,pendingAction);pending=nullptr;return;}
        if(location==Location::Shore&&pending&&pending->id>=602&&pending->id<=605){
            if(pendingAction!=Verb::Use)hero.walk(room().map,p);
            else if(food.usingItem==391&&voodoo.chicken)
                hero.walk(room().map,pole.far?shore::approach598:shore::approach599);
            else hero.path.clear();
            return;
        }
        if(location==Location::Deck)p.x=std::min(p.x,319+stew.cameraLimit()-screen.camera);
        Point walkGoal=pending?pending->approach:Point{p.x+screen.camera,p.y};
        // El extremo inclinado de la cárcel usa la proyección entera de CE06.
        // OC 415 y 417 quedan un píxel por encima del destino al redondear.
        if(location==Location::Jail&&pending)walkGoal=walkTarget(room().map,walkGoal).point;
        if(pending&&pending->id==725)walkGoal=plaqueApproach(walkGoal);
        if(pending&&pending->id==636&&!toll.paid)walkGoal=bridge::approach637;
        // OC 323 entrega el acceso proyectado a la orden de marcha.
        if(location==Location::Bar&&pending&&pending->id==323)
            walkGoal=walkTarget(room().map,walkGoal).point;
        if(location==Location::Lookout)walkTo(walkGoal,pending?pending->facing:-1);
        else if(location==Location::Dock)dockPath.go(hero,room(),walkGoal,pending?pending->facing:-1);
        else if(location==Location::Cabin&&(cabin.arrival||cabin.redirected||lostRemark())){
            cabin.redirected=true;cabin.turn=0;
            if(pending&&pending->id==90)walkGoal=walkTarget(room().map,walkGoal).point;
            cabin.entry.go(hero,room(),walkGoal,pending?pending->facing:-1);
        }
        else if(location==Location::Clearing)circusPath.go(hero,walkGoal);
        else if(location==Location::HighStreet)highArch.path.go(hero,room(),walkGoal);
        else if(location==Location::Street)town.path.go(hero,room(),walkGoal);
        else if(location==Location::Bar)service.go(hero,walkGoal);
        else if(woods::contains(int(location)))forestPath.go(hero,room(),walkGoal);
        else hero.walk(location==Location::Kitchen?food.map():room().map,walkGoal);
        // LS 203 llama al cocinero al ordenar la marcha, antes de llegar a la puerta.
        if(location==Location::Bar&&pending&&pending->id==323&&service.phase&&!service.behind()
           &&!barTalk.memory.allTrials()){
            pending=nullptr;food.usingItem=-1;
            service.warn(hero.pos);
        }
    }
    void stepService(bool leadersTalking=false){
        service.watchTable(hero.pos,town);
        bool wasOpen=service.open;
        service.step(leadersTalking);
        if(wasOpen!=service.open)effects.play(service.open?sounds::effect0002:sounds::effect0003);
        if(!service.phase&&!service.delay&&!service.open&&service.elapsed)service.start(town);
    }
    void kitchenWarning(){
        const bool visible=service.phase!=0;
        const int tick=++service.warningTicks;
        constexpr int stop=ScriptClock::delay(18)+ScriptClock::delay(24);
        constexpr int turn=stop+ScriptClock::delay(6);
        const int speech=visible?ScriptClock::delay(18):ScriptClock::delay(30);
        if(tick==speech){
            replyAt=service.cook.pos;replyColor=11;
            auto key=visible?tavern::Line::kitchenVisible:tavern::Line::kitchenInside;
            for(const auto& text:tavern::script.at(key))talk.pages.say(Voice::Other,text);
        }
        if(visible){
            if(tick==stop)service.player.reset(hero,bar::scene);
            if(tick==turn)hero.facing=hero.pos.x<service.cook.pos.x?Right:Left;
            if(tick<turn)return;
        }
        if(tick<=speech||!talk.pages.empty())return;
        if(!visible){
            // LS 214 cede una vez después de pedir el cierre a SC 26.
            if(!service.closing){
                setDoor(service.open,false);
                service.closing=ScriptClock::cycles(1);
                return;
            }
            if(--service.closing)return;
        }
        service.afterWarning(town);
    }
    bool forwardingUse()const{return forwardedOrders.forwarding();}
    // SC 1:06FA inicia SC 156 en la ranura 2. SC 18 y SC 19 suspenden y
    // reanudan esa ranura, antes de los guiones ambientales de la sala.
    int scriptPhase=-1; // Sin paso previo en una partida nueva o antigua.
    bool scriptsFrozen()const{
        if(inIntro()||location==Location::Ship||readingDocument())return true;
        if(signTicks||returningInWoods||rootSequence())return true;
        if(location==Location::Church||location==Location::ReturnDock)
            return landing.atlas.wedding.freezesScripts(hero,location);
        // SC 62, SC 2 al levantar el ídolo, LS 200 de 42 y LS 201/203 de 83.
        // El menú del vigía y el juramento ya han salido de la secuencia.
        if(plunge.active())return (plunge.phase>=pier::Fall::Threat&&plunge.phase<=pier::Fall::Farewell)||
            (plunge.phase>=pier::Fall::Lift&&plunge.phase<=pier::Fall::News);
        if(location==Location::Hull){
            const auto& cargo=landing.atlas.cargo;
            return cargo.work||cargo.fanfare;
        }
        if(location==Location::LastYard)
            return landing.atlas.wedding.finale.stage>=departure::Finale::Spray;
        if(location==Location::Kitchen)return pourTicks||food.boardSequence(hero);
        if(location==Location::Foyer)return office.active()||theft.active()||meeting.freezesScripts();
        if(location==Location::Mansion)return estateState.freezesScripts();
        if(location==Location::Jail)return prison.freezesScripts();
        if(location==Location::Bar)return service.crossing||service.warning;
        if(location==Location::Tent)return show.freezesScripts();
        if(location==Location::Store)return shop.freezesScripts();
        if(location==Location::Deck)return mutiny.staging()||mutiny.choosing||crossing.hidesVerbs();
        if(location==Location::Galley)return stew.reach||crossing.hidesVerbs();
        if(location==Location::Cliff)return landing.atlas.caves.freezesScripts();
        if(location==Location::CaptainRoom)return landing.atlas.magnet.busy();
        return false;
    }
    void step(){
        if(diskPrompt())return;
        if(initialHead&&(playerVoice(!talk.pages.empty())||
                         (!shop.pages.empty()&&shop.pages.current().voice==Voice::Player)))initialHead=false;
        // SC 156:0000 escribe Var[100] y cede una vez. Los guiones que usan
        // ese temporal lo sobrescriben. El sorteo avanza los dos registros.
        // En LF 58 una salida puede cargar otra sala desde SC 2 en la ranura 1.
        // Primero EN, después SC 156 y por último las luces que sigan activas.
        const bool inForest=woods::contains(int(location));
        const auto beforeWalk=hero.pos;
        bool afterExit=false,afterCaption=false;
        if(!dockPasser.active()){ // La vista de depuración conserva la partida.
            if(scriptPhase<0)scriptPhase=0;
            if(!scriptPhase&&!scriptsFrozen()){
                // SC 24:0000 y SC 156:0000 comparten Var[100]. En los mapas,
                // la ranura 1 se ejecuta antes del sorteo de SC 156.
                if(mapRegion(location)){
                    if(landing.atlas.lateCaption)afterCaption=true;
                    else training.record.scriptRandom(2);
                }
                // LS 212 ocupa la ranura 1 salvo al volver por la campanilla.
                if(inForest||landing.atlas.earlyRoam(location,landing.visit)||
                   (location==Location::Store&&!shop.active()&&!shop.afterBell))afterExit=true;
                else training.record.scriptRandom(233);
            }
            if(++scriptPhase==ScriptClock::cycles(1)){
                scriptPhase=0;
                openingButtons=0;
            }
        }
        portraitReveal.step();
        const bool tracking=followsHero();
        const bool wasWest=location==Location::Village&&landing.atlas.tribe.west;
        const bool visible=tracking&&!followCamera.moved&&!talk.pages.empty();
        const auto previous=location;
        const int remaining=talk.pages.remainingPages();
        trackInventory([&]{advanceScene();});
        if(afterExit)training.record.scriptRandom(233);
        // SC 33 puede cancelar el rótulo de la sala que se abandona.
        if(afterCaption&&location==previous)training.record.scriptRandom(2);
        if(inForest&&location==previous)fireflies.step(beforeWalk,training.record.scriptRandom);
        if(forwardedOrders.stepUse())reject(Verb::Use);
        if(!pending&&!landing.pending)actions.issued.clear();
        if(!followsHero()){
            if(location==Location::Village&&landing.atlas.tribe.busy())
                screen.camera=landing.atlas.tribe.cameraFor(location,hero.pos.x);
            return;
        }
        if(followsIsland()&&(!tracking||previous!=location)){
            followCamera={};
            // LS 202 y la entrega del navegante dejan el plano de conversación.
            if(location!=Location::Village||previous!=location)
                screen.camera=followCamera.initial(hero.pos.x,room().background.width);
            else screen.camera=std::clamp(screen.camera/8*8,0,320);
            // OC 64 y 733. La cámara se fija en la puerta antes del primer
            // paso, que ya es visible en el ciclo de carga de LF 12.
            if(location==Location::Plaza&&landing.atlas.entryWalk){
                auto& atlas=landing.atlas;
                for(int i=0;i<isla::ScriptClock::cycles(1);++i){
                    atlas.entryWalk->step(hero,room(),atlas.terrain(location));
                    if(atlas.gate.arrival)--atlas.gate.arrival;
                }
            }
            return;
        }
        if(location==Location::Dock){
            if(dockPasser.active()||plunge.active()||voyage.active()){
                followCamera.moved=false;
                return;
            }
            dockCamera.follow(followCamera,screen.camera,hero.pos.x,room().background.width);
        }else if(location==Location::HighStreet){
            highArch.follow(followCamera,screen.camera,hero.pos.x);
        }else if(location==Location::Plaza&&landing.atlas.gate.phase==departure::PlazaGate::AlignNose){
            // LS 202 sustituye el seguimiento por un barrido hasta el centro 624.
            if(!landing.atlas.gate.frame)followCamera={};
            constexpr int left=departure::PlazaGate::noseCenter-160;
            followCamera.stepWithin(screen.camera,hero.pos.x,left,left);
        }else if(location==Location::Village&&landing.atlas.tribe.west){
            // LS 209, 000D–002A. Al cruzar x=260, el barrido llega a
            // la franja cero incluso cuando Guybrush ya se ha detenido.
            if(!wasWest&&!followCamera.moved)followCamera.wait=isla::FollowCamera::period-1;
            followCamera.tracking=false;
            followCamera.stepWithin(screen.camera,hero.pos.x,0,0);
        }else if(location==Location::Street&&town.passage){
            followCamera={};
            return;
        }else if(excavation.active()&&excavation.phase>=dig::Excavation::Phase::PanLeft){
            followCamera={};
        }else followCamera.step(screen.camera,hero.pos.x,room().background.width);
        // 4442 retira solo el mensaje ya impreso, nunca el siguiente.
        if(visible&&previous==location&&followCamera.moved&&remaining==talk.pages.remainingPages())
            talk.advance(training.record.scriptRandom);
    }
    Point speechOrigin(const Page& page)const{
        if(location==Location::Bar&&service.warning&&!service.phase)return {280,80};
        const auto who=gearLabel(page)?labelAt:page.voice==Voice::Player?hero.pos:
                       location==Location::Lookout?guard.pos:replyAt;
        // SC 7 deja VAR_V5_TALK_STRING_Y a -80. La entrada a la aldea
        // escribe una coordenada positiva, independiente de la altura.
        return {screen.actorSpeechCenter(who),location==Location::Village?14:std::max(1,who.y-80)};
    }
    void finishPassageCutscene(){
        // SC 19, modo 1. La cubierta sigue limitada a la mitad derecha
        // tras el avistamiento. LS 201 (modo 2) no cambia orden ni cámara.
        clearSentence();
        screen.camera=location==Location::Deck?192:0;
    }
    void advancePassage(bool skip){
        bool hidden=crossing.hidesVerbs();
        crossing.advance(skip,supplies);
        if(hidden&&!crossing.hidesVerbs())finishPassageCutscene();
    }
    void advanceScene(){
        if(returningInWoods){
            forestPath.step(hero,room());
            if(hero.path.empty()){
                returningInWoods=false;
                hero.facing=Front;
                narrate(woods::Line::lost);
            }
            return;
        }
        if(stew.reach){
            ++hero.tick;
            if(!--stew.reach){
                hero.pose=hero.tick=0;
                auto target=pending;
                pending=nullptr;
                interact(*target,pendingAction);
            }
            return;
        }
        if(yard.cardFire&&talk.pages.empty()){yard.fireStep(hero);return;}
        plunge.reveal.step();
        if(plunge.active()||location==Location::Dock)plunge.theme.step();
        if(dockPasser.active()){
            dockPasser.step(room(),doorOpen,[&](bool open){setDoor(doorOpen,open);});
            if(!dockPasser.active())screen.camera=dockPasser.previousCamera;
            return;
        }
        if(readingDocument()){
            if(supplies.recipeBlack)--supplies.recipeBlack;
            advanceVendor();
            return;
        }
        if(location==Location::Shore)cablePalette.step();
        if(location==Location::Street&&voodoo.streetClose&&!--voodoo.streetClose)
            setDoor(town.shopOpen,false);
        if(location==Location::Deck&&!crossing.busy()){
            // LS 205 se congela con SC 18. Las dos órdenes que encienden
            // LS 251 llevan la marca F y la mecha continúa en la conversación.
            if(!mutiny.staging()&&!mutiny.choosing&&!supplies.loading&&!supplies.launch)
                mutiny.rest(training.record.scriptRandom);
            if(stepCannon())return;
        }
        if(mutiny.staging()||mutiny.choosing){
            mutiny.step(talk.pages,screen.camera,training.record.scriptRandom);
            return;
        }
        if(location==Location::Store){
            bool asking=pending&&pending->id==408&&pendingAction==Verb::Talk;
            shop.browseStep(!talk.pages.empty()||(pending&&!asking)||shop.door.active(),
                            training.record.scriptRandom);
            if(shop.door.active()){
                if(auto state=shop.door.step(hero))setDoor(shop.open,*state);
                return;
            }
        }
        if(location==Location::Master&&trail.room()&&!visitAtHouse.active()){
            trail.music=false;
            visitAtHouse.begin(hero);
        }
        // LS 203 cambia 502 en el paso 66. Trail necesita los tres pasos
        // siguientes para dar la primera zancada de SC 64 en el 69.
        bool crossingBridge=trail.crossing&&forest.ravineOpen&&signTicks<=signEnd-signBridge;
        if((!signTicks||crossingBridge)&&trail.step(int(location),forest)){
            turnSign();
            return;
        }
        if(visitAtHouse.active()){
            visitAtHouse.step(hero,screen,trail.room()!=0);
            if(visitAtHouse.blocking())return;
        }
        if(housePath.moving()){
            if(housePath.step(hero)){
                trail.resumeAtHouse();
                arrive(Location::Master,master::approach719,{13,125});
            }
            return;
        }
        if(location==Location::HighStreet){
            highArch.attendant.step();
            if(reservation.active()){reservation.step();finishReservation();return;}
        }
        if(location==Location::Street){
            town.traffic.step(!barTalk.memory.allTrials(),pirates.active()||vendor.active());
            if(streetConversation())return;
            town.citizenCall(screen.camera,vendor.active(),!talk.pages.empty());
        }
        else if(location==Location::HighStreet)
            town.traffic.stepHigh(!highArch.west&&!barTalk.memory.allTrials(),!encounter.met);
        else if(town.traffic.started())town.traffic.reset();
        if(highArch.moving){highArch.step(hero);return;}
        // EN 14 lanza LS 200 con F. El fogón sigue animado durante la escena.
        if(location==Location::Galley)supplies.stepGalley();
        if(location==Location::Hold&&supplies.stepHold(effects))narrateShip("holdSmell");
        if(location==Location::EarlyChurch)landing.atlas.wedding.lights.step(training.record.scriptRandom);
        if(encounter.busy()){encounter.step(hero);return;}
        if(location==Location::HighStreet&&!encounter.met){
            encounter.call.step(hero.pos,screen.camera,!followCamera.moved,talk.pages.empty(),
                                [&](int n){return town.random(n);});
        }
        if(onIsland()){
            bool hadOars=landing.gap.oars;int held=landing.gap.held,notes=landing.atlas.notes;
            auto& tribe=landing.atlas.tribe;
            bool guide=tribe.guide,idol=tribe.idol,picked=tribe.picked,skull=tribe.skull,picker=tribe.picker;
            auto& magnet=landing.atlas.magnet;
            bool hadKey=magnet.key,hadGrease=magnet.grease,hadTools=magnet.tools,hadRoot=landing.atlas.cargo.root,hadBottle=landing.atlas.home.bottle;
            auto lastRoom=location;
            bool feather=landing.atlas.cargo.feather,jug=landing.atlas.cargo.jug;
            int search=landing.atlas.caves.searchTicks;
            bool hadOptic=landing.atlas.hasOptic(),hadPowder=landing.atlas.powder,hadBall=landing.atlas.cannonball;
            landing.step(hero,location,screen.mode4,training.record.scriptRandom,screen.camera+160);
            if(lastRoom==Location::Crack&&location!=lastRoom)actions.selected=Verb::Walk;
            if(lastRoom==Location::Village&&location!=lastRoom){
                tribe.leaveVillage();
                landing.selectedItem=0;
                landing.order=actions.selected=Verb::Walk;
            }
            auto& shot=landing.atlas.shot;
            switch(shot.sound){
                case 43:effects.play(sounds::effect0043);break;
                case 44:effects.play(sounds::effect0044);break;
                case 45:effects.play(sounds::effect0045);break;
                case 46:effects.play(sounds::effect0046);break;
            }
            shot.sound=0;
            const auto& cargo=landing.atlas.cargo;
            landing.atlas.shipSounds.step(location,!landing.text.empty(),cargo.hammering(),effects,
                                          (cargo.work>0&&cargo.work<=2*cargo.pause)||cargo.fanfare>0);
            if(location==Location::Hull&&cargo.work==cargo.pause)effects.play(sounds::effect0002);
            landing.atlas.wedding.finale.sky.play(effects);
            if(cabin.page==fruitPage&&landing.fruit()<2)cabin.page=0;
            if((!hadOptic&&landing.atlas.hasOptic())||(!hadPowder&&landing.atlas.powder)||(!hadBall&&landing.atlas.cannonball))cabin.page=6;
            if(cabin.page==6&&!hasToolPage())cabin.page=0;
            if(landing.atlas.water.wideShot()&&!landing.atlas.water.elapsed)effects.stop(sounds::effect0032);
            if(landing.atlas.water.exploding()){
                effects.play(sounds::effect0032);
                effects.play(sounds::effect0042);
            }
            if(search!=landing.atlas.caves.searchTicks&&landing.atlas.caves.searchSound())
                effects.play(sounds::effect0022);
            if(lastRoom!=location&&location==Location::CaptainRoom)cabin.page=0;
            if((!hadKey&&magnet.key)||(!hadGrease&&magnet.grease)||(lastRoom!=location&&(location==Location::Hull||location==Location::Cellar)))cabin.page=4;
            if((!hadBottle&&landing.atlas.home.bottle)||(!hadTools&&magnet.tools)||(!hadRoot&&landing.atlas.cargo.root)||(magnet.tools&&lastRoom!=location&&location==Location::Hull))cabin.page=5;
            if((!feather&&landing.atlas.cargo.feather)||(!jug&&landing.atlas.cargo.jug))cabin.page=4;
            if(!picked&&tribe.picked)cabin.page=0;
            if((!guide&&tribe.guide)||(!idol&&tribe.idol)||(!skull&&tribe.skull)||(!picker&&tribe.picker))cabin.page=3;
            if(cabin.page==3&&!tribe.items())cabin.page=0;
            if((!hadOars&&landing.gap.oars)||landing.gap.held>held||notes!=landing.atlas.notes)cabin.page=2;
            if(cabin.page==2&&!landing.gear())cabin.page=0;
            return;
        }
        if(voyage.active()){
            voyage.step(effects);
            if(voyage.onDeck())crewThemeStarted=true;
            if(voyage.mode==departure::Voyage::Mode::EnterCabin)setSail();
            return;
        }
        if(crossing.busy()){
            bool hidden=crossing.hidesVerbs();
            bool ladder=crossing.stage==departure::PassageScene::Ladder;
            crossing.step(hero,screen,supplies);
            if(ladder){
                if(!crossing.busy())visitShip(Location::Passage,departure::passage::approach111);
                return;
            }
            if(hidden&&!crossing.hidesVerbs())finishPassageCutscene();
            if(crossing.stage!=departure::PassageScene::Vapour)crewThemeStarted=false;
            return;
        }
        if(supplies.chewing){
            if(supplies.chew(hero.pos,training.record.scriptRandom)){
                supplies.prize=true;narrateShip("found");
            }
            return;
        }
        if(supplies.chestDelay&&talk.pages.empty()){
            // OC 83, 00B7–00DF. Esperar un ciclo tras el borrado del mensaje.
            if(supplies.chestDelay==1){
                auto before=shipPickups();
                supplies.chestDelay=0;
                hero.pose=hero.tick=0;
                narrateShip("cinnamon");
                updateCargo(before);
            }else if(--supplies.chestDelay<=supplies.chestGesture){
                hero.pose=11;
                hero.tick=(supplies.chestGesture-supplies.chestDelay)/ScriptClock::cycles(1)*5;
            }
            return;
        }
        if(supplies.carryingBox){
            if(supplies.carryStep(hero))narrateShip("jewels");
            return;
        }
        if(cabin.arrival||cabin.redirected){stepCabinEntry();return;}
        if(cabin.turn&&!--cabin.turn)hero.facing=Front;
        if(location==Location::Deck)screen.camera=stew.seen&&hero.pos.x>=320?192:std::clamp(hero.pos.x-160,0,stew.cameraLimit());
        if(location==Location::Shipyard){
            yard.lights.step(yard.busy());
            yard.flutterStep(screen.camera);
            if(yard.crossing){yard.cross(hero);return;}
            if(yard.machineStep(screen.camera,hero.pos.x)){
                auto& words=shipyard::lines.at("machineEmpty");
                message(words.front());
                talk.pages.say(Voice::Player,words.back(),0,0,yard.turnCue);
                return;
            }
            // LS 200, 006F. La vuelta 246 empieza al terminar «Vaya.».
            if(!talk.pages.empty()&&talk.pages.current().cue==yard.turnCue){
                auto& page=talk.pages.current();
                int elapsed=page.initial-page.duration+1;
                if(elapsed==3||elapsed==6)hero.facing=isla::WalkCycle::turnToward(hero.facing,Front);
            }
            if(yard.busy()){
                if(yard.step(hero,screen,shop,purse))toMap(island::Lights);
                return;
            }
        }
        if(location==Location::Fortune){
            if(voodoo.entering&&voodoo.musicDelay>fortune::Shop::themeWait){
                if(--voodoo.musicDelay==fortune::Shop::themeWait)
                    hero.walk(room().map,{122,106});
                voodoo.step(screen,hero,barTalk.memory.allTrials(),haveCrew(),true,training.record.scriptRandom);
                return;
            }
            if(!voodoo.entering&&voodoo.musicDelay)--voodoo.musicDelay;
            if(voodoo.door.active()){
                if(auto state=voodoo.door.step(hero))setDoor(town.shopOpen,*state);
                voodoo.step(screen,hero,barTalk.memory.allTrials(),haveCrew(),true,training.record.scriptRandom);
                return;
            }
            bool busy=voodoo.active();
            voodoo.step(screen,hero,barTalk.memory.allTrials(),haveCrew(),pending||!hero.path.empty(),training.record.scriptRandom);
            if(busy||voodoo.active())return;
        }
        if(location==Location::House){
            bool busy=house.busy();
            if(house.step(hero,screen,carla.recruited&&prison.mugs.otisFree)){
                leaveHouse();return;
            }
            house.animate(training.record.scriptRandom);
            using Phase=hook::House::Phase;
            if(house.cageSound)effects.play(sounds::effect0007);
            house.panelAudio(effects);
            if(house.exitOpen())setDoor(pole.doorOpen,true);
            if(house.phase!=Phase::Flee&&house.phase!=Phase::CloseUp){
                int goal=house.phase>=Phase::Lever&&house.phase<Phase::ReturnToDoor?160:0;
                if(house.phase==Phase::ReturnToDoor)goal=std::clamp(hero.pos.x-160,0,160);
                // LS 201 y SC 49 vigilan el primer desplazamiento de cámara a la izquierda.
                int old=screen.camera;
                if(house.testing()&&!house.speaking()&&old==160)
                    house.testCamera.step(screen.camera,hero.pos.x,hook::scene.background.width);
                else{
                    house.testCamera={};
                    screen.camera+=std::clamp(goal-screen.camera,-6,6);
                }
                if(house.testing()&&screen.camera<old){
                    house.escape(screen.camera);pending=nullptr;food.usingItem=-1;
                    actions.selected=Verb::Walk;
                }
            }
            if(busy||house.busy())return;
        }
        int activeMug=prison.mugs.active();
        if(prison.mugs.step(int(location))==grog::Change::Removed&&food.selected==activeMug){
            food.selected=-1;actions.selected=Verb::Walk;
        }
        if(pourTicks){
            if(!--pourTicks)finishPour();
            return;
        }
        if(location==Location::Bar&&barTalk.memory.allTrials())cookTalk.stepPose();
        if(cookTalk.active()){updateCook();return;}
        if(plunge.active()){
            plunge.step(barTalk.memory,training.record.scriptRandom);
            if(!plunge.active()){
                Point landing{plunge.exitX,132};
                arrive(Location::Dock,landing,landing);
                dockCamera.entry=landing.x;
                screen.camera=dockCamera.target(hero.pos.x,screen.camera);
            }
            return;
        }
        if(meeting.active()){
            meeting.step(hero,screen,effects);
            if(meeting.waiting())meeting.menu.step(training.record.scriptRandom);
            return;
        }
        if(theft.active()){
            theft.step(prison,estateState,hero,screen,effects);
            if(!theft.active()){encounter.met=true;meeting.start(barTalk.memory);}
            return;
        }
        if(location==Location::Jail){
            bool busy=prison.active();
            prison.step(hero,encounter.met,effects);
            if(busy)return;
        }
        if(office.active()){
            office.step(estateState,hero,screen,effects);
            if(!office.active())for(auto& text:estate::foyer::script.at("exit"))message(text);
            return;
        }
        if(location==Location::Mansion){
            bool busy=estateState.active();
            estateState.step(food);
            if(busy)return;
        }
        if(carla.active()){
            carla.step(training.record,barTalk.memory,effects);
            if(carla.note==duel::carla::Visit::Note::Yard&&carla.elapsed==0){
                hero.pos=master::approach720;hero.facing=Right;
                screen.camera=std::clamp(hero.pos.x-160,0,144);
            }
            return;
        }
        if(road.active()){road.step(training.record,effects);finishRoad();return;}
        if(location==Location::Bridge)toll.warningStep([&]{return town.random(4);});
        if(toll.active()){
            if(toll.step(hero))toMap({171,135});
            else if(toll.menu==bridge::Toll::Menu::First&&hero.facing==Back&&
                    !toll.pages.empty()&&toll.pages.current().text==bridge::lines.at(bridge::Cue::toll).front())
                hero.facing=Right;
            return;
        }
        if(training.active()){training.step(hero,effects,purse);syncLessonRoom();return;}
        if(location==Location::Bridge&&!toll.paid)toll.guard.step();
        if(excavation.active()){
            excavation.step(screen,effects);
            if(excavation.complete){
                hero.pos={392,108};hero.facing=Front;hero.pose=hero.tick=0;
                barTalk.memory.acquire(tavern::Trial::Treasure);
            }
            return;
        }
        if(shop.active()){shopStep();return;}
        if(signTicks){
            --signTicks;
            int elapsed=signEnd-signTicks;
            if(elapsed==signShift)effects.play(sounds::effect0035);
            if(elapsed==signSpin)effects.play(sounds::effect0036);
            if(elapsed==signStop)effects.stop(sounds::effect0036);
            if(elapsed==signBridge){
                forest.ravineOpen=!forest.ravineOpen;
                effects.play(sounds::effect0037);
            }
            return;
        }
        if(vendor.active()){
            advanceVendor();
            town.citizen.step();
            town.citizen.pose=vendor.pages.empty()?0:vendor.pages.current().pose;
            return;
        }
        if(!town.callTicks&&town.callCamera<0)town.citizen.pose=0;
        if(location==Location::Tent){
            if(show.step(hero,screen,town,food,purse,effects)){
                arrive(Location::Clearing,clearing::approach621,{78,87});
                screen.camera=0;
            }
            return;
        }
        if(barTalk.active()){
            if(location==Location::Bar&&!barTalk.memory.allTrials()&&barTalk.guest==tavern::Guest::Leaders){
                if(service.phase)stepService(true);
                else service.waitForService(town,true,true);
            }
            barTalk.step(&training.record.scriptRandom);
            if(!barTalk.portrait())tickTown();
            updateBarPose();
            if(barTalk.guest==tavern::Guest::Dog&&barTalk.dogPan){
                if(barTalk.tick%3==0)screen.camera+=std::clamp(80-screen.camera,-8,8);
            }
            else screen.camera=hero.pos.x<320?0:320;
            return;
        }
        if(location==Location::Ship){
            if(showHideout){
                hideout.step();
                if(hideout.sequence.done())finishShip();
            }else{
                interlude.step();
                if(interlude.sequence.done())finishShip();
            }
            return;
        }
        tickTown();
        if(location==Location::Bar)panBar();
        if(location==Location::Bar&&service.crossing){
            // LS 218 ve que terminó la marcha en el ciclo siguiente.
            if(!hero.path.empty())service.player.step(hero,bar::scene,Service::doorFloor());
            else if(++hero.tick>=isla::ScriptClock::cycles(1))
                arrive(Location::Kitchen,galley::approach894,galley::approach894);
            return;
        }
        if(location==Location::Kitchen){
            bool grounded=!food.air;
            food.tick(hero);
            if(food.stuck)respond("kitchenBoard");
            // LS 201 (ranura 5) sigue durante el vuelo. El controlador lee
            // primero su petición y luego las de LS 202 y 206 (ranuras 1 y 3).
            kitchenBubbles();
            if(grounded&&food.air)effects.play(sounds::effect0069);
            else if(food.flap)effects.play(sounds::effect0070);
        }
        if(location==Location::Bar&&!barTalk.memory.allTrials()){
            if(service.warning){
                kitchenWarning();
            }else if(service.returning){
                bool wasOpen=service.open;
                service.step();
                if(wasOpen!=service.open)effects.play(service.open?sounds::effect0002:sounds::effect0003);
                if(!service.phase)service.start(town);
            }else if(pending&&pending->id==323&&service.behind()){
                service.waitBehindCurtain();
            }else if(!service.waiting&&(service.phase||!service.waitForService(town,pending&&pending->id==323))){
                stepService();
            }
        }
        if(town.busy()){
            auto route=town.transition(hero,screen);
            if(route==StreetAccess::ExitSteps){
                arrive(Location::HighStreet,high::approach442,{750,128});
            }else if(route==StreetAccess::ExitArch){
                if(town.checkedClock&&town.clockVisits<2)++town.clockVisits;
                town.checkedClock=false;
                if(!interceptDock(true))arrive(Location::Dock,dock::approach436,{992,114});
            }
            return;
        }
        if(inIntro()){
            Mirador::step();
            if(openingScene.done())descend();
            return;
        }
        if(location==Location::Chapter){
            if(--chapterTicks<=0)enterDock();
            return;
        }
        if(pole.phase==shore::Pole::Phase::Returning){
            if(++pole.tick==ScriptClock::cycles(2)){
                setDoor(pole.doorOpen,false);
                pole.phase=shore::Pole::Phase::Ground;
            }
            return;
        }
        if(pole.moving()){
            bool sliding=pole.phase==shore::Pole::Phase::Slide;
            if(pole.step(hero))for(auto& t:fortune::lines.at("bothWays"))message(t);
            if(pole.footstep)effects.play(sounds::effect0009);
            if(pole.phase==shore::Pole::Phase::Ground&&pole.afterDescent){
                auto clickPoint=*pole.afterDescent;
                pole.afterDescent.reset();
                if(pending&&pending->id==600){
                    auto target=pending;pending=nullptr;
                    interact(*target,pendingAction);
                }else hero.walk(room().map,pending?pending->approach:clickPoint);
            }
            if(!sliding&&pole.phase==shore::Pole::Phase::Slide)effects.play(sounds::effect0010);
            // LS 203 detiene la polea antes de esperar cinco ciclos en el extremo.
            if(pole.reachedCableEnd()){
                effects.stop(sounds::effect0010);
                if(!pole.far)effects.play(sounds::effect0012);
            }
            return;
        }
        // SC 2:02DE comprueba la llegada al comienzo del ciclo, antes del
        // avance de actores. Las salidas 666/668/669 no se disparan a mitad
        // del ciclo ni en el mismo paso que alcanza el último punto.
        // En 38, SC 2 también espera a ver la llegada antes de iniciar
        // las salidas 494 y 496 o de mirar y hablar con el vigía.
        const bool waitLookout=location==Location::Lookout&&pending&&lookoutMoving();
        const bool waitExit=woods::contains(int(location))&&pending&&pendingAction==Verb::Walk
            &&pending->id>=666&&pending->id<=669
            &&(scriptPhase!=1||!hero.path.empty());
        if(location==Location::Island){
            housePath.path.step(hero,room());
            road.stepCaption(training.record);
            if(!pending||!hero.path.empty())road.travel(hero,purse.balance,training.record,shop.mintUnlocked,shop.mintBought);
            if(road.active())return;
            // LS 200 mide la mayor separación por eje, incluido el punto diagonal.
            if(!toll.paid&&std::max(std::abs(hero.pos.x-island::approach869.x),
                                   std::abs(hero.pos.y-island::approach869.y))<=2){
                enterBridge(false);return;
            }
        }else if(location==Location::Lookout)moveLookout();
        else if(location==Location::Bar)service.player.step(hero,bar::scene);
        else if(woods::contains(int(location)))forestPath.step(hero,room());
        else if(location==Location::HighStreet)highArch.path.step(hero,room());
        else if(location==Location::Street)town.path.step(hero,room());
        else if(location==Location::Dock)dockPath.step(hero,room());
        else if(location==Location::Clearing){
            if(circusPath.step(hero)){
                pending=nullptr;pendingAction=Verb::Walk;
                actions.selected=Verb::Walk;
                food.usingItem=-1;usingSpade=false;
            }
        }else hero.step();
        if(location==Location::Fortune&&voodoo.entering&&hero.path.empty()){
            voodoo.entering=false;
            setDoor(town.shopOpen,false);
        }
        guard.step();fire.step();
        bool talking=talk.active();
        if(!followsHero()||!followCamera.moved){
            if(!talk.pages.empty()&&!(location==Location::Deck&&talk.pages.current().voice==Voice::Other)){
                const auto at=speechOrigin(talk.pages.current());
                talk.pages.wrapCurrent(screen.voiceFont,Screen::fixedSpeechWidth(at.x));
            }
            talk.step(training.record.scriptRandom);
        }
        if(talking&&!talk.active())guard.facing=Left;
        else if(talk.active())guard.facing=talk.facing();
        if(!waitExit&&!waitLookout&&pending&&hero.path.empty()&&(location!=Location::Lookout||!lookoutMoving())
           &&(location!=Location::Dock||!dockPath.moving(hero))){
            // SC 2 comprueba la clase 143 de la cacerola. OC 670 rechaza
            // la orden antes de llegar al caldero si el pétalo va primero.
            if(location==Location::Galley&&pending->id==176&&pendingAction==Verb::Use
               &&(shipTargetFirst||food.usingItem!=670)){
                hero.facing=Direction(pending->facing);
                hero.pose=10;hero.tick=0;
                stew.reach=ScriptClock::delay(20);
                return;
            }
            auto target=pending;
            pending=nullptr;
            interact(*target,pendingAction);
        }
        if(location==Location::Clearing){
            flags.step(training.record.scriptRandom);
            clearingCamera=clearing::cameraTarget(hero.pos.x,clearingCamera);
            if(hero.pos.x<228)circusDiscovered=true;
            screen.camera+=std::clamp(clearingCamera-screen.camera,-6,6);
        }else if((location==Location::Shipyard&&!followsHero())||location==Location::Foyer||location==Location::Master){
            int goal=std::clamp(hero.pos.x-160,0,room().background.width-320);
            screen.camera+=std::clamp(goal-screen.camera,-6,6);
            if(location==Location::Shipyard&&yard.waitCoins&&yard.machineReady(screen.camera,hero.pos.x)){
                yard.waitCoins=false;
                message(shipyard::lines.at("machineCoins").front());
            }
        }
    }
    // EX 53 desactiva LS 202 al dejar la sala. El retrato de Elaine
    // tiene su propio fondo y su propia cámara.
    void drawFoyerForeground(){
        if(location==Location::Foyer&&!(meeting.active()&&meeting.phase==governor::Meeting::Portrait))
            estate::Estate::foreground(screen);
    }
    template<class DrawHero>
    void drawTownActors(const Room& current,bool egoTalking,DrawHero drawHero){
        // EN 34/35, LS 200 de la calle baja y SC 47/64.
        enum {Player=1,Rat=2,Citizen=3,Leaders=3,Stan=3,Otis=4,Cook=6,Gull=7,Attendant=8,Gang=10,Shopkeeper=11};
        isla::ActorOrder order;
        if(town.passage<2||town.passage>=20)order.add(Player,hero.pos.y);
        bool attendant=location==Location::HighStreet&&barTalk.memory.allTrials();
        if(location==Location::Dock){
            if(dockPasser.visible())order.add(FootTraffic::firstActor,dockPasser.walker.actor.pos.y);
        }else if(location==Location::Bar){
            // LS 204 y 205. Los líderes y el cocinero sentado también son
            // actores. La mesa se puede rodear por ambos pasillos.
            if(barTalk.memory.allTrials())order.add(Cook,seated.pos.y);
            else{
                order.add(Leaders,town.pirates.pos.y);
                if(service.phase)order.add(Cook,service.cook.pos.y);
            }
        }else if(location==Location::Kitchen){
            if(food.birdVisible())order.add(Gull,food.bird.pos.y);
        }else if(location==Location::Store){
            if(!shop.away)order.add(Shopkeeper,shop.owner.pos.y);
        }else if(location==Location::Shipyard){
            if(yard.busy())order.add(Stan,yard.stan.pos.y);
        }else if(location==Location::Jail){
            if(prison.outsideCell())order.add(Otis,prison.prisoner.pos.y);
            if(prison.ratOutside())order.add(Rat,prison.neighbour.pos.y);
        }else if(woods::contains(int(location))){
            // LS 201 coloca los actores 3 y 4 en la sala junto al jugador y el tendero.
            const auto& area=current.map.areas.at(forestPath.area(hero,current));
            int scale=current.actorScale(area,hero.pos.y);
            bool still=!egoTalking&&hero.path.empty()&&!fireflies.redrawsHero(hero,scale);
            for(int i=0;i<2;++i){
                const auto& f=fireflies.insects[i];
                if(f.glow==woods::Glow::Hidden)continue;
                bool first=still&&f.pos.y<hero.pos.y&&std::abs(f.pos.x-hero.pos.x)<=16;
                order.add(3+i,first?std::max(f.pos.y,hero.pos.y+1):f.pos.y);
            }
        }else if(attendant)order.add(Attendant,highArch.attendant.pos.y);
        else town.traffic.collect(order);
        if(location==Location::Street){
            if(town.ratVisible())order.add(Rat,town.rodent.pos.y);
            order.add(Citizen,town.citizen.pos.y);
            order.add(Gang,town.gang.pos.y);
        }
        if(location!=Location::Store&&trail.room()==int(location)&&(trail.steps||trail.crossing))
            order.add(Shopkeeper,trail.guide.pos.y);
        order.each([&](int id){
            if(id==Player)drawHero();
            else if(location==Location::Bar&&id==Leaders)town.drawLeaders(screen);
            else if(location==Location::Bar&&id==Cook&&barTalk.memory.allTrials())
                cookTalk.draw(screen,seated);
            else if(location==Location::Kitchen&&id==Gull)food.drawBird(screen);
            else if(woods::contains(int(location))&&(id==3||id==4))fireflies.draw(screen,id-3);
            else if(location==Location::Store&&id==Shopkeeper)shop.drawKeeper(screen);
            else if(location==Location::Shipyard&&id==Stan)yard.drawStan(screen);
            else if(location==Location::Jail&&id==Otis)prison.drawFreed(screen);
            else if(location==Location::Jail&&id==Rat)prison.drawRat(screen);
            else if(id==Rat)town.drawStreetRat(screen);
            else if(id==Citizen){
                // El traje 14 conserva la acción 2 en reposo, con 13 celdas.
                if(!vendor.active()&&!town.citizen.pose)
                    town.citizen.render(screen,0,255,0,false,nullptr,2,0,Actor::OverlayTime::script(town.citizen.tick));
                else town.citizen.render(screen,0,255,false);
            }
            else if(id==Gang){
                // El traje 41 no ejecuta la orden de detenerse de un peatón.
                auto poses=pirates.poses(ratPages,town.ratAge,town.gang.tick);
                town.gang.renderActions(screen,0,255,0,town.gang.costume,0,nullptr,
                    false,0,0,{},false,-1,poses.layers());
            }
            else if(id==Shopkeeper)trail.draw(screen,current,int(location));
            else if(location==Location::Bar&&id==Cook){
                const auto& map=Service::doorFloor();
                const auto zone=service.cookPath.trail.current>=0&&service.phase!=4?
                    service.cookPath.trail.current:nearest(map,service.cook.pos).area;
                service.cook.render(screen,0,255,service.phase==4?0:map.areas.at(zone).depth);
            }
            else if(location==Location::Dock)dockPasser.draw(screen,current);
            else if(attendant)highArch.draw(screen,!reservation.pages.empty()&&!egoTalking);
            else town.traffic.drawActor(screen,id);
        });
    }
    void draw(){
        drawScene();
        if(activePortrait&&!crossing.reduceFlashes)portraitReveal.cover(screen,144);
    }
    void drawScene(){
        if(encounter.busy()){encounter.draw(screen,hero,actions.cursor.y);return;}
        if(onIsland()){
            auto bag=islandBag();
            int chosen=islandSelection();
            auto panel=islandActions(bag,chosen);
            landing.draw(screen,hero,panel,location,town.lights);
            if(location==Location::ReturnHigh)landing.atlas.wedding.awaitingHighView=false;
            const auto& wedding=landing.atlas.wedding;
            const auto& finale=wedding.finale;
            if(!finale.active()&&weddingRoom(location)&&!landing.atlas.home.active()){
                if(wedding.showsBag(location,landing.text)){
                    auto slots=inventorySlots();
                    drawInventoryList(slots,int(slots.size()),0);
                }
                return;
            }
            if(finale.active()){
                if(finale.stage==departure::Finale::Ready&&landing.text.empty()){
                    auto slots=inventorySlots();
                    drawInventoryList(slots,int(slots.size()),finale.selected);
                }
                return;
            }
            if(!landing.beforeReply()&&!landing.atlas.shot.busy()&&!landing.atlas.water.busy()&&!landing.atlas.fortBusy()&&!landing.atlas.visitor.busy()&&!landing.atlas.art.busy()&&!landing.atlas.telescope.busy()&&location!=Location::Altar&&location!=Location::LastYard&&landing.atlas.wedding.phase==departure::Wedding::Free&&!landing.atlas.home.active()&&!landing.atlas.magnet.busy()&&!landing.atlas.cargo.busy()&&!landing.atlas.ghosts.hidesPanel(location)&&!landing.atlas.navigatorTalk.portrait&&!mapRegion(location)&&!landing.atlas.caves.pan&&!landing.atlas.caves.handlingGuide()&&!landing.atlas.gate.busy()&&(!landing.atlas.tribe.busy()||landing.atlas.tribe.offering())&&!landing.atlas.peak.busy()&&!landing.gap.busy()&&!landing.visit.locked()&&landing.stage==departure::Landing::Free&&!landing.text.blocksInput()){
                bool cave=departure::CaveLighting::underground(location);
                if(!weddingRoom(location)){
                    if(!islandList)screen.label(U"Lista",{2,189},cave?12:14);
                    if(islandList){
                        drawInventoryList(inventorySlots(),int(islandEntries().size()),islandSelectedId(),cave);
                        return;
                    }
                }
                if(!weddingRoom(location))screen.label((cabin.page==fruitPage||cabin.page==lastIslandPage())?U"< Volver":U"Objetos >",{63,189},
                    cave?(actions.cursor.y>=189&&actions.cursor.x>=63&&actions.cursor.x<150?6:12):14);
                int y=153;
                for(auto& item:bag){
                    if(!item.empty()){
                        bool active=chosen==(y-153)/9||(cabin.page==3&&landing.atlas.caves.equipped&&y==189);
                        bool hover=actions.cursor.x>=157&&actions.cursor.y>=y&&actions.cursor.y<y+9;
                        screen.label(item,{157,y},cave?(active||hover?12:4):(active?14:11));
                    }
                    y+=9;
                }
            }
            return;
        }
        if(crossing.busy()){
            crossing.draw(screen,hero,supplies);
            if(!crossing.hidesVerbs())drawPanel();
            return;
        }
        if(supplies.recipeBlack||vendor.black){screen.pixels.fill(0xff000000);return;}
        if(supplies.reading){supplies.scroll(screen);return;}
        if(voyage.active()){voyage.draw(screen);if(!voyage.options().empty())drawPanel();return;}
        if(plunge.active()){
            plunge.draw(screen,actions);
            if(plunge.underwater()&&!crossing.reduceFlashes)plunge.reveal.cover(screen,144);
            drawPanel();return;
        }
        if(carla.fullScreen()){carla.draw(screen,actions.cursor,training.record);return;}
        if(visitAtHouse.indoors()){visitAtHouse.interior(screen);return;}
        if(visitAtHouse.fixedCamera())screen.camera=128;
        else if(location==Location::Master&&!visitAtHouse.blocking())screen.camera=std::clamp(hero.pos.x-160,0,144);
        if(road.active()){road.draw(screen,actions.cursor,training.record);return;}
        if(training.active()){training.draw(screen,hero);drawPanel();return;}
        if(excavation.active()){excavation.draw(screen);return;}
        if(vendor.viewing){vendor.drawMap(screen);return;}
        if(location==Location::Tent){show.draw(screen,hero);drawPanel();return;}
        if(location==Location::Ship){if(showHideout)hideout.draw(screen);else interlude.draw(screen);return;}
        if(inIntro()){Mirador::draw();return;}
        if(location==Location::Chapter){
            screen.palette=chapterPalette;
            screen.camera=0;
            screen.background(chapter,0);
            return;
        }
        if(barTalk.portrait()){
            barTalk.drawPortrait(screen);
            drawPanel();
            barTalk.drawSpeech(screen,hero.pos);
            return;
        }
        if(location==Location::House&&house.phase==hook::House::Phase::CloseUp){house.closeUp(screen);return;}
        const auto& current=room();
        screen.palette=location==Location::Fortune?voodoo.palette(current.colors):
                       location==Location::Shore?cablePalette.apply(current.colors):current.colors;
        screen.mask=current.mask;
        screen.background(current.background,0);
        if(aboard())supplies.draw(screen,location,hero.tick);
        if(location==Location::Cabin){
            using namespace departure::cabin;
            if(cabin.pen)screen.tile(img81,{152,64},0);
            if(cabin.ink)screen.tile(img88,{144,80},0);
            if(cabin.drawer)screen.tile(img89,{112,96},0);
            if(cabin.chest)screen.tile(img82,{40,96},0);
        }else if(location==Location::Deck){
            if(cabin.door)screen.tile(departure::deck::img261,{88,32},0);
            if(!stew.seen)screen.tile(departure::deck::img263,{304,32},0);
            mutiny.draw(screen);
            int age=supplies.fuseAge();
            int fuseFrame=!supplies.fuse?-1:!age?0:age<=departure::CannonTiming::spark?1:2;
            departure::drawCannon(screen,fuseFrame,supplies.blast,supplies.launch,age-1);
        }
        if(location==Location::Mansion)estateState.drawDogs(screen);
        if(location==Location::Foyer)estateState.drawFoyer(screen);
        if(location==Location::Jail)prison.draw(screen);
        if(location==Location::Fortune)voodoo.draw(screen,town.shopOpen);
        if(location==Location::House)house.draw(screen,pole.doorOpen);
        if(location==Location::Shipyard)yard.draw(screen);
        if(location==Location::Shore&&pole.doorOpen)screen.tile(shore::door,{232,40},0);
        if(location==Location::Foyer&&prison.idol)screen.tile(estate::foyer::img887,{544,16},0);
        if(meeting.active()){
            meeting.draw(screen,hero);
            drawFoyerForeground();
            drawPanel();return;
        }
        if(theft.active()){
            theft.draw(screen,hero);
            drawFoyerForeground();
            theft.fx.draw(screen);
            return;
        }
        if(office.active()){office.draw(screen,hero,estateState);return;}
        if(location==Location::Master)carla.exterior(screen,visitAtHouse.active()?visitAtHouse.ticks:hero.tick);
        if(woods::contains(int(location))){
            for(const auto& layer:forest.get(int(location)).layers)screen.tile(layer.image,layer.pos,0);
            if(signTicks>signEnd-signShift)screen.tile(woods::turningSign,{160,96},0);
        }
        if(location==Location::Island){
            if(housePath.moving())hero.render(screen,0,255,false,false,&island::traveller);
            else island::render(screen,hero);
            road.drawMap(screen);
            trail.draw(screen,current,int(location));
            // La máscara de texto de SC 24 protege el rótulo frente a todos los viajeros.
            auto title=road.label(actions.cursor);
            if(title.text.empty()&&!housePath.moving())
                title=island::label(hero,actions.cursor,circusDiscovered,road.visibleTitle(),
                                    housePath.discovered||carla.met,shipyardDiscovered||yard.met);
            title.draw(screen);
            if(missingRoom){
                auto id=std::to_string(missingRoom);
                screen.label(U"Sala "+std::u32string(id.begin(),id.end())+U" pendiente",{4,190},15);
            }
            return;
        }
        const auto& floor=location==Location::Bar&&service.crossing?Service::doorFloor():current.map;
        int zone=location==Location::Dock?dockPath.area(hero,current):
                 location==Location::Clearing?circusPath.area(hero):
                 woods::contains(int(location))?forestPath.area(hero,current):
                 location==Location::HighStreet?highArch.path.area(hero,current):
                 location==Location::Street?town.path.area(hero,current):nearest(floor,hero.pos).area;
        auto& area=floor.areas.at(zone);
        bool hasText=!talk.paused()&&!talk.pages.empty()&&(!followsHero()||!followCamera.moved);
        if(rootSequence()&&(diskPrompt()||talk.pages.current().text.empty()))hasText=false;
        bool egoTalking=playerVoice(hasText);
        if(location==Location::Lookout){
            drawFire();
            if(watchmanPresent())guard.render(screen,0,239,1,false,nullptr,hasText&&!egoTalking?4:0,
                                              0,Actor::OverlayTime::script(talk.faceAge()));
        }else if(location==Location::Dock){
            if(doorOpen)screen.tile(dock::openDoor,{696,80},0);
        }
        else if(location==Location::GymInside&&training.doorOpen)screen.tile(gym::inside::door,{24,56},0);
        else if(location==Location::Gym&&training.doorOpen)screen.tile(gym::door,{120,56},0);
        else if(location==Location::Clearing)flags.draw(screen);
        else if(location==Location::Bar){
            town.barView(screen,doorOpen,service.open,barTalk.memory.allTrials());
            if(barTalk.memory.allTrials()){
                for(int id=373;id<=377;++id)if(prison.mugs.available(id,true))Town::tile(screen,bar::scene,bar::tiles,id);
            }
        }
        else if(location==Location::Kitchen)food.draw(screen,service);
        else if(location==Location::Street)town.streetObjects(screen);
        else if(location==Location::HighStreet){
            if(shop.open||town.traffic.door(446))screen.tile(high::img446,{656,96},0);
            if(churchOpen||town.traffic.door(447))screen.tile(high::img447,{528,80},0);
        }
        else if(location==Location::EarlyChurch)landing.atlas.wedding.lights.draw(screen);
        else if(location==Location::Store)shop.draw(screen);
        else if(location==Location::Bridge&&(!toll.paid||toll.active()))
            // Al reaccionar, la capa 6 del traje 20 pasa tras la máscara 1.
            toll.drawGuard(screen,1);
        int scale=current.actorScale(area,hero.pos.y);
        if(auto dialog=conversation();dialog&&dialog->speaking())egoTalking=dialog->pages.current().voice==Voice::Player;
        if(toll.visiblePage())egoTalking=toll.pages.current().voice==Voice::Player;
        if(!prison.pages.empty())egoTalking=prison.pages.current().voice==Voice::Player;
        if(!shop.pages.empty())egoTalking=shop.pages.current().voice==Voice::Player;
        auto drawHero=[&]{
            if(rootSequence()&&talk.pages.current().pose==11){
                auto looking=hero;
                looking.pose=11;
                looking.render(screen,0,scale,area.depth,egoTalking);
                return;
            }
            if(vendor.holdingMap||vendor.unfold){
                auto reading=hero;
                if(vendor.poseMap(reading)){
                    reading.render(screen,0,scale,area.depth,false,&pier::reader);
                    return;
                }
            }
            if(hasText&&talk.pages.current().pose==940){
                auto reading=hero;
                reading.facing=Right;reading.pose=6;
                reading.render(screen,0,scale,area.depth,false,&pier::reader);
            }else if(town.access.route!=StreetAccess::None)hero.render(screen,0,town.access.scale,false);
            else if(town.passage>=2&&town.passage<20){} // Fuera de vista entre las puertas.
            else if(pole.moving()&&!pole.onTop())hero.render(screen,0,pole.scale(),false,false,pole.phase==shore::Pole::Phase::Slide?&shore::pulley:&shore::ladder);
            else if(estateState.phase==estate::Estate::Phase::Feed&&estateState.tick<estate::Estate::meal){
                Actor actor=hero;
                actor.pose=estateState.tick<estate::Estate::release?6:7;
                actor.tick=(estateState.tick-(actor.pose==7?estate::Estate::release:0))/ScriptClock::cycles(1)*5;
                actor.render(screen,0,scale,false,false,&estate::thrower);
            }else if(location==Location::Bridge&&toll.offerTicks){
                auto giving=hero;giving.pose=10;
                giving.tick=(toll.offerDuration-toll.offerTicks)/toll.cycle*5;
                giving.render(screen,0,scale,area.depth);
            }else if(location==Location::Jail&&prison.pouring())prison.drawPour(screen,hero,scale);
            else if(supplies.launch>0){} // El traje 80 sustituye al protagonista.
            else if(supplies.carryingBox)hero.render(screen,0,scale,area.depth,false,
                &departure::carrying,supplies.carryPose(),0,supplies.carryAge());
            else if(egoTalking&&!talk.pages.empty()&&gearLabel(talk.pages.current())){
                // La acción 2 ya lleva cabeza y pausa la capa de la boca.
                hero.render(screen,0,scale,area.depth,false,nullptr,hero.path.empty()?4:0,0,
                            Actor::OverlayTime::script(talk.age()));
            }else if(location==Location::Lookout&&egoTalking)
                hero.render(screen,0,scale,area.depth,false,nullptr,4,0,Actor::OverlayTime::script(talk.age()));
            else {
                // El traje 1 conserva en la cabeza la acción 5 al detenerse.
                // La celda difiere de la inicial solo al dar la espalda.
                bool back=hero.facing==Back&&hero.path.empty()&&!egoTalking&&!hero.pose&&
                          !initialHead&&townHeadRoom(location);
                hero.render(screen,0,scale,pole.phase==shore::Pole::Phase::Ground?area.depth:0,
                            egoTalking,nullptr,back?5:0);
            }
        };
        if(location==Location::Bar||location==Location::Kitchen||location==Location::Store||
           location==Location::Shipyard||location==Location::Jail||location==Location::Dock||
           location==Location::Street||location==Location::HighStreet||woods::contains(int(location)))
            drawTownActors(current,egoTalking,drawHero);
        else{
            trail.draw(screen,current,int(location));
            drawHero();
        }
        if(location==Location::Dock&&!crossing.reduceFlashes)plunge.reveal.cover(screen,144);
        if(visitAtHouse.active()){
            visitAtHouse.exterior(screen,hero,trail.room()!=0);
            if(visitAtHouse.blocking())return;
        }
        drawFoyerForeground();
        if(estateState.active()){estateState.overlay(screen,hero.pos);return;}
        if(carla.active()){
            if(!carla.pages.empty())screen.actorSpeech(carla.pages.current().text,{384,75},10);
            return;
        }
        if(supplies.chewing){
            if(supplies.crunchVisible())screen.fixedSpeech(departure::lines.at("crunch").front(),
                supplies.crunchAt.x,supplies.crunchAt.y,15);
            return;
        }
        if(!mutiny.hidesPanel())drawPanel();
        if(diskPrompt()){
            screen.fillRows(80,12,screen.inkColor(12));
            screen.fillRows(81,10,screen.inkColor(0));
            const auto& text=talk.pages.current().text;
            screen.label(text,{160-(screen.textWidth(text)+1)/2,82},12);
            return;
        }
        if(location==Location::Bridge&&toll.shout)
            toll.speech(screen,bridge::lines.at(bridge::Cue::none).front(),2);
        if(toll.visiblePage()){
            auto& line=toll.pages.current();
            bool player=line.voice==Voice::Player;
            toll.speech(screen,line.text,player?15:2);
        }
        if(!shop.pages.empty()){
            const auto& line=shop.pages.current();
            bool player=line.voice==Voice::Player;
            auto at=player?hero.pos:shop.owner.pos;
            screen.actorSpeech(line.text,at,player?15:13);
        }else if(location==Location::Store&&!shop.away&&!shop.active()&&talk.pages.empty()&&!shop.remarks.empty()){
            screen.actorSpeech(shop.remarks.current().text,shop.owner.pos,13);
        }
        if(ratBusy()||pirates.active()){
            const auto& pages=ratBusy()?ratPages:pirates.pages;
            if(pages.empty())return;
            const auto& line=pages.current();
            int pose=line.pose;
            if(line.text.empty()||(!ratBusy()&&StreetPirates::silent(line)))return;
            if(egoTalking)screen.fixedSpeech(line.text,110,40,15);
            else if(pose==26){
                auto split=line.text.find(U'.')+1;
                auto first=line.text.substr(0,split);
                const auto& face=prologue::smallFont;
                screen.paragraph(face,first,{20,50},320,prologue::smallHeight,13);
                int x=20+Screen::paragraphWidth(face,first);
                screen.paragraph(face,line.text.substr(split),{x,50},320,prologue::smallHeight,10);
            }else if(pose==255)screen.fixedSpeech(line.text,80,110,7);
            else if(pose==16)screen.fixedSpeech(pirates.squawkText.empty()?line.text:pirates.squawkText,70,70,11);
            else screen.fixedSpeech(line.text,110,40,pose==9?11:pose==12||pose==17?10:13);
            return;
        }
        if(location==Location::Street&&town.callText&&town.callAnchor==screen.camera&&!vendor.active()&&talk.pages.empty())
            screen.fixedSpeech(U"¡Braaak!",312-screen.camera,70,10);
        if(!vendor.pages.empty()&&!vendor.mapMoving()){
            auto& line=vendor.pages.current();
            bool player=line.voice==Voice::Player;
            auto at=player?hero.pos:town.citizen.pos;
            screen.actorSpeech(line.text,at,player?15:12);
        }
        if(!prison.pages.empty()){
            screen.actorSpeech(prison.pages.current().text,prison.speakerPosition(hero),egoTalking?15:prison.speaking()?12:14);
        }
        if(cookTalk.active()){
            cookTalk.drawPage(screen);
            return;
        }
        if(reservation.active()){
            if(!reservation.pages.empty()){
                auto pos=egoTalking?hero.pos:highArch.attendant.pos;
                screen.actorSpeech(reservation.pages.current().text,pos,egoTalking?15:11);
            }
            return;
        }
        if(location==Location::HighStreet&&!encounter.met&&talk.pages.empty())encounter.call.draw(screen);
        if(location==Location::Fortune)voodoo.speech(screen,hero,voodoo.lady,2);
        if(location==Location::Shipyard){
            yard.noise(screen);
            yard.speech(screen,hero,yard.stan,13);
        }
        if(location==Location::House)house.drawSpeech(screen,hero);
        if(barTalk.active())barTalk.drawSpeech(screen,hero.pos);
        if(hasText){
            if(location==Location::Deck&&!egoTalking){
                const auto& page=talk.pages.current();
                screen.actorSpeech(page.text,departure::Mutiny::feet(page.pose),page.pose==8?12:14);
                return;
            }
            if(aboard()&&egoTalking){
                screen.actorSpeech(talk.pages.current().text,hero.pos,15);
                return;
            }
            const auto& page=talk.pages.current();
            const auto at=speechOrigin(page);
            const int ink=page.voice==Voice::Player?15:location==Location::Lookout?7:replyColor;
            screen.fixedSpeech(page.text,at.x,at.y,ink);
        }
    }
};
}
