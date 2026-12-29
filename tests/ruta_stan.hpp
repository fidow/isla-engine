#pragma once

struct Negociacion {
    Recorrido& r;
    void settle(){
        auto& g=r.g;
        auto& yard=g.yard;
        for(int i=0;i<8000;++i){
            if(!yard.busy()||(!yard.speaking()&&!yard.menu.empty()))return;
            r.step();
        }
        r.check(false,"Esperar la siguiente oferta de Stan");
    }
    void choose(const char* option){
        auto& yard=r.g.yard;
        settle();
        auto it=std::find(yard.menu.begin(),yard.menu.end(),option);
        if(it==yard.menu.end()){
            std::fprintf(stderr,"Falta %s. Opciones de Stan",option);
            for(auto& k:yard.menu)std::fprintf(stderr," %s",k.c_str());
            std::fprintf(stderr,"\n");
        }
        r.check(it!=yard.menu.end(),"Negociar con Stan");
        r.key(char('1'+(it-yard.menu.begin())));
    }
};

// Con la casa ya descubierta, el mapa permite regresar sin repetir el bosque.
static void rutaReclutarCarla(Recorrido& r){
    using L=lookout::Location;
    auto& g=r.g;
    if(g.location==L::Island){
        r.melee(96,48);r.run(700);
    }
    r.check(g.location==L::Master&&g.plunge.hasLetter,"Regresar a casa de Carla con la carta");
    for(int i=0;i<3&&g.screen.camera<144;++i){r.click(315,95);r.run(250);}
    r.click(240,66,true);
    for(int i=0;i<3;++i){
        for(int j=0;j<3200&&g.carla.options().empty();++j)r.step();
        r.check(!g.carla.options().empty(),"Explicar el secuestro a Carla");
        r.key('1');
    }
    r.run(2200);
    r.check(g.carla.recruited&&!g.carla.active(),"Reclutar a Carla");
    r.click(15,118);r.run(250);
    if(g.screen.camera){r.click(20,118);r.run(250);}
    r.click(9,119);
    for(int i=0;i<1000&&g.location==L::Master;++i)r.step();
    if(!g.house.recruited&&!g.prison.mugs.otisFree){
        r.check(g.location==L::Ship&&g.showHideout,"Interludio al reclutar primero a Carla");
        for(int i=0;i<8000&&g.location==L::Ship;++i)r.step();
    }
    r.check(g.location==L::Island&&g.hideoutSeen,"Volver de casa de Carla");
}

static void rutaConsulta(Recorrido& r){
    using L=lookout::Location;
    auto& g=r.g;
    r.melee(204,142);r.run(480);
    r.check(g.location==L::Shipyard&&g.yard.busy(),"Visitar el astillero");
    Negociacion stan{r};
    stan.settle();
    r.check(g.hero.pos==isla::Point{370,104}&&g.hero.facing==isla::Right&&g.screen.camera==296&&
            g.yard.stan.pos==isla::Point{425,104}&&g.yard.stan.facing==isla::Left,
            "Presentar los barcos al final del barrido");
    stan.choose("cheap");stan.choose("credit");stan.choose("reconsider");stan.choose("leave");
    stan.settle();
    r.check(g.location==L::Island&&g.shop.referred&&g.yard.compass&&g.yard.card,
            "Obtener la brújula y la recomendación de Stan");
    r.melee(66,124);r.run(540);
    r.check(g.location==L::Dock,"Volver al pueblo a pedir crédito");
    for(int i=0;i<6&&g.screen.camera<688;++i){r.click(305,138);r.run(190);}
    r.click(309,96);r.run(240);
    r.check(g.location==L::Street,"Volver a la calle del vendedor");
    r.click(5,130);r.run(240);r.click(10,125);r.run(240);
    r.world(160,72);r.run(280);
    r.check(g.location==L::HighStreet,"Cruzar el arco hacia la tienda");
    if(!g.shop.open){r.click(188,111,true);r.run(260);}
    r.click(188,111);r.run(280);
    r.check(g.location==L::Store,"Llegar a la tienda tras la visita a Stan");
    r.check(g.hero.pos==isla::Point{80,126}&&g.hero.facing==isla::Right,"Entrada por la puerta 401");
}

static void rutaStan(Recorrido& r){
    using L=lookout::Location;
    auto& g=r.g;
    auto& yard=g.yard;
    Negociacion stan{r};
    r.check(g.location==L::Shipyard&&g.shop.hasCredit(),"Llegar a Stan con la carta de crédito");
    int coins=g.purse.balance;
    stan.choose(yard.seen&4?"cheapAgain":"cheap");stan.choose("creditNote");stan.settle();
    auto aboard=[&](int left){
        return g.hero.pos==isla::Point{428,42}&&g.hero.facing==isla::Back&&g.screen.camera==left&&
               yard.stan.pos==isla::Point{435,40}&&yard.stan.facing==isla::Front;
    };
    r.check(aboard(296),"Negociar con la cámara fija en el Sea Monkey");
    stan.choose("options");
    for(int i=0;i<5;++i)stan.choose("remove");
    stan.choose("doneOptions");stan.choose("asking");stan.settle();
    r.check(yard.trade.quote()==8200,"Retirar cinco extras");
    stan.choose("makeOffer");stan.choose("four");stan.choose("forget");stan.choose("leaving");stan.settle();
    r.check(g.location==L::Island&&yard.trade.quote()==7200,"Salir del astillero para rebajar el precio");
    auto saved=r.cargar(r.guardar());
    r.check(saved&&saved->yard.trade.lastOffer()==4000&&saved->shop.hasCredit(),"Conservar la primera oferta");
    std::ostringstream antes;
    saved->writeTownOrder(antes);
    r.check(saved->yard.cards()==2&&antes.str().ends_with(" 683 800 411 683"),
            "Conservar las dos tarjetas, la brújula y el pagaré tras cargar");
    r.melee(204,142);r.run(180);
    stan.choose("makeOffer");stan.choose("five");stan.choose("makeOffer");stan.settle();
    r.check(aboard(264),"Regresar directamente al Sea Monkey siguiendo a Guybrush");
    stan.choose("repeatFive");stan.settle();
    r.check(g.hero.pos==isla::Point{386,56}&&g.hero.facing==isla::Front&&g.screen.camera==264,
            "Entregar el pagaré tras bajar al barco vikingo");
    r.check(yard.bought()&&g.shop.redeemed&&!g.shop.hasCredit()&&g.purse.balance==coins&&yard.compass,
            "Comprar el Sea Monkey a crédito");
    std::ostringstream después;
    g.writeTownOrder(después);
    r.check(yard.cards()==2&&después.str().ends_with(" 683 800 683"),
            "Retirar solo el pagaré al comprar el barco");
    for(int i=0;i<6&&g.location==L::Shipyard;++i){
        r.click(12,121);r.run(320);
    }
    r.check(g.location==L::Island,"Salir del astillero tras la compra");
    r.melee(70,126);
    for(int i=0;i<800&&!g.voyage.active();++i)r.step();
    r.check(g.voyage.active(),"Reunir a la tripulación para zarpar");
}
