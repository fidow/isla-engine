#pragma once

inline void rutaMono(Recorrido& r){
    using L=lookout::Location;
    using Tribe=lookout::departure::VillageVisit;
    using Visit=lookout::departure::GroveVisit;
    const auto& state=r.g.landing;
    const auto& tribe=state.atlas.tribe;
    const auto& monkey=state.visit;
    r.check(r.g.location==L::Beach&&state.gap.equipped&&state.fruit()==3,"Playa con barca y tres plátanos");

    r.key('u');r.world(145,116);
    r.wait();
    r.check(r.g.location==L::Jungle&&state.gap.rowing,"Embarcar en la playa");
    r.go(302,2,5);
    r.go(61,3,6);
    r.go(266,157,132);
    r.go(100,40,6,true);
    r.go(116,51,25);
    for(int i=0;i<4&&!tribe.west;++i)r.go(8,137,25);
    r.check(tribe.west,"Alcanzar el lado oeste de la aldea");
    r.key('p');r.go(100,132,25);
    r.check(tribe.picked&&state.fruit()==5&&state.heldFruit()==31,"Recoger los dos plátanos de la aldea");

    // Esperar al menú de los aldeanos antes de contestar.
    r.click(300,139);
    for(int i=0;i<1800&&tribe.phase!=Tribe::Choose;++i)r.run(1);
    r.check(tribe.phase==Tribe::Choose,"Conversación con los aldeanos");
    r.key('3');
    r.wait();
    r.check(r.g.location==L::Hut&&state.fruit()==5,"Encierro con los cinco plátanos");
    r.key('p');r.go(95,128,27);
    r.check(tribe.skull,"Recoger la calavera");
    r.key('o');r.go(115,130,27);
    r.check(tribe.hole,"Abrir la salida bajo el tablón");
    r.go(115,130,6,true);
    r.check(tribe.escaped,"Escapar de la choza");

    r.go(266,157,132);
    r.go(100,111,6,true);
    r.go(300,196,5);
    r.go(76,197,2);
    r.go(151,148,20);
    r.check(!state.gap.rowing&&state.fruit()==5,"Desembarcar con los cinco plátanos");
    r.world(300,50);
    r.wait();
    r.check(r.g.location==L::Jungle,"Regresar a la selva");
    r.run(60);
    r.go(monkey.tiny.pos.x,monkey.tiny.pos.y,21);
    for(int i=1;i<=5;++i){
        for(int t=0;t<Visit::climbTicks&&monkey.motion==Visit::Climb;++t)r.run(1);
        constexpr int fruit[5]={273,274,275,298,299};
        r.item(fruit[i-1],'g');
        r.click(monkey.ape.pos.x,monkey.ape.pos.y-9-monkey.elevation());
        r.wait();
        r.check(monkey.fed==i&&state.fruit()==5-i,"Entregar un plátano al mono");
    }
    r.check(monkey.following&&!state.heldFruit(),"El mono sigue a Guybrush");
    r.go(25,94,2);
    r.go(124,3,4);
    r.go(308,132,5);
    r.check(state.atlas.monkeyRoom==L::East,"El mono acompaña al jugador al este");
    r.go(231,96,12);
    r.check(r.g.location==L::Plaza&&monkey.fed==5,"Llegar a la explanada con el mono");
}
