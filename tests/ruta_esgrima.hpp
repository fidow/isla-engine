#pragma once

static void rutaEsgrima(Recorrido& r){
    using namespace lookout;
    using L=Location;
    using V=duel::carla::Visit;
    using E=duel::Encounter;
    auto& g=r.g;
    auto& road=g.road;
    auto& record=g.training.record;
    auto& carla=g.carla;
    auto travel=[&](int x,int y,int room){
        if(g.location==L::Island){
            // Reanudar el viaje al acabar la despedida, antes de otro encuentro.
            r.melee(x,y);
            r.run(640);
        }else{
            r.click(x,y);
            for(int t=0;t<640&&(room!=int(L::Island)||g.location!=L::Island);++t)r.step();
            g.draw();
        }
        r.check(int(g.location)==room,"Llegar por el camino a la sala prevista");
    };
    auto forest=[&]{
        travel(70,87,218);
        auto trail=[&](int id,int room){
            auto& objects=g.forest.get(int(g.location)).room->objects;
            auto it=std::find_if(objects.begin(),objects.end(),[&](const auto& o){return o.id==id;});
            r.check(it!=objects.end(),"Encontrar el sendero de Carla");
            travel(it->origin.x+it->size.x/2,it->origin.y+it->size.y/2,room);
        };
        trail(666,215);trail(666,203);trail(668,202);
        trail(668,205);trail(669,217);trail(666,209);
        if(!g.forest.ravineOpen){r.key('s');trail(662,209);}
        r.check(g.forest.ravineOpen,"Abrir el paso al otro lado del barranco");
        trail(668,61);
    };
    forest();
    travel(8,110,85);
    travel(271,104,int(L::Bridge));
    r.key('g');r.click(170,181);r.click(135,99);r.run(750);
    r.check(g.toll.paid&&g.food.place[Kitchen::Fish]==Kitchen::Consumed&&g.location==L::Island,
            "Pagar el peaje del puente con el pescado");
    travel(271,104,int(L::Gym));
    r.click(135,73,true);r.run(600);
    using Cue=gym::Cue;
    auto lesson=[&](Cue cue){
        auto options=g.training.options(g.purse.balance,g.shop.blade.paid,
            g.barTalk.memory.trials[0]!=tavern::Progress::Unknown);
        auto it=std::find(options.begin(),options.end(),cue);
        r.check(it!=options.end(),"Elegir la respuesta de la lección de esgrima");
        r.key(char('1'+(it-options.begin())));
        r.run(5000);
    };
    lesson(Cue::train);lesson(Cue::yes);lesson(Cue::insist);lesson(Cue::insist);
    lesson(Cue::pay);lesson(Cue::inspect);
    r.check(g.location==L::GymInside&&g.previousRoom==L::Gym&&g.training.insideGym(),"Entrar en la sala de entrenamiento");
    const auto& fondo=gym::inside::background;
    if(g.screen.ega)r.check(fondo.egaPairs!=nullptr,"Tabla SP del gimnasio");
    for(int y=16;y<48;++y)for(int x=0;x<320;++x){
        const auto index=fondo.pixels[y*fondo.width+x];
        const auto expected=g.screen.ega?(isla::Screen::pairTag|fondo.egaPairs[index])
                                         :gym::inside::palette[index];
        r.check(g.screen.pixels[y*320+x]==expected,
                "Comprobar el fondo interior antes de contestar al maestro");
    }
    lesson(Cue::mother);lesson(Cue::cowAgain);
    r.check(g.location==L::Gym&&g.previousRoom==L::GymInside,"Salir de la sala de entrenamiento");
    r.check(g.training.trained&&g.training.paid&&g.purse.balance==173&&record.known.replies.count()==2,
            "Aprender las dos primeras réplicas y pagar treinta doblones");
    travel(95,139,85);

    // Si aún no conocemos la réplica, lanzamos el insulto para oír la contestación.
    auto exchange=[&](E& contest){
        for(int turn=0;turn<10&&contest.active();++turn){
            for(int t=0;t<2000&&contest.active()&&!contest.ready();++t)r.step();
            if(!contest.active())break;
            r.check(contest.ready()&&contest.phase==E::Phase::Exchange,"Esperar el turno del duelo");
            const auto& fight=contest.fight;
            auto moves=fight.choices(record.known);
            auto it=std::find_if(moves.begin(),moves.end(),[&](int index){
                return index<16&&(fight.playerStarts?!record.known.replies.test(index):index==fight.pending);
            });
            int row=it==moves.end()?0:int(it-moves.begin());
            for(int j=0;j<20&&contest.scroll()>row;++j)r.key('7');
            for(int j=0;j<20&&contest.scroll()+6<=row;++j)r.key('8');
            int button=row-contest.scroll();
            r.check(button>=0&&button<6,"Mostrar la respuesta de esgrima");
            r.key(char('1'+button));
            r.check(!contest.pages.empty(),"Pronunciar la frase elegida");
        }
        r.check(!contest.active(),"Terminar el duelo");
    };
    for(int match=0;match<100&&(!record.eligible()||record.known.replies.count()<10);++match){
        for(int tick=0;tick<800&&!road.active();++tick){
            if(g.hero.path.empty()){
                for(auto& walker:road.walkers)if(!walker.wait&&walker.actor.pos.y>=3&&
                        isla::nearest(island::walkmap,walker.actor.pos).point==walker.actor.pos){
                    r.click(walker.actor.pos.x,walker.actor.pos.y-3);
                    break;
                }
            }
            r.step();
        }
        r.run(400);
        auto topics=road.topics();
        auto challenge=std::find(topics.begin(),topics.end(),"challenge");
        r.check(road.ready()&&challenge!=topics.end(),"Retar a un pirata del mapa");
        r.key(char('1'+(challenge-topics.begin())));
        exchange(road);
    }
    r.check(record.eligible()&&record.known.replies.count()>=10,"Ganar tres duelos y reunir diez réplicas por la vía normal");
    for(int visit=0;visit<50&&!V::hasShirt(g.barTalk.memory);++visit){
        // La visita inicial al bosque ya ha descubierto la casa en el mapa.
        for(int t=0;t<640&&g.housePath.moving();++t)r.step();
        r.check(g.housePath.discovered&&!g.housePath.moving(),"Esperar al regreso al mapa");
        r.melee(96,48);
        r.check(g.location==L::Master,"Regresar por el acceso descubierto de Carla");
        travel(315,95,61);
        r.click(240,66,true);
        for(int i=0;i<2000&&carla.phase!=V::Phase::Duel;++i){
            if(carla.phase==V::Phase::Decide)r.key('2');
            r.step();
        }
        r.check(carla.phase==V::Phase::Duel,"Desafiar a Carla");
        exchange(carla.battle);
        r.run(700);
        r.check(!carla.active()&&carla.inside,"Recibir el resultado de Carla");
        travel(15,118,61);
        if(g.screen.camera)travel(20,118,61);
        travel(9,119,85);
    }
    r.check(!road.active()&&V::hasShirt(g.barTalk.memory)&&g.location==L::Island,"Volver al mapa con la camiseta");
}
