static void checkStanObjects(){
    using namespace shipyard;
    // EX de 34, 0013–0027. Solo corta la partitura al cargar la sala 63.
    for(Location place:{Location::HighStreet,Location::Street}){
        for(bool seen:{false,true}){
            auto run=std::make_unique<Coast>();
            run->location=place;run->trail.start();run->trail.music=true;
            run->vendor.owns=true;run->vendor.read=seen;
            run->vendor.inspect(place,run->hero);
            for(int i=0;i<80&&run->vendor.mapMoving();++i){
                CHECK(run->trail.music);
                run->advanceVendor();
            }
            if(!seen){
                CHECK(run->trail.music&&!run->vendor.viewing);
                run->skip();
            }
            CHECK(run->vendor.viewing&&run->trail.music==(place!=Location::HighStreet));
            run->closeDocument();
            CHECK(!run->vendor.viewing&&run->trail.music==(place!=Location::HighStreet));
        }
    }
    for(int left=0;left<=320;++left)
        CHECK(Yard::machineReady(left,268)==(left>=104&&left<=111));
    CHECK(Yard::hit({232,16})->id==800&&!Yard::hit({232,16},true));
    auto game=std::make_unique<Coast>();
    game->key('v');
    game->location=Location::Shipyard;
    game->hero.pos={268,97};game->hero.path.clear();game->screen.camera=0;
    game->key('u');game->click({266,68});
    for(int i=0;i<60&&game->talk.pages.empty();++i){
        CHECK(game->screen.camera<108);
        game->step();
    }
    CHECK(game->screen.camera==108&&!game->yard.waitCoins&&!game->talk.pages.empty());
    CHECK(game->talk.pages.current().text==shipyard::lines.at("machineCoins").front());
    game->talk.pages.clear();
    game->actions.selected=Verb::Push;game->click({158,68});
    for(int i=0;i<70&&game->talk.pages.empty();++i)game->step();
    CHECK(game->hero.facing==Back&&!game->talk.pages.empty());
    game->click({166,50});
    CHECK(game->talk.pages.current().text==shipyard::lines.at("machineEmpty").back());
    for(int i=1;i<=6;++i){
        game->step();
        CHECK(game->hero.facing==(i<3?Back:i<6?Left:Front));
    }
    game->talk.pages.clear();
    auto& yard=game->yard;
    yard.met=true;
    auto depart=[&](const char* required,const char* absent){
        yard.leave(game->hero);
        bool has=false;
        while(!yard.pages.empty()){
            const auto& text=yard.pages.current().text;
            CHECK(text!=shipyard::lines.at(absent).front());
            if(text==shipyard::lines.at(required).front())has=true;
            yard.pages.advance();
        }
        CHECK(has);
        for(int i=0;i<200&&yard.busy();++i)yard.step(game->hero,game->screen,game->shop,game->purse);
        CHECK(!yard.busy()&&yard.card&&yard.compass);
        std::stringstream stream;
        yard.write(stream,game->purse);
        Yard restored;
        CHECK(restored.read(stream,game->purse)&&yard.cards()==restored.cards());
    };
    depart("souvenir","tooMany");
    for(int count=2;count<=5;++count){
        depart("thanks","tooMany");
        CHECK(yard.cards()==count);
    }
    depart("tooMany","thanks");CHECK(yard.cards()==5);
    // El objeto 683 reenvía Usar al segundo objeto. OC 329 quema todas
    // las copias a la vez. Volver a Stan no vuelve a entregar la brújula.
    game->location=Location::Bar;
    game->barTalk.memory.trials.fill(tavern::Progress::Acquired);
    game->screen.camera=320;
    game->hero.pos={503,102};game->hero.path.clear();
    game->showStan=game->estateState.showLoot=true;
    game->key('u');game->click({165,156});
    CHECK(!game->talk.pages.empty()&&game->talk.pages.current().text==shipyard::lines.at("compassHere").front());
    game->talk.pages.clear();
    game->key('u');game->click({165,165});
    CHECK(game->food.selected==683);
    game->click({205,68});
    for(int i=0;i<200&&game->talk.pages.empty();++i)game->step();
    CHECK(!game->talk.pages.empty()&&game->talk.pages.current().text==shipyard::lines.at("burnCard").front());
    game->click({120,70});
    for(int i=0;i<6;++i){
        game->step();
        CHECK(yard.cards()==5&&game->hero.pose==10&&saveGame(*game).empty());
    }
    game->step();
    CHECK(!yard.cards()&&!yard.card&&yard.compass&&!yard.locked());
    depart("forgot","souvenir");CHECK(yard.cards()==1);

    for(bool ship:{false,true}){
        auto visit=debug::create(debug::destinations[ship?debug::Cabin:debug::GuideStart]);
        CHECK(visit&&visit->yard.compass&&visit->yard.card);
        auto& run=*visit;
        auto& text=ship?run.talk.pages:run.landing.text;
        auto check=[&](const auto& pages){
            for(const auto& line:pages){
                CHECK(!text.empty()&&text.current().text==line);
                text.advance();
            }
            CHECK(text.empty());
        };
        run.cabin.page=ship?1:0;
        run.key('u');run.click({165,ship?174:165});
        check(shipyard::lines.at("compassIsland"));
        run.cabin.page=ship?0:1;
        for(int i=0;i<3;++i){
            run.key('u');run.click({165,156+i*9});
            check(departure::lines.at(departure::leaflets[i].title));
        }
        if(ship)continue;
        auto& tribe=run.landing.atlas.tribe;
        CHECK(tribe.hostsPresent());
        for(int id:{859,861,683,800}){
            run.cabin.page=id>=859?1:0;
            int row=id>=859?id-859:id==800?1:2;
            run.key('g');run.click({165,156+row*9});
            CHECK(run.landing.selectedItem==id);
            run.click({355-run.screen.camera,116});
            for(int i=0;i<200&&text.empty();++i)run.step();
            if(id==800){
                int line=0;
                for(auto& page:departure::lines.at("villageRejectCompass")){
                    CHECK(!text.empty()&&text.current().text==page&&text.current().pose==(line==1?4:5));
                    text.advance();++line;
                }
            }else check(departure::lines.at("villageRejectEnough"));
            CHECK(text.empty()&&!tribe.guide&&tribe.hostsPresent()&&!run.landing.selectedItem);
        }
        auto restored=loadGame(saveGame(run));
        CHECK(restored&&restored->yard.card&&restored->yard.compass&&!restored->landing.atlas.tribe.guide);
    }
    departure::VillageVisit tribe;
    tribe.begin(departure::VillageVisit::WaitGift);
    Dialogue text;
    tribe.offer(1,1,text);
    CHECK(tribe.offering()&&!tribe.guide&&text.current().text==departure::lines.at("villageRejectGuide").front());
}

// Salida para research/comercio.py. Usa los controladores jugables y las salas
// del paquete. Los datos de la copia de referencia solo los consume la sonda.
static int traceTrade(){
    auto game=std::make_unique<Coast>();
    auto& run=*game;
    run.key('v');
    for(int i=0;i<7;++i){
        run.yard.trade.chooseExtra(false);
        std::cout<<"extra "<<i<<' '<<run.yard.trade.quote()<<'\n';
    }
    store::Shop arrivals;
    for(int n=0;n<40;++n){
        arrivals.arrive(false);
        std::cout<<"absent "<<arrivals.visitSeed<<' '<<arrivals.away<<'\n';
    }
    for(int mask=0;mask<8;++mask){
        store::Shop comments;
        comments.caughtLeaving=mask&1;comments.blade.paid=mask&2;comments.spade.paid=mask&4;
        for(int i=0;i<40;++i){
            comments.waitForRemark=1;
            comments.browseStep(false);
            CHECK(!comments.remarks.empty());
            std::cout<<"remark "<<mask<<' '<<comments.remarks.current().cue<<' '
                     <<comments.waitForRemark<<' '<<comments.remarkSeed<<'\n';
            comments.remarks.clear();
        }
    }
    auto write=[](const Actor& actor){
        std::cout<<' '<<actor.pos.x<<' '<<actor.pos.y<<' '<<int(actor.facing);
    };
    {
        store::Visit meeting;
        run.hero.pos={78,129};run.hero.facing=Right;run.screen.camera=0;
        meeting.begin(run.hero);
        for(int tick=1;tick<=180&&meeting.phase==store::Visit::Approach;++tick){
            meeting.step(run.hero,run.screen,true);
            if(tick>3&&tick%3==0){
                std::cout<<"hide "<<tick;
                write(run.hero);std::cout<<'\n';
            }
        }
        CHECK(meeting.phase==store::Visit::Hide);
        meeting.phase=store::Visit::Pause;meeting.ticks=0;meeting.pages.clear();
        for(int tick=1;tick<=40&&meeting.phase==store::Visit::Pause;++tick){
            bool before=meeting.indoors();
            meeting.step(run.hero,run.screen,false);
            if(before!=meeting.indoors()||!meeting.pages.empty())std::cout<<"greet "<<tick<<'\n';
        }
        meeting.leave();
        for(int tick=1;tick<=90&&meeting.active();++tick){
            meeting.step(run.hero,run.screen,false);
            if(tick%3==0){
                std::cout<<"leave "<<tick<<' '<<meeting.fixedCamera();
                write(meeting.keeperAtHouse);std::cout<<'\n';
            }
        }
        CHECK(!meeting.active());
    }
    for(bool held:{false,true})for(int y=0;y<144;y+=8){
        std::cout<<(held?"held":"hit");
        for(int x=0;x<640;x+=8){
            auto obj=shipyard::Yard::hit({x,y},held);
            std::cout<<' '<<(obj?obj->id:0);
        }
        std::cout<<'\n';
    }
    for(int i=0;i<180;++i){
        auto& yard=run.yard;
        int left=(i/3*8)%328;
        yard.flutterStep(left);
        std::cout<<"flag "<<left+160;
        for(int id:yard.flags)std::cout<<' '<<id;
        std::cout<<' '<<yard.flagDraw.first<<' '<<yard.flagDraw.second<<'\n';
    }
    using H=hook::House;
    H home;
    run.hero.pos={105,129};run.hero.path.clear();run.hero.facing=Right;
    home.host.pos={155,129};home.host.facing=Left;home.menu={"barber"};home.choose(0);
    home.pages.advance();
    for(int tick=0;tick<150;++tick){
        if(home.step(run.hero,run.screen,false))break;
        if(tick%3)continue;
        std::cout<<"chase "<<tick;
        write(run.hero);write(home.host);
        std::cout<<' '<<int(home.exitOpen())<<'\n';
    }
    for(int phase=0;phase<2;++phase){
        run.location=Location::House;
        for(int x=0;x<480;++x){
            run.house.phase=phase?H::Phase::Bird:H::Phase::Door;
            run.house.host.path.clear();run.house.pages.clear();
            run.house.testCamera={};run.hero.pos={x,130};run.hero.path.clear();
            run.screen.camera=160;
            run.step();
            std::cout<<"camera "<<phase<<' '<<x<<' '<<run.screen.camera
                     <<' '<<(run.house.phase==H::Phase::Flee)<<'\n';
        }
    }
    store::Shop shop;
    shop.arrive(false);
    std::cout<<"greeting "<<shop.greeting<<' '<<shop.waitForRemark<<'\n';
    shop.away=true;shop.bell();
    for(int i=1;i<=180;++i){
        bool away=shop.away;
        shop.step();
        if(away&&!shop.away)std::cout<<"entry "<<i<<'\n';
        if(!shop.pages.empty()){
            std::cout<<"bell "<<i<<'\n';
            shop.pages.clear();shop.step();
            break;
        }
    }
    for(int tick=1;tick<=210&&shop.menu==store::Shop::Menu::ComeBack;++tick){
        shop.step();
        if(tick%3)continue;
        std::cout<<"counter";write(shop.owner);std::cout<<'\n';
    }
    shop.pages.clear();shop.menu=store::Shop::Menu::Closed;
    shop.away=true;shop.spade.held=true;
    run.hero.pos={80,126};run.hero.facing=Right;
    shop.collect(run.hero,true);
    for(int tick=1;tick<=200;++tick){
        shop.step();
        shop.customerWalk.step(run.hero,store::scene);
        if(tick%3==0){
            std::cout<<"debt";write(shop.owner);write(run.hero);std::cout<<'\n';
        }
        auto before=shop.collection;
        shop.collectionStep(run.hero);
        if(before!=shop.collection)std::cout<<"collect "<<tick<<' '<<int(shop.collection)<<'\n';
        if(shop.menu==store::Shop::Menu::Ask){
            std::cout<<"ask "<<tick;write(shop.owner);write(run.hero);std::cout<<'\n';
            break;
        }
        shop.pages.clear();
    }
    for(int n=0;n<4;++n){
        bridge::Toll toll;
        toll.enter(n);
        int wait=toll.idle;
        for(int i=0;i<wait;++i)toll.warningStep([]{return 0;});
        std::cout<<"warning "<<wait<<' '<<toll.shout<<'\n';
    }
    bridge::Toll toll;
    run.hero.pos={91,125};run.hero.path.clear();run.hero.facing=Right;
    run.food.place[Kitchen::Fish]=Kitchen::Bag;
    toll.give(Kitchen::Fish,run.food);
    toll.pages.clear();
    using Stage=bridge::Toll::Stage;
    for(int tick=0;tick<550&&toll.active();++tick){
        if(tick%3==0){
            if(toll.stage==Stage::Walk||toll.stage==Stage::Reaction&&toll.animation==1){
                std::cout<<"paid";write(run.hero);std::cout<<'\n';
            }
            if(toll.stage==Stage::HandOver||toll.stage==Stage::Walk&&toll.animation==30||toll.stage==Stage::Reaction){
                bridge::Toll::Samples history{};
                int n=toll.history(history);
                auto& actor=toll.guard;
                auto layers=actor.sampleLayers(actor.costume,0,false,0,0,{},true,-1,std::span(history).first(n));
                std::cout<<"guard "<<actor.pose;
                for(int i=0;i<16;++i)if(layers[i]>=0)std::cout<<' '<<i<<' '<<layers[i];
                std::cout<<'\n';
            }
            if(toll.stage==Stage::LookBack)std::cout<<"turn "<<int(run.hero.facing)<<'\n';
        }
        toll.step(run.hero);
    }
    CHECK(!toll.active());
    for(auto leg:store::Trail::legs){
        store::Trail guide;
        guide.index=int(std::find_if(std::begin(guide.legs),std::end(guide.legs),
                        [&](auto& row){return row.room==leg.room;})-std::begin(guide.legs));
        for(int i=1;i<2000&&guide.room()==leg.room;++i){
            if(guide.step(leg.room,run.forest))run.forest.ravineOpen=true;
            if(i%3)continue;
            std::cout<<"guide "<<leg.room<<' '<<i;
            write(guide.guide);
            std::cout<<' '<<guide.departing<<'\n';
        }
    }
    return 0;
}
