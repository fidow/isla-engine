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
    CHECK((!gate.held&&gate.phase==gate.Closing&&hero.pos==Point{679,114}));
    advance(28*3);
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
