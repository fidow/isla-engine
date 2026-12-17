#pragma once

static void rutaBarco(Recorrido& r){
    using L=lookout::Location;
    using Trip=lookout::departure::PassageScene;
    auto& g=r.g;
    const auto& stock=g.supplies;
    int replies=0;
    for(int i=0;i<6000&&g.location!=L::Cabin;++i){
        g.step();
        if(!g.voyage.active())continue;
        if(!g.voyage.options().empty()){r.key('4');++replies;}
        else if(!g.voyage.pages.empty()||g.voyage.wait)r.click(90,38);
    }
    r.check(replies==2&&g.location==L::Cabin,"Zarpar y responder a la tripulación");
    auto settle=[&]{
        r.run(150);
        for(int i=0;i<60&&!g.talk.pages.empty();++i)r.click(90,38);
        r.check(g.talk.pages.empty()&&!g.pending&&g.hero.path.empty(),"Finalizar acción a bordo");
    };
    auto act=[&](char verb,int x,int y){
        r.key(verb);r.world(x,y);settle();
    };
    auto through=[&](int x,int y,L room){
        act('w',x,y);
        r.check(g.location==room,"Cambiar de estancia del barco");
    };
    settle();
    act('o',118,104);act('l',118,104);
    r.page(0);r.click(166,182);settle();
    act('p',157,74);act('p',149,86);
    r.check(g.cabin.bookmark&&g.cabin.ink,"Leer el diario y recoger la tinta");
    through(14,130,L::Deck);
    through(192,35,L::Mast);
    act('p',155,20);
    through(145,130,L::Deck);
    through(158,71,L::Passage);
    through(205,124,L::Hold);
    act('o',285,123);act('l',285,123);
    act('p',216,129);act('p',102,105);
    r.check(stock.flag&&stock.wine&&stock.holdRope&&g.stew.portion,"Bandera y suministros de bodega");
    through(201,56,L::Passage);
    through(235,78,L::Galley);
    act('p',96,99);act('o',59,64);act('p',78,75);
    r.key('o');r.click(166,156);settle();
    r.check(stock.pan&&stock.prize,"Cacerola y premio del cereal");
    through(25,92,L::Passage);
    through(271,55,L::Deck);
    through(109,60,L::Cabin);
    r.page(3);r.key('l');r.click(175,165);settle();
    r.key('u');r.click(175,165);r.world(272,92);settle();
    act('p',287,110);act('o',150,121);act('l',150,121);
    r.check(stock.identified&&stock.cupboard&&stock.paper,"Abrir el armario y registrar el baúl");
    r.click(165,174);
    r.check(stock.reading,"Leer la receta");
    r.click(160,100);
    through(14,130,L::Deck);
    through(158,71,L::Passage);
    through(235,78,L::Galley);

    auto mix=[&](int page,int row){
        auto count=g.stew.added.count();
        r.page(page);r.key('u');r.click(176,156+9*row);r.world(196,94);
        for(int i=0;i<200&&!g.crossing.busy()&&g.stew.added.count()==count;++i)g.step();
        r.check(g.stew.added.count()==count+1,"Añadir un ingrediente al caldero");
        if(!g.crossing.busy())settle();
    };
    mix(1,1);mix(4,3);mix(4,1);mix(3,0);
    mix(4,2);mix(3,4);mix(2,0);mix(3,3);
    r.check(g.crossing.stage==Trip::Vapour&&!g.stew.portion,"Vapores de la receta completa");
    bool woke=false;
    for(int i=0;i<1400&&g.crossing.busy();++i){
        g.step();
        if(!woke&&g.crossing.stage==Trip::Sleeping&&g.crossing.tick>=20){
            r.click(123,93);woke=true;
        }
    }
    r.check(woke&&!g.crossing.busy()&&!g.stew.seen,"Despertar antes de avistar la isla");
    r.page(3);r.key('u');r.click(165,174);
    r.check(g.food.selected==91,"Seleccionar el papel de la receta");
    r.world(192,116);settle();
    r.check(stock.flame&&g.cabin.page==5,"Prender el papel en el fuego de la cocina");
    r.key('u');r.click(165,165);
    r.check(g.food.selected==951,"Masa en llamas en la segunda fila");
    r.key('w');
    r.page(4);
    through(25,92,L::Passage);
    through(205,124,L::Hold);
    act('p',102,105);
    through(201,56,L::Passage);
    r.key('w');r.world(271,55);
    bool sighted=false;
    for(int i=0;i<520;++i){
        g.step();
        sighted|=g.crossing.stage==Trip::Land;
    }
    g.draw();
    r.check(sighted&&g.stew.seen&&!g.crossing.busy()&&g.location==L::Deck,"Avistar Isla Mono");
    r.check(stock.holdRope&&g.stew.portion&&stock.pan&&stock.flame&&g.cabin.page==4,"Material para el disparo");
    r.key('u');r.click(165,193);r.world(272,85);settle();
    r.check(stock.fuse&&stock.cuts==1,"Cortar una mecha de la cuerda");
    r.key('u');r.click(165,183);r.world(303,63);settle();
    r.check(stock.loaded&&!g.stew.portion,"Cargar pólvora por la boquilla");
    auto saved=lookout::saveGame(g);
    auto copy=lookout::loadGame(saved);
    r.check(copy&&copy->supplies.loaded&&copy->supplies.fuse&&copy->supplies.flame&&
            copy->supplies.burnt==stock.burnBit(91),"Guardar el cañón preparado");
    // Ensayos sobre copias. La partida principal no se recarga ni se modifica.
    {
        Recorrido miss{*copy};
        miss.page(5);miss.key('u');miss.click(165,165);miss.world(242,76);
        for(int i=0;i<200&&!copy->supplies.burning;++i)copy->step();
        miss.check(copy->supplies.burning!=0,"Encender para el tiro en vacío");
        miss.run(107);
        miss.check(copy->supplies.burning&&!copy->supplies.blast,"La mecha sigue ardiendo");
        miss.run(1);copy->draw();
        miss.check(copy->supplies.blast&&!copy->supplies.fuse&&!copy->supplies.loaded,
                   "Disparo en vacío al agotarse la mecha");
        miss.run(14);
        miss.check(!copy->supplies.blast&&copy->location==L::Deck,"Fin de la humareda");
        miss.page(4);miss.key('u');miss.click(165,193);miss.world(272,85);miss.run(130);
        miss.check(copy->supplies.cuts==2&&copy->supplies.fuse,"Reponer la mecha");
        miss.page(5);miss.key('u');miss.click(165,165);miss.world(242,76);
        for(int i=0;i<200&&!copy->supplies.burning;++i)copy->step();
        miss.check(copy->supplies.burning!=0,"Encender sin pólvora");
        miss.key('u');miss.world(303,63);miss.run(85);
        miss.check(!copy->supplies.fuse&&!copy->supplies.launch&&copy->location==L::Deck,
                   "El cañón descargado no lanza al jugador");
    }
    {
        auto shortcut=lookout::loadGame(saved);
        Recorrido pan{*shortcut};
        pan.page(4);pan.key('u');pan.click(165,156);
        pan.run(170);
        pan.check(shortcut->location==L::Beach,"Encender y disparar al usar la cacerola");
    }
    r.page(5);r.key('u');r.click(165,165);r.world(242,76);
    for(int i=0;i<150&&!stock.burning;++i)g.step();
    r.check(stock.burning&&lookout::saveGame(g).empty(),"Encender la mecha");
    r.key('u');r.world(303,63);
    bool helmet=false;
    for(int i=0;i<320&&g.location==L::Deck;++i){
        g.step();
        if(stock.launch>0){g.draw();helmet=true;}
    }
    r.check(helmet&&g.location==L::Beach&&g.landing.stage==lookout::departure::Landing::Flight,
            "Disparar el cañón hacia Isla Mono");
}
