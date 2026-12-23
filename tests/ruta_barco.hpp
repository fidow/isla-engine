#pragma once

static void rutaBarco(Recorrido& r){
    using L=lookout::Location;
    using Trip=lookout::departure::PassageScene;
    auto& g=r.g;
    const auto& stock=g.supplies;
    int replies=0;
    for(int i=0;i<6000&&g.location!=L::Cabin;++i){
        r.step();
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
        for(int i=0;i<200&&!g.crossing.busy()&&g.stew.added.count()==count;++i)r.step();
        r.check(g.stew.added.count()==count+1,"Añadir un ingrediente al caldero");
        if(!g.crossing.busy())settle();
    };
    mix(1,1);mix(4,3);mix(4,1);mix(3,0);
    mix(4,2);mix(3,4);mix(2,0);mix(3,3);
    r.check(g.crossing.stage==Trip::Vapour&&!g.stew.portion,"Vapores de la receta completa");
    bool woke=false;
    for(int i=0;i<1400&&g.crossing.busy();++i){
        r.step();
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
        r.step();
        // Consumir el audio de bodega para que su prioridad no tape el cañonazo.
        if(g.effects.active())for(int n=0;n<isla::audio::sampleRate/30;++n)g.effects.sample();
        sighted|=g.crossing.stage==Trip::Land;
    }
    g.draw();
    r.check(sighted&&g.stew.seen&&!g.crossing.busy()&&g.location==L::Deck,"Avistar Isla Mono");
    r.check(stock.holdRope&&g.stew.portion&&stock.pan&&stock.flame&&g.cabin.page==4,"Material para el disparo");
    r.key('u');r.click(165,193);r.world(272,85);
    for(int t=0;t<150&&!stock.rigging;++t)r.step();
    r.check(lookout::saveGame(g).empty(),"No guardar a mitad del corte de mecha");
    r.key('w');r.world(158,71);
    r.check(!g.pending&&g.hero.path.empty(),"Esperar a que termine el corte antes de salir");
    for(int left=3;left>0;--left){
        r.check(stock.rigging==left&&g.hero.pose==10&&stock.fuse&&stock.cuts==1,
                "Instalar la mecha con un solo corte");
        r.step();
    }
    r.check(!stock.rigging&&!g.hero.pose&&stock.fuse&&stock.cuts==1,"Terminar de colocar la mecha");
    r.key('u');r.click(165,183);r.world(303,63);
    for(int t=0;t<150&&!stock.loading;++t)r.step();
    r.check(lookout::saveGame(g).empty(),"No guardar mientras se carga la boquilla");
    for(int left=9;left>0;--left){
        r.check(stock.loading==left&&g.hero.pose==12&&g.hero.facing==isla::Back&&
                !stock.loaded&&g.stew.portion,"Preparar la pólvora sin consumirla antes de tiempo");
        r.step();
    }
    r.check(!stock.loading&&!g.hero.pose&&stock.loaded&&!g.stew.portion,"Cargar pólvora por la boquilla");
    auto saved=lookout::saveGame(g);
    auto copy=lookout::loadGame(saved);
    r.check(copy&&copy->supplies.loaded&&copy->supplies.fuse&&copy->supplies.flame&&
            copy->supplies.burnt==stock.burnBit(91),"Guardar el cañón preparado");
    const auto& hiss=lookout::sounds::effect0030;
    const auto& shot=lookout::sounds::effect0029;
    auto ignite=[&](Recorrido& test){
        test.page(5);test.key('u');test.click(165,165);test.world(242,76);
        for(int i=0;i<200&&!test.g.supplies.burning;++i)test.step();
        test.check(test.g.supplies.burning==1&&test.g.effects.playing(hiss)&&lookout::saveGame(test.g).empty(),
                   "Encender la mecha");
    };
    // Ensayos sobre copias. La partida principal no se recarga ni se modifica.
    {
        auto retreat=lookout::loadGame(saved);
        r.check(bool(retreat),"Recuperar el cañón antes de salir de cubierta");
        Recorrido exit{*retreat};
        const auto& s=retreat->supplies;
        ignite(exit);
        exit.key('w');exit.world(158,71);
        for(int t=0;t<135&&retreat->location==L::Deck;++t)retreat->step();
        exit.check(retreat->location==L::Passage&&!retreat->effects.playing(hiss)&&
                   !s.burning&&s.loaded&&s.fuse&&s.cuts==1&&s.fusePose,
                   "Salir de cubierta detiene la cuenta sin reiniciar la animación");
        auto restore=lookout::loadGame(lookout::saveGame(*retreat));
        exit.check(restore&&restore->supplies.fusePose==s.fusePose&&!restore->supplies.burning,
                   "Conservar la pose sin volver a activar la cuenta al cargar");
        exit.key('w');exit.world(271,55);exit.run(150);
        exit.check(retreat->location==L::Deck&&!retreat->effects.playing(hiss)&&!retreat->effects.playing(shot)&&
                   !s.burning&&s.loaded&&s.fuse&&s.cuts==1&&s.fusePose>=72,
                   "Volver al cañón sin gastar pólvora ni cuerda");
        ignite(exit);
        exit.check(!s.fusePose,"Volver a encender reinicia la animación");
    }
    {
        Recorrido miss{*copy};
        ignite(miss);
        miss.run(134);
        miss.check(copy->supplies.burning==135&&!copy->supplies.blast&&copy->supplies.loaded&&
                   copy->effects.playing(hiss)&&!copy->effects.playing(shot),"La mecha sigue ardiendo");
        miss.run(1);
        miss.check(copy->supplies.blast==1&&!copy->supplies.fuse&&!copy->supplies.loaded&&
                   !copy->effects.playing(hiss)&&copy->effects.playing(shot),
                   "Disparo en vacío al agotarse la mecha");
        miss.run(20);
        miss.check(copy->supplies.blast==21,"Último cuadro de humo del cañón");
        miss.run(1);
        miss.check(!copy->supplies.blast&&copy->location==L::Deck,"Fin de la humareda");
        miss.page(4);miss.key('u');miss.click(165,193);miss.world(272,85);miss.run(130);
        miss.check(copy->supplies.cuts==2&&copy->supplies.fuse,"Reponer la mecha");
        ignite(miss);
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
    ignite(r);
    r.key('u');r.world(303,63);
    for(int t=0;t<135&&stock.launch<1;++t){
        int elapsed=stock.launch<0?-stock.launch-1:-1;
        int camera=g.screen.camera;
        r.step();
        if(elapsed>=0){
            r.check(g.screen.camera==std::min(192,camera+(elapsed%3?0:8)),
                    "La cámara del cañón solo avanza una franja cada tres pasos");
        }
    }
    const int initial=stock.burning;
    r.check(initial<=135&&initial+116>135,"La cuenta atrás vence durante el lanzamiento");
    auto actual=std::make_unique<isla::Screen>(g.screen);
    auto model=std::make_unique<isla::Screen>(*actual);
    for(int t=1;t<=117;++t){
        r.check(g.location==L::Deck&&stock.launch==t&&stock.fuse&&!stock.blast&&g.effects.playing(hiss),
                "Mantener la mecha durante la entrada en el cañón");
        r.check(stock.burning==initial+t-1&&stock.loaded==(stock.burning<=135),
                "Contar la mecha en paralelo sin disparar en vacío");
        r.check(g.effects.playing(shot)==(t>=100),"Sincronizar el cañonazo con el traje 80");
        actual->pixels.fill(0);model->pixels.fill(0);
        lookout::departure::drawCannon(*actual,-1,0,t);
        int frame=t<25?(t-1)/3:(t-25)/3+(t>=103);
        isla::Actor passenger{lookout::departure::cannonPassenger,{301,108},isla::Front,{},5*frame,t<25?6:7};
        passenger.render(*model,0,255,0);
        r.check(actual->pixels==model->pixels,"Cambiar del casco al vuelo al paso 25");
        g.draw();
        r.check(std::all_of(g.screen.pixels.begin()+320*144,g.screen.pixels.end(),[](auto p){return p==0xff000000;}),
                "SC 104 oculta verbos e inventario durante el lanzamiento");
        r.step();
    }
    r.check(!stock.launch&&!stock.burning&&!stock.fuse&&!g.effects.playing(hiss)&&
            g.location==L::Beach&&g.landing.stage==lookout::departure::Landing::Flight,
            "Disparar el cañón hacia Isla Mono");
}
