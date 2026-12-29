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

// SC 33. Al llegar a una playa se conserva la dirección de la marcha.
// Una coordenada de mapa puede pertenecer a un sector distinto en barca.
static void checkMapShore(){
    using namespace departure;
    using L=Location;
    struct Arrival {L from;int sector;Point at;Direction facing;Point click;int cycles;L to;Point end;Direction last;};
    constexpr Arrival samples[]={
        {L::Jungle,Atlas::Sea,{156,168},Front,{3,83},39,L::West,{249,197},Back},
        {L::Jungle,Atlas::Sea,{156,168},Front,{151,148},3,L::Beach,{148,95},Back},
        {L::Jungle,Atlas::Sea,{156,168},Front,{170,149},5,L::Beach,{148,95},Right},
        {L::Jungle,Atlas::Sea,{156,168},Front,{219,180},65,L::Jungle,{219,180},Right},
        {L::Jungle,Atlas::Sea,{156,168},Front,{149,123},7,L::Jungle,{149,166},Left},
        {L::West,Atlas::Sea,{249,197},Back,{124,180},33,L::WestBeach,{166,111},Left},
        {L::West,Atlas::Sea,{249,197},Back,{156,196},7,L::Jungle,{16,69},Front},
        {L::West,Atlas::Sea,{136,191},Front,{316,12},131,L::Center,{37,62},Right},
        {L::Center,Atlas::Northwest,{5,66},Right,{36,4},17,L::North,{75,196},Back},
        {L::East,Atlas::Sea,{66,196},Back,{128,117},18,L::EastBeach,{160,109},Left},
        {L::North,Atlas::Sea,{300,195},Left,{266,157},10,L::NorthBeach,{128,109},Back},
        {L::Jungle,Atlas::Foot,{145,138},Back,{188,148},3,L::Beach,{170,73},Back},
        {L::West,Atlas::Foot,{274,155},Back,{124,180},38,L::WestBeach,{169,81},Left},
        {L::East,Atlas::Foot,{167,116},Right,{132,124},10,L::EastBeach,{145,76},Left},
        {L::North,Atlas::Foot,{126,64},Back,{266,157},54,L::NorthBeach,{140,81},Right}
    };
    for(auto r:samples){
        Landing land;
        Actions actions;
        Actor hero{guybrush,r.at,r.facing,{}};
        auto room=r.from;
        land.atlas.sector=r.sector;
        land.gap.equipped=true;land.gap.rowing=r.sector>=Atlas::Sea;
        land.click(r.click,false,hero,actions,0,room);
        for(int i=1;i<=r.cycles*3;++i){
            land.step(hero,room);
            if(i%3==0&&i<r.cycles*3)CHECK(room==r.from&&(land.atlas.entryWalk||land.pending));
        }
        CHECK(room==r.to&&hero.pos==r.end&&hero.facing==r.last);
        CHECK(!land.pending&&hero.path.empty()&&!land.atlas.entryWalk);
    }
    // El terreno tapa un píxel en el oeste y dos en el este.
    for(auto [room,at,facing]:{std::tuple{L::West,Point{274,155},Back},
                             std::tuple{L::East,Point{167,116},Right}}){
        auto& area=*findRoom(int(room));
        Screen view{area.colors,area.mask,font};
        view.background(area.background,0);
        auto background=view.pixels;
        Actor actor{guybrush,at,facing,{}};
        actor.renderMode4(view,{{0,15}},0,255,0,false,&hiker);
        auto free=view.pixels;
        Landing land;
        land.draw(view,actor,Actions{},room);
        int hidden=0;
        for(int i=0;i<320*200;++i)if(free[i]!=background[i]&&view.pixels[i]==background[i])++hidden;
        CHECK(hidden==(room==L::West?1:2));
    }
}


// El reloj se muestrea antes de la marcha. Si coincide con el clic no
// aparece otra marca en la posición de reposo.
static void checkBoatAnimation(){
    using namespace departure;
    using namespace debug;
    using L=Location;
    for(int elapsed:{0,3,6}){
        Landing land;
        Actor hero{guybrush,{156,168},Front,{}};
        auto room=L::Jungle;
        Actions actions;
        land.gap.equipped=land.gap.rowing=true;
        land.atlas.sector=Atlas::Sea;
        auto& wake=land.atlas.wake;
        wake.region=room;wake.elapsed=elapsed;
        land.click({212,173},false,hero,actions,0,room);
        for(int i=1;i<=70;++i){
            auto previous=hero.pos;
            auto facing=hero.facing;
            for(int j=0;j<3;++j)land.step(hero,room);
            int born=0;
            for(auto& mark:wake.marks)if(mark.age==0){
                ++born;
                CHECK(mark.pos==previous&&mark.facing==facing);
            }
            CHECK(born==int(i>1&&i<=59&&(i+elapsed/3)%3==0));
        }
    }
    auto game=create(destinations[JungleStart]);
    CHECK(game);
    auto& land=game->landing;
    auto& atlas=land.atlas;
    auto& m=land.visit;
    land.gap.equipped=land.gap.rowing=true;
    land.gap.held=0;land.gap.first=1;land.gap.second=2;land.gap.oars=false;
    atlas.sector=Atlas::Sea;
    game->hero.pos={156,168};
    game->hero.facing=Front;
    m.tiny.pos={149,124};m.tiny.facing=Back;
    m.tiny.path.clear();
    m.tinyElapsed=-1;m.pause=0;
    m.tinyWalk.trail.destination=16;
    CHECK(atlas.mapLabel(L::Jungle,m.tiny.pos,game->hero,land.gap,m).text==U"mono");
    atlas.labelRoom=L::Jungle;atlas.labelTick=12;
    CHECK(atlas.mapLabel(L::Jungle,{312,190},game->hero,land.gap,m).text.empty());
    // Estado de los dos registros al final del ciclo anterior a LS 200.
    // Órdenes observadas al salir de cada pantalla y volver a entrar.
    {
        Atlas chart;
        GroveVisit visit;
        chart.captionOrder(L::Beach,L::Jungle,false,visit);
        CHECK(!chart.lateCaption);
        chart.captionOrder(L::Jungle,L::West,false,visit);
        CHECK(chart.lateCaption);
        chart.captionOrder(L::Beach,L::Jungle,true,visit);
        CHECK(chart.earlyRoam(L::Jungle,visit));
        chart.captionOrder(L::Jungle,L::West,true,visit);
        CHECK(chart.lateCaption);
        chart.captionOrder(L::West,L::Jungle,true,visit);
        CHECK(!chart.lateCaption);
        chart.captionOrder(L::Fort,L::West,false,visit);
        CHECK(!chart.lateCaption);
        chart.captionOrder(L::West,L::Jungle,true,visit);
        CHECK(chart.earlyRoam(L::Jungle,visit));
        chart.captionOrder(L::Jungle,L::Crack,false,visit);
        CHECK(!chart.lateCaption);
        chart.captionOrder(L::Crack,L::Jungle,false,visit);
        CHECK(chart.earlyRoam(L::Jungle,visit));
        visit.fed=5;
        CHECK(!chart.earlyRoam(L::Jungle,visit));
        chart.captionOrder(L::Grove,L::Jungle,false,visit);
        CHECK(!chart.lateCaption);
    }
    // A pie SC 24, SC 156 y LS 200 ocupan las ranuras 1, 2 y 4.
    // En el ciclo 48 se vuelve a sortear el mismo destino. El tercer
    // sorteo de LS 200 (la demora) cabe en esa misma vuelta.
    {
        auto walk=create(destinations[JungleStart]);
        auto& roam=walk->landing.visit;
        auto& chart=walk->landing.atlas;
        walk->hero.pos={145,138};
        walk->hero.facing=Back;
        chart.captionOrder(L::Beach,L::Jungle,false,roam);
        auto& source=walk->training.record.scriptRandom;
        source={3121042799u,855017922u};
        walk->scriptPhase=0;
        roam.tiny.pos={150,128};
        roam.tiny.facing=Front;
        roam.tiny.path.clear();
        roam.tinyElapsed=-1;roam.pause=0;
        struct Stop {int cycle;Point feet;Direction facing;isla::ScriptRandom state;};
        constexpr Stop stops[]={
            {3,{150,127},Right,{2618556257u,1224624939u}},
            {4,{150,126},Back,{4284565608u,2932348651u}},
            {5,{150,125},Back,{1214776135u,2946154969u}},
            {18,{149,125},Left,{2653495403u,492009064u}},
            {20,{149,126},Front,{4139875226u,1089830475u}},
            {36,{152,125},Right,{2979939819u,2205850261u}},
            {47,{152,125},Right,{3192022173u,268980510u}},
            {48,{152,125},Right,{2371570973u,2169023295u}},
            {59,{152,125},Right,{2853098619u,308159726u}},
            {60,{151,125},Front,{4230412568u,2790705581u}},
            {63,{150,127},Front,{1345516661u,1346735179u}},
            {82,{153,125},Back,{520213292u,78487254u}}
        };
        int tick=2;
        for(const auto& stop:stops){
            for(;tick<stop.cycle;++tick)for(int j=0;j<3;++j)walk->step();
            CHECK(roam.tiny.pos==stop.feet&&roam.tiny.facing==stop.facing&&source==stop.state);
        }
    }
    // Los otros cuatro mapas conservan dos sorteos en cada ciclo de reposo.
    struct Idle {
        L room;int sector;Point feet;Direction facing;
        isla::ScriptRandom from,to;
    };
    constexpr Idle idle[]={
        {L::West,Atlas::Foot,{274,155},Back,{3941174298u,3851318360u},{2068568467u,2119093495u}},
        {L::Center,Atlas::Northwest,{5,66},Right,{3463853738u,2804548505u},{2072971263u,3748463168u}},
        {L::East,Atlas::Sea,{66,196},Back,{581102152u,100566674u},{1869312029u,3171575165u}},
        {L::North,Atlas::Sea,{300,195},Left,{3682190098u,3309752320u},{24098568u,800462400u}}
    };
    for(const auto& test:idle){
        auto map=create(destinations[JungleStart]);
        map->location=test.room;
        map->landing.atlas.sector=test.sector;
        map->landing.gap.rowing=test.sector>=Atlas::Sea;
        map->hero.pos=test.feet;map->hero.facing=test.facing;
        map->training.record.scriptRandom=test.from;
        map->scriptPhase=0;
        for(int tick=0;tick<64*3;++tick)map->step();
        CHECK(map->training.record.scriptRandom==test.to);
    }
    auto& rng=game->training.record.scriptRandom;
    rng={297907374u,1373441319u};
    atlas.captionOrder(L::Beach,L::Jungle,true,m);
    CHECK(atlas.earlyRoam(L::Jungle,m));
    game->scriptPhase=0;
    for(int i=0;i<64;++i){
        // LS 200 ocupa la ranura 1, SC 156 y 24 las ranuras 2 y 5.
        for(int j=0;j<3;++j)game->step();
        CHECK((m.tiny.pos==Point{149,124})&&m.tiny.facing==Back);
        if(i==0)CHECK((rng==isla::ScriptRandom{1686485989u,3976571470u}));
        if(i==2)CHECK((rng==isla::ScriptRandom{496525274u,3365411774u}));
        if(i==14)CHECK((rng==isla::ScriptRandom{3778961086u,2800937577u}));
        if(i==62)CHECK((rng==isla::ScriptRandom{2355208577u,720668460u}));
    }
    for(int pause:{-6,-1,0,16}){
        m.pause=pause;
        auto save=saveGame(*game);
        auto copy=loadGame(save);
        CHECK(copy&&save.find(" AFTER24 TINYSEA")!=save.npos&&saveGame(*copy)==save);
        for(int i=0;i<168;++i){
            copy->step();game->step();
            auto& peer=copy->landing.visit;
            CHECK(peer.tiny.pos==m.tiny.pos&&peer.tiny.facing==m.tiny.facing&&peer.pause==m.pause);
            CHECK(peer.tinyWalk.trail.destination==16&&copy->training.record.scriptRandom==rng);
        }
    }
}

static void checkTinySave(){
    checkBoatAnimation();
    checkMapShore();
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
