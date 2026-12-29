// Sala 2. Cada línea representa una orden completa del actor 2.
static void checkMonkeyRoutes(bool trace){
    using namespace departure;
    int total=0;
    auto trial=[&](Point from,Point to,int face,bool returning){
        GroveVisit visit;
        auto& actor=visit.tiny;
        actor.pos=from;actor.facing=Direction(face);
        if(returning)visit.returnToTree();
        int calls=0;
        auto draw=[&](int count){
            if(count==31)return 0;
            CHECK(count==5&&calls<2);
            return calls++?to.y-124:to.x-149;
        };
        int cycles=0;
        do{
            auto before=actor.pos;
            for(int step=1;step<=3;++step){
                if(returning&&from==to)visit.moveTiny();
                else visit.mapStep(visit.ape,1,draw);
                if(step<3)CHECK(actor.pos==before);
            }
            if(trace)std::cout<<actor.pos.x<<' '<<actor.pos.y<<' '<<int(actor.facing)<<' ';
            ++cycles;
            CHECK(cycles<=256);
        }while(!actor.path.empty());
        if(trace)std::cout<<'\n';
        CHECK(actor.pos==to&&calls==(returning?0:2));
        total+=cycles;
    };
    for(int x=149;x<=153;++x)for(int y=124;y<=128;++y)
        for(int tx=149;tx<=153;++tx)for(int ty=124;ty<=128;++ty)
            for(int face=0;face<4;++face)trial({x,y},{tx,ty},face,false);
    CHECK(total==7460);
    for(auto p:{Point{141,128},Point{150,126},Point{151,126},Point{157,122},Point{175,116},
                Point{151,96},Point{121,126},Point{181,126},Point{169,132},Point{148,132}})
        for(int face=0;face<4;++face)trial(p,{151,126},face,true);
    CHECK(total==8680);
    // SC 43 en los mapas y en la explanada, después de la quinta entrega.
    // Las posiciones proceden de research/contraste_isla_seguir.py.
    GroveVisit visit;
    visit.fed=5;visit.following=true;
    visit.tiny.pos={151,126};
    Actor hero{hiker,{162,126},Right,{}};
    const auto& jungleMap=Atlas::mask(Location::Jungle,Atlas::Foot);
    for(int tick=1;tick<=36;++tick){
        visit.mapStep(hero,1,[](int){return 0;},jungle::scene,jungleMap);
        CHECK((visit.tiny.pos==Point{151+std::clamp(tick/3-1,0,9),126}));
    }
    CHECK(visit.tiny.path.empty());
    PlazaGate gate;
    int pending=0;
    gate.ape.pos={167,126};hero.pos={300,129};
    for(int tick=1;tick<=36;++tick){
        gate.step(hero,pending,true,Atlas::mask(Location::Plaza,Atlas::Foot));
        if(tick==3)CHECK((gate.ape.pos==Point{174,127}));
    }
    CHECK((gate.ape.pos==Point{264,132}&&gate.ape.path.empty()));
    // SC 34 desplaza a los dos actores con el mismo vector, sin superponerlos.
    Landing land;
    auto room=Location::Jungle;
    visit.tiny.pos={33,25};hero.pos={28,28};
    land.atlas.finish(hero,room,24,Verb::Walk,land.gap,visit,land.text);
    CHECK((room==Location::West&&visit.tiny.pos==Point{279,153}&&visit.tiny.pos!=hero.pos));
}


// El protagonista permanece quieto para aislar la ruta de SC 43 de una nueva orden de clic.
static void checkFollowerSave(bool plaza){
    using namespace debug;
    auto game=create(destinations[EastStart]);
    CHECK(game);
    auto& land=game->landing;
    auto& atlas=land.atlas;
    land.visit.following=true;
    if(plaza){
        game->location=Location::Plaza;
        game->hero.pos={300,129};
        atlas.gate.ape.pos={167,126};
        atlas.visitor.plazaSeen=true;
    }else{
        game->location=atlas.monkeyRoom=Location::Jungle;
        game->hero.pos={162,126};
        land.visit.tiny.pos={151,126};
    }
    game->hero.path.clear();
    auto state=[&](const Coast& g){
        const auto& l=g.landing;
        const auto& a=plaza?l.atlas.gate.ape:l.visit.tiny;
        return std::tuple{a.pos,a.facing,a.tick,a.walkFrame,a.path,
                          plaza?l.atlas.gate.followTick:l.visit.followTick};
    };
    std::vector<std::string> saves;
    std::vector<decltype(state(*game))> expected;
    for(int tick=0;tick<80;++tick){
        if(tick<40)saves.push_back(saveGame(*game));
        expected.push_back(state(*game));
        game->step();
    }
    for(int tick=0;tick<40;++tick){
        auto saved=saves[tick];
        auto copy=loadGame(saved);
        CHECK(copy&&saveGame(*copy)==saved);
        auto at=saved.find(" SC43 ");
        CHECK((at!=saved.npos)==(tick!=0));
        for(int i=0;i<40;++i){
            CHECK(state(*copy)==expected[tick+i]);
            copy->step();
        }
        if(tick!=28)continue;
        if(!plaza){
            CHECK(std::get<0>(expected[tick]).x==159);
            CHECK(std::get<0>(expected[tick+2]).x==160);
        }
        auto end=saved.find(" ",at+6);
        CHECK(!loadGame(std::string(saved).replace(at+6,end-at-6,"6")));
        CHECK(!loadGame(std::string(saved).replace(end+1,1,"4")));
        // El siguiente campo comienza con la palabra del bloque posterior.
        auto next=saved.find_first_of("ABCDEFGHIJKLMNOPQRSTUVWXYZ",at+6);
        CHECK(next!=saved.npos);
        auto legacy=std::string(saved).erase(at,next-at-1);
        auto old=loadGame(legacy);
        CHECK(old&&saveGame(*old)==legacy);
        old->step();
    }
}

static void checkPartialReturn(){
    using namespace debug;
    using namespace departure;
    // SC 2, SC 43, OC 279/280. La salida izquierda añade una cesión
    // antes de que SC 43 vuelva a tomar el origen en el mapa.
    for(bool right:{false,true})for(bool early:{false,true}){
        auto game=create(destinations[GroveStart]);
        auto& m=game->landing.visit;
        if(early)grant(*game,2);
        m.fed=early?2:1;m.delivered=early?3:1;m.following=true;m.motion=m.Follow;
        m.earlyFollow=early;
        game->hero.pos={178,106};game->hero.facing=Right;
        game->click(right?Point{304,98}:Point{25,81});
        for(int i=1;i<=(right?48:63);++i){
            CHECK(game->location==Location::Grove);
            game->step();
        }
        CHECK((game->location==Location::Jungle&&game->hero.pos==Point{151,126}));
        CHECK(game->hero.facing==(right?Right:Left));
        CHECK(m.returning&&m.returning->resume==(right?3:6));
        CHECK(!m.onMap(m.tiny.pos,game->hero));
        auto same=[](const Coast& g){
            auto& m=g.landing.visit;
            CHECK(m.returning);
            return std::tuple{m.tiny.pos,m.tiny.facing,m.tiny.walkFrame,m.tiny.path,m.followTick,
                              m.returning->resume,m.returning->wait,m.returning->origin,m.following,m.earlyFollow,
                              g.landing.atlas.caves.random};
        };
        auto restore=[&](){
            auto record=saveGame(*game);
            auto copy=loadGame(record);
            CHECK(copy&&saveGame(*copy)==record);
            CHECK((record.find(" FIRST43 ")!=record.npos)==m.earlyFollow);
            auto at=record.find(" LS202 ");
            CHECK(at!=record.npos&&record.find(" SC43 ",at)!=record.npos);
            CHECK(!loadGame(std::string(record).replace(at+7,record.find(" SC43 ",at)-at-7,"0 13 0 0")));
            return copy;
        };
        for(int i=0;i<42;++i){
            if(i==9)CHECK((m.tiny.pos==Point{right?149:150,126}));
            if(i==16)CHECK(m.onMap(game->hero.pos,game->hero));
            if(i<15||i==30||i==41){
                auto a=restore();
                CHECK(same(*game)==same(*a));
                a->step();game->step();
                CHECK(same(*game)==same(*a));
                continue;
            }
            game->step();
        }
        game->click({105,101});
        for(int j=0;j<210;++j)game->step();
        CHECK(m.returning&&!m.following&&m.fed==(early?2:1)&&!m.earlyFollow);
        auto copy=restore();
        for(int j=0;j<100;++j){
            CHECK(same(*game)==same(*copy));
            game->step();copy->step();
        }
    }
    // LS 203 distingue quién ocupa la franja. Un clic en Guybrush con
    // distancia cuatro sigue a OC 32. Con distancia tres se abre el claro.
    auto game=create(destinations[JungleStart]);
    auto& m=game->landing.visit;
    m.tinyElapsed=-1;m.tiny.path.clear();
    game->hero.pos={138,100};game->hero.facing=Front;
    for(int x:{134,135}){
        m.tiny.pos={x,100};
        game->click({138,100});
        CHECK(game->landing.pending==(x==134?32:2));
    }
}

static void checkTinySave(){
    checkPartialReturn();
    checkFollowerSave(false);
    checkFollowerSave(true);
    using namespace debug;
    for(int tick:{0,5,222,524,525,526,545}){
        auto game=create(destinations[JungleStart]);
        CHECK(game);
        auto& visit=game->landing.visit;
        visit.tiny.pos={151,96};
        visit.returnToTree();
        for(int i=0;i<tick;++i)game->step();
        if(tick==545)CHECK(visit.pause>0&&visit.tiny.path.empty());
        auto data=saveGame(*game);
        auto copy=loadGame(data);
        CHECK(copy&&saveGame(*copy)==data);
        auto at=data.find(" TINYWALK ");
        CHECK((at!=std::string::npos)==(visit.tinyElapsed>=0));
        if(!tick){
            auto end=data.find(" GAP ",at);
            CHECK(end!=std::string::npos);
            auto legacy=data;
            legacy.erase(at,end-at);
            auto old=loadGame(legacy);
            CHECK(old&&saveGame(*old)==legacy);
            old->step();
            for(auto bad:{" TINYWALK 151 96 1 -1"," TINYWALK 151 96 1 4"," TINYWALK 151 96 4 0"}){
                auto invalid=data;
                invalid.replace(at,end-at,bad);
                CHECK(!loadGame(invalid));
            }
        }
        for(int i=0;i<60;++i){
            game->step();copy->step();
            auto& a=game->landing.visit;
            auto& b=copy->landing.visit;
            CHECK(a.pause==b.pause&&a.tiny.pos==b.tiny.pos&&a.tiny.path==b.tiny.path);
            CHECK(a.tiny.facing==b.tiny.facing&&a.tinyElapsed==b.tinyElapsed);
            CHECK(game->landing.atlas.caves.random==copy->landing.atlas.caves.random);
        }
    }
}
