#pragma once
#include "game/partida.hpp"

namespace lookout::debug {
enum Stop { LookoutStart, DockStart, Tavern, StreetStart, Map, MansionStart,
            Jail, Carla, Fortune, Credit, Stan, Boarding,
            Cabin, Galley, Hold, Key, Recipe, Land, PartThree, Arrival, BeachStart, JungleStart, GroveStart, CrackStart, FortStart, RiverStart, TerraceStart, SummitStart, PondStart, RowStart, NorthStart, VillageStart, BowlStart, CaughtStart, HutStart, EscapeStart, EastStart, AloneStart, NoseStart, GateStart, IdolStart, OfferingStart, PickerStart, HermanStart, KeyBeach, EarStart, MouthStart, HallStart, GuideStart, LostStart, MazeStart, CrossingStart, SixthStart, CliffStart, GhostStart, BunksStart, HullStart, FeatherStart, TickleStart, JugStart, CaptainDoor, CaptainStart, KeyFound, HatchStart, RatStart, GreaseStart, RootStart, RootCliff, RootVillage, RootMonkey, BottleStart, GhostTalk, WeddingDock, WeddingPass, WeddingStreet, WeddingArch, WeddingDoor, WeddingVows, FinalTalk, FinalRhymes, FinalMap, FinalMachine, FinalYard, FinalBeer };
struct Destination { Stop stop; std::u32string_view title; Location room; Point point; };
inline constexpr Destination destinations[]{
    {LookoutStart,U"Mirador",Location::Lookout,{225,141}},
    {DockStart,U"Muelle",Location::Dock,{307,133}},
    {Tavern,U"Bar SCUMM",Location::Bar,{120,135}},
    {StreetStart,U"Calles del pueblo",Location::Street,{150,132}},
    {Map,U"Mapa de la isla",Location::Island,{76,120}},
    {MansionStart,U"Mansión de la gobernadora",Location::Mansion,{60,128}},
    {Jail,U"Otis en la cárcel",Location::Jail,{142,131}},
    {Carla,U"Reclutar a Carla",Location::Master,{85,131}},
    {Fortune,U"Tienda de vudú",Location::Fortune,{68,134}},
    {Credit,U"Pedir crédito",Location::Store,{135,134}},
    {Stan,U"Negociar con Stan",Location::Shipyard,{53,121}},
    {Boarding,U"Embarque",Location::Island,{76,120}},
    {Cabin,U"Camarote del capitán",Location::Cabin,{160,123}},
    {Galley,U"Cocina del barco",Location::Galley,{160,127}},
    {Hold,U"Bodega",Location::Hold,{160,127}},
    {Key,U"Camarote con la llave",Location::Cabin,{160,123}},
    {Recipe,U"Receta con ingredientes",Location::Galley,{160,127}},
    {Land,U"Isla a la vista",Location::Deck,{326,121}},
    {PartThree,U"Parte III",Location::Beach,{344,105}},
    {Arrival,U"Llegada a la playa",Location::Beach,{344,105}},
    {BeachStart,U"Explorar la playa",Location::Beach,{344,105}},
    {JungleStart,U"Mapa de la jungla",Location::Jungle,{149,136}},
    {GroveStart,U"El mono y los plátanos",Location::Grove,{89,101}},
    {CrackStart,U"La grieta y los remos",Location::Crack,{28,136}},
    {FortStart,U"El fuerte",Location::Fort,{225,127}},
    {RiverStart,U"El cauce del río",Location::River,{164,137}},
    {TerraceStart,U"La terraza y la nota",Location::Terrace,{252,122}},
    {SummitStart,U"La cima",Location::Summit,{114,134}},
    {PondStart,U"Charca con agua",Location::Pond,{150,142}},
    {RowStart,U"Remar desde el sur",Location::Jungle,{156,168}},
    {NorthStart,U"Mapa norte",Location::North,{250,154}},
    {VillageStart,U"Entrada al poblado",Location::Village,{506,133}},
    {BowlStart,U"Cuenco de fruta",Location::Village,{120,141}},
    {CaughtStart,U"Encuentro al salir",Location::Village,{257,140}},
    {HutStart,U"Choza de invitados",Location::Hut,{230,140}},
    {EscapeStart,U"Agujero en el suelo",Location::Hut,{100,140}},
    {EastStart,U"Mapa este",Location::East,{208,101}},
    {AloneStart,U"La nariz sin el mono",Location::Plaza,{626,132}},
    {NoseStart,U"Imitación del mono",Location::Plaza,{626,132}},
    {GateStart,U"Paso abierto",Location::Plaza,{699,126}},
    {IdolStart,U"Los ídolos",Location::Sanctuary,{186,120}},
    {OfferingStart,U"Regreso con el mini-ídolo",Location::Village,{257,140}},
    {PickerStart,U"Choza abierta",Location::Hut,{220,126}},
    {HermanStart,U"Devolver el recoge-plátanos",Location::Village,{448,139}},
    {KeyBeach,U"La llave y la barca",Location::NorthBeach,{125,110}},
    {EarStart,U"Oreja gigante",Location::Sanctuary,{300,122}},
    {MouthStart,U"Boca abierta",Location::Plaza,{876,80}},
    {HallStart,U"Pasillo de las setas",Location::HellHall,{64,82}},
    {GuideStart,U"El segundo folleto",Location::Village,{437,136}},
    {LostStart,U"Entrada sin guía",Location::HellHall,{904,96}},
    {MazeStart,U"Entrada con guía",Location::HellHall,{904,96}},
    {CrossingStart,U"Cruce de las cuevas",Location::Maze,{158,47}},
    {SixthStart,U"Sexta cueva",Location::Maze,{158,47}},
    {CliffStart,U"El acantilado",Location::Cliff,{110,96}},
    {GhostStart,U"Cubierta con collar",Location::GhostDeck,{271,103}},
    {BunksStart,U"Tripulaci\u00f3n dormida",Location::Bunks,{54,102}},
    {HullStart,U"Los pollos fantasma",Location::Hull,{74,98}},
    {FeatherStart,U"De vuelta con la pluma",Location::Bunks,{262,102}},
    {TickleStart,U"Segundas cosquillas",Location::Bunks,{137,103}},
    {JugStart,U"Jarra de grog fantasma",Location::Hull,{74,98}},
    {CaptainDoor,U"Puerta del capit\u00e1n",Location::GhostDeck,{85,116}},
    {CaptainStart,U"Br\u00fajula y llave",Location::CaptainRoom,{249,117}},
    {KeyFound,U"Llave del camarote",Location::CaptainRoom,{181,116}},
    {HatchStart,U"Escotilla cerrada",Location::Hull,{192,122}},
    {RatStart,U"Plato de las ratas",Location::Cellar,{63,118}},
    {GreaseStart,U"Tinaja de manteca",Location::Cellar,{145,126}},
    {RootStart,U"Ra\u00edz en la bodega",Location::Hull,{226,105}},
    {RootCliff,U"Salida con la ra\u00edz",Location::Cliff,{114,111}},
    {RootVillage,U"Regreso al poblado",Location::Village,{506,133}},
    {RootMonkey,U"Charla con el mono",Location::Village,{512,140}},
    {BottleStart,U"Botella de seltz",Location::Village,{512,140}},
    {GhostTalk,U"El barco ha partido",Location::Cliff,{110,96}},
    {WeddingDock,U"El muelle de Mêlée",Location::ReturnDock,{80,121}},
    {WeddingPass,U"El muelle despejado",Location::ReturnDock,{128,121}},
    {WeddingStreet,U"Camino de la iglesia",Location::ReturnStreet,{413,131}},
    {WeddingArch,U"El arco de la calle",Location::ReturnStreet,{299,128}},
    {WeddingDoor,U"Puerta de la iglesia",Location::ReturnHigh,{579,124}},
    {WeddingVows,U"Interrumpir la boda",Location::Church,{544,101}},
    {FinalTalk,U"LeChuck en el altar",Location::Altar,{136,132}},
    {FinalRhymes,U"Las seis réplicas",Location::Altar,{136,132}},
    {FinalMap,U"Vuelo sobre Mêlée",Location::Altar,{136,132}},
    {FinalMachine,U"La máquina de grog",Location::LastYard,{297,106}},
    {FinalYard,U"Cerveza en el suelo",Location::LastYard,{297,106}},
    {FinalBeer,U"Cerveza en la mano",Location::LastYard,{297,106}}
};

inline void trials(Coast& g){
    g.show.heard=g.show.agreed=g.show.paid=true;
    g.food.place[Kitchen::Pan]=g.food.place[Kitchen::Fish]=Kitchen::Consumed;
    g.food.outside=g.toll.paid=true;
    g.purse.balance=478;
    g.vendor.met=g.vendor.offered=g.vendor.owns=g.vendor.read=true;
    g.shop.spade.held=g.shop.spade.paid=g.shop.blade.held=g.shop.blade.paid=g.excavation.complete=true;
    auto& t=g.training;
    t.knocked=t.challenged=t.persuaded=t.paid=t.trained=true;
    t.record.known.attacks.set();
    t.record.known.replies.set();
    t.record.victories=4;
    g.carla.met=true;
    g.carla.attempts=1;
    g.barTalk.memory.trials.fill(tavern::Progress::Acquired);
    g.barTalk.memory.applicant=true;
    g.shop.mintUnlocked=g.shop.mintBought=g.prison.fresh=g.prison.met=true;
    g.prison.asked=g.prison.exchanged=g.prison.idol=true;
    g.estateState.raided=g.estateState.asleep=true;
    g.meeting.excuse=2;
    g.plunge.hasLetter=true;
}
inline void crew(Coast& g){
    g.voodoo.chicken=g.carla.recruited=g.prison.mugs.otisFree=true;
    g.house.met=g.house.named=g.house.tattoo=g.house.seen=g.house.recruited=true;
    g.hideoutSeen=g.shop.referred=true;
    g.yard.met=g.yard.card=g.yard.compass=true;
}
inline void purchase(Coast& g){
    g.yard.pitches=g.yard.seen=4;
    auto& trade=g.yard.trade;
    for(int i=0;i<5;++i)trade.chooseExtra(false);
    trade.walkAway();
    trade.offer(4000);
    trade.offer(5000);
    trade.offer(5000);
    g.shop.redeemed=true;
}
// Only mutate a temporary debug session. Each grant updates the real
// inventory fields and the prerequisite flags used when restoring a save.
struct Grant { std::u32string label; bool owned; bool toggle=false; bool preview=false; };
inline std::vector<Grant> grants(const Coast& g){
    std::vector<Grant> result{{U"100 doblones",false}};
    if(weddingRoom(g.location)){
        result.push_back({U"Regreso con Herman",g.landing.atlas.home.withHerman});
        return result;
    }
    if(g.onIsland()){
        result.push_back({U"Plátano de la playa",g.landing.banana});
        result.push_back({U"Otros cuatro plátanos",g.landing.visit.extra==4});
        result.push_back({U"Dos cuerdas",g.landing.gap.acquired()==3});
        result.push_back({U"Río y charca con agua",g.landing.atlas.water.flowing});
        if(g.location==Location::Village&&g.landing.atlas.tribe.key&&!g.landing.atlas.tribe.guide)
            result.push_back({U"Repetir el favor",g.landing.busy()});
        else if(g.location==Location::Cliff)result.push_back({U"Regreso con Herman",g.landing.atlas.home.withHerman});
        else if(g.location==Location::Fort||g.location==Location::Terrace||g.location==Location::Summit)
            result.push_back({U"Catalejo",g.landing.atlas.optic==departure::Atlas::Spyglass});
        else if(g.location==Location::Beach)
            result.push_back({U"Caída de plátanos",g.landing.bunch!=departure::Landing::Bunch::OnPalm});
        else result.push_back({U"Mini-ídolo",g.landing.atlas.tribe.idol||g.landing.atlas.tribe.accepted});
        if(g.location==Location::Plaza&&g.landing.atlas.gate.opened)
            result.push_back({U"Cierre y apertura de la boca",g.landing.busy()||!g.hero.path.empty(),false,true});
        if(g.location==Location::Jungle||g.location==Location::Crack)
            result.push_back({U"Grieta (modo 4)",g.landing.gap.mode4,true});
        if(g.location==Location::Terrace||g.location==Location::Summit)
            result.push_back({U"Barco hundido",g.landing.atlas.home.withHerman});
        if(g.location==Location::Fort)
            result.push_back({U"Visita de Herman",g.landing.atlas.visitor.fortReady});
    }else if(departure::onShip(g.location)){
        result.push_back({U"Diario y marcapágina",g.cabin.bookmark});
        result.push_back({U"Pluma y tinta",g.cabin.ink});
        result.push_back({U"Cereal y llave",g.supplies.identified});
        result.push_back({U"Receta y canela",g.supplies.paper});
        result.push_back({U"Cacerola, bandera, vino y cuerda",g.supplies.pan&&g.supplies.flag&&g.supplies.wine&&g.supplies.holdRope});
        if(g.location==Location::Hold)
            result.push_back({U"Olor de la bodega",g.supplies.smellDelay>0||!g.talk.pages.empty(),false,true});
    }else{
        result.push_back({U"Mapa",g.vendor.owns});
        result.push_back({U"Pollo de goma",g.voodoo.chicken});
        result.push_back({U"Pétalo amarillo",g.forest.petal});
        result.push_back({U"Pastillas de menta",g.shop.mintBought});
        result.push_back({U"Pala pagada",g.shop.spade.paid});
        if(g.location==Location::Dock)
            result.push_back({U"Transeúnte del muelle",!g.canPreviewDock(),false,true});
        if(g.location==Location::Island&&!g.road.active()&&!g.housePath.moving()&&!g.trail.room())
            result.push_back({U"Interior del gimnasio",false,false,true});
        if(g.location==Location::Master)
            result.push_back({U"Carla (modo 4)",g.carla.portraitMode4,true});
        if(g.location==Location::Shore)
            result.push_back({U"Paleta del cable",g.cablePalette.active(),true});
        if(g.location==Location::Bar){
            if(g.barTalk.guest==tavern::Guest::Vendor)
                result.push_back({g.barTalk.vendorFrame()==857?U"LS 201 · objeto 857":
                                  g.barTalk.vendorFrame()==854?U"LS 201 · objeto 854":U"Vendedor (LS 201)",
                                  g.barTalk.vendorLoopStart>=0,true});
            else if(g.barTalk.guest==tavern::Guest::Estevan)
                result.push_back({U"Esteban (objeto 897)",g.barTalk.estevanLayer,true});
            else result.push_back({U"Vendedor (modo 4)",g.barTalk.vendorMode4,true});
        }
        if(g.location==Location::Shipyard)
            result.push_back({U"Luces de Stan (LS 202)",g.yard.lights.active(),true});
    }
    return result;
}
inline void grant(Coast& g,int index){
    const auto list=grants(g);
    if(index<0||index>=int(list.size()))return;
    if(index==6&&(g.location==Location::Jungle||g.location==Location::Crack)){
        g.landing.gap.mode4=!g.landing.gap.mode4;
        return;
    }
    if(index==6&&g.location==Location::Dock){
        if(g.canPreviewDock())g.previewDock(g.dockPasser.choose());
        return;
    }
    if(index==6&&g.location==Location::Plaza){
        if(!list[index].owned)g.landing.atlas.gate.begin(departure::PlazaGate::PreviewMouth);
        return;
    }
    if(index==6&&g.location==Location::Bar){
        if(g.barTalk.guest==tavern::Guest::Vendor)g.barTalk.toggleVendorLoop();
        else if(g.barTalk.guest==tavern::Guest::Estevan)g.barTalk.estevanLayer=!g.barTalk.estevanLayer;
        else g.barTalk.vendorMode4=!g.barTalk.vendorMode4;
        return;
    }
    if(index==6&&g.location==Location::Island){
        // El interior solo se carga en la lección de SC 57 durante la partida.
        g.previewGym();
        return;
    }
    if(index==6&&g.location==Location::Master){
        g.carla.portraitMode4=!g.carla.portraitMode4;
        return;
    }
    if(index==6&&g.location==Location::Shore){
        g.cablePalette.toggle();
        return;
    }
    if(index==6&&g.location==Location::Shipyard){
        if(g.yard.lights.active())g.yard.lights.stop();
        else g.yard.lights.start(g.yard.busy());
        return;
    }
    if(list[index].owned)return;
    if(index==6&&g.location==Location::Hold){
        g.supplies.holdSmell=true;
        g.supplies.enterHold();
        return;
    }
    if(index==6&&g.location==Location::Fort){
        g.landing.atlas.visitor.fortReady=true;
        return;
    }
    if(index==6||(index==1&&weddingRoom(g.location))||(index==5&&g.location==Location::Cliff)){
        g.landing.atlas.home.withHerman=true;
        return;
    }
    if(index==0){
        g.purse.change(std::min(100,32767-g.purse.balance),0);
        if(g.onIsland())g.cabin.page=1;
        else if(departure::onShip(g.location))g.cabin.page=2;
    }else if(g.onIsland()){
        if(index==1)g.landing.banana=true;
        else if(index==2)g.landing.visit.extra=4;
        else if(index==5&&(g.location==Location::Fort||g.location==Location::Terrace||g.location==Location::Summit)){
            g.landing.atlas.optic=departure::Atlas::Spyglass;g.cabin.page=6;return;
        }
        else if(index==5&&g.location==Location::Beach){g.landing.dropFruit();return;}
        else if(index==5&&g.location==Location::Village&&g.landing.atlas.tribe.key&&!g.landing.atlas.tribe.guide){
            auto& atlas=g.landing.atlas;
            atlas.tribe.favor={};
            atlas.tribe.welcome(g.hero,atlas.home.withHerman);return;
        }
        else if(index==5){g.landing.atlas.tribe.idol=true;g.cabin.page=3;return;}
        else if(index==4){
            auto& atlas=g.landing.atlas;
            atlas.water.primed=false;atlas.water.flowing=true;
            if(g.location==Location::River||g.location==Location::Pond){
                g.landing.pending=0;g.hero.path.clear();
                g.hero.pos=nearest(atlas.terrain(g.location),g.hero.pos).point;
            }
            return;
        }
        else{
            g.landing.gap.held|=3&~g.landing.gap.acquired();
            g.cabin.page=2;return;
        }
        g.cabin.page=0;
    }else if(departure::onShip(g.location)){
        auto& s=g.supplies;
        if(index==1){g.cabin.book=g.cabin.bookmark=true;g.cabin.page=0;}
        if(index==2){g.cabin.pen=g.cabin.ink=true;g.cabin.page=1;}
        if(index==3||index==4){
            s.pantry=s.cereal=s.prize=s.identified=true;g.cabin.page=3;
            if(index==4)s.cupboard=s.moved=s.open=s.paper=true;
        }
        if(index==5){s.pan=s.flag=s.locker=s.wine=s.holdRope=true;g.cabin.page=4;}
    }else{
        if(index==1)g.vendor.met=g.vendor.offered=g.vendor.owns=true;
        if(index==2)g.voodoo.chicken=true;
        if(index==3)g.forest.petal=true;
        if(index==4)g.shop.mintUnlocked=g.shop.mintBought=true;
        if(index==5)g.shop.spade.held=g.shop.spade.paid=true;
    }
}
inline std::unique_ptr<Coast> create(const Destination& d){
    auto seed=std::make_unique<Coast>();
    auto& g=*seed;
    g.exploreLookout();
    g.location=d.stop==WeddingVows?Location::ReturnHigh:d.room;
    g.chapterShown=g.town.shipSeen=g.circusDiscovered=true;
    if(d.stop>=Jail)trials(g);
    if(d.stop>=Credit)crew(g);
    if(d.stop>=Stan){
        g.shop.askedJob=true;
        g.shop.safe.emplace(store::CreditPuzzle::Sequence{1,2,3,1},true);
    }
    if(d.stop>=Boarding)purchase(g);
    if(d.stop>=Cabin){
        g.shop.blade.held=g.shop.spade.held=g.prison.idol=false;
        g.cabin.door=true;
    }
    auto& s=g.supplies;
    if(d.stop>=Key){
        g.cabin.book=g.cabin.bookmark=g.cabin.pen=g.cabin.ink=true;
        s.pantry=s.cereal=s.prize=s.identified=true;
    }
    if(d.stop>=Recipe){
        s.cupboard=s.moved=s.open=s.paper=s.flag=s.locker=s.wine=s.pan=true;
        g.stew.portion=d.stop==Recipe;
    }
    if(d.stop>=Land){g.stew.added.set();g.stew.stirred=g.stew.seen=true;}
    if(d.stop==JungleStart)g.landing.visit.returnToTree();
    if(d.stop==GroveStart)g.landing.banana=true;
    if(d.stop==CrackStart)g.landing.gap.held=3;
    if(d.stop==FortStart)g.landing.atlas.fortSeen=true;
    if(d.stop>=RiverStart&&d.stop<=PondStart)g.landing.gap.held=2;
    if(d.stop==PondStart)g.landing.atlas.water.flowing=true;
    if(d.stop>=NorthStart&&d.stop<=EscapeStart){
        auto& state=g.landing;
        state.banana=true;
        state.gap.first=2;state.gap.second=1;state.gap.equipped=true;
        state.atlas.dock=Location::NorthBeach;
        auto& t=state.atlas.tribe;
        t.west=d.stop==BowlStart||d.stop==CaughtStart;
        if(d.stop>=CaughtStart){state.visit.extra=2;t.picked=true;}
        if(d.stop>=HutStart){t.encounters=1;t.replies=4;}
        if(d.stop==EscapeStart)t.skull=t.hole=true;
    }
    if(d.stop>=EastStart){
        auto& state=g.landing;
        state.banana=true;state.bunch=departure::Landing::Bunch::Taken;state.visit.extra=4;state.visit.fed=d.stop==AloneStart?0:5;
        state.visit.delivered=state.visit.fed?31u:0u;
        auto& atlas=state.atlas;
        atlas.tribe.picked=true;atlas.tribe.encounters=1;atlas.tribe.replies=4;
        atlas.tribe.skull=atlas.tribe.hole=atlas.tribe.escaped=true;
        state.gap.first=2;state.gap.second=1;state.gap.equipped=true;atlas.dock=Location::EastBeach;
        atlas.gate.latched=d.stop>=GateStart;
        if(state.visit.fed==5){
            atlas.monkeyRoom=Location::East;
            state.visit.tiny.pos=nearest(atlas.terrain(Location::East),{231,96}).point;
        }
        if(d.stop==OfferingStart){atlas.tribe.idol=true;atlas.tribe.west=true;}
    }
    if(d.stop>=PickerStart){
        auto& atlas=g.landing.atlas;
        atlas.tribe.accepted=true;atlas.tribe.replies|=1;
        atlas.tribe.picker=d.stop==HermanStart;
        atlas.tribe.key=d.stop>=KeyBeach;
        atlas.gate.opened=d.stop>=MouthStart;
        atlas.tribe.visitedHall=d.stop>=HallStart;
    }
    if(d.stop>=GuideStart){
        g.landing.atlas.tribe.favor.facts=departure::VillageFavor::Potion|departure::VillageFavor::Place|departure::VillageFavor::Promise;
        auto& atlas=g.landing.atlas;
        atlas.gate.mushrooms=true;
        atlas.tribe.guide=atlas.caves.equipped=d.stop>=MazeStart;
        if(d.stop==CrossingStart||d.stop==SixthStart){
            auto& c=atlas.caves;
            c.left=2;c.right=12;c.side=0;c.entry=509;c.rebuild();
            c.guide({158,47});c.progress=d.stop==SixthStart?5:0;
        }
        if(d.stop>=CliffStart)atlas.caves.progress=6;
        if(d.stop>=GhostStart){
            atlas.caves.equipped=false;
            auto& nav=atlas.navigatorTalk;
            nav.memory=nav.Met|nav.Asked;nav.pleas=4;nav.worn=true;
            atlas.cargo.feather=d.stop>=FeatherStart;
            atlas.cargo.tickles=d.stop>=JugStart?2:d.stop==TickleStart?1:0;
            atlas.cargo.jug=d.stop>=JugStart;
            atlas.ghosts.open=d.stop>=CaptainStart;
            atlas.magnet.key=d.stop>=KeyFound;
            atlas.magnet.hatch=atlas.magnet.unlocked=d.stop>=RatStart;
            atlas.magnet.fed=d.stop>=GreaseStart;
            if(d.stop>=RootStart){
                atlas.magnet.grease=atlas.magnet.tools=true;
                atlas.ghosts.oiled=atlas.ghosts.rightOpen=true;
                atlas.cargo.crate=atlas.cargo.root=true;
                if(d.room==Location::Village)atlas.caves.progress=0;
                atlas.home.bottle=d.stop>=BottleStart;
                if(d.stop>=WeddingDock){
                    atlas.caves.progress=0;atlas.home.learned=true;
                    atlas.wedding.pierClear=d.stop>=WeddingPass;
                    atlas.wedding.streetClear=d.stop>=WeddingArch;
                    atlas.wedding.door=d.stop>=WeddingVows;
                    if(d.stop>=FinalTalk){
                        using F=departure::Finale;
                        atlas.wedding.revealed=true;
                        auto& f=atlas.wedding.finale;
                        f.start(d.stop>=FinalYard?F::Ready:d.stop==FinalMachine?F::Trapped:d.stop==FinalRhymes?F::Rhymes:F::Retort);
                        f.beer=d.stop==FinalBeer;
                    }
                }
            }
        }
    }
    if(d.room==Location::Village||d.room==Location::Hut||d.room==Location::NorthBeach)
        g.landing.atlas.dock=Location::NorthBeach;
    if(d.stop==RowStart){
        auto& gap=g.landing.gap;
        gap.first=2;gap.second=1;gap.equipped=gap.rowing=true;
        g.landing.atlas.sector=departure::Atlas::Sea;
    }
    const auto& room=d.stop==MansionStart?estate::guarded:*findRoom(int(d.room),g.forest);
    g.hero.pos=nearest(g.onIsland()?g.landing.atlas.terrain(g.location):room.map,d.point).point;
    if(g.location==Location::Dock)g.dockPath.reset(g.hero,room);
    if(g.followsHero())g.screen.camera=g.followCamera.initial(g.hero.pos.x,room.background.width);
    if(d.stop==WeddingArch)g.screen.camera=160;
    if(g.location==Location::HighStreet)g.highArch.enter(g.hero.pos.x,g.screen);
    if(g.location==Location::Lookout)g.resetLookoutPath();
    g.hero.path.clear();
    auto result=loadGame(saveGame(g));
    if(!result)return {};
    if(d.stop==OfferingStart||d.stop>=HermanStart)result->cabin.page=3;
    if(d.stop==CaughtStart||d.stop==OfferingStart)result->hero.walk(departure::village::scene.map,{310,138});
    if(d.stop>=GhostStart)result->cabin.page=d.stop==CaptainStart?0:4;
    if(d.stop>=RootStart)result->cabin.page=5;
    auto& home=result->landing.atlas.home;
    if(d.stop==RootVillage)home.villageEntry(result->hero,result->location);
    if(d.stop==RootMonkey){home.start(departure::RootReturn::Monkey);result->hero.facing=Right;}
    if(d.stop==FinalMap)result->landing.atlas.wedding.finale.start(departure::Finale::Map);
    if(d.stop==WeddingVows){
        auto& w=result->landing.atlas.wedding;
        w.enter(result->hero,result->location,Location::Church,{145,142},Back);
        w.start(departure::Wedding::Ceremony);w.say(result->landing.text,"church004A",1);
    }
    if(d.stop==GhostTalk)home.cliffEntry(result->hero,result->location,result->landing.text);
    if(d.stop==GuideStart)result->cabin.page=1;
    if(d.stop==Stan)result->yard.enter(result->hero,true,result->purse,true);
    if(d.stop==Boarding)result->voyage.begin();
    if(d.stop==PartThree)result->landing.enter(departure::Landing::Flight);
    if(d.stop==GroveStart)result->landing.visit.pause=16;
    if(result->landing.gap.held)result->cabin.page=2;
    if(d.stop==Arrival)result->landing.enter(departure::Landing::Approach);
    return result;
}
}
