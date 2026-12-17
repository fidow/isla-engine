#pragma once

inline void rutaFantasma(Recorrido& r){
    using L=lookout::Location;
    const auto& g=r.g;
    const auto& atlas=g.landing.atlas;
    const auto& nav=atlas.navigatorTalk;
    const auto& cargo=atlas.cargo;
    const auto& magnet=atlas.magnet;
    r.check(g.location==L::Cliff&&atlas.caves.progress==6&&!atlas.caves.equipped,
            "Llegar al acantilado con la cabeza guardada");
    r.check(atlas.tribe.guide&&g.yard.compass&&!nav.worn,"Cabeza de navegante y brújula");

    auto use=[&](int page,int row){
        r.page(page);
        r.key('u');
        r.click(166,156+row*9);
    };
    auto world=[&](int x,int y,L destination){
        r.world(x,y);
        r.wait();
        r.check(g.location==destination,"Destino en el barco fantasma");
    };
    // Preguntar por el collar y agotar la serie de ruegos.
    r.page(3);
    r.key('t');
    r.click(166,193);
    for(int answer=0;answer<5;++answer){
        for(int i=0;i<1200&&!g.landing.text.empty();++i)r.run(1);
        r.check(nav.active&&g.landing.text.empty()&&nav.options().size()==4,
                "Esperar la respuesta del navegante");
        r.key('2');
    }
    r.wait();
    r.check(nav.allowed()&&!nav.active&&!nav.worn,"Obtener permiso para llevar el collar");
    use(4,0);
    r.wait();
    r.check(nav.worn,"Ponerse el collar");
    r.go(211,77,77);

    // La pluma permite hacer dos veces cosquillas al fantasma y quitarle la jarra.
    world(369,124,L::Bunks);
    r.go(271,72,75);
    r.key('p');
    world(200,115,L::Hull);
    r.check(cargo.feather,"Recoger la pluma");
    world(67,77,L::Bunks);
    for(int n=1;n<=2;++n){
        use(4,1);
        r.go(135,55,73);
        r.check(cargo.tickles==n,"Hacer cosquillas al fantasma");
    }
    r.key('p');
    r.go(63,95,73);
    r.check(cargo.jug,"Recoger la jarra de grog");
    r.go(39,70,77);

    // Acercarse al camarote por la izquierda para atraer la llave sin despertar al capitán.
    world(185,126,L::GhostDeck);
    r.key('o');
    world(70,80,L::GhostDeck);
    world(70,80,L::CaptainRoom);
    use(0,1);
    r.go(149,63,72);
    r.check(magnet.key,"Atraer la llave con la brújula");
    r.go(280,80,77);
    world(273,115,L::GhostDeck);
    world(360,124,L::Bunks);
    r.go(270,72,75);
    use(4,3);
    world(226,99,L::Hull);
    r.check(magnet.unlocked&&magnet.hatch,"Abrir la escotilla");
    world(226,99,L::Cellar);
    use(4,2);
    r.go(114,131,74);
    r.check(magnet.fed,"Dar grog a la rata");
    r.key('p');
    r.go(270,114,74);
    r.check(magnet.grease,"Recoger la manteca");
    r.go(53,78,75);
    world(78,65,L::Bunks);
    r.go(35,60,77);

    // Engrasar la puerta antes de entrar a por las herramientas.
    use(4,4);
    world(430,86,L::GhostDeck);
    r.check(atlas.ghosts.oiled,"Engrasar la puerta");
    r.key('o');
    world(430,86,L::GhostDeck);
    world(430,86,L::Brig);
    r.key('p');
    r.go(120,72,71);
    r.check(magnet.tools,"Recoger las herramientas");
    r.go(230,81,77);
    world(360,124,L::Bunks);
    r.go(270,72,75);
    use(5,0);
    world(312,88,L::Hull);
    r.check(cargo.crate&&!cargo.fanfare,"Abrir la caja de la raíz");
    r.key('l');
    world(321,88,L::Hull);
    r.check(cargo.root,"Encontrar la raíz vudú");
    world(146,103,L::Hull);
    world(67,77,L::Bunks);
    r.go(39,70,77);
    r.check(nav.worn&&cargo.root,"Regresar a cubierta con la raíz");
}
