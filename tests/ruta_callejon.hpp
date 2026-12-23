#pragma once

static void rutaCallejon(Recorrido& r){
    using L=lookout::Location;
    auto& g=r.g;
    auto walk=[&](int x,int y,bool right=false){
        r.world(x,y,right);
        r.run(220);
    };
    auto& visit=g.encounter;
    r.check(g.location==L::HighStreet&&!visit.met,"Llegar al callejón antes de conocer al sheriff");
    walk(604,85,true);
    r.check(g.location==L::Alley&&visit.busy(),"Entrar en el callejón");
    for(auto phase:{lookout::alley::Encounter::Reply,lookout::alley::Encounter::Name}){
        for(int i=0;i<2000&&visit.options().empty();++i)r.step();
        r.check(visit.phase==phase&&visit.options().size()==3,"Esperar las preguntas del sheriff");
        r.key('1');
    }
    for(int i=0;i<2400&&visit.busy();++i)r.step();
    r.check(visit.met&&!visit.busy(),"Terminar la conversación con el sheriff");
    walk(45,99,true);
    r.check(g.location==L::HighStreet&&g.hero.pos==isla::Point{611,102},"Salir del callejón");

    walk(540,93,true);
    r.check(g.churchOpen,"Abrir la iglesia");
    walk(540,93);
    r.check(g.location==L::EarlyChurch&&g.music()==&lookout::churchMusic&&
            g.landing.atlas.wedding.phase==lookout::departure::Wedding::Free,
            "Visitar la iglesia antes de la boda");
    walk(155,104);
    r.check(g.location==L::EarlyChurch&&g.hero.pos.y<=106,"Caminar por la iglesia");
    walk(308,118);
    r.check(g.location==L::HighStreet&&g.churchOpen,"Regresar a la calle alta");
    walk(540,93,true);
    r.check(!g.churchOpen,"Cerrar la iglesia");
    // Recuperar el encuadre que usa rutaCompras para pulsar la puerta de la tienda.
    walk(675,131);
    r.check(g.location==L::HighStreet&&g.screen.camera==480,"Volver frente a la tienda");
}
