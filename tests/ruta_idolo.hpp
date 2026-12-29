#pragma once

static void rutaIdolo(Recorrido& r){
    using L=lookout::Location;
    using K=lookout::Kitchen;
    using Fall=lookout::pier::Fall;
    auto& g=r.g;
    const auto& estate=g.estateState;
    const auto& prison=g.prison;
    auto walk=[&](int x,int y,bool right=false,int ticks=350){
        r.click(x,y,right);r.run(ticks);
    };
    auto until=[&](auto ready,const char* message){
        for(int i=0;i<8000&&!ready();++i)r.step();
        r.dibujar();
        r.check(ready(),message);
    };
    r.check(g.location==L::Island&&g.forest.petal&&g.food.place[K::Meat]==K::Bag&&
            !g.food.cooked[K::Meat]&&g.excavation.complete&&g.carla.hasShirt(g.barTalk.memory),
            "Volver al pueblo con dos pruebas, carne cruda y el pétalo");
    r.melee(66,124);
    r.run(180);
    r.check(g.location==L::Dock,"Volver al muelle tras vencer a Carla");
    for(int i=0;i<5&&g.screen.camera<688;++i)walk(305,138);
    walk(309,96);
    r.check(g.location==L::Street,"Volver a las calles del pueblo");
    walk(5,130);walk(10,125);
    r.world(160,72);r.run(350);
    auto mansion=[&]{
        r.check(g.location==L::HighStreet,"Llegar a la calle alta");
        for(int i=0;i<6&&g.screen.camera>0;++i)walk(18,115);
        walk(60,45);
        r.check(g.location==L::Mansion,"Llegar a la mansión");
    };
    mansion();
    r.click(267,165);r.click(166,165);
    r.check(estate.seasoned&&!g.forest.petal,"Condimentar la carne con el pétalo");
    r.click(166,165);walk(70,128);
    r.check(estate.asleep,"Dormir a los perros");
    r.key('o');walk(110,90);
    r.check(estate.open,"Abrir la puerta de la mansión");
    walk(110,90);
    r.check(g.location==L::Foyer,"Entrar en el vestíbulo");
    r.key('p');walk(215,75);
    r.check(estate.vase,"Recoger el jarrón");
    r.world(178,76,true);r.run(180);
    r.check(estate.study,"Abrir el despacho");
    r.world(178,76);
    until([&]{return estate.raided&&!g.office.active()&&g.talk.pages.empty();},"Registrar el despacho");
    walk(50,130);walk(22,130);
    r.world(91,75);r.run(400);
    r.check(g.location==L::Mansion,"Salir de la mansión");
    walk(305,100);

    auto jail=[&]{
        r.check(g.location==L::HighStreet,"Volver a la calle de la cárcel");
        if(!g.screen.camera)walk(270,110);
        for(int i=0;i<5&&g.screen.camera>455;++i)walk(18,115);
        r.world(462,66);r.run(400);
        r.check(g.location==L::Jail,"Entrar en la cárcel");
    };
    jail();
    walk(53,92,true);
    until([&]{return !prison.active();},"Escuchar a Otis");
    r.check(g.shop.mintUnlocked&&!prison.fresh,"Descubrir que Otis necesita mentas");
    walk(265,95);walk(303,130);
    r.world(668,110);r.run(350);
    r.check(g.location==L::Store,"Entrar en la tienda a por mentas");
    auto cash=g.purse.balance;
    if(g.shop.away)walk(268,117,true);
    else walk(290,110,true);
    until([&]{return !g.shop.options(g.purse).empty();},"Hablar con el tendero");
    auto offers=g.shop.options(g.purse);
    auto mint=std::find(offers.begin(),offers.end(),lookout::store::Cue::mintOffer);
    r.check(mint!=offers.end(),"Pedir las mentas");
    r.key(char('1'+(mint-offers.begin())));r.run(900);
    r.check(g.shop.mintBought&&g.purse.balance==cash-1,"Pagar un doblón por las mentas");
    auto more=g.shop.options(g.purse);
    r.check(!more.empty()&&more.back()==lookout::store::Cue::browse,"Volver al menú tras las mentas");
    r.key('0'+int(more.size()));r.run(450);
    if(!g.shop.open)walk(75,109,true);
    walk(75,109);
    jail();
    r.click(82,192);r.click(170,192);walk(53,92);
    auto answer=[&](const char* topic){
        until([&]{return !prison.options(true).empty();},"Esperar la respuesta de Otis");
        auto choices=prison.options(true);
        auto it=std::find(choices.begin(),choices.end(),topic);
        r.check(it!=choices.end(),"Encontrar la respuesta para Otis");
        r.key(char('1'+(it-choices.begin())));
    };
    answer("askFile"); // 13BB vuelve directamente a 19E9.
    until([&]{return !prison.active();},"Terminar la conversación con Otis");
    r.check(prison.fresh&&prison.asked,"Preguntar a Otis por la lima");
    r.click(170,184);walk(53,92);
    until([&]{return !prison.active();},"Entregar el repelente");
    r.check(prison.exchanged&&!prison.file,"Recibir el pastel de Otis");
    r.key('o');r.click(170,184);
    until([&]{return g.talk.pages.empty();},"Abrir el pastel");
    r.check(prison.file,"Encontrar la lima");
    r.click(82,192);
    walk(265,95);
    mansion();
    walk(110,90);
    r.check(g.location==L::Foyer,"Regresar al vestíbulo con la lima");
    r.click(284,63);
    until([&]{return g.meeting.waiting();},"Robar el ídolo y enfrentarse al sheriff");
    r.check(prison.idol&&!prison.file&&g.meeting.options().size()==4,"Obtener el ídolo");
    r.key('3');
    for(int round=0;round<3;++round){
        until([&]{return g.meeting.waiting();},"Esperar una pregunta de la gobernadora");
        r.check(g.meeting.round==round&&g.meeting.options().size()==4,"Responder a la gobernadora");
        r.key(char('1'+round));
    }
    until([&]{return !g.meeting.active();},"Despedirse de la gobernadora");
    walk(12,120);
    r.world(86,65,true);
    until([&]{return g.plunge.phase==Fall::Excuse;},"Explicarse ante el sheriff");
    r.key('2');
    until([&]{return g.plunge.phase==Fall::Tied;},"Caer al agua con el ídolo");
    r.key('p');r.click(127,120);
    until([&]{return g.plunge.phase==Fall::Ask;},"Emerger y escuchar la noticia del secuestro");
    r.check(g.barTalk.memory.allTrials()&&!g.plunge.hasLetter,"Completar las tres pruebas");
    r.key('4');
    until([&]{return g.plunge.phase==Fall::Pier;},"Recibir la carta");
    walk(315,120);
    r.check(g.location==L::Dock&&!g.plunge.active()&&g.plunge.hasLetter&&!estate.showLoot,
            "Salir al muelle con la carta de LeChuck");
}
