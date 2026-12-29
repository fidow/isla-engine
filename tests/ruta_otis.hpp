#pragma once

static void rutaOtis(Recorrido& r){
    using L=lookout::Location;
    auto& g=r.g;
    const auto& mugs=g.prison.mugs;
    const bool first=!g.house.recruited&&!g.carla.recruited;
    r.check(g.location==L::Dock&&g.plunge.hasLetter&&!mugs.otisFree&&g.hideoutSeen!=first,
            "Muelle con la carta antes de liberar a Otis");
    // El reloj del grog sigue corriendo mientras Guybrush cruza el pueblo.
    auto go=[&](int x,int y,bool right=false){
        r.click(x,y,right);
        for(int i=0;i<500;++i){
            r.step();
            if(g.pending||g.service.crossing||g.pourTicks||!g.hero.path.empty()||g.town.busy())continue;
            if(g.location==L::Bar&&g.screen.camera!=(g.hero.pos.x<320?0:320))continue;
            r.dibujar();
            return;
        }
        r.check(false,"Trayecto con las jarras");
    };
    if(!g.doorOpen)go(715-g.screen.camera,105,true);
    go(715-g.screen.camera,105);
    r.check(g.location==L::Bar,"Volver al bar tras el secuestro");
    go(110,102,true);go(180,118,true);go(270,102,true);
    go(313,65);go(70,110,true);go(160,110,true);
    for(int id=373;id<=377;++id)
        r.check(mugs.state(id)==lookout::grog::State::Empty,"Recoger las cinco jarras");
    if(!g.service.open)go(285,91,true);
    go(285,91);
    r.check(g.location==L::Kitchen&&g.showMugs,"Entrar en la cocina con las jarras");
    r.click(171,155);go(17,124);
    r.check(mugs.active()==373&&mugs.warned,"Llenar la primera jarra");
    r.click(4,135); // Avanzar el aviso de que la jarra se funde.
    go(37,100);go(4,64);go(51,85);
    r.check(g.location==L::Dock,"Salir al muelle con el grog");
    auto pour=[&](int row){
        r.click(170,155+9*row);r.click(170,164+9*row);
        r.check(mugs.active()==374+row,"Trasvasar el grog a una jarra vacía");
    };
    pour(0);
    go(300,135);go(300,135);
    for(int i=0;i<30&&g.screen.camera<688;++i)r.step();
    go(310,100);
    r.check(g.location==L::Street,"Llegar a la calle baja con el grog");
    go(5,130);go(10,125);
    go(160-g.screen.camera,72);
    r.check(g.location==L::HighStreet,"Subir al pueblo con el grog");
    pour(1);
    for(int i=0;i<5&&g.screen.camera>455;++i)go(18,115);
    go(462-g.screen.camera,66);
    r.check(g.location==L::Jail,"Entrar en la cárcel con el grog");
    r.click(170,173);go(77,95);
    r.check(mugs.otisFree&&!mugs.ratFree,"Disolver la cerradura de Otis");
    r.check(mugs.state(376)==lookout::grog::State::Empty&&mugs.state(377)==lookout::grog::State::Empty,
            "Conservar las dos últimas jarras tras los dos trasvases de la ruta VGA");
    for(int i=0;i<5000&&g.prison.active();++i)r.step();
    r.check(!g.prison.active(),"Terminar la conversación con Otis");
    go(265,95);
    if(first)r.check(g.location==L::Ship&&g.showHideout,"Interludio del primer recluta");
    else r.check(g.location==L::HighStreet,"No repetir el interludio al liberar a Otis");
    for(int i=0;i<8000&&g.location==L::Ship;++i)r.step();
    r.check(g.location==L::HighStreet&&g.hideoutSeen,"Regreso a la calle alta");
    for(int i=0;i<3&&g.location==L::HighStreet;++i)go(300,135);
    r.run(60);
    r.check(g.location==L::Street&&g.screen.camera<=231&&g.hero.path.empty()&&
            !g.pending&&g.talk.pages.empty()&&!g.town.busy(),"Calle baja frente a la tienda de vudú");
}
