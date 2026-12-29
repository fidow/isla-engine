static void checkPlazaTargets(){
    using namespace departure;
    PlazaGate gate;
    VillageVisit tribe;
    auto target=[&](int x,int y){
        const auto* o=gate.hit(Location::Plaza,{x,y},tribe);
        return o?o->id:0;
    };
    CHECK(target(652,55)==149&&target(645,55)==143);
    gate.held=true;
    CHECK(target(652,55)==143&&!target(660,55));
    gate.held=false;
    gate.latched=true;
    CHECK(target(652,78)==143&&!target(660,78));
    tribe.key=true;
    CHECK(target(652,78)==143&&target(660,78)==62);
    tribe.key=false;tribe.keyReturned=true;
    CHECK(target(660,78)==62);
}

static void checkPlazaCamera(){
    auto game=debug::create(debug::destinations[debug::EastStart]);
    game->draw();
    game->click({231,96});
    for(int i=0;i<600&&game->location==Location::East;++i)game->step();
    CHECK(game->location==Location::Plaza);
    // El primer cuadro tras la entrada ya contiene el primer paso.
    constexpr Point entry[]={{174,127},{182,128},{190,130},{198,131},{208,133},{216,134},{224,136}};
    for(Point expected:entry){
        game->draw();
        CHECK(game->hero.pos==expected&&game->screen.camera==0);
        for(int i=0;i<3;++i)game->step();
    }
    auto saved=saveGame(*game);
    std::string tag=" @FOLLOW 0 0 0";
    auto where=saved.find(tag);
    CHECK(where!=saved.npos);
    auto legacy=loadGame(saved.erase(where,tag.size()));
    CHECK(legacy&&legacy->screen.camera==0);

    game->click({315,129});
    for(int i=1;i<=13;++i){
        for(int j=0;j<3;++j)game->step();
        game->draw();
        CHECK(game->screen.camera==8*std::max(0,i-3));
    }
    // Guardar cuando el actor está quieto, pero aún pasan franjas.
    game->step();
    CHECK(game->hero.path.empty()&&game->followCamera.tracking&&game->followCamera.moved);
    saved=saveGame(*game);
    CHECK(saved.find(" @SLIDE")!=saved.npos);
    auto copy=loadGame(saved);
    CHECK(copy&&saveGame(*copy)==saved);
    for(int i=0;i<33;++i){
        game->step();copy->step();game->draw();copy->draw();
        CHECK(game->screen.camera==copy->screen.camera);
        CHECK(game->followCamera.wait==copy->followCamera.wait);
        CHECK(game->followCamera.tracking==copy->followCamera.tracking);
    }
    CHECK(game->screen.camera==152&&!game->followCamera.moved);
    CHECK((game->hero.pos==Point{315,129}));
}

// LS 204, 203, 205 y 202, con el mono al pie de la nariz.
static void checkPlazaCopy(){
    using namespace departure;
    auto game=debug::create(debug::destinations[debug::NoseStart]);
    auto& gate=game->landing.atlas.gate;
    auto& hero=game->hero;
    hero.pos=PlazaGate::grip;
    hero.facing=Front;
    gate.ape.pos={610,132};gate.ape.facing=Right;
    game->landing.atlas.visitor.plazaSeen=true;
    gate.interact(149,Verb::Pull,hero,game->landing.text,game->landing.atlas.tribe);
    auto advance=[&](int count){for(int i=0;i<count;++i)game->step();};
    advance(24);
    CHECK(gate.held&&!gate.busy()&&hero.pose==12&&hero.sampleLayers(guybrush)[0]==44);
    auto held=loadGame(saveGame(*game));
    CHECK(held&&held->hero.pose==12&&held->landing.atlas.gate.held);
    game->landing.atlas.walkOnFoot(hero,game->location,{735,132});
    advance(3);
    CHECK((gate.held&&hero.pos==Point{677,112}));
    advance(3);
    CHECK((gate.held&&hero.pos==Point{679,114}));
    advance(3);
    CHECK((!gate.held&&gate.phase==gate.Closing&&hero.pos==Point{681,116}));
    advance(27*3);
    CHECK(gate.phase==gate.ClimbNose&&gate.frame==0&&gate.ape.pos==PlazaGate::grip);
    const int frames[]={0,1,1,2,3,4,8,8,10,11,12,13,14,15,16,17,18,19,20,14,15,16};
    for(int cell:frames){
        CHECK(!gate.latched&&gate.climber().sampleLayers(climbing)[0]==cell);
        advance(3);
    }
    CHECK(gate.latched&&!gate.busy()&&gate.swingTick==9);
    auto saved=saveGame(*game);
    auto at=saved.find(" SWING 9 ");
    CHECK(at!=saved.npos);
    auto copy=loadGame(saved);
    CHECK(copy&&saveGame(*copy)==saved);
    CHECK(!loadGame(std::string(saved).replace(at,8," SWING 21")));
    auto legacy=loadGame(std::string(saved).erase(at,8));
    CHECK(legacy&&legacy->landing.atlas.gate.swingTick==0);
    for(int i=0;i<42;++i){
        auto visible=gate.climber();
        CHECK(visible.pos==PlazaGate::grip&&visible.sampleLayers(climbing)[0]==14+(3+i/3)%7);
        CHECK(copy->landing.atlas.gate.swingTick==gate.swingTick);
        copy->step();game->step();
    }
}
