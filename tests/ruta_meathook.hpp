#pragma once

static void rutaPollo(Recorrido& r){
    using L=lookout::Location;
    auto& g=r.g;
    auto walk=[&](int x,int y,bool right=false,int ticks=240){
        r.click(x,y,right);r.run(ticks);
    };
    r.check(g.location==L::Street,"Comenzar en la calle baja");
    if(!g.town.shopOpen){r.world(231,76,true);r.run(240);}
    r.world(231,76);r.run(240);
    r.check(g.location==L::Fortune,"Entrar en la tienda de vudú");
    r.key('p');walk(244,111,false,600);
    r.check(g.voodoo.chicken,"Recoger el pollo de goma");
    walk(101,76,true);walk(101,76);
    r.check(g.location==L::Street,"Salir de la tienda de vudú");
}
static void rutaSalirDelPueblo(Recorrido& r){
    using L=lookout::Location;
    auto& g=r.g;
    auto walk=[&](int x,int y,bool right=false,int ticks=240){
        r.click(x,y,right);r.run(ticks);
    };
    if(g.screen.camera<145)walk(313,132);
    r.world(437,85);r.run(320);
    r.check(g.location==L::Dock,"Volver al muelle desde la calle baja");
    for(int i=0;i<8&&g.location==L::Dock&&g.screen.camera>0;++i)walk(10,137);
    if(g.location==L::Dock)walk(15,75,false,480);
    r.check(g.location==L::Lookout,"Subir al mirador desde el muelle");
    r.click(300,72);
    for(int i=0;i<500&&g.location==L::Lookout;++i)r.step();
    r.check(g.location==L::Island,"Salir al mapa desde el mirador");
}
static void rutaMeathook(Recorrido& r){
    using L=lookout::Location;
    auto& g=r.g;
    auto& h=g.house;
    auto walk=[&](int x,int y,bool right=false,int ticks=240){
        r.click(x,y,right);r.run(ticks);
    };
    const bool first=!g.carla.recruited&&!g.prison.mugs.otisFree;
    r.check(g.location==L::Island&&g.voodoo.chicken&&g.hideoutSeen!=first,"Mapa antes de visitar a Meathook");
    r.melee(219,21);
    r.run(180);
    r.check(g.location==L::Shore,"Llegar a la costa de Meathook");

    auto cross=[&](int x,int y){
        for(int i=0;i<3&&g.estateState.showLoot;++i)r.click(87,193);
        r.click(17,192);
        r.check(g.food.selected==391,"Seleccionar el pollo de goma");
        walk(x,y,false,360);
    };
    cross(234,28);
    r.check(g.pole.far,"Cruzar el cable hacia la casa");
    walk(155,62);walk(238,46,true);walk(238,46);
    r.check(g.location==L::House&&!h.menu.empty()&&h.menu.front()=="news","Contar el secuestro a Meathook");
    r.key('1');r.run(1800);
    r.check(!h.speaking()&&h.menu.size()==4&&h.menu[2]=="gather","Proponer reunir una tripulación");
    r.key('3');r.run(4200);
    r.check(!h.busy()&&h.phase==lookout::hook::House::Phase::Door,"Llegar a la prueba de valor");
    walk(215,80,true,900);
    r.check(h.birdPanel(),"Abrir la jaula");
    walk(215,80,true,6000);
    r.check(g.location==L::Shore&&h.recruited,"Reclutar a Meathook tras tocar al loro");
    cross(173,51);
    r.check(!g.pole.far&&g.pole.returned,"Regresar por el cable");
    walk(264,122);r.click(8,138);
    for(int i=0;i<500&&g.location==L::Shore;++i)r.step();
    if(first){
        r.check(g.location==L::Ship&&g.showHideout&&g.fromShore,"Interludio al reclutar primero a Meathook");
        for(int i=0;i<8000&&g.location==L::Ship;++i)r.step();
    }
    r.check(g.location==L::Island&&g.hideoutSeen&&!g.fromShore,"Volver al mapa tras reclutar a Meathook");
}
