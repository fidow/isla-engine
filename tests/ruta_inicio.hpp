#pragma once

static void rutaInicio(Recorrido& r){
    using L=lookout::Location;
    using K=lookout::Kitchen;
    using Progress=lookout::tavern::Progress;
    auto& g=r.g;
    auto walk=[&](int x,int y,bool right=false){
        r.click(x,y,right);
        r.run(180);
    };
    r.check(g.location==L::Lookout&&!g.chapterShown,"Empezar en el mirador");
    for(int i=0;i<2300&&g.location==L::Lookout;++i)r.step();
    r.check(g.location==L::Chapter&&g.chapterShown,"Presentación de la primera parte");
    r.run(g.chapterTicks+450);
    r.check(g.location==L::Dock,"Llegada al muelle");
    for(int i=0;i<3;++i)walk(305,138);
    r.world(715,105,true);r.run(100);
    r.check(g.doorOpen,"Abrir la puerta del bar");
    r.world(715,105);r.run(180);
    r.check(g.location==L::Bar,"Entrar en el bar");
    walk(313,65);
    for(int i=0;i<120&&g.screen.camera!=320;++i)r.step();
    r.check(g.screen.camera==320,"Llegar al fondo del bar");

    r.key('t');walk(120,100);
    const auto& council=g.barTalk;
    auto listen=[&]{
        for(int i=0;i<80&&!council.pages.empty();++i)r.click(90,38);
        r.check(council.pages.empty(),"Escuchar a los piratas importantes");
    };
    listen();
    for(char choice:std::string("212355")){
        r.check(int(council.options().size())>=choice-'0',"Elegir una pregunta sobre las pruebas");
        r.key(choice);listen();
    }
    r.check(!council.active()&&council.memory.applicant,"Recibir el encargo de los piratas");
    for(auto stage:council.memory.trials)r.check(stage==Progress::Explained,"Conocer las tres pruebas");

    // El cocinero debe haber cruzado la cortina antes de entrar.
    for(int i=0;i<5000&&!g.service.behind();++i)r.step();
    r.check(g.service.behind()&&g.service.open,"Esperar la salida del cocinero");
    walk(284,92);
    r.check(g.location==L::Kitchen,"Entrar en la cocina");
    r.key('p');walk(80,100);
    r.key('p');walk(111,115);
    r.check(g.food.place[K::Meat]==K::Bag&&g.food.place[K::Pan]==K::Bag,"Recoger carne y cacerola");

    // El tercer salto mantiene a la gaviota en el aire el tiempo suficiente.
    walk(211,90,true);
    for(int i=0;i<3;++i){
        r.click(301,134);
        for(int n=0;n<40&&!g.food.air;++n)r.step();
        r.check(g.food.air,"Ahuyentar a la gaviota");
        if(i<2)for(int t=0;t<80&&(g.food.air||g.food.landed);++t)r.step();
    }
    r.key('p');walk(239,131);
    r.check(g.food.place[K::Fish]==K::Bag,"Recoger el pescado para el puente");
    walk(37,100);
    r.check(g.location==L::Bar,"Salir de la cocina");
    walk(4,64);
    for(int i=0;i<120&&g.screen.camera!=0;++i)r.step();
    r.check(g.screen.camera==0,"Volver al primer plano del bar");
    walk(51,85);
    r.check(g.location==L::Ship,"Primer encuentro con el barco fantasma");
    for(int i=0;i<7000&&g.location==L::Ship;++i)r.step();
    r.run(30);
    r.check(g.location==L::Dock,"Volver al muelle");
    for(int i=0;i<8&&g.location==L::Dock&&g.screen.camera>0;++i)walk(10,137);
    if(g.location==L::Dock){r.click(15,75);r.run(480);}
    r.check(g.location==L::Lookout,"Regresar al mirador");
    walk(300,72);
    r.check(g.location==L::Island&&g.food.place[K::Pan]==K::Bag,"Mapa con la cacerola para el circo");
}
