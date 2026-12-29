#pragma once

static void rutaCirco(Recorrido& r){
    using L=lookout::Location;
    using K=lookout::Kitchen;
    using Phase=lookout::circus::Phase;
    const auto& g=r.g;
    const auto& show=g.show;
    r.check(g.location==L::Island&&g.food.place[K::Pan]==K::Bag&&
            g.food.place[K::Meat]==K::Bag&&g.food.place[K::Fish]==K::Bag,
            "Llegar al mapa con la cacerola, la carne y el pescado");
    const int initial=g.purse.balance;
    r.click(135,86);r.run(500);
    r.check(g.location==L::Clearing&&g.initialHead,"Llegar al claro del circo con el traje recién cambiado");
    r.click(0,118);r.run(450);
    r.check(g.hero.pos==isla::Point{210,117},"Parada ante la curva de la carpa");
    r.click(93,60);
    auto menu=[&](Phase phase){
        for(int i=0;i<8000;i+=5){
            if(g.location==L::Tent&&show.phase==phase&&show.lines.empty())return;
            r.run(5);
        }
        r.check(false,"Esperar la siguiente decisión en el circo");
    };
    menu(Phase::Interrupt);
    r.check(!show.argument.empty()&&show.argument.current().cue==int(lookout::circus::Cue::argument1),
            "Iniciar la discusión al abrir el menú de la carpa");
    r.check(g.hero.pos==isla::Point{243,135}&&g.hero.facing==isla::Left,"Mirar a los hermanos al interrumpirlos");
    r.key('2');
    menu(Phase::Offer);r.key('1');
    menu(Phase::Helmet);r.key('2');
    menu(Phase::Give);
    r.check(show.agreed&&show.inventory(),"Aceptar la prueba del hombre bala");
    auto slots=g.inventorySlots();
    r.check(g.townList&&slots.size()==3,"Inventario en la carpa");
    // Coordenadas observadas al entregar el casco, incluidos ambos extremos.
    constexpr int ends[]={253,219,217};
    for(int i=0;i<3;++i){
        const auto& row=slots[i];
        int top=152+8*i;
        r.check(row.id==i&&row.contains({176,top})&&row.contains({ends[i]-1,top+7})
                &&!row.contains({175,top})&&!row.contains({ends[i],top})
                &&!row.contains({176,top-1})&&!row.contains({176,top+8}),
                "Límites de carne, cacerola y pescado");
    }
    r.check(g.pointedRow({170,175})<0&&g.pointedRow({176,160})==1,"Zona de selección del casco");
    r.item(333,'g');r.click(148,105);
    menu(Phase::Answer);
    r.check(g.hero.pos==isla::Point{317,122}&&g.hero.facing==isla::Front&&g.hero.pose==9,
            "Conservar la posición del cañón mientras el actor 11 representa la caída");
    r.check(g.food.place[K::Pan]==K::Consumed&&!show.paid,"Usar la cacerola como casco");
    r.key('2');
    for(int i=0;i<3000&&g.location==L::Tent;i+=5)r.run(5);
    r.run(90);
    r.check(g.location==L::Clearing&&show.paid&&g.purse.balance==initial+478,
            "Cobrar los 478 doblones en el circo");
    r.click(310,94);r.run(500);
    r.click(300,115);r.run(500);
    r.check(g.location==L::Island&&g.food.place[K::Meat]==K::Bag&&g.food.place[K::Fish]==K::Bag,
            "Volver al mapa conservando la carne y el pescado");
    r.check(g.hero.pos==isla::Point{132,87}&&g.hero.facing==isla::Left,
            "Orientarse hacia el camino al volver del circo por la entrada 867");
}
