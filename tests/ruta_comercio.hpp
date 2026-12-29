static void checkRestock(bool trace=false){
    using Shop=store::Shop;
    for(bool shovel:{false,true})for(int skipAt:{-1,1,2,3}){
        auto game=std::make_unique<Coast>();
        auto& run=*game;
        run.key('v');
        run.location=Location::Store;
        run.hero.pos=store::approach408;
        run.hero.facing=Right;
        run.hero.path.clear();
        run.screen.camera=0;
        run.purse.balance=70;
        auto& shop=run.shop;
        auto& article=shovel?shop.spade:shop.blade;
        article.held=true;
        shop.begin();
        run.skip();
        run.key('1');run.skip();
        run.key('3');
        CHECK(shop.menu==Shop::Menu::Restock&&article.due());
        CHECK(!shop.pages.empty()&&shop.pages.current().voice==Voice::Player);
        run.click({0,0});
        CHECK(!shop.pages.empty()&&shop.pages.current().text==store::lines.at(
              shovel?store::Cue::putBack:store::Cue::expected).front());
        run.click({0,0});
        CHECK(shop.restock==Shop::Restock::Outward&&shop.pages.empty());
        auto sample=std::make_unique<Screen>(store::scene.colors,store::scene.mask,lookout::font,prologue::smallFont,9);
        auto shelf=[&]{
            sample->background(store::scene.background,0);
            store::Shop full;
            full.draw(*sample);
            auto before=sample->pixels;
            sample->background(store::scene.background,0);
            shop.draw(*sample);
            return sample->pixels==before;
        };
        CHECK(!shelf()&&saveGame(run).empty());
        int elapsed=0;
        const int distance=shovel?60:4,returning=shovel?61:7;
        while(shop.menu==Shop::Menu::Restock&&elapsed<400){
            if(skipAt==int(shop.restock)){
                run.skip();
                break;
            }
            run.step();++elapsed;
            const int since=elapsed-3*distance;
            if(trace&&skipAt<0&&elapsed%3==0)
                std::cout<<"restock "<<(shovel?410:402)<<' '<<elapsed<<' '<<run.hero.pos.x<<' '
                         <<run.hero.pos.y<<' '<<int(run.hero.facing)<<' '<<run.hero.pose<<' '
                         <<shelf()<<' '<<article.held<<'\n';
            if(skipAt<0){
                CHECK(run.hero.pose==(since>=0&&since<(shovel?6:9)?10:0));
                if(since==-1||since==0||since==9)CHECK(shelf()==(since>=0));
                if(elapsed<3*(distance+3+returning))CHECK(article.due()&&shop.options(run.purse).empty());
            }
        }
        if(skipAt<0)CHECK(elapsed==3*(distance+3+returning));
        CHECK(shop.menu==Shop::Menu::Ask&&!shop.pages.empty()&&shelf());
        CHECK(!article.held&&!article.paid&&run.purse.balance==70);
        CHECK(run.hero.pos==store::approach408&&run.hero.facing==Right&&run.hero.pose==0&&run.hero.path.empty());
        CHECK(shop.pages.current().text==store::lines.at(shovel?store::Cue::afford:store::Cue::waste).front());
        run.click({0,0});
        CHECK(shop.options(run.purse)==std::vector{store::Cue::browse});
        run.skip();
        auto target=shop.hit(shovel?Point{143,60}:Point{226,95});
        CHECK(!shop.active()&&target&&target->id==(shovel?410:402));
    }
}

static void checkCursorOrders(){
    auto game=std::make_unique<Coast>();
    game->key('v');
    auto& screen=game->screen;
    screen.palette=store::scene.colors;
    auto reference=std::make_unique<Screen>(screen);
    // Al mover el puntero o hacer clic solo se admite el ancho de cada
    // rótulo y sus ocho líneas. La celda adyacente puede solapar un píxel.
    for(bool bird:{false,true}){
        const auto& widths=bird?hook::House::birdWidths:Actions::verbWidths;
        const auto& birdLabels=hook::lines.at("birdVerbs");
        for(int i=0;i<12;++i){
            Point start=Actions::origin(i);
            int width=screen.textWidth(bird?std::u32string_view(birdLabels.at(i)):
                                           std::u32string_view(verbs[i].label));
            CHECK(width==widths[i]);
            int end=std::min(start.x+width,i<8?Actions::origin(i+4).x:150);
            CHECK(Actions::hit(start,widths)==i);
            CHECK(Actions::hit({end-1,start.y+7},widths)==i);
            CHECK(Actions::hit({end,start.y},widths)!=i);
            CHECK(Actions::hit({start.x-1,start.y},widths)!=i);
            CHECK(Actions::hit({start.x,start.y+8},widths)==-1);
            CHECK(Actions::hit({start.x,start.y-1},widths)==-1);
        }
    }
    auto label=[&](std::u32string_view title,int color){
        reference->pixels.fill(0);
        reference->label(title,{(320-reference->textWidth(title))/2,144},color);
        CHECK(std::equal(reference->pixels.begin()+144*320,reference->pixels.begin()+153*320,
                         screen.pixels.begin()+144*320));
    };
    for(bool cave:{false,true}){
        Actions panel;
        auto colors=cave?ActionColors{4,4,4,14,12}:ActionColors{};
        panel.selected=Verb::Look;
        screen.pixels.fill(0);panel.drawCommand(screen,U"Mirar puerta",colors);
        label(U"Mirar puerta",cave?4:3);
        for(int i=0;i<12;++i)reference->label(verbs[i].label,Actions::origin(i),cave?4:2);
        CHECK(std::equal(reference->pixels.begin()+153*320,reference->pixels.begin()+189*320,
                         screen.pixels.begin()+153*320));
        panel.issued=U"Abrir puerta";
        screen.pixels.fill(0);panel.drawCommand(screen,U"Ir a",colors);
        label(U"Abrir puerta",cave?12:11);
    }
    game->location=Location::Store;
    game->hero.pos={232,135};game->hero.path.clear();screen.camera=0;
    game->key('o');game->click({75,109});
    CHECK(game->pending&&game->pending->id==401&&game->actions.issued==U"Abrir puerta");
    game->actions.cursor={30,50};
    game->step();
    CHECK(game->actions.issued==U"Abrir puerta");
    for(int t=0;t<270&&game->pending;++t)game->step();
    CHECK(!game->pending&&game->actions.issued.empty());
    game->location=Location::Bar;
    game->actions.selected=Verb::Give;
    CHECK(game->commandTarget(332,true));
    game->barTalk.memory.trials.fill(tavern::Progress::Acquired);
    CHECK(!game->commandTarget(332,true));
    game->actions.selected=Verb::Talk;
    CHECK(game->commandTarget(332,false));
    game->cookTalk.memory=12;
    CHECK(!game->commandTarget(332,false));
    game->location=Location::Village;
    CHECK(!game->commandTarget(972,false)&&game->commandTarget(310,false));
    game->actions.selected=Verb::Give;
    CHECK(game->commandTarget(972,true)&&game->commandTarget(310,true));
    game->location=Location::Grove;
    CHECK(game->commandTarget(2,true));
    game->location=Location::Village;
    CHECK(!game->commandTarget(2,true));

    auto& home=game->house;
    game->location=Location::House;
    home.phase=hook::House::Phase::Door;
    CHECK(game->suggestedVerb(486)==Verb::Open);
    home.phase=hook::House::Phase::Bird;
    auto bird=home.hit({375,80});
    CHECK(bird&&bird->id==486&&!game->suggestedVerb(486));
    auto& labels=hook::lines.at("birdVerbs");
    screen.palette=reference->palette=hook::scene.colors;
    {
        auto run=std::make_unique<Coast>();
        run->key('v');
        run->location=Location::House;
        run->house.phase=hook::House::Phase::Bird;
        run->key('g');
        CHECK(run->house.birdVerb==7);
        run->click({47,157});
        CHECK(run->house.birdVerb==7);
        run->click({5,152});
        CHECK(run->house.birdVerb==7);
        run->click({47,184});
        CHECK(run->house.birdVerb==3);
        run->click({48,184});
        CHECK(run->house.birdVerb==7);
    }
    game->actions.cursor={215,80};
    for(int selected=0;selected<12;++selected){
        home.birdVerb=selected;
        screen.pixels.fill(0);reference->pixels.fill(0);
        home.birdActions(screen,game->actions,bird);
        for(int i=0;i<12;++i)
            reference->label(labels.at(i),Actions::origin(i),i==0?14:2);
        CHECK(std::equal(reference->pixels.begin()+153*320,reference->pixels.end(),
                         screen.pixels.begin()+153*320));
        label(labels.at(selected)+U" "+bird->name,3);
    }
    auto gym=debug::create(debug::destinations[debug::Map]);
    CHECK(gym);
    debug::grant(*gym,6);
    CHECK(gym->location==Location::GymInside&&gym->suggestedVerb(713)==Verb::Open);
    auto door=[&](bool secondary=false){
        gym->draw();gym->click({40,86},secondary);
        for(int i=0;i<120&&(gym->pending||!gym->hero.path.empty());++i)gym->step();
    };
    door(true);
    CHECK(gym->training.doorOpen&&!gym->suggestedVerb(713));
    gym=loadGame(saveGame(*gym));
    CHECK(gym&&gym->training.doorOpen&&!gym->suggestedVerb(713));
    gym->key('c');door();
    CHECK(!gym->training.doorOpen&&gym->suggestedVerb(713)==Verb::Open);
    gym->key('o');door();door();
    CHECK(gym->location==Location::Gym&&gym->suggestedVerb(592)==Verb::Close);
    // OC 592 rechaza Cerrar vía SC 3. La frase no consume el siguiente verbo.
    gym->click({135,73},true);
    for(int t=0;t<120&&gym->talk.pages.empty();++t)gym->step();
    auto& pages=gym->talk.pages;
    CHECK(!pages.empty()&&pages.current().text==replies::lines.at("other").front());
    CHECK(!gym->pending&&gym->actions.issued.empty()&&gym->actions.selected==Verb::Walk);
    CHECK(gym->food.selected==-1&&gym->food.usingItem==-1&&!gym->spadeSelected&&saveGame(*gym).empty());
    int duration=pages.current().duration;
    gym->click({104,165});
    CHECK(gym->actions.selected==Verb::Look&&!pages.empty()&&pages.current().duration==duration);
    gym->key('o');
    CHECK(gym->actions.selected==Verb::Open&&!pages.empty()&&pages.current().duration==duration);
    for(int t=1;t<duration;++t)gym->step();
    CHECK(!pages.empty()&&pages.current().duration==1&&saveGame(*gym).empty());
    gym->step();
    CHECK(pages.empty()&&gym->actions.selected==Verb::Open&&loadGame(saveGame(*gym)));
    gym->key('w');
    refusal(pages,Verb::Take);
    refusal(pages,Verb::Open);
    CHECK(pages.remainingPages()==1&&pages.current().text==replies::lines.at("open").front());
    pages.say(Voice::Player,U"Control");
    CHECK(pages.remainingPages()==1&&pages.blocksInput()&&pages.current().text==U"Control");
    gym->key('p');
    CHECK(gym->actions.selected==Verb::Walk);
    gym->click({104,165});
    CHECK(pages.empty()&&gym->actions.selected==Verb::Walk);
    // El panel visible tras SC 12 conserva sus píxeles mientras habla Guybrush.
    for(auto destination:{debug::IdolStart,debug::CliffStart,debug::BunksStart}){
        auto panel=debug::create(debug::destinations[destination]);
        CHECK(panel&&panel->landing.text.empty());
        auto& text=panel->landing.text;
        panel->key('o');
        panel->draw();
        auto& pixels=panel->screen.pixels;
        auto initial=pixels;
        auto sameTitle=[&]{
            return std::equal(initial.begin()+144*320,initial.begin()+152*320,pixels.begin()+144*320);
        };
        refusal(text,Verb::Use);
        panel->draw();
        CHECK(sameTitle()&&!text.blocksInput()&&saveGame(*panel).empty());
        panel->click({104,165});
        panel->draw();
        CHECK(!sameTitle()&&panel->actions.selected==Verb::Look&&!text.empty());
        panel->key('o');
        panel->draw();
        CHECK(sameTitle()&&!text.empty());
    }
}

static void checkTradeSpeech(){
    auto visit=std::make_unique<Coast>();
    auto& run=*visit;
    run.key('v');
    auto& screen=run.screen;
    CHECK(&screen.voiceFont==&prologue::smallFont&&screen.voiceHeight==9);
    screen.palette=store::scene.colors;screen.camera=0;
    run.shop.queueRemark(5);
    CHECK(run.shop.remarks.current().characters()==26);
    run.shop.say(store::Cue::masterSays);
    run.shopStep();
    CHECK(run.shop.pages.current().characters()==58);
    run.town.citizen.pos={240,135};
    run.vendor.begin();run.advanceVendor();
    CHECK(run.vendor.pages.current().characters()==43);
    run.yard.say("glad");
    run.yard.step(run.hero,screen,run.shop,run.purse);
    CHECK(run.yard.pages.current().characters()==33);

    auto expected=std::make_unique<Screen>(screen);
    auto& house=run.house;
    screen.camera=160;
    auto count=[&](const char* key,int x,int n){
        house.host.pos={x,139};house.say(key);
        house.step(run.hero,screen,false);
        CHECK(!house.pages.empty()&&house.pages.current().characters()==n);
        house.pages.clear();
    };
    count("first",200,28);
    count("bold",260,33);
    house.host.pos={137,139};
    auto aside=[&](const char* key,int center,int y,int ink){
        screen.pixels.fill(0);expected->pixels.fill(0);
        while(!house.pages.empty()&&!house.pages.current().cue)house.pages.advance();
        CHECK(!house.pages.empty()&&house.pages.current().text==hook::lines.at(key).front());
        house.drawSpeech(screen,run.hero);
        expected->fixedSpeech(hook::lines.at(key).front(),center,y,ink);
        CHECK(screen.pixels==expected->pixels);
        house.pages.clear();
    };
    screen.camera=0;
    house.skull();
    aside("skull",137,59,7);
    house.menu={"mistake"};house.choose(0);
    aside("farewell",137,59,7);
    screen.camera=160;
    house.tick=2*hook::House::cycle;
    house.advanceJoin(run.hero);
    aside("squawk",210,67,10);

    screen.camera=108;
    constexpr Point left[]={{153,52},{131,65},{171,70}};
    for(int i=0;i<3;++i){
        screen.pixels.fill(0);expected->pixels.fill(0);
        run.yard.rattle=1+9*i;
        run.yard.noise(screen);
        expected->paragraph(prologue::smallFont,shipyard::lines.at("machineNoise")[i],
                            left[i],320,9,i==1?12:4,false);
        CHECK(screen.pixels==expected->pixels);
    }
}

static void checkStanObjects(){
    checkTradeSpeech();
    checkCursorOrders();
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
    auto depart=[&](const char* required,const char* absent,bool track=false){
        if(track)game->location=Location::Shipyard;
        yard.leave(game->hero);
        bool has=false;
        while(!yard.pages.empty()){
            const auto& text=yard.pages.current().text;
            CHECK(text!=shipyard::lines.at(absent).front());
            if(text==shipyard::lines.at(required).front())has=true;
            yard.pages.advance();
        }
        CHECK(has);
        for(int i=0;i<200&&yard.busy();++i){
            if(track)game->step();
            else yard.step(game->hero,game->screen,game->shop,game->purse);
        }
        CHECK(!yard.busy()&&yard.card&&yard.compass);
        std::stringstream stream;
        yard.write(stream,game->purse);
        Yard restored;
        CHECK(restored.read(stream,game->purse)&&yard.cards()==restored.cards());
        CHECK(yard.cardSlots()==restored.cardSlots());
    };
    depart("souvenir","tooMany");
    for(int count=2;count<=5;++count){
        depart("thanks","tooMany");
        CHECK(yard.cards()==count);
    }
    depart("tooMany","thanks");CHECK(yard.cards()==5);
    {
        game->townList=true;
        game->townScroll=999;
        CHECK(game->restoreTownOrder({683,800,683,683,683,683}));
        CHECK(!game->restoreTownOrder({683,800,683,683,683,683,683}));
        auto items=game->inventorySlots();
        CHECK(items.size()==6&&items[1].id==800&&
              std::count_if(items.begin(),items.end(),[](auto& e){return e.id==683;})==5);
        game->townList=false;
        game->townScroll=0;
    }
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
    auto order=[&]{
        std::ostringstream out;
        game->writeTownOrder(out);
        return out.str();
    };
    CHECK(yard.cardSlots()==4&&order()==" @MELEEORDER 5 800 683 683 683 683");
    game->townList=true;
    for(auto& slot:game->inventorySlots())CHECK(slot.id!=683);
    {
        std::ostringstream out;
        yard.write(out,game->purse);
        auto saved=out.str();
        auto slash=saved.find("/4");
        CHECK(slash!=std::string::npos);
        for(auto bad:{"/0","/-1","/76","/x"}){
            std::istringstream input(std::string(saved).replace(slash,2,bad));
            Yard invalid;
            CHECK(!invalid.read(input,game->purse));
        }
        std::istringstream input(saved);
        CHECK(yard.read(input,game->purse)&&!yard.cards()&&yard.cardSlots()==4);
    }
    depart("forgot","souvenir",true);
    CHECK(yard.cards()==1&&yard.cardSlots()==5);
    CHECK(order()==" @MELEEORDER 6 800 683 683 683 683 683");
    for(int count=2;count<=5;++count){
        depart("thanks","tooMany",true);
        CHECK(yard.cards()==count&&yard.cardSlots()==count+4);
    }
    depart("tooMany","thanks",true);
    CHECK(yard.cards()==5&&yard.cardSlots()==9);
    CHECK(order()==" @MELEEORDER 10 800 683 683 683 683 683 683 683 683 683");

    for(bool ship:{false,true}){
        auto visit=debug::create(debug::destinations[ship?debug::Cabin:debug::GuideStart]);
        CHECK(visit&&visit->yard.compass&&visit->yard.card);
        {
            auto copy=loadGame(saveGame(*visit));
            CHECK(copy);
            copy->yard.copies=2;
            CHECK(copy->restoreTownOrder({683,800,683}));
            if(ship)copy->cargoList=true;
            else{copy->islandList=true;copy->landedBag=true;}
            copy=loadGame(saveGame(*copy));
            CHECK(copy&&copy->yard.cards()==2);
            std::vector<int> bag;
            for(int offset=0;offset<80;++offset){
                if(ship)copy->cargoScroll=offset;
                else copy->islandScroll=offset;
                auto items=copy->inventorySlots();
                if(items.empty())break;
                if(!offset)for(auto& i:items)bag.push_back(i.id);
                else if(items.back().id!=bag.back())bag.push_back(items.back().id);
            }
            auto card=std::find(bag.begin(),bag.end(),683);
            CHECK(std::count(bag.begin(),bag.end(),683)==2&&bag.end()-card>=3&&
                  card[1]==800&&card[2]==683);
            copy->yard.remnants=4;
            CHECK(copy->restoreTownOrder({800,683,683,683,683,683,683}));
            copy=loadGame(saveGame(*copy));
            CHECK(copy&&copy->yard.cards()==2&&copy->yard.cardSlots()==6);
            std::ostringstream out;
            copy->writeTownOrder(out);
            CHECK(out.str()==" @MELEEORDER 7 800 683 683 683 683 683 683");
        }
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
    tribe.offer(860,text,[](int){return 0;});
    CHECK(tribe.offering()&&!tribe.guide&&text.current().text==departure::lines.at("villageRejectGuide").front());
}

// Salida para research/comercio.py. Usa los controladores jugables y las salas
// del paquete. Los datos de la copia de referencia solo los consume la sonda.
static int traceTrade(){
    checkRestock(true);
    auto game=std::make_unique<Coast>();
    auto& run=*game;
    run.key('v');
    for(int i=0;i<7;++i){
        run.yard.trade.chooseExtra(false);
        std::cout<<"extra "<<i<<' '<<run.yard.trade.quote()<<'\n';
    }
    store::Shop arrivals;
    for(int n=0;n<40;++n){
        arrivals.arrive(false,isla::drawSeeded(arrivals.visitSeed,4));
        std::cout<<"absent "<<arrivals.visitSeed<<' '<<arrivals.away<<'\n';
    }
    for(int mask=0;mask<8;++mask){
        store::Shop comments;
        comments.caughtLeaving=mask&1;comments.blade.paid=mask&2;comments.spade.paid=mask&4;
        for(int i=0;i<40;++i){
            comments.waitForRemark=1;
            comments.browseStep(false,[&](int n){return isla::drawSeeded(comments.remarkSeed,n);});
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
    shop.arrive(false,1);
    std::cout<<"greeting "<<shop.greeting<<' '<<shop.waitForRemark<<'\n';
    shop.away=true;shop.bell();
    for(int i=1;i<=180;++i){
        bool away=shop.away;
        shop.step(run.purse);
        if(away&&!shop.away)std::cout<<"entry "<<i<<'\n';
        if(!shop.pages.empty()){
            std::cout<<"bell "<<i<<'\n';
            shop.pages.clear();shop.step(run.purse);
            break;
        }
    }
    for(int tick=1;tick<=210&&shop.menu==store::Shop::Menu::ComeBack;++tick){
        shop.step(run.purse);
        if(tick%3)continue;
        std::cout<<"counter";write(shop.owner);std::cout<<'\n';
    }
    shop.pages.clear();shop.menu=store::Shop::Menu::Closed;
    shop.away=true;shop.spade.held=true;
    run.hero.pos={80,126};run.hero.facing=Right;
    shop.collect(run.hero,true);
    for(int tick=1;tick<=200;++tick){
        shop.step(run.purse);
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
