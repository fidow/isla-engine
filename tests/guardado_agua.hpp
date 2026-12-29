#pragma once

// La trayectoria de control es continua. Solo la segunda se recarga.
static void checkWaterSave(const Coast& start){
    using pier::Fall;
    auto first=saveGame(start);
    CHECK(first.size()<4096&&first.find(" @WATER ")!=std::string::npos);
    auto malformed=first;
    malformed[malformed.find(" @WATER ")+8]='1';
    CHECK(!loadGame(malformed));
    CHECK(!loadGame(first.substr(0,first.find(" @WATER ")+12)));
    auto continuous=loadGame(first),reloaded=loadGame(first);
    CHECK(continuous&&reloaded&&saveGame(*continuous)==first);
    auto& d=continuous->plunge;
    auto equal=[&](){
        const auto value=saveGame(*continuous);
        CHECK(!value.empty()&&value.size()<4096&&value==saveGame(*reloaded));
        continuous->draw();
        reloaded->draw();
        CHECK(std::equal(continuous->screen.pixels.begin(),continuous->screen.pixels.begin()+320*144,
                         reloaded->screen.pixels.begin()));
    };
    auto restore=[&](){
        equal();
        reloaded=loadGame(saveGame(*reloaded));
        CHECK(reloaded);
        equal();
    };
    auto to=[&](int frame){
        CHECK(d.fauna.frame<=frame);
        while(d.fauna.frame<frame){
            continuous->step();
            reloaded->step();
        }
        restore();
    };
    auto look=[&](){
        for(auto* world:{continuous.get(),reloaded.get()}){
            world->key('l');
            world->click({127,120});
        }
        restore();
    };
    to(2696);
    CHECK(!d.passers.entered);
    to(2697);
    CHECK(d.passers.a.actor.pos.x==-17&&d.passers.b.actor.pos.x==347);
    to(2703);
    to(2772);
    CHECK(d.passers.line==0&&!d.passers.words.empty());
    to(2791);
    to(3090);
    to(3750);
    to(3930);
    to(4000);
    CHECK(d.passers.phase==pier::Passers::Done);
    // El segundo pez ya ha llegado a X=304 mientras su Y aún es 111.
    // Varios ciclos comparten la misma pareja de coordenadas enteras.
    to(5829);
    CHECK((d.fauna.fish[1].pos==Point{304,111}));
    CHECK(d.fauna.fish[1].leg.remainder==reloaded->plunge.fauna.fish[1].leg.remainder);
    to(5842);
    to(14343);
    look();
    to(14347);
    CHECK(!d.player.path.empty());
    to(14358);
    CHECK(!d.pages.empty()&&d.speechObject==586);
    to(14396);
    CHECK(!d.pages.empty()&&d.pages.current().text==pier::lines.at("look586").front());
    to(14397);
    CHECK(!d.speechObject&&d.pages.remainingPages()==1&&d.pages.current().text==pier::lines.at("air").front());
    to(14514);
    CHECK(d.pages.empty());
    to(16200);
    to(17103);
    to(17556);
    to(18008);
    CHECK(d.phase==Fall::Tied);
    to(18009);
    CHECK(d.phase==Fall::Drowned);
    to(18036);
    to(18120);
    CHECK(pier::Air::panel(d.ticks));
    for(auto* world:{continuous.get(),reloaded.get()})world->click(Fall::lastOrigin(5));
    restore();
    to(18135);
    CHECK(d.lastChoice==5&&d.choiceTicks==18);
    to(18153);
    CHECK(!d.lastChoice&&!d.choiceTicks);
    to(18372);

    // Una segunda orden sustituye a la primera. El estado intermedio conserva
    // el objeto origen y la marcha hasta que SC 2 entregue el ídolo.
    auto command=loadGame(first);
    command->key('u');
    command->click({127,120});
    command=loadGame(saveGame(*command));
    CHECK(command&&command->plunge.sourceObject==586&&command->actions.selected==Verb::Use);
    command->click({54,166});
    command->click({127,120},true);
    for(int i=0;i<4;++i)command->step();
    command=loadPlayerGame(saveGame(*command));
    CHECK(command&&command->plunge.takingIdol);
    for(int i=0;i<11;++i)command->step();
    CHECK(command->plunge.phase==Fall::Lift&&saveGame(*command).empty());
}
