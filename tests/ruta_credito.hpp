static void rutaCredito(Recorrido& r){
    using L=lookout::Location;
    using Cue=lookout::store::Cue;
    using Motion=lookout::store::Shop::Motion;
    auto& g=r.g;
    const auto& shop=g.shop;
    r.check(g.location==L::Store&&!shop.hasCredit(),"Inicio del crédito");
    // Observar los giros visibles del tendero. Ignorar el retorno del
    // tirador a su posición inicial cuando se cierra la caja.
    std::vector<char> turns;
    auto ask=[&](Cue cue,bool observe=false){
        int previous=shop.display;
        for(int i=0;i<2000;++i){
            r.step();
            if(observe&&shop.motion!=Motion::Returning&&shop.display!=previous)
                turns.push_back((shop.display-previous+4)%4==1?'s':'y');
            previous=shop.display;
            auto options=shop.options(g.purse);
            if(options.empty())continue;
            auto it=std::find(options.begin(),options.end(),cue);
            r.check(it!=options.end(),"Falta una respuesta en la tienda");
            r.key(char('1'+(it-options.begin())));
            return;
        }
        std::fprintf(stderr,"Petición %d, menú %d, movimiento %d, fuera %d, tendero %d,%d, cámara %d, activo %d\n",
            int(cue),int(shop.menu),int(shop.motion),shop.away,shop.owner.pos.x,shop.owner.pos.y,g.screen.camera,shop.active());
        r.check(false,"El tendero no responde");
    };
    if(shop.away)r.click(268,117,true);
    else r.click(290,110,true);
    ask(Cue::credit);
    ask(Cue::yesJob);
    ask(Cue::pirate,true);
    r.check(turns.size()>=4&&turns.size()<=16,"Giros observados en la caja");
    ask(Cue::master);
    for(int i=0;i<2000&&shop.active();++i)r.step();
    r.check(shop.away&&!shop.active(),"El tendero sale a buscar a Carla");
    for(char turn:turns){
        r.key(turn);
        r.click(190,66);
        r.wait();
    }
    for(int i=0;i<500&&shop.active();++i)r.step();
    r.check(shop.hasCredit()&&!shop.active(),"Recoger la nota de crédito");
    r.key('o');r.go(75,109,30);
    r.go(75,109,34);
    r.go(300,112,35);
    r.go(299,130,35);
    if(g.screen.camera<145)r.go(313,132,35);
    r.world(437,85);r.run(300);
    r.check(g.location==L::Dock,"Regreso al muelle");
    for(int i=0;i<8&&g.screen.camera>0;++i){
        r.go(10,137,33);
        for(int t=0;t<90&&g.screen.camera>0&&g.followCamera.tracking;++t)r.step();
    }
    r.click(15,75);r.run(300);
    r.check(g.location==L::Lookout,"Subir al mirador");
    r.click(300,72);
    for(int i=0;i<500&&g.location==L::Lookout;++i)r.step();
    r.check(g.location==L::Island,"Salir al mapa de Mêlée");
    r.melee(204,142);
    r.check(g.location==L::Shipyard&&g.yard.busy()&&shop.hasCredit(),"Llegada a Stan con la nota");
}
