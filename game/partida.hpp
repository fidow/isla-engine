#pragma once
#include "game/rooms/costa.hpp"
#include "game/guardado_agua.hpp"
#include "game/partida_inicio.hpp"
#include "game/viajeros.hpp"
#include "game/seguimiento_mono.hpp"
#include <memory>
#include <sstream>
namespace lookout {
// Las partidas previas a @SKY conservan su música y arrancan el primer
// estallido al entrar. La pareja de azar global ya viaja en el registro de duelos.
inline void writePortraitSky(std::ostream& out,const departure::Finale& f){
    const auto& s=f.sky;
    const auto& l=f.lights;
    if(s.mode!=departure::SkyShow::Visible||l.age<0)return;
    out<<" @SKY "<<s.age<<' '<<s.wait<<' '<<s.pause<<' '<<s.pose
       <<' '<<s.green<<' '<<s.left<<' '<<s.delayPending<<' '<<s.at.x<<' '<<s.at.y
       <<' '<<l.age<<' '<<l.pause<<' '<<l.base<<' '<<l.white<<' '<<l.dim;
}
inline bool readPortraitSky(std::istream& in,departure::Finale& f){
    using Sky=departure::SkyShow;
    auto& s=f.sky;
    auto& l=f.lights;
    std::string tag;
    if(!(in>>tag>>s.age>>s.wait>>s.pause>>s.pose>>s.green>>s.left>>s.delayPending
           >>s.at.x>>s.at.y>>l.age>>l.pause>>l.base>>l.white>>l.dim)||tag!="@SKY")return false;
    if(s.at.x<0||s.at.x>320||s.at.y<0||s.at.y>50||s.wait<0||s.wait>Sky::cycle||
       s.pause<-Sky::Clock::normal||s.pause>60||s.age<0||s.age>Sky::duration)return false;
    if(s.pose){
        if(s.pose<7||s.pose>9||s.wait||s.delayPending||s.age==Sky::duration)return false;
    }else if(!s.wait||s.age!=Sky::duration||(!s.delayPending&&s.pause<0))return false;
    constexpr int longest=Sky::Clock::cycles(3)+Sky::Clock::delay(20)+Sky::Clock::delay(60);
    if(l.base<2||l.base>3||l.age<0||l.age>=longest||l.pause<-Sky::Clock::normal||
       l.pause>(l.dim?60:20)||(l.dim&&l.age<Sky::Clock::cycles(4)))return false;
    s.mode=Sky::Visible;
    return true;
}
// Puntos de guardado de exploración. El estado se reconstruye antes de reemplazar la partida activa.
inline std::string saveGame(const Coast& game){
    if((game.location==Location::Lookout&&!game.freeWalk&&!game.openingScene.done())
       ||(game.location==Location::Chapter&&(game.openingSkipped||!game.freeWalk)))
        return saveOpening(game);
    if(game.mutiny.staging()||game.forwardingUse())return {};
    if(game.location==Location::Lookout&&game.lookoutMoving())return {};
    if(game.location==Location::Dock&&game.dockPath.approach.turnTicks)return {};
    if(game.dockPasser.active()||game.housePath.moving()||game.visitAtHouse.active()||game.pirates.active()||game.ratBusy()||game.pourTicks||game.cookTalk.active()||game.reservation.active()||game.highArch.moving||game.mutiny.choosing||game.encounter.busy()||game.landing.gap.selected||game.landing.busy()||game.crossing.busy()||game.supplies.busy()||game.supplies.burning||game.voyage.active()||game.cabin.arrival||game.yard.busy()||game.yard.locked()||(!game.freeWalk&&!game.openingScene.done())||game.location==Location::Tent||game.location==Location::Chapter
       ||game.shop.door.active()||game.voodoo.active()||game.voodoo.locked()||(game.location==Location::House&&game.house.busy())
       ||(game.plunge.active()&&!pier::waterSave(game))||game.meeting.active()||game.prison.active()||game.theft.active()||game.office.active()||game.estateState.active()||game.carla.active()||game.road.active()||game.toll.active()||game.training.active()||game.shop.active()||game.excavation.active()||game.signTicks||game.vendor.active()||game.barTalk.active()||game.talk.active()||!game.talk.pages.empty()||game.pending||!game.hero.path.empty()||game.pole.moving()
       ||game.location==Location::Ship||game.town.busy()||game.service.blocking()||game.food.arrival||(game.food.air&&game.food.place[Kitchen::Fish]==Kitchen::Counter))return {};
    std::ostringstream out;
    auto& m=game.talk.memory;
    out<<"ISLA 23 "<<int(game.location)<<' '
       <<game.hero.pos.x<<' '<<game.hero.pos.y<<' '<<game.hero.facing<<' '
       <<game.guard.facing<<' '<<game.doorOpen<<' '<<game.chapterShown<<' '
       <<game.purse.balance<<' '<<m.met<<' '<<m.realName<<' '<<m.alias<<' '
       <<m.occupation<<' '<<m.busy<<' '<<m.visitors<<' '<<m.blind<<' '
       <<m.identityAsked<<' '<<m.governorAsked;
    for(bool spent:game.purse.spentFlags)out<<' '<<spent;
    out<<' '<<m.legacySeed<<' '<<game.circusDiscovered<<' '
       <<(game.pole.phase==shore::Pole::Phase::Perched);
    const auto& town=game.town;
    out<<' '<<town.shipSeen<<' '<<town.shopOpen<<' '<<town.checkedClock<<' '<<town.clockVisits<<' '<<town.seed;
    for(int exit:town.exits)out<<' '<<exit;
    out<<' '<<game.stew.encode()<<' '<<game.supplies.encode();
    if(game.mutiny.flags)out<<':'<<std::bitset<7>(game.mutiny.flags);
    if(game.location==Location::Deck&&game.mutiny.restState())
        out<<'~'<<std::bitset<10>(game.mutiny.restState());
    auto& cabin=game.cabin;
    out<<' '<<cabin.drawer<<' '<<cabin.book<<' '<<cabin.bookmark<<' '<<cabin.pen<<' '<<cabin.ink<<' '<<cabin.chest<<' '<<cabin.door;
    game.yard.write(out,game.purse);
    game.shop.write(out);
    const auto& v=game.voodoo;
    const auto& h=game.house;
    out<<' '<<v.chicken<<' '<<v.identified<<' '<<v.inside<<' '<<v.met<<' '<<v.introduced
       <<' '<<v.askedPrice<<' '<<v.askedPalm<<' '<<v.refused<<' '<<v.curious<<' '<<v.vision;
    if(v.visited&&(!v.met||game.location==Location::Fortune))
        out<<'/'<<(game.location==Location::Fortune?v.poseAge:-1);
    // El bit bajo conserva el antiguo indicador de regreso por cable.
    out<<' '<<game.pole.far<<' '<<(game.pole.returned+2*game.pole.climbedFar)<<' '<<game.pole.doorOpen
       <<' '<<h.met<<' '<<h.bobbin<<' '<<h.named<<' '<<h.insulted<<' '<<h.tattoo<<' '<<h.sign
       <<' '<<h.fled<<' '<<h.seen<<' '<<h.recruited<<' '<<(game.location==Location::House&&h.phase==hook::House::Phase::Bird);
    game.prison.mugs.write(out);
    out<<' '<<game.prison.pact;
    if(game.prison.askedSheriff)out<<(game.prison.introducedBySheriff?":1":":2");
    out<<' '<<game.carla.recruited<<' '<<game.hideoutSeen;
    out<<' '<<game.plunge.hasLetter<<' '<<game.meeting.excuse;
    const auto& cell=game.prison;
    out<<' '<<game.shop.mintUnlocked<<' '<<game.shop.mintBought<<' '<<cell.fresh<<' '<<cell.met
       <<' '<<cell.named<<' '<<cell.asked<<' '<<cell.ate<<' '<<cell.exchanged<<' '<<cell.file<<' '<<cell.idol;
    if(cell.explainedCrime)out<<" @OTIS "<<cell.explainedFlowers<<' '<<cell.explainedPlot;
    if(cell.toldEverything)out<<":1";
    const auto& yard=game.estateState;
    out<<' '<<yard.raided<<' '<<yard.vaseGone<<' '<<yard.asleep<<' '<<yard.open<<' '<<yard.vase<<' '<<yard.study<<' '<<yard.upstairs
       <<' '<<yard.seasoned<<' '<<yard.fishSeasoned;
    if(game.location==Location::Mansion&&!yard.asleep)yard.writeDogs(out);
    const auto& c=game.carla;
    out<<' '<<c.met<<' '<<c.warned<<' '<<c.inside<<' '<<c.attempts<<' '<<c.battle.seed;
    const auto& seller=game.vendor;
    out<<' '<<seller.met<<' '<<seller.offered<<' '<<seller.owns<<' '<<seller.read<<' '<<seller.askedFile;
    out<<' '<<game.show.heard<<' '<<game.show.agreed<<' '<<game.show.paid;
    auto& forest=game.forest;
    out<<' '<<forest.ravineOpen<<' '<<forest.eastBank<<' '<<forest.petal<<' '<<forest.rootSeen<<' '<<forest.explored;
    const auto& t=game.toll;
    const auto& g=game.training;
    g.record.write(out);
    if(game.scriptPhase>=0)out<<'/'<<game.scriptPhase;
    out<<' '<<t.paid<<' '<<t.greeted<<' '<<t.heardDog<<' '<<t.guessed<<' '<<t.asked<<' '<<t.attempts;
    out<<' '<<g.knocked<<' '<<g.challenged<<' '<<g.persuaded<<' '<<g.paid<<' '<<g.trained<<' '<<g.topics;
    duel::writeRoad(out,game.road,game.location==Location::Island);
    out<<' '<<game.shop.open;
    for(auto item:{game.shop.spade,game.shop.blade})out<<' '<<item.held<<' '<<item.paid<<' '<<item.quoted;
    out<<' '<<game.excavation.complete;
    game.barTalk.memory.write(out);
    const auto& food=game.food;
    for(int item:food.place)out<<' '<<item;
    for(bool cooked:food.cooked)out<<' '<<cooked;
    const auto& service=game.service;
    out<<' '<<food.outside<<' '<<food.jumps<<' '<<(service.delay?service.delay:service.shortWait)<<' '<<service.table
       <<' '<<service.elapsed<<' '<<service.open;
    if(game.location==Location::Bar)town.writeBar(out);
    if(game.location==Location::Kitchen&&food.bubbleDelay)out<<" @BUBBLE "<<food.bubbleDelay;
    if(service.elapsed&&!service.legacyWalk){
        out<<" @WALK28";
        if(!service.priorRoute)out<<" @TABLE28";
    }
    if(service.shortWait){
        if(service.delay)out<<" @WAIT212 "<<service.shortWait;
        else out<<" @RECHECK";
    }
    if(service.restarting)out<<" @POLL211";
    if(service.waiting)out<<" @CURTAIN";
    if(service.departure.x)out<<" @DETOUR "<<service.departure.x<<' '<<service.departure.y<<' '<<int(service.heading);
    if(cell.offeredMug&&!cell.mugs.otisFree)out<<" OFFERED";
    if(game.location==Location::Jail&&cell.repelled&&!cell.mugs.ratFree)out<<" SPRAY";
    if(game.encounter.met&&game.meeting.excuse<0)out<<" ALLEY";
    if(!game.onIsland()&&(game.churchOpen||game.churchVisited)){
        if(game.churchVisited&&game.location!=Location::EarlyChurch)
            out<<(game.churchOpen?" CHURCH_OPEN":" CHURCH_SHUT");
        else out<<" CHURCH";
    }
    if(game.heardAbduction&&!game.plunge.hasLetter)out<<" NEWS";
    if(game.reservation.memory&&!game.onIsland())out<<" RESERVE "<<game.reservation.memory;
    if(game.cookTalk.memory&&!game.onIsland())out<<" KITCHEN "<<game.cookTalk.memory;
    // Incluso salir sin preguntar nada consume sorteos durante el menú de LS 216.
    if(!game.onIsland()&&(game.pirates.visited||game.pirates.memory||game.pirates.minutes||game.town.ratCount))
        out<<" GANG "<<game.pirates.memory<<' '<<game.pirates.minutes<<' '<<game.town.ratCount;
    if(!game.onIsland()&&food.gullSeen&&!food.jumps&&food.place[Kitchen::Fish]==Kitchen::Counter)out<<" GULL";
    if(!game.onIsland()&&food.spicy)out<<" SPICE";
    if(!game.onIsland()&&game.location!=Location::Shipyard&&game.shipyardDiscovered&&!game.yard.met)out<<" YARD";
    if(!game.onIsland()&&yard.topping)out<<" TOPPING "<<yard.topping;
    if((game.location==Location::Street||game.location==Location::HighStreet)&&game.town.traffic.started()){
        out<<" TRAFFIC";
        game.town.traffic.write(out);
    }
    if(game.onIsland()){
        auto& m=game.landing.visit;
        out<<' '<<game.landing.banana;
        game.writeTownOrder(out);
        if(game.islandList&&!weddingRoom(game.location))out<<" @ISLANDLIST "<<game.islandOffset();
        game.writeLuggage(out);
        game.writeIslandOrder(out);
        out<<" MONO "<<m.extra<<' '<<m.fed<<' '<<m.entrance.x<<' '<<m.entrance.y
           <<' '<<m.variant<<' '<<m.ape.pos.x<<' '<<m.ape.pos.y<<' '<<m.tiny.pos.x<<' '<<m.tiny.pos.y;
        auto& gap=game.landing.gap;
        if(game.location==Location::Jungle&&m.fed<5&&!m.following&&!m.returning&&(m.pause||!m.tiny.path.empty()||m.tiny.facing!=Right)){
            out<<" ROAM "<<m.pause<<' '<<int(m.tiny.facing)<<' '<<m.tiny.path.size();
            for(auto p:m.tiny.path)out<<' '<<p.x<<' '<<p.y;
            if(m.tinyElapsed>=0&&!m.tiny.path.empty())
                out<<" TINYWALK "<<m.tinyStart.x<<' '<<m.tinyStart.y<<' '<<int(m.tinyFacing)<<' '<<m.tinyElapsed;
        }
        if(m.delivered)out<<" GIVEN "<<m.delivered;
        if(m.following&&m.fed<5)out<<" FOLLOW 1";
        if(game.location==Location::Grove){
            bool chasing=m.motion==m.Follow&&m.followTick>=0;
            out<<" TREE "<<int(m.motion)<<' '<<(m.motion==m.Climb?m.frame:0)<<' '<<m.pause
               <<' '<<int(m.ape.facing)<<' '<<m.ape.pose<<' '<<m.ape.tick<<' '<<(chasing?0:m.ape.path.size());
            if(!chasing)for(auto p:m.ape.path)out<<' '<<p.x<<' '<<p.y;
            if(m.turnAfterRefusal)out<<" TURN8 "<<m.turnAfterRefusal<<' '<<int(m.desired);
            if(!chasing&&m.apeElapsed>=0&&!m.ape.path.empty())
                out<<" APEWALK "<<m.apeStart.x<<' '<<m.apeStart.y<<' '<<int(m.apeFacing)<<' '<<m.apeElapsed;
        }
        if(game.location==Location::Plaza&&m.fed==5&&!game.landing.atlas.gate.latched){
            const auto& gate=game.landing.atlas.gate;
            out<<" COMPANION "<<gate.arrival<<' '<<gate.ape.pos.x<<' '<<gate.ape.pos.y;
        }
        out<<" GAP "<<gap.held<<' '<<gap.first<<' '<<gap.second<<' '<<gap.oars<<' '<<gap.equipped
           <<' '<<gap.rowing<<' '<<gap.entrance.x<<' '<<gap.entrance.y
           <<' '<<(int(gap.visited)+2*int(gap.mode4));
        auto& atlas=game.landing.atlas;
        out<<" ATLAS "<<int(atlas.dock)<<' '<<atlas.sector<<' '<<int(atlas.monkeyRoom)<<' '<<atlas.notes;
        if(mapRegion(game.location)&&atlas.lateCaption)out<<" AFTER24";
        // A bordo, LS 200 puede haber perdido el acceso a la caja 7 sin que
        // cambie la posición. Recuperar solo el punto reanudaría su paseo.
        if(game.location==Location::Jungle&&gap.rowing&&m.fed<5&&m.tinyWalk.trail.destination==16)
            out<<" TINYSEA";
        if(m.earlyFollow&&((game.location==Location::Grove&&m.motion==m.Follow)||m.returning))
            out<<" FIRST43";
        if(game.location==Location::Grove&&m.motion==m.Follow)
            departure::writeFollower(out,m.ape,m.apeWalk,m.followTick);
        else if(game.location==Location::Plaza&&m.fed==5&&!atlas.gate.latched&&!atlas.gate.arrival)
            departure::writeFollower(out,atlas.gate.ape,atlas.gate.apeWalk,atlas.gate.followTick);
        else if(atlas.hasMonkey(game.location,gap)&&(m.fed==5||m.following||m.returning)){
            if(m.returning){
                const auto& r=*m.returning;
                out<<" LS202 "<<r.resume<<' '<<r.wait<<' '<<r.origin.x<<' '<<r.origin.y;
            }
            departure::writeFollower(out,m.tiny,m.tinyWalk,m.followTick);
        }
        if(game.location==Location::EastBeach&&atlas.emptyBottle)out<<" BOTTLE";
        const auto& sky=atlas.sky;
        if(sky.random!=ScriptRandom{}){
            bool active=sky.previous==game.location&&sky.limits(game.location).has_value();
            out<<" BIRDS "<<sky.random.first<<' '<<sky.random.second<<' '<<active;
            if(active){
                out<<' '<<sky.clock;
                for(const auto& bird:sky.birds){
                    auto goal=bird.path.empty()?bird.pos:bird.path.front();
                    out<<' '<<bird.pos.x<<' '<<bird.pos.y<<' '<<int(bird.facing)<<' '<<goal.x<<' '<<goal.y;
                }
                if(!sky.birds[0].path.empty()&&!sky.birds[1].path.empty()){
                    out<<" WINGS";
                    for(const auto& move:sky.flight)out<<' '<<move.leg.from.x<<' '<<move.leg.from.y<<' '<<move.elapsed;
                }
            }
        }
        const auto& flight=atlas.vultures;
        if(flight.wait||flight.stage){
            out<<(flight.legacy?" VULTURES ":" VULTURES2 ")<<flight.stage<<' '<<flight.wait<<' '<<flight.elapsed<<' '<<flight.flyby;
            for(auto p:flight.centers)out<<' '<<p.x<<' '<<p.y;
            out<<' '<<flight.lastHero.x<<' '<<flight.lastHero.y;
        }
        out<<" RIVER "<<atlas.water.flowing<<' '<<atlas.water.identified<<' '<<atlas.water.talks;
        if(atlas.water.noticedSun)out<<" SUN";
        if(atlas.powder||atlas.cannonball||atlas.water.primed)
            out<<" POWDER "<<atlas.powder<<' '<<atlas.cannonball<<' '<<atlas.water.primed;
        if(atlas.optic!=departure::Atlas::Absent)out<<" OPTIC "<<int(atlas.optic);
        if(atlas.art.last)out<<" ART "<<atlas.art.angle<<' '<<atlas.art.last;
        out<<" PEAK "<<atlas.peak.broken;
        const auto& shot=atlas.shot;
        if(shot.used||shot.placed||shot.rock!=123)
            out<<" SHOT "<<shot.used<<' '<<shot.placed<<' '<<shot.rock;
        const auto& guest=atlas.visitor;
        if(atlas.fortSeen)out<<" FORTSEEN";
        if(guest.plazaSeen||guest.nearHead)out<<" PLAZAGUEST "<<guest.plazaSeen<<' '<<guest.nearHead;
        if(guest.beachSeen)out<<" SHOREVISIT";
        if(guest.fortReady)out<<" FORTVISIT "<<guest.talk.fortMet<<' '<<guest.fortDone;
        if(guest.summitSeen||guest.pondSeen||guest.delay>=0||guest.talk.sanctuary||guest.talk.encounters||guest.talk.memory){
            out<<" VISITOR "<<guest.summitSeen<<' '<<guest.pondSeen<<' '<<guest.talk.encounters
               <<' '<<guest.talk.memory<<' '<<guest.talk.sanctuary<<' '<<guest.delay;
            if(guest.phase==departure::HermanVisit::Remain)out<<" WAITING "<<guest.pos.x<<' '<<guest.pos.y;
        }
        if(guest.departing())
            out<<" WALK94 "<<guest.retreatStart.x<<' '<<guest.retreatStart.y<<' '
               <<int(guest.retreatFace)<<' '<<guest.retreatTicks;
        auto& tribe=atlas.tribe;
        out<<" VILLAGE "<<tribe.picked<<' '<<tribe.west<<' '<<tribe.encounters<<' '<<tribe.replies
           <<' '<<tribe.skull<<' '<<tribe.hole<<' '<<tribe.picker<<' '<<tribe.escaped
           <<" GIFT "<<tribe.idol<<' '<<tribe.accepted<<(tribe.hutClosed?" CLOSED":"")
           <<" HUTS "<<tribe.inspected.to_ulong();
        if(game.location==Location::Village&&tribe.reinforced()&&tribe.doorTicks)
            out<<" DOORCLOCK "<<tribe.doorTicks;
        if(game.location==Location::Village&&tribe.herman()&&tribe.ambientTicks>0)
            out<<" VILLAGEVOICE "<<tribe.ambientLine<<' '<<tribe.ambientTicks;
        out<<" FAVOR "<<tribe.favor.facts;
        if(game.location==Location::Village&&tribe.hostsPresent()&&tribe.gesturing>=0)
            out<<" GESTURE "<<tribe.gesturing<<' '<<tribe.gestureTicks;
        out<<" PLAZA "<<atlas.gate.latched<<' '<<atlas.gate.held<<' '<<atlas.gate.signedArt;
        if(atlas.gate.latched&&atlas.gate.swingTick)out<<" SWING "<<atlas.gate.swingTick;
        if(atlas.gate.pinchos.first)out<<" PINCHOS "<<atlas.gate.pinchos.first;
        out<<" HEAD "<<tribe.key<<' '<<atlas.gate.opened<<' '<<atlas.gate.mushrooms;
        auto& caves=atlas.caves;
        if(tribe.keyReturned)out<<" KEYGIFT";
        if(tribe.visitedHall&&!atlas.gate.mushrooms)out<<" HALL";
        out<<" MAZE "<<tribe.guide<<' '<<caves.equipped<<' ';
        if(caves.legacySeed)out<<*caves.legacySeed;
        else out<<"RNG "<<caves.random.first<<' '<<caves.random.second;
        out<<' '<<caves.left<<' '<<caves.right
           <<' '<<caves.side<<' '<<caves.entry<<' '<<caves.target<<' '<<caves.progress;
        if(caves.left&&caves.right&&caves.changed29())out<<" ZONE29 "<<!caves.map.areas.at(29).blocked();
        if(caves.returnEdge)out<<" EDGE "<<caves.returnEdge;
        if(caves.explained||caves.hintDelay||caves.watchHall||caves.emptySearchSeen)
            out<<" NAVIGATOR "<<caves.explained<<' '<<caves.hintDelay<<' '<<caves.watchHall<<' '<<caves.emptySearchSeen;
        if(caves.probeTicks||caves.probeFacing!=Front)
            out<<" PROBE "<<caves.probeTicks<<' '<<int(caves.probeFacing);
        if(caves.probeTicks&&!caves.probeMarks.empty()){
            // Sólo persisten el estado actual y los cambios aún pendientes.
            auto first=caves.probeMarks.begin(),last=caves.probeMarks.end();
            while(first+1!=last&&(first+1)->at<=caves.probeAge)++first;
            while(last!=first&&(last-1)->at-caves.probeAge>=caves.probeTicks)--last;
            out<<" TRIALS "<<(last-first);
            for(auto mark=first;mark!=last;++mark)
                out<<' '<<std::max(0,mark->at-caves.probeAge)<<' '<<mark->random.first
                   <<' '<<mark->random.second<<' '<<mark->legacy<<' '<<int(mark->facing);
        }
        auto& retry=caves.retry;
        if(retry.at>caves.probeAge&&retry.at-caves.probeAge<caves.probeTicks)
            out<<" RETRY "<<retry.at-caves.probeAge<<' '<<retry.doors<<' '<<retry.passages<<' '<<retry.afterChange;
        if(caves.bearingTicks||caves.bearingFacing!=Front)
            out<<" BEARING "<<caves.bearingTicks<<' '<<caves.readingExit<<' '<<int(caves.bearingFacing);
        if(caves.bearingFixed)out<<" FIXEDBEARING";
        if(caves.turn.first||caves.turn.action)
            out<<" HEADTURN "<<caves.turn.first<<' '<<caves.turn.action<<' '<<caves.turn.wait<<' '<<caves.turn.waitingActor;
        if(caves.reactions)out<<" DETAILS "<<caves.reactions<<' '<<caves.lastDetail;
        auto& nav=atlas.navigatorTalk;
        out<<" COLLAR "<<nav.memory<<' '<<nav.pleas<<' '<<nav.threats<<' '<<nav.worn;
        if(nav.collarExplained)out<<" RETURNEDCOLLAR";
        out<<" GHOST "<<atlas.ghosts.caught<<' '<<atlas.ghosts.open;
        out<<" CARGO "<<atlas.cargo.feather<<' '<<atlas.cargo.tickles<<' '<<atlas.cargo.jug;
        if(game.location==Location::Bunks&&atlas.cargo.tickles<2)
            out<<" BUNKCLOCK "<<int(atlas.cargo.bunkPhase)<<' '<<atlas.cargo.bunkTicks;
        auto& magnet=atlas.magnet;
        out<<" MAGNET "<<magnet.key<<' '<<magnet.unlocked<<' '<<magnet.hatch<<' '<<magnet.fed<<' '<<magnet.grease;
        auto& deck=atlas.ghosts;
        out<<" BRIG "<<deck.squeaked<<' '<<deck.oiled<<' '<<deck.rightOpen<<' '<<magnet.tools<<' '<<atlas.cargo.crate<<' '<<atlas.cargo.root;
        out<<" ROOT "<<atlas.home.bottle<<' '<<atlas.home.learned;
        if(game.landing.bunch!=departure::Landing::Bunch::OnPalm)
            out<<" FRUIT "<<int(game.landing.bunch);
        if(atlas.home.withHerman)out<<" HERMAN";
        if(weddingRoom(game.location)){
            auto& w=atlas.wedding;
            out<<" WEDDING "<<w.pierClear<<' '<<w.streetClear<<' '<<w.door<<' '<<w.revealed;
            auto& f=w.finale;
            if(f.active())out<<" FINALE "<<int(f.stage)<<' '<<f.used<<' '<<f.beer<<' '<<(f.stage==departure::Finale::Ready?f.tick:0);
            if(f.stage==departure::Finale::Ready){
                out<<" @SITE "<<f.site<<' '<<f.initialYard<<' '<<f.seed;
                if(f.coinsTaken)out<<" @COINS";
            }
            if(f.stage==departure::Finale::Offer||f.stage==departure::Finale::Lesson){
                out<<" @CUE "<<std::max(0,f.musicTick);
                writePortraitSky(out,f);
            }
        }
    }
    if(game.location==Location::Dock&&game.plunge.theme.tick>=0)
        out<<" PIER "<<(game.plunge.theme.tick<pier::PierMusic::loopAt?117:118)
           <<" @CUE "<<game.plunge.theme.tick;
    if(game.location==Location::Dock&&game.dockCamera.contains(game.hero.pos.x))
        out<<" DOCK "<<game.dockCamera.entry;
    game.shop.writeBrowse(out,game.location==Location::Store);
    if(game.location==Location::Store&&!game.shop.away&&game.shop.afterBell)out<<" @AFTERBELL";
    if(game.shop.visitSeed!=store::Shop::initialSeed)out<<" @SHOP "<<game.shop.visitSeed;
    if(game.shop.errand)out<<" @ERRAND";
    if(game.shop.askedFile||game.shop.askedSpray)
        out<<" @STORETOPICS "<<(2*int(game.shop.askedFile)+int(game.shop.askedSpray));
    if(game.shop.caughtLeaving){
        out<<" @CAUGHT";
        if(game.shop.interceptions)out<<':'<<game.shop.interceptions;
    }
    if(game.housePath.discovered&&!game.carla.met)out<<" @HOUSE";
    if(game.visitAtHouse.heard)out<<" @VISIT";
    if(yard.yardVisited&&!yard.asleep&&game.location!=Location::Mansion)out<<" @DOGS";
    if(game.location==Location::Bridge&&!t.paid)out<<" @TROLL "<<t.idle<<' '<<t.shout;
    if(game.location==Location::Fortune&&v.musicDelay!=fortune::Shop::cameraWait+fortune::Shop::themeWait)
        out<<" @VOODOO "<<v.musicDelay;
    if(game.location==Location::House&&h.animation.remaining)
        out<<" @HOOK "<<h.animation.image<<' '<<h.animation.remaining<<' '<<h.animation.birdWait;
    if(game.location==Location::Street&&v.streetClose)out<<" @VUDUEXIT "<<v.streetClose;
    if(game.training.doorOpen)out<<" @GYMDOOR";
    if(game.location==Location::EarlyChurch){
        auto& lights=game.landing.atlas.wedding.lights;
        out<<" @CANDLES "<<lights.flames<<' '<<lights.wait;
    }
    if(game.location==Location::Jail)cell.writeLights(out);
    if(game.location==Location::Clearing)game.flags.write(out);
    if(woods::contains(int(game.location)))game.fireflies.write(out);
    if(game.location==Location::Clearing&&
       (game.hero.pos.x==228||game.screen.camera!=game.clearingCamera))
        out<<" @CLEARING "<<game.screen.camera<<' '<<game.clearingCamera;
    if(game.followsHero()||(game.location==Location::Bar&&game.screen.camera!=game.barCameraGoal()))
        out<<" @FOLLOW "<<game.screen.camera<<' '<<int(game.followCamera.tracking)<<' '<<game.followCamera.wait;
    if(game.followsHero()&&game.followCamera.moved)out<<" @SLIDE";
    if(game.location==Location::Dock){
        const auto& path=game.dockPath.trail;
        int usual=nearest(dock::scene.map,game.hero.pos).area;
        if(path.current>=0&&path.destination>=0&&(path.current!=usual||path.destination!=usual))
            out<<" @DOCKAREA "<<path.current<<' '<<path.destination;
    }
    if(!game.onIsland())game.writeTownOrder(out);
    if(game.townList&&!game.onIsland()&&!departure::onShip(game.location))out<<" @MELEELIST "<<game.townOffset();
    if(game.initialHead&&Coast::townHeadRoom(game.location))out<<" @HEAD1";
    game.writeCargo(out);
    // LS 209 solo avanza en la calle baja. Al volver en la boda, LF 35
    // conserva los dibujos que se dejaron encendidos en la primera parte.
    unsigned windows=0;
    for(int i=0;i<10;++i)if(town.lights[i])windows|=1u<<i;
    if(windows||town.lightsWait!=300)out<<" @WINDOWS "<<windows<<' '<<town.lightsWait;
    if(game.location==Location::Shore&&game.cablePalette.colorTime)
        out<<" @CYCLE "<<game.cablePalette.colorTime;
    if((game.location==Location::Maze||game.location==Location::HellHall)&&
       game.landing.lights.previous==game.location){
        auto& lights=game.landing.lights;
        out<<" @CYCLE "<<lights.cursor<<' '<<lights.phase<<' '<<lights.slow<<' '<<lights.fast;
    }
    if(game.location==Location::Maze||game.location==Location::HellHall||game.location==Location::Cliff){
        auto& guide=game.landing.atlas.caves;
        if(guide.equipped&&guide.headFacing==game.hero.facing&&
           guide.headPose==guide.guidePose(game.location,game.hero)){
            out<<" @GUIDE "<<guide.headTick;
            if(guide.spoke)out<<":5";
        }
    }
    if(game.plunge.active())pier::writeWater(out,game);
    game.trail.write(out);
    out<<'\n';
    return out.str();
}
inline std::unique_ptr<Coast> loadGame(const std::string& data){
    if(data.empty()||data.size()>4095)return {};
    std::istringstream in(data);
    auto game=std::make_unique<Coast>();
    auto& m=game->talk.memory;
    std::string magic;
    int version,room,face,guard;
    Point pos;
    if(!(in>>magic>>version>>room))return {};
    in>>std::ws;
    if(magic=="ISLA"&&version==23&&in.peek()=='@'){
        if(!readOpening(in,room,*game))return {};
        return game;
    }
    if(!(in>>pos.x>>pos.y>>face>>guard
         >>game->doorOpen>>game->chapterShown>>game->purse.balance
         >>m.met>>m.realName>>m.alias>>m.occupation>>m.busy>>m.visitors>>m.blind
         >>m.identityAsked>>m.governorAsked))return {};
    if(magic!="ISLA"||(version<1||version>23)||room==51||!findRoom(room)||face<0||face>3||guard<0||guard>3)return {};
    if(version==1&&room!=33&&room!=38)return {};
    if(game->purse.balance<0||game->purse.balance>32767)return {};
    for(auto& spent:game->purse.spentFlags)if(!(in>>spent))return {};
    unsigned seed;
    if(!(in>>seed)||!seed||seed>=2147483647u)return {};
    bool perched=false;
    if(version>=2&&!(in>>game->circusDiscovered>>perched))return {};
    if(version<3&&(room==28||room==35||room==41))return {};
    if(version>=3){
        auto& town=game->town;
        long long townSeed;
        if(!(in>>town.shipSeen>>town.shopOpen>>town.checkedClock>>town.clockVisits>>townSeed)
            ||town.clockVisits<0||town.clockVisits>2||townSeed<0||townSeed>4294967295LL
            ||(town.checkedClock&&room!=35))return {};
        town.seed=unsigned(townSeed);
        for(int& dest:town.exits)if(!(in>>dest)||dest<0||dest>3)return {};
        if(town.exits!=std::array<int,4>{}){
            int mask=0;
            for(int i=0;i<4;++i){
                if(i&&town.exits[i]==i)return {};
                mask|=1<<town.exits[i];
            }
            if(mask!=15)return {};
        }
    }
    auto& h=game->house;
    auto& v=game->voodoo;
    auto& pole=game->pole;
    const bool onIsland=islandLocation(Location(room));
    const bool aboard=onIsland||departure::onShip(Location(room));
    unsigned ingredients=0;
    if(version>=23&&!(in>>ingredients))return {};
    if(version>=22){
        std::string bits;
        if(!(in>>bits))return {};
        if(auto pos=bits.find('~');pos!=bits.npos){
            auto rest=bits.substr(pos+1);
            if(Location(room)!=Location::Deck||rest.size()!=10||rest.find_first_not_of("01")!=rest.npos)return {};
            if(!game->mutiny.resumeRest(unsigned(std::bitset<10>(rest).to_ulong())))return {};
            bits.resize(pos);
        }
        if(auto pos=bits.find(':');pos!=bits.npos){
            auto topics=bits.substr(pos+1);
            if(!aboard||topics.size()!=7||topics.find_first_not_of("01")!=topics.npos)return {};
            game->mutiny.flags=unsigned(std::bitset<7>(topics).to_ulong());
            if(!game->mutiny.flags)return {};
            bits.resize(pos);
        }
        if(!game->supplies.decode(bits,aboard))return {};
    }else if(aboard&&room!=7&&room!=19)return {};
    auto& cabin=game->cabin;
    if(version>=21){
        if(!(in>>cabin.drawer>>cabin.book>>cabin.bookmark>>cabin.pen>>cabin.ink>>cabin.chest>>cabin.door)
           ||(cabin.bookmark&&!cabin.book)||(cabin.ink&&!cabin.pen)
           ||(!aboard&&(cabin.drawer||cabin.book||cabin.pen||cabin.chest||cabin.door)))return {};
    }else if(aboard)return {};
    if(version>=20&&!game->yard.read(in,game->purse))return {};
    if(version>=19&&!game->shop.read(in))return {};
    if(game->yard.pitches&&!game->shop.hasCredit())return {};
    game->shop.redeemed=game->yard.bought();
    if(room==30)game->shop.enter([&](int n){return game->town.random(n);});
    if(version>=18){
        bool bird;
        if(!(in>>v.chicken>>v.identified>>v.inside>>v.met>>v.introduced>>v.askedPrice>>v.askedPalm
           >>v.refused>>v.curious>>v.vision))return {};
        if(in.peek()=='/'){
            in.get();
            if(version<23||!(in>>v.poseAge)||v.poseAge< -1||v.poseAge>=2*fortune::Shop::poseTime
               ||(room!=int(Location::Fortune)&&v.poseAge!=-1))return {};
            v.visited=true;
            v.lady.pose=v.poseAge<fortune::Shop::poseTime?9:8;
        }
        int cable=0;
        if(!(in>>pole.far>>cable>>pole.doorOpen
           >>h.met>>h.bobbin>>h.named>>h.insulted>>h.tattoo>>h.sign>>h.fled>>h.seen>>h.recruited>>bird))return {};
        if(cable<0||cable>3)return {};
        pole.returned=cable&1;
        pole.climbedFar=cable&2;
        if(pole.climbedFar&&(pole.far?!perched:!pole.returned))return {};
        if(v.vision<0||v.vision>2||(v.vision&&!v.met)||(v.askedPrice&&!v.chicken)
           ||(v.refused&&!v.askedPalm)||(v.curious&&!v.introduced))return {};
        if((pole.far&&room!=48&&room!=37)||(!v.chicken&&(pole.far||pole.returned||h.met))
           ||(bird&&(room!=37||!h.seen))||(h.recruited&&(!h.met||!h.seen||!h.named||!h.tattoo)))return {};
        if(room==37){
            if(!pole.far||!h.met||h.recruited)return {};
            h.phase=bird?hook::House::Phase::Bird:hook::House::Phase::Door;
            h.host.pos=bird?Point{137,139}:Point{201,129};
            h.birdDoor.pos.y=bird?76:100;
        }
    }else if(room==29||room==37)return {};
    if(version>=17&&(!game->prison.mugs.read(in)||!(in>>game->prison.pact)||game->prison.pact<0||game->prison.pact>2))return {};
    if(version>=23&&in.peek()==':'){
        in.get();
        int topic=in.get();
        if((topic!='1'&&topic!='2')||in.peek()!=' ')return {};
        game->prison.introducedBySheriff=topic=='1';
        game->prison.askedSheriff=true;
    }
    if(version>=16&&!(in>>game->carla.recruited>>game->hideoutSeen))return {};
    if(version>=15&&!(in>>game->plunge.hasLetter))return {};
    auto& meeting=game->meeting;
    if(version>=14&&(!(in>>meeting.excuse)||meeting.excuse< -1||meeting.excuse>4))return {};
    auto& cell=game->prison;
    if(!game->plunge.hasLetter){
        if(h.recruited||h.fled||h.seen||room==37||cell.pact||cell.mugs.warned||cell.mugs.otisFree||cell.mugs.ratFree)return {};
        for(int id=373;id<=377;++id)if(cell.mugs.state(id)!=grog::State::Bar)return {};
    }
    if(version>=13){
        if(!(in>>game->shop.mintUnlocked>>game->shop.mintBought>>cell.fresh>>cell.met
            >>cell.named>>cell.asked>>cell.ate>>cell.exchanged>>cell.file>>cell.idol))return {};
        if((game->shop.mintBought&&!game->shop.mintUnlocked)||(cell.fresh&&!game->shop.mintBought)
           ||cell.met!=cell.fresh||((cell.named||cell.asked||cell.askedSheriff||cell.ate||cell.exchanged)&&!cell.met)
           ||((cell.idol||cell.file)&&!cell.exchanged)||(cell.idol&&cell.file))return {};
        in>>std::ws;
        if(in.peek()=='@'){
            std::string topic;
            if(!cell.named||!(in>>topic>>cell.explainedFlowers>>cell.explainedPlot)||topic!="@OTIS")return {};
            cell.explainedCrime=true;
            if(in.peek()==':'){
                in.get();
                if(in.get()!='1'||in.peek()!=' '||!cell.ate||!cell.explainedFlowers||!cell.explainedPlot)return {};
                cell.toldEverything=true;
            }
        }
    }else if(room==31)return {};
    auto& yard=game->estateState;
    if(version>=12&&!(in>>yard.raided>>yard.vaseGone))return {};
    if(cell.exchanged&&!yard.raided)return {};
    if(!aboard&&!cell.idol&&meeting.excuse!=-1)return {};
    if(version>=11){
        if(!(in>>yard.asleep>>yard.open>>yard.vase>>yard.study>>yard.upstairs
             >>yard.seasoned>>yard.fishSeasoned))return {};
        if(in.peek()=='/'&&(version<23||room!=36||yard.asleep||!yard.readDogs(in)))return {};
        if((yard.vaseGone&&(!yard.asleep||yard.vase))||(yard.raided&&(!yard.asleep||yard.study||yard.upstairs)))return {};
        if(!yard.asleep&&(yard.open||yard.vase||yard.study||yard.upstairs||room==53))return {};
    }else if(room==36||room==53)return {};
    auto& c=game->carla;
    if(version>=10){
        long long rng;
        if(!(in>>c.met>>c.warned>>c.inside>>c.attempts>>rng)||rng<0||rng>4294967295LL
           ||c.attempts<0||c.attempts>4||(c.inside&&room!=61)||(!c.met&&(c.inside||c.attempts||c.warned)))return {};
        c.battle.seed=unsigned(rng);
    }
    if(version>=5){
        auto& seller=game->vendor;
        if(!(in>>seller.met>>seller.offered>>seller.owns>>seller.read>>seller.askedFile)
          ||(seller.offered&&!seller.met)||(seller.owns&&!seller.offered)||(seller.read&&!seller.owns))return {};
        auto& show=game->show;
        if(!(in>>show.heard>>show.agreed>>show.paid)||(show.agreed&&!show.heard)||(show.paid&&!show.agreed))return {};
    }
    auto& forest=game->forest;
    if(version>=6&&!(in>>forest.ravineOpen>>forest.eastBank>>forest.petal>>forest.rootSeen>>forest.explored))return {};
    if(version>=8){
        auto& t=game->toll;
        auto& g=game->training;
        if(version>=9&&!g.record.read(in))return {};
        if(version>=9&&in.peek()=='/'){
            in.get();
            if(!(in>>game->scriptPhase)||game->scriptPhase<0||game->scriptPhase>=ScriptClock::cycles(1))return {};
        }
        if(!(in>>t.paid>>t.greeted>>t.heardDog>>t.guessed>>t.asked>>t.attempts
              >>g.knocked>>g.challenged>>g.persuaded>>g.paid>>g.trained>>g.topics)
            ||t.asked<0||t.asked>31||t.attempts<0||t.attempts>10||g.topics<0||g.topics>31
            ||(g.trained&&!g.paid)||(g.paid&&!g.persuaded)||(g.persuaded&&!g.challenged)
            ||(g.challenged&&!g.knocked)||((room==43||room==60||g.knocked)&&!t.paid))return {};
        if(version==8&&g.trained)g.record.known.lesson();
        if(!duel::readRoad(in,game->road,room==85,g.trained))return {};
    }else if(room==43||room==60||room==57)return {};
    if(version>=7){
        auto& store=game->shop;
        if(!(in>>store.open))return {};
        for(auto item:{&store.spade,&store.blade}){
            if(!(in>>item->held>>item->paid>>item->quoted)||(!aboard&&item->paid&&!item->held))return {};
        }
        if(!(in>>game->excavation.complete)||(game->excavation.complete&&!store.spade.paid)
           ||(store.owes()&&room!=30))return {};
    }
    if(version>=4&&!game->barTalk.memory.read(in))return {};
    if(v.vision==2&&!game->barTalk.memory.allTrials())return {};
    if((c.recruited&&!game->plunge.hasLetter)||(game->hideoutSeen&&!c.recruited&&!cell.mugs.otisFree&&!h.recruited))return {};
    if(game->plunge.hasLetter&&(!game->barTalk.memory.allTrials()||(!aboard&&!cell.idol)||meeting.excuse<0))return {};
    if(version>=3){
        auto& food=game->food;
        for(int& item:food.place)if(!(in>>item)||item<0||item>Kitchen::Consumed)return {};
        if((food.place[Kitchen::Pan]==Kitchen::Consumed)!=game->show.paid||
           (aboard?food.place[Kitchen::Meat]==Kitchen::Bag:food.place[Kitchen::Meat]==Kitchen::Consumed)||(food.place[Kitchen::Fish]==Kitchen::Consumed)!=game->toll.paid)return {};
        for(bool& value:food.cooked)if(!(in>>value))return {};
        int delay,table,elapsed;
        bool open;
        if(!(in>>food.outside>>food.jumps>>delay>>table>>elapsed>>open)
            ||food.jumps<0||food.jumps>4||delay<0||delay>Service::maxDelay||table<0||table>28
            ||elapsed<0||elapsed>1000||(delay&&elapsed)||food.place[Kitchen::Pan]==Kitchen::Stew
            ||food.cooked[Kitchen::Pan]||(food.place[0]==Kitchen::Stew&&food.place[2]==Kitchen::Stew)
            ||(!food.outside&&food.place[Kitchen::Fish]!=Kitchen::Counter))return {};
        game->service.reset(delay,table);
        in>>std::ws;
        if(version>=23&&room==int(Location::Bar)&&!in.eof()&&data.compare(size_t(in.tellg()),6,"@BAR28")==0){
            std::string tag;
            if(!(in>>tag)||tag!="@BAR28"||!game->town.readBar(in))return {};
            in>>std::ws;
            if(!in.eof()&&data.compare(size_t(in.tellg()),7,"@POSE28")==0){
                int& at=game->town.leadersAt;
                if(!(in>>tag>>at)||tag!="@POSE28"||at<1||at>game->town.barCycle())return {};
                in>>std::ws;
            }
        }
        if(version>=23&&room==int(Location::Kitchen)&&!in.eof()&&data.compare(size_t(in.tellg()),7,"@BUBBLE")==0){
            std::string tag;
            if(!(in>>tag>>food.bubbleDelay)||tag!="@BUBBLE"||food.bubbleDelay<1||
                food.bubbleDelay>ScriptClock::delay(24))return {};
            in>>std::ws;
        }
        if(elapsed){
            // Reconstruir el trayecto con la misma cadencia que al guardar.
            game->service.legacyWalk=true;
            if(version>=23&&!in.eof()&&data.compare(size_t(in.tellg()),7,"@WALK28")==0){
                std::string tag;
                if(!(in>>tag)||tag!="@WALK28")return {};
                game->service.legacyWalk=false;
                game->service.priorRoute=true;
                in>>std::ws;
                if(!in.eof()&&data.compare(size_t(in.tellg()),8,"@TABLE28")==0){
                    if(!(in>>tag)||tag!="@TABLE28")return {};
                    game->service.priorRoute=false;
                    in>>std::ws;
                }
            }
        }
        if(version>=23&&!in.eof()&&in.peek()=='@'&&data.compare(size_t(in.tellg()),8,"@RECHECK")==0){
            std::string tag;
            // En 1.0.3 el aviso sustituía el plazo anterior.
            if(!(in>>tag)||tag!="@RECHECK"||elapsed||delay>2*Service::recheck||open)return {};
            game->service.shortWait=delay;
            game->service.delay=0;
            in>>std::ws;
        }else if(version>=23&&!in.eof()&&data.compare(size_t(in.tellg()),8,"@WAIT212")==0){
            std::string tag;
            int ticks;
            if(!(in>>tag>>ticks)||tag!="@WAIT212"||!delay||open||ticks<1||ticks>2*Service::recheck)return {};
            game->service.shortWait=ticks;
            in>>std::ws;
        }
        if(version>=23&&!in.eof()&&data.compare(size_t(in.tellg()),8,"@POLL211")==0){
            std::string tag;
            if(!(in>>tag)||tag!="@POLL211"||delay<1||delay>ScriptClock::cycles(1)||open)return {};
            game->service.restarting=true;
            in>>std::ws;
        }
        bool waiting=version>=23&&!in.eof()&&in.peek()=='@'&&data.compare(size_t(in.tellg()),8,"@CURTAIN")==0;
        if(waiting){
            std::string tag;
            if(!(in>>tag)||tag!="@CURTAIN"||delay)return {};
            in>>std::ws;
        }
        if(version>=23&&!in.eof()&&in.peek()=='@'&&data.compare(size_t(in.tellg()),7,"@DETOUR")==0){
            std::string tag;
            Point from{};
            int heading;
            if(!(in>>tag>>from.x>>from.y>>heading)||tag!="@DETOUR"||delay||game->service.shortWait
                ||from.x<1||from.x>595||from.y<1||from.y>144||heading<0||heading>3
                ||nearest(bar::walkmap,from).distance>2)return {};
            game->service.redirect(table,from,Direction(heading));
        }
        for(int i=0;i<elapsed;++i)game->service.step();
        if(game->service.elapsed!=elapsed)return {};
        if(waiting){
            if(!game->service.behind())return {};
            game->service.waitBehindCurtain();
        }
        game->service.open=open;
        if(room==41&&nearest(food.map(),pos).distance>2)return {};
    }
    using Crew=departure::Mutiny;
    auto topics=game->mutiny.flags;
    if((topics&(Crew::allTopics|Crew::Exhausted))&&!(topics&Crew::Visited))return {};
    if((topics&Crew::Exhausted)&&(topics&Crew::allTopics)!=Crew::allTopics)return {};
    if((topics&Crew::Map)&&!game->supplies.paper)return {};
    if((topics&Crew::Arrival)&&!(ingredients&512))return {};
    if(!game->stew.restore(ingredients,onIsland?Location::Deck:Location(room),game->supplies,cabin.ink,v.chicken,game->shop.mintBought))return {};
    if(game->stew.toolDiscarded&&!yard.raided)return {};
    if((game->stew.keptMap&&!game->vendor.owns)||
       (game->stew.discarded(80)&&!cabin.book)||
       (game->stew.discarded(81)&&!cabin.pen)||
       (game->stew.discarded(92)&&!cabin.bookmark)||
       (game->stew.discarded(175)&&!game->supplies.prize)||
       (game->stew.discarded(721)&&!c.hasShirt(game->barTalk.memory))||
       (game->stew.discarded(729)&&!game->excavation.complete)||
       (game->stew.discarded(683)&&!game->yard.card)||
       (game->stew.discarded(670)&&!forest.petal))return {};
    if(aboard){
        if(!game->plunge.hasLetter||!game->yard.bought()||!cell.mugs.otisFree||!h.recruited||!c.recruited||
           game->shop.spade.held||game->shop.blade.held||cell.idol||!cell.exchanged||cell.file||yard.vase)return {};
        for(int id=373;id<=377;++id)if(cell.mugs.state(id)!=grog::State::Bar)return {};
    }
    in>>std::ws;
    if(!in.eof()&&in.peek()=='O'){
        std::string flag;
        if(!(in>>flag)||flag!="OFFERED"||!game->plunge.hasLetter||cell.mugs.otisFree)return {};
        cell.offeredMug=true;
        in>>std::ws;
    }
    if(room==31&&!in.eof()&&in.peek()=='S'){
        std::string flag;
        if(!(in>>flag)||flag!="SPRAY"||!yard.raided||cell.mugs.ratFree)return {};
        cell.resetRat(true);
        in>>std::ws;
    }
    if(!in.eof()&&in.peek()=='A'){
        std::string flag;
        if(!(in>>flag)||flag!="ALLEY")return {};
        game->encounter.met=true;
    }
    in>>std::ws;
    if(!onIsland&&!in.eof()&&in.peek()=='C'){
        std::string flag;
        if(!(in>>flag))return {};
        if(flag=="CHURCH"){
            game->churchOpen=true;
            game->churchVisited=room==int(Location::EarlyChurch);
        }else if(version>=23&&room!=int(Location::EarlyChurch)&&(flag=="CHURCH_OPEN"||flag=="CHURCH_SHUT")){
            game->churchVisited=true;
            game->churchOpen=flag=="CHURCH_OPEN";
        }else return {};
    }
    in>>std::ws;
    if(!onIsland&&!in.eof()&&in.peek()=='N'){
        std::string flag;
        if(!(in>>flag)||flag!="NEWS"||game->plunge.hasLetter||!game->barTalk.memory.allTrials())return {};
        game->heardAbduction=true;
    }
    in>>std::ws;
    if(!onIsland&&!in.eof()&&in.peek()=='R'){
        std::string flag;
        int memory;
        if(!(in>>flag>>memory)||flag!="RESERVE"||(memory!=1&&memory!=3&&memory!=7)
           ||!game->barTalk.memory.allTrials())return {};
        game->reservation.memory=memory;
    }
    in>>std::ws;
    if(!onIsland&&!in.eof()&&in.peek()=='K'){
        std::string flag;
        int memory;
        if(!(in>>flag>>memory)||flag!="KITCHEN"||memory<1||memory>63||!(memory&1)
           ||!game->barTalk.memory.allTrials()||(!game->heardAbduction&&!game->plunge.hasLetter))return {};
        game->cookTalk.memory=memory;
        game->heardAbduction=true;
    }
    in>>std::ws;
    auto& kitchen=game->food;
    kitchen.gullSeen=kitchen.jumps>0||kitchen.place[Kitchen::Fish]!=Kitchen::Counter;
    if(!onIsland&&!in.eof()&&in.peek()=='G'){
        std::string flag;
        if(!(in>>flag))return {};
        if(flag=="GANG"){
            auto& group=game->pirates;
            group.visited=true;
            auto& rat=game->town.ratCount;
            if(!(in>>group.memory>>group.minutes>>rat)||group.memory<0||group.memory>127
               ||rat<0||rat>5||(group.minutes&&!(group.memory&StreetPirates::Maps)))return {};
            flag.clear();
            in>>std::ws;
            if(!in.eof()&&in.peek()=='G'&&!(in>>flag))return {};
        }
        if(!flag.empty()){
            if(flag!="GULL"||kitchen.gullSeen)return {};
            kitchen.gullSeen=true;
            in>>std::ws;
        }
    }
    if(version>=8){
        // SC 156 ya puede haber sorteado antes de cualquier encuentro.
        // Sin fase guardada se mantienen los criterios de partidas antiguas.
        const auto& g=game->training;
        if(!g.record.valid(g.trained,game->scriptPhase>=0||m.met||v.visited||v.met||h.met||game->road.visits>0||
                           cell.idol||g.knocked||game->pirates.visited||game->churchVisited||game->town.shipSeen||
                           room==int(Location::Bar)||room==int(Location::Kitchen)))return {};
    }
    if(!onIsland&&!in.eof()&&in.peek()=='S'){
        std::string flag;
        if(!(in>>flag)||flag!="SPICE")return {};
        kitchen.spicy=true;
        in>>std::ws;
    }
    game->shipyardDiscovered=game->yard.met||room==int(Location::Shipyard);
    if(!onIsland&&!in.eof()&&in.peek()=='Y'){
        std::string flag;
        if(!(in>>flag)||flag!="YARD")return {};
        game->shipyardDiscovered=true;
        in>>std::ws;
    }
    const bool upperStreet=room==int(Location::HighStreet);
    if(!onIsland&&!in.eof()&&in.peek()=='T'){
        std::string flag;
        if(!(in>>flag))return {};
        if(flag=="TOPPING"){
            if(!(in>>yard.topping)||yard.topping<1||yard.topping>3)return {};
            if((yard.topping&estate::Estate::meatLabel)&&(!yard.seasoned||!kitchen.cooked[Kitchen::Meat]))return {};
            if((yard.topping&estate::Estate::fishLabel)&&kitchen.place[Kitchen::Fish]==Kitchen::Counter)return {};
            flag.clear();
            in>>std::ws;
            if(!in.eof()&&in.peek()=='T'&&!(in>>flag))return {};
        }
        if(!flag.empty()){
            bool occupied=upperStreet&&!game->encounter.met&&meeting.excuse<0;
            if(flag!="TRAFFIC"||(!upperStreet&&room!=int(Location::Street))
               ||game->barTalk.memory.allTrials()||!game->town.traffic.read(in,upperStreet,occupied))return {};
        }
    }
    // Hasta 0.61.31 el mismo indicador representaba el nombre y la clase.
    if(!onIsland&&yard.fishSeasoned&&(!kitchen.spicy||!kitchen.cooked[Kitchen::Fish])){
        if(kitchen.place[Kitchen::Fish]==Kitchen::Counter)return {};
        yard.fishSeasoned=false;
        yard.topping|=estate::Estate::fishLabel;
    }
    if(room==int(Location::EarlyChurch)&&!game->churchOpen)return {};
    if(meeting.excuse>=0)game->encounter.met=true;
    if(room==32&&!game->encounter.met)return {};
    if(onIsland&&(version<23||!game->stew.seen||!(in>>game->landing.banana)))return {};
    in>>std::ws;
    std::vector<int> townOrder;
    auto readTownOrder=[&]{
        if(version<23||in.eof()||in.peek()!='@'||data.compare(size_t(in.tellg()),11,"@MELEEORDER")!=0)return true;
        std::string tag;
        int count;
        // Hasta 26 referencias distintas, otras cuatro tarjetas de Stan
        // y las copias retenidas tras usar la chimenea del bar.
        if(!(in>>tag>>count)||tag!="@MELEEORDER"||count<1||count>30+game->yard.remnants)return false;
        townOrder.resize(count);
        for(auto& id:townOrder)if(!(in>>id))return false;
        in>>std::ws;
        return !onIsland||!in.eof();
    };
    if(onIsland&&!readTownOrder())return {};
    std::vector<int> islandOrder;
    if(onIsland&&!in.eof()&&in.peek()=='@'&&data.compare(size_t(in.tellg()),11,"@ISLANDLIST")==0){
        std::string tag;
        if(weddingRoom(Location(room))||!(in>>tag>>game->islandScroll)||tag!="@ISLANDLIST"||game->islandScroll<0)return {};
        game->islandList=true;
        in>>std::ws;
        if(in.eof())return {};
    }
    std::vector<int> luggage;
    if(onIsland&&!in.eof()&&in.peek()=='@'&&data.compare(size_t(in.tellg()),10,"@LANDEDBAG")==0){
        std::string tag;
        int count;
        if(weddingRoom(Location(room))||!(in>>tag>>count)||tag!="@LANDEDBAG"||count<0||count>2)return {};
        game->landedBag=true;
        luggage.resize(count);
        for(auto& id:luggage)if(!(in>>id)||(id!=80&&id!=88))return {};
        in>>std::ws;
        if(in.eof())return {};
    }
    if(onIsland&&!in.eof()&&in.peek()=='@'&&data.compare(size_t(in.tellg()),9,"@MINTGIFT")==0){
        std::string tag;
        if(weddingRoom(Location(room))||!(in>>tag)||tag!="@MINTGIFT")return {};
        game->landing.mintsGiven=true;
        in>>std::ws;
        if(in.eof())return {};
    }
    if(onIsland&&!in.eof()&&in.peek()=='@'){
        std::string tag;
        int count;
        if(weddingRoom(Location(room))||!(in>>tag>>count)||tag!="@ISLANDORDER"||
           count<1||count>int(departure::IslandOrder::snapshot(game->landing).size()))return {};
        islandOrder.resize(count);
        for(auto& id:islandOrder)if(!(in>>id))return {};
        in>>std::ws;
        if(in.eof())return {};
    }
    bool hasAtlas=false,hasRiver=false,hasPeak=false,hasVillage=false,hasPlaza=false;
    if(onIsland&&!in.eof()){
        auto& m=game->landing.visit;
        std::string tag;
        if(!(in>>tag>>m.extra>>m.fed>>m.entrance.x>>m.entrance.y>>m.variant
             >>m.ape.pos.x>>m.ape.pos.y>>m.tiny.pos.x>>m.tiny.pos.y)||tag!="MONO")return {};
        if(m.extra<0||m.extra>4||m.fed<0||m.fed>5||game->landing.fruit()<0)return {};
        auto valid=[](const Room& scene,Point p){
            return p.x>=0&&p.y>=0&&p.x<scene.background.width&&p.y<scene.background.height&&nearest(scene.map,p).distance<=2;
        };
        if(!valid(departure::jungle::scene,m.entrance)
           ||!valid(departure::grove::scene,m.ape.pos))return {};
        in>>std::ws;
        bool roaming=!in.eof()&&data.compare(size_t(in.tellg()),5,"ROAM ")==0;
        if(roaming){
            int facing,count;
            if(room!=2||m.fed>=5||!(in>>tag>>m.pause>>facing>>count)||m.pause< -ScriptClock::cycles(2)||m.pause>35||
               facing<0||facing>3||count<0||count>320*200||(count&&m.pause>0))return {};
            m.tiny.facing=Direction(facing);
            for(int i=0;i<count;++i){
                Point p;
                if(!(in>>p.x>>p.y)||!valid(departure::jungle::scene,p))return {};
                m.tiny.path.push_back(p);
            }
            in>>std::ws;
            if(!in.eof()&&in.peek()=='T'){
                Point start;int direction,ticks;
                if(!(in>>tag>>start.x>>start.y>>direction>>ticks)||tag!="TINYWALK"||direction<0||direction>3
                   ||!valid(departure::jungle::scene,start)||!m.replayTiny(start,Direction(direction),ticks))return {};
                in>>std::ws;
            }
        }
        if(!in.eof()&&data.compare(size_t(in.tellg()),6,"GIVEN ")==0){
            if(!(in>>tag>>m.delivered)||!m.delivered||m.delivered>31)return {};
            in>>std::ws;
        }
        m.following=m.fed==5;
        if(!in.eof()&&in.peek()=='F'){
            if(roaming||!(in>>tag>>m.following)||tag!="FOLLOW"||!m.following||m.fed<1||m.fed>=5)return {};
            in>>std::ws;
        }
        if(room==21&&m.following)m.motion=m.Follow;
        if(!in.eof()&&data.compare(size_t(in.tellg()),5,"TREE ")==0){
            int motion,facing,count;
            if(room!=21||!(in>>tag>>motion>>m.frame>>m.pause>>facing>>m.ape.pose>>m.ape.tick>>count)
               ||(motion!=m.Roam&&motion!=m.ToTree&&motion!=m.Climb&&motion!=m.Follow)
               ||(motion==m.Follow)!=m.following||m.frame<0||m.frame>=m.climbTicks
               ||(motion!=m.Climb&&m.frame)||m.pause<0||m.pause>65||facing<0||facing>3
               ||(m.ape.pose!=0&&m.ape.pose!=8)||m.ape.tick<0||m.ape.tick>0x3fffffff
               ||count<0||count>320*200||(motion==m.Climb&&(count||m.pause||facing!=Left||m.ape.pose)))return {};
            m.motion=departure::GroveVisit::Motion(motion);
            m.ape.facing=Direction(facing);
            for(int i=0;i<count;++i){
                Point p;
                if(!(in>>p.x>>p.y)||!valid(departure::grove::scene,p))return {};
                m.ape.path.push_back(p);
            }
            in>>std::ws;
            if(!in.eof()&&data.compare(size_t(in.tellg()),6,"TURN8 ")==0){
                int desired;
                if(m.motion!=m.Roam||m.ape.pose!=8||count||m.pause||
                   !(in>>tag>>m.turnAfterRefusal>>desired)||desired<0||desired>1||
                   m.turnAfterRefusal<1||m.turnAfterRefusal>ScriptClock::cycles(3)||
                   facing!=(m.turnAfterRefusal>ScriptClock::cycles(2)?int(Front):desired))return {};
                m.desired=Direction(desired);
                in>>std::ws;
            }
            if(!in.eof()&&in.peek()=='A'){
                Point start;int direction,ticks;
                if(!(in>>tag>>start.x>>start.y>>direction>>ticks)||tag!="APEWALK"||direction<0||direction>3
                   ||!valid(departure::grove::scene,start)||!m.replayApe(start,Direction(direction),ticks))return {};
                in>>std::ws;
            }
        }
        bool companion=!in.eof()&&in.peek()=='C';
        if(companion){
            auto& gate=game->landing.atlas.gate;
            if(room!=12||m.fed!=5||!(in>>tag>>gate.arrival>>gate.ape.pos.x>>gate.ape.pos.y)
               ||tag!="COMPANION"||gate.arrival<0||gate.arrival>departure::PlazaGate::arrivalDelay||!valid(departure::plaza::scene,gate.ape.pos))return {};
            in>>std::ws;
        }
        if(!in.eof()){
            auto& gap=game->landing.gap;
            if(!(in>>tag>>gap.held>>gap.first>>gap.second>>gap.oars>>gap.equipped>>gap.rowing
                   >>gap.entrance.x>>gap.entrance.y)||tag!="GAP")return {};
            if(gap.held<0||gap.held>3||gap.first<0||gap.first>2||gap.second<0||gap.second>2
               ||(gap.held&(gap.first|gap.second))||(gap.first&gap.second)||(gap.second&&!gap.first)
               ||((gap.oars||gap.equipped)&&!gap.second)||(gap.oars&&gap.equipped)
               ||(gap.rowing&&(!gap.equipped||!mapRegion(Location(room))))||!valid(departure::jungle::scene,gap.entrance))return {};
            auto& atlas=game->landing.atlas;
            in>>std::ws;
            if(!in.eof()&&in.peek()!='A'){
                int flags;
                if(!(in>>flags)||flags<0||flags>3)return {};
                gap.visited=(flags&1)!=0;
                gap.mode4=(flags&2)!=0;
                in>>std::ws;
            }
            if(!in.eof()){
                int dock,monkey;
                if(!(in>>tag>>dock>>atlas.sector>>monkey>>atlas.notes)||atlas.notes<0||atlas.notes>511||tag!="ATLAS")return {};
                hasAtlas=true;atlas.dock=Location(dock);atlas.monkeyRoom=Location(monkey);
                if((dock!=20&&(!remoteBeach(atlas.dock)||!gap.equipped))||!mapRegion(atlas.monkeyRoom)
                    ||(m.fed<5&&monkey!=2))return {};
                in>>std::ws;
                if(!in.eof()){
                    auto& water=atlas.water;
                    if(!(in>>tag))return {};
                    if(tag=="AFTER24"){
                        if(!mapRegion(Location(room))||!(in>>tag))return {};
                        atlas.lateCaption=true;
                    }
                    if(tag=="TINYSEA"){
                        if(room!=2||!gap.rowing||m.fed>=5||!m.tiny.path.empty()||!(in>>tag))return {};
                        m.tinyWalk.trail.destination=16;
                    }
                    if(tag=="FIRST43"){
                        // Al devolver el control en LF 21 aún no se ha
                        // ejecutado SC 43. El primer paso inicia su reloj.
                        if(!(in>>tag)||m.fed<2||m.fed>=5||!m.following||
                           !((room==2&&tag=="LS202")||(room==21&&m.motion==m.Follow)))return {};
                        m.earlyFollow=true;
                    }
                    if(tag=="LS202"){
                        auto& r=m.returning.emplace();
                        if(room!=2||gap.rowing||roaming||m.fed<1||m.fed>=5||
                           !(in>>r.resume>>r.wait>>r.origin.x>>r.origin.y>>tag)||tag!="SC43"||
                           r.resume< -1||r.resume>ScriptClock::cycles(2)||r.wait< -3||(r.wait==-3&&r.resume!=3&&r.resume!=6)||
                           (m.earlyFollow&&r.wait> -2)||r.wait>ScriptClock::delay(70)/ScriptClock::cycles(1)||
                           (r.resume<0?!valid(departure::jungle::scene,r.origin):!m.following||r.origin!=Point{}))return {};
                    }
                    if(tag=="SC43"){
                        if(room==21){
                            if(!m.following||m.motion!=m.Follow||!m.ape.path.empty()||
                               !departure::readFollower(in,m.ape,m.apeWalk,m.followTick,departure::grove::scene,true))return {};
                        }else if(room==12){
                            auto& gate=atlas.gate;
                            if(!companion||gate.arrival||!departure::readFollower(in,gate.ape,gate.apeWalk,
                                    gate.followTick,departure::plaza::scene,true))return {};
                        }else if(room!=monkey||(gap.rowing&&(room!=2||m.fed!=5))||(!m.following&&!m.returning)||
                                 !departure::readFollower(in,m.tiny,m.tinyWalk,m.followTick,*findRoom(room),false))return {};
                        if(m.returning&&m.returning->resume>=0&&
                           (m.followTick+m.returning->resume)%ScriptClock::cycles(2))return {};
                        if(!(in>>tag))return {};
                    }
                    if(tag=="BOTTLE"){
                        if(room!=int(Location::EastBeach)||!(atlas.notes&8)||!(in>>tag))return {};
                        atlas.emptyBottle=true;
                    }
                    if(tag=="BIRDS"){
                        auto& sky=atlas.sky;
                        bool active=false;
                        if(!(in>>sky.random.first>>sky.random.second>>active)||
                           !sky.random.first||!sky.random.second)return {};
                        if(active){
                            auto bounds=sky.limits(Location(room));
                            if(!bounds||!(in>>sky.clock)||sky.clock<0||sky.clock>=3)return {};
                            sky.previous=Location(room);
                            for(int i=0;i<2;++i){
                                auto& bird=sky.birds[i];
                                Point goal;
                                int facing;
                                if(!(in>>bird.pos.x>>bird.pos.y>>facing>>goal.x>>goal.y)||
                                   facing<0||facing>3||!bounds->contains(bird.pos)||!bounds->contains(goal)||
                                   std::abs(bird.pos.x-goal.x)>45||std::abs(bird.pos.y-goal.y)>5)return {};
                                bird.facing=Direction(facing);
                                if(goal!=bird.pos){
                                    bird.path.push_back(goal);
                                    sky.flight[i].begin(bird.pos,goal);
                                }
                            }
                        }
                        if(!(in>>tag))return {};
                        if(tag=="WINGS"){
                            if(!active)return {};
                            auto bounds=sky.limits(Location(room));
                            for(int i=0;i<2;++i){
                                Point from;int cycles;
                                if(sky.birds[i].path.empty())sky.birds[i].path.push_back(sky.birds[i].pos);
                                if(!(in>>from.x>>from.y>>cycles)||!bounds||!bounds->contains(from)
                                   ||!sky.flight[i].restore(sky.birds[i],from,cycles))return {};
                            }
                            if(!(in>>tag))return {};
                        }
                    }
                    if(tag=="VULTURES"||tag=="VULTURES2"){
                        auto& flight=atlas.vultures;
                        flight.legacy=tag=="VULTURES";
                        bool walking=mapRegion(Location(room))&&!gap.rowing;
                        if(!(in>>flight.stage>>flight.wait>>flight.elapsed>>flight.flyby))return {};
                        for(auto& p:flight.centers)if(!(in>>p.x>>p.y))return {};
                        if(!(in>>flight.lastHero.x>>flight.lastHero.y>>tag)||!flight.valid(walking))return {};
                        if(walking)atlas.flightRoom=Location(room);
                        flight.refresh();
                    }
                    if(!(in>>water.flowing>>water.identified>>water.talks)||tag!="RIVER"
                        ||water.talks<0||water.talks>0xffff)return {};
                    hasRiver=true;in>>std::ws;
                    if(!in.eof()){
                        if(!(in>>tag))return {};
                        if(tag=="SUN"){water.noticedSun=true;if(!(in>>tag))return {};}
                        if(tag=="POWDER"){
                            if(!(in>>atlas.powder>>atlas.cannonball>>water.primed>>tag)
                               ||(water.primed&&water.flowing))return {};
                        }
                        if(tag=="OPTIC"){
                            int value;
                            if(!(in>>value>>tag)||value<1||value>3)return {};
                            atlas.optic=departure::Atlas::Optic(value);
                        }
                        if(tag=="ART"){
                            int angle,direction;
                            if(!(in>>angle>>direction>>tag)||!atlas.art.restore(angle,direction))return {};
                        }
                        if(tag!="PEAK"||!(in>>atlas.peak.broken))return {};
                        hasPeak=true;in>>std::ws;
                        if(!in.eof()&&data.compare(size_t(in.tellg()),5,"SHOT ")==0){
                            auto& shot=atlas.shot;
                            if(!(in>>tag>>shot.used>>shot.placed>>shot.rock))return {};
                            // Las partidas anteriores conservan la roca inicial 123.
                            // Una vez lanzada, el hueco queda vacío hasta colocar otra.
                            if(!shot.used){
                                if(shot.placed||shot.rock!=123)return {};
                            }else if(shot.rock&&(!shot.placed||shot.rock<123||shot.rock>125))return {};
                            in>>std::ws;
                        }
                        if(!in.eof()&&data.compare(size_t(in.tellg()),9,"FORTSEEN ")==0){
                            in>>tag>>std::ws;atlas.fortSeen=true;
                        }
                        if(!in.eof()&&data.compare(size_t(in.tellg()),11,"PLAZAGUEST ")==0){
                            auto& g=atlas.visitor;
                            if(!(in>>tag>>g.plazaSeen>>g.nearHead)||(g.nearHead&&(room!=12||g.plazaSeen)))return {};
                            in>>std::ws;
                        }
                        if(!in.eof()&&data.compare(size_t(in.tellg()),11,"SHOREVISIT ")==0){
                            in>>tag>>std::ws;atlas.visitor.beachSeen=true;
                        }
                        if(!in.eof()&&data.compare(size_t(in.tellg()),10,"FORTVISIT ")==0){
                            auto& g=atlas.visitor;
                            if(!(in>>tag>>g.talk.fortMet>>g.fortDone)||(g.fortDone&&(room!=80||!g.talk.fortMet)))return {};
                            g.fortReady=true;
                            in>>std::ws;
                        }
                        // FORTVISIT conserva el vuelco del cañón. Tras cargar la presa
                        // se puede volver al fuerte y recoger otra ración de pólvora.
                        if((atlas.powder||atlas.cannonball||water.primed)&&!atlas.visitor.fortReady)return {};
                        if(!in.eof()&&data.compare(size_t(in.tellg()),8,"VISITOR ")==0){
                            auto& g=atlas.visitor;
                            if(!(in>>tag>>g.summitSeen>>g.pondSeen>>g.talk.encounters>>g.talk.memory>>g.talk.sanctuary>>g.delay)
                               ||g.talk.encounters<0||g.talk.encounters>2||g.talk.memory<0||g.talk.memory>63
                               ||g.delay< -1||g.delay>g.stayDelay)return {};
                            if(g.delay>=0){
                                if(!departure::HermanVisit::here(Location(room)))return {};
                                if(room==80&&(!g.fortReady||!atlas.hasOptic()))return {};
                                if(room==80?g.fortDone:remoteBeach(Location(room))?g.beachSeen:room==11?g.summitSeen:room==12?g.plazaSeen:g.pondSeen){
                                    if(!g.delay||!(in>>tag>>g.pos.x>>g.pos.y)||tag!="WAITING"
                                        ||g.pos.x< -30||g.pos.x>findRoom(room)->background.width+30||g.pos.y<0||g.pos.y>144)return {};
                                    g.phase=departure::HermanVisit::Remain;
                                    g.talk.met=true;g.talk.place=Location(room);
                                }else if(room==12||g.delay>(room==80?g.fortDelay:remoteBeach(Location(room))?g.beachDelay:g.landDelay))return {};
                            }
                            in>>std::ws;
                        }
                        if(!in.eof()&&data.compare(size_t(in.tellg()),7,"WALK94 ")==0){
                            auto& guest=atlas.visitor;
                            Point start;int facing,elapsed;
                            auto* shore=remoteBeach(Location(room))?&atlas.terrain(Location(room)):nullptr;
                            if(guest.delay>=0||!(in>>tag>>start.x>>start.y>>facing>>elapsed)||
                               !guest.restoreReturn(Location(room),shore,start,facing,elapsed))return {};
                            in>>std::ws;
                        }
                        if(!in.eof()){
                            auto& t=atlas.tribe;
                            if(!(in>>tag>>t.picked>>t.west>>t.encounters>>t.replies>>t.skull>>t.hole>>t.picker>>t.escaped)
                                ||tag!="VILLAGE"||t.encounters<0||t.encounters>6||t.replies<0||t.replies>31
                                ||((t.replies&16)&&!(t.replies&8))
                                ||(t.picked&&m.extra<2)||(t.west&&room!=25)||(t.hole&&!t.skull)
                                ||(t.encounters&&!t.picked)
                                ||(!t.encounters&&(room==27||t.skull||t.escaped||t.replies||(atlas.notes&64)))
                                ||(t.escaped&&!t.skull))return {};
                            hasVillage=true;in>>std::ws;
                            if(!in.eof()){
                                if(!(in>>tag>>t.idol>>t.accepted)||tag!="GIFT"
                                   ||(t.accepted&&(t.idol||!t.encounters||!(t.replies&11))))return {};
                                in>>std::ws;
                            }
                            if(!in.eof()){
                                if(in.peek()=='C'){
                                    if(!t.accepted||!(in>>tag)||tag!="CLOSED")return {};
                                    t.hutClosed=true;in>>std::ws;
                                }
                                if(in.peek()=='H'){
                                    int huts;
                                    if(!(in>>tag>>huts)||tag!="HUTS"||huts<0||huts>31)return {};
                                    t.inspected=huts;in>>std::ws;
                                }
                                if(in.peek()=='D'){
                                    if(room!=25||!t.reinforced()||!(in>>tag>>t.doorTicks)||tag!="DOORCLOCK"
                                       ||t.doorTicks<0||t.doorTicks>=2*isla::ScriptClock::delay(60))return {};
                                    in>>std::ws;
                                }
                                if(in.peek()=='V'){
                                    const auto& pages=departure::lines.at("villageHerman");
                                    // La preferencia de lectura puede haber cambiado desde el guardado.
                                    if(room!=25||!t.herman()||!(in>>tag>>t.ambientLine>>t.ambientTicks)
                                       ||tag!="VILLAGEVOICE"||t.ambientLine<0||t.ambientLine>=int(pages.size())
                                       ||t.ambientTicks<1||t.ambientTicks>isla::ScriptClock::message(int(pages[t.ambientLine].size()),9)+t.cycle)return {};
                                    in>>std::ws;
                                }
                                if(in.peek()=='F'){
                                    if(!(in>>tag>>t.favor.facts)||tag!="FAVOR"||!t.favor.valid()||(t.favor.facts&&!t.accepted))return {};
                                    in>>std::ws;
                                }
                                if(in.peek()=='G'){
                                    if(room!=25||!t.hostsPresent()||!(in>>tag>>t.gesturing>>t.gestureTicks)
                                       ||tag!="GESTURE"||t.gesturing<0||t.gesturing>2
                                       ||t.gestureTicks<1||t.gestureTicks>153)return {};
                                }
                                auto& gate=atlas.gate;
                                if(!(in>>tag>>gate.latched>>gate.held>>gate.signedArt)||tag!="PLAZA"
                                   ||(gate.latched&&m.fed!=5)||(room==69&&!gate.latched)
                                   ||(gate.held&&(room!=12||gate.latched||
                                       (pos!=walkTarget(atlas.terrain(Location::Plaza),departure::plaza::approach149).point&&
                                        pos!=nearest(atlas.terrain(Location::Plaza),departure::plaza::approach149).point))))return {};
                                hasPlaza=true;
                                if((companion||m.followTick>=0)&&gate.latched)return {};
                                if(room==12&&!companion)gate.ape.pos=nearest(atlas.terrain(Location::Plaza),{pos.x-18,pos.y}).point;
                                in>>std::ws;
                                if(!in.eof()&&in.peek()=='S'){
                                    if(!gate.latched||!(in>>tag>>gate.swingTick)||tag!="SWING"||
                                       gate.swingTick<=0||gate.swingTick>=gate.swingPeriod)return {};
                                    in>>std::ws;
                                }
                                if(!in.eof()&&in.peek()=='P'){
                                    if(!(in>>tag>>gate.pinchos.first)||tag!="PINCHOS"||!gate.pinchos.accepts(gate.pinchos.first))return {};
                                    in>>std::ws;
                                }
                            }
                            if(!in.eof()){
                                auto& gate=atlas.gate;
                                if(!(in>>tag>>t.key>>gate.opened>>gate.mushrooms)||tag!="HEAD")return {};
                                in>>std::ws;
                                if(!in.eof()&&in.peek()=='K'){
                                    if(!(in>>tag)||tag!="KEYGIFT"||!gate.opened||t.key||
                                       !t.favor.knows(departure::VillageFavor::Promise))return {};
                                    t.keyReturned=true;in>>std::ws;
                                }
                                if(((t.key||t.keyReturned)&&(!t.accepted||t.picker))||
                                   (gate.opened&&((!t.key&&!t.keyReturned)||!gate.latched||room==69))||
                                   (gate.mushrooms&&!gate.opened))return {};
                            }
                            if(!in.eof()){
                                t.visitedHall=atlas.gate.mushrooms||room==65;
                                if(in.peek()=='H'){
                                    if(!(in>>tag)||tag!="HALL"||!atlas.gate.opened)return {};
                                    t.visitedHall=true;
                                }
                                auto& c=atlas.caves;
                                // LS 203 y SC 101. El folleto se puede entregar antes
                                // del intercambio con Herman. La llave abre la boca.
                                if(!(in>>tag>>t.guide>>c.equipped>>std::ws)||tag!="MAZE")return {};
                                if(in.peek()=='R'){
                                    // Sin bits activos en las 31 posiciones bajas el registro se queda a cero.
                                    if(!(in>>tag>>c.random.first>>c.random.second)||tag!="RNG"
                                       ||!(c.random.first&0x7fffffffu)||!(c.random.second&0x7fffffffu))return {};
                                }else if(!(in>>c.legacySeed.emplace()))return {};
                                if(!(in>>c.left>>c.right>>c.side>>c.entry>>c.target>>c.progress)
                                   ||(t.guide&&(!t.accepted||t.gesturing>=0))||(c.equipped&&!t.guide)||c.progress<0||c.progress>6
                                   ||(c.progress&&!t.guide)||((c.progress==6)!=(room==70||aboardGhost(Location(room)))))return {};
                                if(c.left||c.right){
                                    if(!c.validPiece(c.left,false)||!c.validPiece(c.right,true)||c.piece(c.left).group!=c.piece(c.right).group)return {};
                                    in>>std::ws;
                                    std::optional<bool> zone29;
                                    if(!in.eof()&&in.peek()=='Z'){
                                        bool open;
                                        if(!(in>>tag>>open)||tag!="ZONE29"||c.piece(c.left).group!=1
                                           ||c.opens29(c.left)||open==c.opens29(c.right))return {};
                                        zone29=open;
                                    }
                                    c.rebuild(zone29);
                                }
                                if(room==39){
                                    if(c.left==0||c.side<0||c.side>1||((pos.x>=320)!=bool(c.side)))return {};
                                    if(c.entry){
                                        if(c.entranceSide(c.entry)<0)return {};
                                        // Las partidas anteriores conservaban la entrada de la mitad retirada.
                                        if(c.entranceSide(c.entry)!=c.side||!c.door(c.entry))c.entry=0;
                                    }
                                    if(c.target){
                                        auto goal=c.door(c.target);
                                        auto step=c.door(c.nextStep(pos));
                                        if(!goal||!step||!c.reachable(pos,*step))return {};
                                        // Una pista obtenida antes del cambio de suelo puede
                                        // haber quedado aislada en la mitad que se conserva.
                                        if(goal!=step&&!c.visible(*goal)&&!c.withinExit(c.probeExit(pos,*goal,
                                            c.probeFacing,[](const auto&){}).pos,goal->approach))return {};
                                    }
                                }else if(c.side||c.target||c.entry||(room!=70&&!aboardGhost(Location(room))&&c.progress))return {};
                                in>>std::ws;
                                if(!in.eof()&&in.peek()=='E'){
                                    if(!(in>>tag>>c.returnEdge)||tag!="EDGE"||room!=39||c.returnEdge<304
                                       ||c.returnEdge>336||int(c.returnEdge>=320)!=c.side)return {};
                                    in>>std::ws;
                                }
                                if(!in.eof()&&in.peek()=='N'){
                                    if(!(in>>tag>>c.explained>>c.hintDelay>>c.watchHall>>c.emptySearchSeen)
                                       ||tag!="NAVIGATOR"||!t.guide||c.hintDelay<0||c.hintDelay>c.firstHint
                                       ||(c.hintDelay&&(room!=39||!c.equipped||c.explained))
                                       ||(c.watchHall&&(room!=65||!c.equipped)))return {};
                                    in>>std::ws;
                                }
                                if(!in.eof()&&in.peek()=='P'){
                                    int facing;
                                    if(!(in>>tag>>c.probeTicks>>facing)||tag!="PROBE"||facing<0||facing>3
                                       ||c.probeTicks<0||(c.probeTicks&&room!=39))return {};
                                    c.probeFacing=Direction(facing);
                                    in>>std::ws;
                                }
                                if(!in.eof()&&in.peek()=='T'){
                                    int count;
                                    if(!(in>>tag>>count)||tag!="TRIALS"||room!=39||count<1||count>c.probeTicks)return {};
                                    for(int i=0;i<count;++i){
                                        departure::Catacombs::ProbeMark mark{};
                                        int facing;
                                        if(!(in>>mark.at>>mark.random.first>>mark.random.second>>mark.legacy>>facing)
                                           ||mark.at>=c.probeTicks||(i?mark.at<=c.probeMarks.back().at:mark.at!=0)
                                           ||!(mark.random.first&0x7fffffffu)||!(mark.random.second&0x7fffffffu)
                                           ||facing<0||facing>3)return {};
                                        mark.facing=Direction(facing);
                                        c.probeMarks.push_back(mark);
                                    }
                                    in>>std::ws;
                                }
                                if(!in.eof()&&in.peek()=='R'){
                                    auto& retry=c.retry;
                                    if(!(in>>tag>>retry.at>>retry.doors>>retry.passages>>retry.afterChange)
                                       ||tag!="RETRY"||c.probeMarks.empty()||retry.at<=0||retry.at>=c.probeTicks
                                       ||!retry.doors||retry.doors>31||retry.passages>3
                                       ||(retry.passages&&retry.doors!=31))return {};
                                    in>>std::ws;
                                }
                                if(!in.eof()&&in.peek()=='B'){
                                    int facing;
                                    if(!(in>>tag>>c.bearingTicks>>c.readingExit>>facing)||tag!="BEARING"||facing<0||facing>3
                                       ||c.bearingTicks<0||c.bearingTicks>isla::ScriptClock::cycles(6)
                                       ||(c.bearingTicks&&(room!=39||!c.target))
                                       ||(c.readingExit&&(!c.bearingTicks||c.bearingTicks>isla::ScriptClock::cycles(1))))return {};
                                    c.bearingFacing=Direction(facing);
                                    in>>std::ws;
                                }
                                if(!in.eof()&&in.peek()=='F'){
                                    if(!(in>>tag)||tag!="FIXEDBEARING"||room!=39||!c.target||c.probeTicks||c.readingExit)return {};
                                    c.bearingFixed=true;
                                    in>>std::ws;
                                }
                                if(!in.eof()&&in.peek()=='H'){
                                    auto& h=c.turn;
                                    if(!(in>>tag>>h.first>>h.action>>h.wait>>h.waitingActor)||tag!="HEADTURN"
                                       ||room!=39||!c.equipped||(h.action!=0&&h.action!=12&&h.action!=17)
                                       ||h.wait<0||h.wait>=isla::ScriptClock::cycles(1)||(!h.action&&h.wait)
                                       ||(h.waitingActor&&h.action!=17))return {};
                                    in>>std::ws;
                                }
                                if(!in.eof()&&in.peek()=='D'){
                                    if(!(in>>tag>>c.reactions>>c.lastDetail)||tag!="DETAILS"
                                       ||c.reactions<1||c.reactions>26||(c.lastDetail&&!c.sharedReaction(c.lastDetail)))return {};
                                    if(room==39&&c.lastDetail&&!c.detail(c.lastDetail))c.lastDetail=0;
                                    in>>std::ws;
                                }
                                if(!in.eof()){
                                    auto& nav=atlas.navigatorTalk;
                                    if(!(in>>tag>>nav.memory>>nav.pleas>>nav.threats>>nav.worn)
                                        ||tag!="COLLAR"||!nav.valid(t.guide))return {};
                                    in>>std::ws;
                                    if(!in.eof()&&in.peek()=='R'){
                                        if(!(in>>tag)||tag!="RETURNEDCOLLAR"||!nav.allowed())return {};
                                        nav.collarExplained=true;in>>std::ws;
                                    }
                                    if(!in.eof()){
                                        auto& g=atlas.ghosts;
                                        if(!(in>>tag>>g.caught>>g.open)||tag!="GHOST"||(g.caught&&!t.guide)||(g.open&&!nav.allowed()))return {};
                                        in>>std::ws;
                                        if(!in.eof()){
                                            auto& cargo=atlas.cargo;
                                            if(!(in>>tag>>cargo.feather>>cargo.tickles>>cargo.jug)||tag!="CARGO"||
                                               !cargo.valid()||(cargo.feather&&!nav.allowed()))return {};
                                            in>>std::ws;
                                            if(!in.eof()&&in.peek()=='B'){
                                                int phase,ticks;
                                                if(room!=73||!(in>>tag>>phase>>ticks)||tag!="BUNKCLOCK"||
                                                   !cargo.restoreBunks(phase,ticks))return {};
                                                in>>std::ws;
                                            }else if(room==73&&cargo.tickles<2&&pos.x<120){
                                                // Las partidas antiguas ocultaban ambos objetos en este lado.
                                                cargo.restoreBunks(cargo.Tucked,cargo.poll);
                                            }
                                            if(!in.eof()){
                                                auto& a=atlas.magnet;
                                                if(!(in>>tag>>a.key>>a.unlocked>>a.hatch>>a.fed>>a.grease)||tag!="MAGNET"
                                                   ||(a.key&&(!nav.allowed()||!game->yard.compass))||(a.unlocked&&!a.key)
                                                   ||(a.hatch&&!a.unlocked)||(a.fed&&(!cargo.jug||!a.unlocked))||(a.grease&&!a.fed))return {};
                                                in>>std::ws;
                                                if(!in.eof()){
                                                    if(!(in>>tag>>g.squeaked>>g.oiled>>g.rightOpen>>a.tools>>cargo.crate>>cargo.root)
                                                       ||tag!="BRIG"||(g.squeaked&&!nav.allowed())||(g.oiled&&!a.grease)
                                                       ||((g.rightOpen||a.tools)&&!g.oiled)||((cargo.crate||cargo.root)&&!a.tools))return {};
                                                    in>>std::ws;
                                                    if(!in.eof()){
                                                        auto& ret=atlas.home;
                                                        if(!(in>>tag>>ret.bottle>>ret.learned)||tag!="ROOT"
                                                            ||(ret.bottle&&(!cargo.root||aboardGhost(Location(room))||room==39))
                                                            ||(ret.learned&&!ret.bottle))return {};
                                                        in>>std::ws;
                                                        if(!in.eof()&&in.peek()=='F'){
                                                            int fruitState;
                                                            if(!(in>>tag>>fruitState)||tag!="FRUIT"||fruitState<1||fruitState>2)return {};
                                                            if(fruitState==2&&(!game->landing.banana||m.extra<(t.picked?4:2)))return {};
                                                            game->landing.bunch=departure::Landing::Bunch(fruitState);
                                                            in>>std::ws;
                                                        }
                                                        if(!in.eof()&&in.peek()=='H'){
                                                            if(!(in>>tag)||tag!="HERMAN")return {};
                                                            ret.withHerman=true;
                                                            in>>std::ws;
                                                        }
                                                        if(weddingRoom(Location(room))&&!in.eof()){
                                                            auto& w=atlas.wedding;
                                                            if(!(in>>tag>>w.pierClear>>w.streetClear>>w.door>>w.revealed)||tag!="WEDDING")return {};
                                                            in>>std::ws;
                                                            if(!in.eof()&&in.peek()=='F'){
                                                                using F=departure::Finale;
                                                                int stage;
                                                                auto& f=w.finale;
                                                                if(!(in>>tag>>stage>>f.used>>f.beer>>f.tick)||tag!="FINALE")return {};
                                                                if(stage<F::Retort||stage>F::Complete||f.used<0||f.used>63)return {};
                                                                f.stage=F::Stage(stage);
                                                                if(!f.resting()||f.tick<0||f.tick>=F::readyWait||(f.stage!=F::Ready&&f.tick))return {};
                                                                if((f.menu()?45:159)!=room||(f.beer&&stage<F::Ready))return {};
                                                                if(std::popcount(unsigned(f.used))>(stage==F::Rhymes?2:3))return {};
                                                                if((stage>=F::Offer&&!f.beer)||(stage==F::Trapped&&f.beer))return {};
                                                                in>>std::ws;
                                                                if(stage==F::Ready&&!in.eof()&&data.compare(size_t(in.tellg()),5,"@SITE")==0){
                                                                    long long seed;
                                                                    if(!(in>>tag>>f.site>>f.initialYard>>seed)||tag!="@SITE"||seed<0||seed>4294967295LL)return {};
                                                                    if(F::venue(f.site).room!=f.site||(f.initialYard&&f.site!=59))return {};
                                                                    f.seed=unsigned(seed);
                                                                    in>>std::ws;
                                                                    if(!in.eof()&&data.compare(size_t(in.tellg()),6,"@COINS")==0){
                                                                        if(!(in>>tag)||tag!="@COINS"||game->purse.balance<2)return {};
                                                                        f.coinsTaken=true;
                                                                        in>>std::ws;
                                                                    }
                                                                }
                                                                if(stage==F::Offer||stage==F::Lesson){
                                                                    f.musicTick=0;
                                                                    if(!in.eof()&&data.compare(size_t(in.tellg()),4,"@CUE")==0){
                                                                        if(!(in>>tag>>f.musicTick)||tag!="@CUE"||f.musicTick<0||f.musicTick>1000000000)return {};
                                                                        in>>std::ws;
                                                                        if(!in.eof()&&data.compare(size_t(in.tellg()),4,"@SKY")==0){
                                                                            if(!readPortraitSky(in,f))return {};
                                                                            in>>std::ws;
                                                                        }
                                                                    }
                                                                }
                                                            }
                                                        }
                                                    }
                                                }
                                            }
                                        }else if(room==73||room==75)return {};
                                    }else if(aboardGhost(Location(room)))return {};
                                }
                            }
                            if(t.picker&&room!=27&&!t.accepted)return {};
                        }
                    }else if(atlas.notes>31)return {};
                }else if(room==15||atlas.notes>15)return {};
            }else if(gap.rowing)atlas.sector=departure::Atlas::Sea;
            if(!atlas.valid(Location(room),atlas.sector,gap.rowing))return {};
        }else if(room==18)return {};
        if(roaming&&m.pause< -1&&m.tinyWalk.trail.destination!=16)return {};
        if(!valid(*findRoom(int(game->landing.atlas.monkeyRoom)),m.tiny.pos))return {};
    }else if(onIsland&&room!=20&&room!=2)return {};
    if(room==int(Location::Dock)&&!in.eof()&&in.peek()=='P'){
        std::string tag;
        int track;
        if(!(in>>tag>>track)||tag!="PIER"||(track!=117&&track!=118)||!cell.idol)return {};
        game->plunge.theme.tick=track==117?0:pier::PierMusic::loopAt;
        in>>std::ws;
        // Los guardados anteriores solo identificaban la partitura.
        if(version>=23&&!in.eof()&&data.compare(size_t(in.tellg()),4,"@CUE")==0){
            auto& tick=game->plunge.theme.tick;
            if(!(in>>tag>>tick)||tag!="@CUE"||tick<0||tick>pier::PierMusic::maxTick||
               ((tick<pier::PierMusic::loopAt)!=(track==117)))return {};
            in>>std::ws;
        }
    }
    if(room==int(Location::Dock)&&!in.eof()&&in.peek()=='D'){
        std::string tag;
        if(!(in>>tag>>game->dockCamera.entry)||tag!="DOCK"||!game->dockCamera.contains(pos.x))return {};
        in>>std::ws;
    }
    if(version>=23&&!in.eof()&&in.peek()=='@'&&data.compare(size_t(in.tellg()),7,"@BROWSE")==0){
        if(!game->shop.readBrowse(in,room==int(Location::Store)))return {};
        in>>std::ws;
    }
    if(version>=23&&!in.eof()&&in.peek()=='@'&&data.compare(size_t(in.tellg()),10,"@AFTERBELL")==0){
        std::string tag;
        if(!(in>>tag)||tag!="@AFTERBELL"||room!=int(Location::Store)||game->shop.away||
           !game->shop.rang||game->shop.greeting||game->shop.greetingMessage)return {};
        game->shop.afterBell=true;
        in>>std::ws;
    }
    if(version>=23&&!in.eof()&&in.peek()=='@'&&data.compare(size_t(in.tellg()),5,"@SHOP")==0){
        std::string tag;
        long long seed;
        if(!(in>>tag>>seed)||tag!="@SHOP"||seed<0||seed>4294967295LL)return {};
        game->shop.visitSeed=unsigned(seed);
        in>>std::ws;
    }
    if(version>=23&&!in.eof()&&in.peek()=='@'&&data.compare(size_t(in.tellg()),7,"@ERRAND")==0){
        std::string tag;
        if(!(in>>tag)||tag!="@ERRAND")return {};
        game->shop.errand=true;
        in>>std::ws;
    }
    if(version>=23&&!in.eof()&&in.peek()=='@'&&data.compare(size_t(in.tellg()),12,"@STORETOPICS")==0){
        std::string tag;
        int flags;
        if(!(in>>tag>>flags)||tag!="@STORETOPICS"||flags<1||flags>3)return {};
        game->shop.askedSpray=bool(flags&1);
        game->shop.askedFile=bool(flags&2);
        if((game->shop.askedFile&&!game->estateState.raided)||(game->shop.askedSpray&&!game->prison.asked))return {};
        in>>std::ws;
    }
    if(version>=23&&!in.eof()&&in.peek()=='@'&&data.compare(size_t(in.tellg()),7,"@CAUGHT")==0){
        std::string tag;
        if(!(in>>tag))return {};
        if(tag!="@CAUGHT"){
            if(tag.size()!=9||tag[7]!=':'||tag[8]<'1'||tag[8]>'7')return {};
            game->shop.interceptions=tag[8]-'0';
        }
        game->shop.caughtLeaving=true;
        in>>std::ws;
    }
    if(version>=23&&!in.eof()&&in.peek()=='@'&&data.compare(size_t(in.tellg()),6,"@HOUSE")==0){
        std::string tag;
        if(!(in>>tag)||tag!="@HOUSE")return {};
        game->housePath.discovered=true;
        in>>std::ws;
    }
    if(version>=23&&!in.eof()&&in.peek()=='@'&&data.compare(size_t(in.tellg()),6,"@VISIT")==0){
        std::string tag;
        if(!(in>>tag)||tag!="@VISIT")return {};
        game->visitAtHouse.heard=true;
        in>>std::ws;
    }
    // La ubicación y el sueño acreditan la visita en partidas antiguas.
    yard.yardVisited=room==int(Location::Mansion)||yard.asleep;
    if(version>=23&&!in.eof()&&in.peek()=='@'&&data.compare(size_t(in.tellg()),5,"@DOGS")==0){
        std::string tag;
        if(yard.yardVisited||!(in>>tag)||tag!="@DOGS")return {};
        yard.yardVisited=true;
        in>>std::ws;
    }
    if(version>=23&&!in.eof()&&in.peek()=='@'&&data.compare(size_t(in.tellg()),6,"@TROLL")==0){
        auto& toll=game->toll;
        std::string tag;
        if(room!=int(Location::Bridge)||toll.paid||!(in>>tag>>toll.idle>>toll.shout)||tag!="@TROLL"||
           toll.idle<1||toll.idle>bridge::Toll::warningDelay(3)||
           toll.shout<0||toll.shout>bridge::Toll::shoutDuration)return {};
        in>>std::ws;
    }
    if(version>=23&&!in.eof()&&in.peek()=='@'&&data.compare(size_t(in.tellg()),7,"@VOODOO")==0){
        std::string tag;
        if(room!=int(Location::Fortune)||!(in>>tag>>v.musicDelay)||tag!="@VOODOO"||
           v.musicDelay<0||v.musicDelay>fortune::Shop::cameraWait+fortune::Shop::themeWait)return {};
        in>>std::ws;
    }
    if(version>=23&&!in.eof()&&in.peek()=='@'&&data.compare(size_t(in.tellg()),5,"@HOOK")==0){
        auto& a=h.animation;
        std::string tag;
        if(room!=int(Location::House)||!(in>>tag>>a.image>>a.remaining>>a.birdWait)||tag!="@HOOK"
           ||a.image<491||a.image>493||a.remaining<1||a.remaining>isla::ScriptClock::cycles(1)
           ||a.birdWait<0||a.birdWait>a.longest||(a.birdWait>0)!=(h.phase==hook::House::Phase::Bird))return {};
        in>>std::ws;
    }
    if(version>=23&&!in.eof()&&in.peek()=='@'&&data.compare(size_t(in.tellg()),9,"@VUDUEXIT")==0){
        std::string tag;
        if(room!=int(Location::Street)||!(in>>tag>>v.streetClose)||tag!="@VUDUEXIT"||
           v.streetClose<1||v.streetClose>fortune::Shop::themeWait)return {};
        in>>std::ws;
    }
    if((room==60||room==43)&&version>=23&&!in.eof()&&in.peek()=='@'&&data.compare(size_t(in.tellg()),8,"@GYMDOOR")==0){
        std::string tag;
        if(!(in>>tag)||tag!="@GYMDOOR")return {};
        game->training.doorOpen=true;
        in>>std::ws;
    }
    if(room==int(Location::EarlyChurch)&&version>=23&&!in.eof()&&in.peek()=='@'&&data.compare(size_t(in.tellg()),8,"@CANDLES")==0){
        auto& lights=game->landing.atlas.wedding.lights;
        std::string tag;
        int flames;
        if(!(in>>tag>>flames>>lights.wait)||tag!="@CANDLES"||flames<0||flames>255||
           lights.wait<0||lights.wait>=isla::ScriptClock::cycles(1))return {};
        lights.flames=unsigned(flames);
        in>>std::ws;
    }
    if(room==31&&version>=23&&!in.eof()&&in.peek()=='@'&&data.compare(size_t(in.tellg()),8,"@TORCHES")==0){
        std::string tag;
        if(!(in>>tag)||tag!="@TORCHES"||!cell.readLights(in))return {};
        in>>std::ws;
    }
    if(room==52&&version>=23&&!in.eof()&&in.peek()=='@'&&data.compare(size_t(in.tellg()),6,"@FLAGS")==0){
        std::string tag;
        if(!(in>>tag)||tag!="@FLAGS"||!game->flags.read(in))return {};
        in>>std::ws;
    }
    bool savedFireflies=false;
    if(woods::contains(room)&&version>=23&&!in.eof()&&in.peek()=='@'&&data.compare(size_t(in.tellg()),6,"@FLIES")==0){
        std::string tag;
        if(!(in>>tag)||tag!="@FLIES"||!game->fireflies.read(in))return {};
        savedFireflies=true;
        in>>std::ws;
    }
    int savedPan=-1;
    if(room==52&&version>=23&&!in.eof()&&in.peek()=='@'&&data.compare(size_t(in.tellg()),9,"@CLEARING")==0){
        std::string tag;
        int goal;
        if(!(in>>tag>>savedPan>>goal)||tag!="@CLEARING")return {};
        const int right=clearing::background.width-320;
        if(savedPan<0||savedPan>right||(goal!=0&&goal!=right)||goal!=clearing::cameraTarget(pos.x,goal))return {};
        game->clearingCamera=goal;
        in>>std::ws;
    }
    int savedFollow=-1;
    if(version>=23&&!in.eof()&&in.peek()=='@'&&data.compare(size_t(in.tellg()),7,"@FOLLOW")==0){
        std::string tag;
        auto& camera=game->followCamera;
        if(!(in>>tag>>savedFollow>>camera.tracking>>camera.wait)||tag!="@FOLLOW")return {};
        if(savedFollow<0||savedFollow%camera.strip||
           camera.wait<0||camera.wait>=camera.period)return {};
        in>>std::ws;
        if(!in.eof()&&in.peek()=='@'&&data.compare(size_t(in.tellg()),6,"@SLIDE")==0){
            if(!(in>>tag)||tag!="@SLIDE")return {};
            camera.moved=true;
            in>>std::ws;
        }
    }
    int dockArea=-1,dockGoal=-1;
    if(version>=23&&!in.eof()&&in.peek()=='@'&&data.compare(size_t(in.tellg()),9,"@DOCKAREA")==0){
        std::string tag;
        const auto& map=dock::scene.map;
        if(room!=int(Location::Dock)||!(in>>tag>>dockArea>>dockGoal)||tag!="@DOCKAREA")return {};
        // El último paso de hasta ocho píxeles puede terminar al otro lado del borde.
        if(dockArea<0||dockArea>=int(map.areas.size())||dockGoal<0||dockGoal>=int(map.areas.size())
           ||nearest(map,pos,dockArea).distance>68||nearest(map,pos,dockGoal).distance>2)return {};
        in>>std::ws;
    }
    if(!onIsland&&!readTownOrder())return {};
    if(version>=23&&!in.eof()&&in.peek()=='@'&&data.compare(size_t(in.tellg()),10,"@MELEELIST")==0){
        std::string tag;
        if(aboard||!(in>>tag>>game->townScroll)||tag!="@MELEELIST"||game->townScroll<0||
           game->townScroll!=game->townOffset())return {};
        game->townList=true;
        in>>std::ws;
    }
    if(version>=23&&!in.eof()&&in.peek()=='@'&&data.compare(size_t(in.tellg()),6,"@HEAD1")==0){
        std::string tag;
        if(!(in>>tag)||tag!="@HEAD1"||!Coast::townHeadRoom(Location(room)))return {};
        game->initialHead=true;
        in>>std::ws;
    }
    if(version>=23&&!in.eof()&&in.peek()=='@'&&data.compare(size_t(in.tellg()),6,"@CARGO")==0){
        if(!departure::onShip(Location(room))||!game->readCargoOrder(in))return {};
        in>>std::ws;
    }
    if(version>=23&&!in.eof()&&data.compare(size_t(in.tellg()),8,"@WINDOWS")==0){
        std::string tag;
        int windows;
        auto& street=game->town;
        if(!(in>>tag>>windows>>street.lightsWait)||tag!="@WINDOWS"||windows<0||windows>=1024||
           street.lightsWait<1||street.lightsWait>450)return {};
        for(int i=0;i<10;++i)street.lights[i]=(windows&(1<<i))!=0;
        in>>std::ws;
    }
    if(version>=23&&!in.eof()&&data.compare(size_t(in.tellg()),6,"@CYCLE")==0){
        std::string tag;
        if(!(in>>tag)||tag!="@CYCLE")return {};
        if(room==int(Location::Shore)){
            auto& time=game->cablePalette.colorTime;
            if(!(in>>time)||time<0||time>=isla::ScriptClock::cycles(2))return {};
        }else if(room==int(Location::Maze)||room==int(Location::HellHall)){
            auto& lights=game->landing.lights;
            lights.previous=Location(room);
            if(!(in>>lights.cursor>>lights.phase>>lights.slow>>lights.fast)||
               lights.cursor<0||lights.cursor>=lights.period(lights.previous)||
               lights.phase<0||lights.phase>=isla::ScriptClock::cycles(1)||
               lights.slow<0||lights.slow>=6||lights.fast< -1||lights.fast>=3||
               (lights.previous==Location::Maze&&lights.fast!=lights.slow%3))return {};
        }else return {};
        in>>std::ws;
    }
    std::optional<int> savedGuide;
    if(version>=23&&!in.eof()&&data.compare(size_t(in.tellg()),6,"@GUIDE")==0){
        std::string tag;
        int age;
        int minimum=room==int(Location::HellHall)?-isla::ScriptClock::cycles(1):0;
        if(!(in>>tag>>age)||tag!="@GUIDE"||!game->landing.atlas.caves.equipped||
           !departure::CaveLighting::underground(Location(room))||age<minimum||age>1000000000)return {};
        if(in.peek()==':'){
            char separator;int expression;
            if(!(in>>separator>>expression)||expression!=5)return {};
            game->landing.atlas.caves.spoke=true;
        }
        savedGuide=age;
        in>>std::ws;
    }
    if(version>=23&&!in.eof()&&data.compare(size_t(in.tellg()),6,"@WATER")==0){
        if(!pier::readWater(in,*game,room))return {};
        in>>std::ws;
    }
    if(version>=23&&!in.eof()&&in.peek()=='@'){
        if(!game->shop.away||!game->trail.read(in,forest))return {};
        in>>std::ws;
    }
    if(!in.eof())return {};
    if(weddingRoom(Location(room))){
        auto& atlas=game->landing.atlas;
        const auto& w=atlas.wedding;
        if(!atlas.home.learned||!atlas.home.bottle||room==78)return {};
        if(room!=83&&!w.pierClear)return {};
        if((room==134||room==45)&&!w.streetClear)return {};
        if((room==83&&w.streetClear)||((room==83||room==135)&&w.door))return {};
        if(w.revealed!=(room==45||room==159)||(w.revealed&&(!w.door||!w.streetClear)))return {};
        if(room==159&&!w.finale.active())return {};
        if(room==45&&!w.finale.active())atlas.wedding.finale.begin();
    }
    if((room==65||room==39||room==70||aboardGhost(Location(room)))&&!game->landing.atlas.gate.opened)return {};
    if(room==39&&game->landing.atlas.caves.map.areas.empty())return {};
    // Las partidas anteriores podían contener una pista sin el objeto 311.
    if(room==39&&!game->landing.atlas.tribe.guide){
        auto& caves=game->landing.atlas.caves;
        caves.target=0;
        caves.clearSearch();
    }
    if(room==71&&!game->landing.atlas.ghosts.oiled)return {};
    if(room==72&&(!game->landing.atlas.ghosts.open||pos.x<180))return {};
    if(room==74&&(!game->landing.atlas.magnet.hatch||(!game->landing.atlas.magnet.fed&&pos.x>150)))return {};
    if(aboardGhost(Location(room))&&(!game->landing.atlas.navigatorTalk.worn||game->landing.atlas.caves.equipped))return {};
    if((room==70||aboardGhost(Location(room)))&&game->landing.atlas.caves.progress!=6)return {};
    if((room==12||room==69)&&!hasPlaza)return {};
    if((room==25||room==27||game->landing.atlas.notes>63)&&!hasVillage)return {};
    if(onIsland){
        const auto& atlas=game->landing.atlas;
        if((atlas.notes&atlas.palmWarning)&&!(atlas.notes&atlas.secondMemo))return {};
        if((atlas.notes&atlas.secondMemo)&&(!atlas.shot.used||
            (!(atlas.notes&atlas.palmWarning)&&game->landing.bunch==departure::Landing::Bunch::OnPalm)))return {};
    }
    if((room==11||room==16)&&!hasPeak)return {};
    if(room==15&&!hasRiver)return {};
    if(onIsland&&room!=2&&room!=18&&room!=20&&room!=21&&!hasAtlas)return {};
    if(game->training.trained&&!game->shop.blade.paid)return {};
    if(version>=10&&((c.attempts&&!game->training.record.eligible())
       ||(c.hasShirt(game->barTalk.memory)&&(!c.attempts||game->training.record.victories<4))))return {};
    if((yard.seasoned&&game->food.place[Kitchen::Meat]==Kitchen::Counter)
        ||(yard.fishSeasoned&&game->food.place[Kitchen::Fish]==Kitchen::Counter))return {};
    const auto& here=room==7&&game->supplies.moved?departure::cabinWithChest():room==48&&pole.far?shore::farSide:room==53&&yard.raided?estate::foyer::broken:room==36&&!yard.asleep?estate::guarded:room==57&&!game->toll.paid?bridge::closed:*findRoom(room,forest);
    if(pos.x< -64||pos.y<0||pos.x>here.background.width+32||pos.y>here.background.height+32)return {};
    if(perched){
        if(room!=48||pos!=pole.perch())return {};
        game->pole.phase=shore::Pole::Phase::Perched;
    }else if(nearest(onIsland?game->landing.atlas.terrain(Location(room)):here.map,pos).distance>2)return {};
    if(room==18){
        auto& gap=game->landing.gap;
        gap.level=departure::CrackPuzzle::floorOf(nearest(here.map,pos).area);
        if((gap.level>=1&&!gap.first)||(gap.level==2&&!gap.second))return {};
    }
    game->exploreLookout();
    if(!game->landing.restoreFruit())return {};
    m.legacySeed=seed;
    if((room==39||room==70||aboardGhost(Location(room)))&&game->landing.atlas.tribe.guide)game->cabin.page=3;
    if(room==80&&game->landing.atlas.hasFortItems())game->cabin.page=6;
    if(room==73||room==75||room==74)game->cabin.page=4;
    if(room==77&&game->landing.atlas.magnet.grease)game->cabin.page=4;
    if((room==75||room==71)&&game->landing.atlas.magnet.tools)game->cabin.page=5;
    if(room==72)game->cabin.page=game->landing.atlas.magnet.key?4:0;
    if(game->landing.atlas.cargo.root)game->cabin.page=5;
    game->hero.pos=pos;
    if(room==38)game->resetLookoutPath();
    game->hero.facing=Direction(face);
    if(room==12&&game->landing.atlas.gate.held)game->hero.pose=12;
    game->guard.facing=Direction(guard);
    game->location=Location(room);
    if(room==159)game->landing.atlas.wedding.finale.placeHero(game->hero);
    if(savedGuide){
        auto& guide=game->landing.atlas.caves;
        guide.headFacing=game->hero.facing;
        guide.headPose=guide.guidePose(game->location,game->hero);
        guide.headTick=*savedGuide;
    }
    if(!townOrder.empty()&&!game->restoreTownOrder(townOrder))return {};
    if(onIsland&&!game->restoreLuggage(luggage))return {};
    if(!islandOrder.empty()&&!game->restoreIslandOrder(islandOrder))return {};
    if(game->islandList&&game->islandScroll!=game->islandOffset())return {};
    if(room==61||c.met||game->visitAtHouse.heard)game->housePath.discovered=true;
    // Las partidas de 0.44 podían terminar justo después de la despedida.
    if(room==70&&game->landing.atlas.home.learned)game->landing.atlas.home.resumeCrew(game->hero);
    if(woods::contains(room)&&!savedFireflies)game->fireflies.legacy(room);
    if(room==85){
        if(!game->road.visits)game->enterRoad();
        else if(game->road.count&&(game->barTalk.memory.allTrials()||game->trail.room()))return {};
    }
    game->screen.camera=std::clamp(pos.x-160,0,here.background.width-320);
    if(savedFollow>=0){
        if(savedFollow>here.background.width-320)return {};
        if(room==int(Location::Bar)){
            if(game->followCamera.tracking||game->followCamera.moved)return {};
        }else if(!game->followsHero())return {};
    }
    if(game->followsHero())game->screen.camera=savedFollow<0?
        game->followCamera.initial(pos.x,here.background.width):savedFollow;
    if(room==int(Location::Plaza)&&savedFollow<0&&pos==Point{224,136})game->screen.camera=0;
    if(room==135&&savedFollow<0&&pos.x>=299)game->screen.camera=160;
    if(room==int(Location::Dock)){
        game->dockPath.reset(game->hero,here);
        if(dockArea>=0){
            game->dockPath.trail.current=dockArea;
            game->dockPath.trail.destination=dockGoal;
        }
        int left=game->dockCamera.target(pos.x,game->screen.camera);
        if(savedFollow>=0&&savedFollow!=left)return {};
        game->screen.camera=left;
    }
    if(upperStreet){
        game->highArch.enter(pos.x,game->screen);
        if(savedFollow>=0){
            // Tras WaitForActor puede guardarse con el barrido aún en marcha.
            if(game->highArch.west?savedFollow>pos.x:savedFollow+320<=pos.x)return {};
            game->screen.camera=savedFollow;
        }
    }
    if(room==19)game->screen.camera=game->stew.seen&&pos.x>=320?192:std::min(game->stew.cameraLimit(),game->screen.camera);
    if(room==29)game->screen.camera=v.inside?176:0;
    if(room==37)game->screen.camera=160;
    if(room==28)game->screen.camera=savedFollow>=0?savedFollow:game->barCameraGoal();
    if(room==52){
        if(savedPan<0)game->clearingCamera=clearing::cameraTarget(pos.x,0);
        game->screen.camera=savedPan<0?game->clearingCamera:savedPan;
    }
    if(room==53&&cell.idol&&meeting.excuse<0)meeting.start(game->barTalk.memory);
    return game;
}

// F5 en la copia VGA vuelve a pedir la pista activa desde su principio.
// Los pases internos por loadGame conservan el instante exacto del guion.
inline std::unique_ptr<Coast> loadPlayerGame(const std::string& data){
    auto game=loadGame(data);
    if(!game)return {};
    if(game->plunge.underwater())game->plunge.resetMargin();
    if(game->location==Location::Chapter)game->chapterTicks=chapterDuration();
    auto* song=game->music();
    if(song==&endingMusic||song==&creditsMusic){
        int tick=song==&endingMusic?0:pier::PierMusic::loopAt;
        if(game->location==Location::Dock)game->plunge.theme.tick=tick;
        if(game->location==Location::LastYard)game->landing.atlas.wedding.finale.musicTick=tick;
    }
    return game;
}
}
