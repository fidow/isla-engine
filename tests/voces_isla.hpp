// Recibir las muestras de research/voces_isla.py y comprobar el cuadro del juego.
static void islandSpeechSamples(){
    using namespace departure;
    int room,actor,x,y,heroX,heroY,index,steps,pixels;
    std::string key;
    while(std::cin>>room>>actor>>x>>y>>heroX>>heroY>>key>>index>>steps>>pixels){
        auto game=debug::create(debug::destinations[debug::BeachStart]);
        auto& land=game->landing;
        auto& atlas=land.atlas;
        auto& tribe=atlas.tribe;
        auto& screen=game->screen;
        auto& hero=game->hero;
        hero.pos={heroX,heroY};
        game->location=Location(room);
        land.stage=Landing::Free;
        if(room==2){
            screen.camera=0;
            screen.palette=jungle::scene.colors;
            screen.background(jungle::scene.background,0);
            for(const auto& item:jungle::scene.objects)if(item.id==index)
                MapCaption(item.name,{x,y}).draw(screen);
        }else{
            if(room==86){
                game->location=Location::Village;
                tribe.begin(VillageVisit::GivingGuide);
                tribe.delivery.stage=GuideDelivery::Necklace;
            }else if(key=="villageLocked"){
                tribe.begin(VillageVisit::LockDoor);
                tribe.encounters=1;tribe.clock=VillageVisit::doorSpeech;
            }else if(key=="villageIntro1")tribe.begin(VillageVisit::Intro);
            else if(key=="villageEscape"){
                tribe.begin(VillageVisit::Escape);
                tribe.escapeCamera=VillageVisit::panEnd;
            }else if(key=="villageHerman"){
                tribe.accepted=tribe.picker=true;
                for(int line=0;line<=index;++line){
                    tribe.ambientHerman(tribe.cameraFor(Location::Village,heroX),false);
                    if(line==index)break;
                    while(tribe.ambientTicks>1)tribe.ambientHerman(tribe.cameraFor(Location::Village,heroX),false);
                }
                CHECK(tribe.ambientLine==index&&tribe.ambientTicks==steps+VillageVisit::cycle);
            }else if(key=="beachVisit0"){
                land.enter(Landing::Calls);land.tick=index*Landing::callTime;
                CHECK(Landing::callTime==steps);
            }else if(room==20&&actor==7){
                land.stage=Landing::Speech;land.guest.pos={x,y};
            }else if(actor==7){
                atlas.visitor.pos={x,y};
                atlas.visitor.phase=HermanVisit::Conversation;
                atlas.visitor.talk.place=game->location;
            }
            if(key!="beachVisit0"&&key!="villageHerman"){
                int who=actor==1?0:actor==255?5:actor;
                land.text.say(who?Voice::Other:Voice::Player,lines.at(key).at(index),who);
                land.measureSpeech(hero,game->location);
                CHECK(land.text.current().duration==steps);
            }
            game->draw();
        }
        CHECK(pixels>0);
        for(int i=0;i<pixels;++i){
            int at,color;
            CHECK(std::cin>>at>>color);
            if(screen.pixels.at(at)!=screen.inkColor(color)){
                std::cerr<<key<<" ["<<index<<"] ("<<at%320<<","<<at/320<<") "<<color<<"\n";
                CHECK(false);
            }
        }
        std::cout<<key<<' '<<index<<' '<<pixels<<'\n';
    }
}

static void islandSpeechRestore(){
    auto game=debug::create(debug::destinations[debug::HermanStart]);
    auto& tribe=game->landing.atlas.tribe;
    CHECK(tribe.herman()&&tribe.ambientLine<0);
    using isla::TextSpeed;
    int speed=TextSpeed::level();
    while(TextSpeed::level()>0)TextSpeed::change(-1);
    game->step();
    auto slow=saveGame(*game);
    while(TextSpeed::level()<9)TextSpeed::change(1);
    auto copy=loadGame(slow);
    CHECK(copy&&copy->landing.atlas.tribe.ambientTicks==tribe.ambientTicks);
    while(TextSpeed::level()>speed)TextSpeed::change(-1);
    unsigned visible=0,pauses=0;
    for(int tick=0;tick<800;++tick){
        auto& next=copy->landing.atlas.tribe;
        CHECK(tribe.ambientLine==next.ambientLine&&tribe.ambientTicks==next.ambientTicks);
        CHECK(tribe.ambientLine>=0&&tribe.ambientLine<6);
        if(tribe.ambientTicks==18||tribe.ambientTicks==2){
            auto data=saveGame(*game);
            auto first=data.find(" VILLAGEVOICE "),last=data.find(" FAVOR ");
            CHECK(first!=std::string::npos&&last!=std::string::npos&&last>first);
            (tribe.ambientTicks==18?visible:pauses)|=1u<<tribe.ambientLine;
            auto prefix=data.substr(0,first),tail=data.substr(last);
            auto old=loadGame(prefix+tail);
            CHECK(old&&saveGame(*old)==prefix+tail&&old->landing.atlas.tribe.ambientLine<0);
            old->step();
            CHECK(old->landing.atlas.tribe.ambientLine==0);
            for(auto bad:{" -1 1"," 6 1"," 0 0"," 0 999"})
                CHECK(!loadGame(prefix+" VILLAGEVOICE"+bad+tail));
            copy=loadGame(data);
            CHECK(copy&&saveGame(*copy)==data);
        }
        game->step();
        copy->step();
    }
    CHECK(visible==63&&pauses==63);
    tribe.leaveVillage();
    CHECK(tribe.ambientLine<0&&tribe.ambientTicks==0);
}

static void islandSpeechTiming(){
    islandSpeechRestore();
    using namespace departure;
    auto game=debug::create(debug::destinations[debug::BeachStart]);
    auto& land=game->landing;
    land.enter(Landing::Calls);
    for(int tick=0;tick<60;++tick){
        CHECK(land.stage==Landing::Calls&&land.tick/12==tick/12);
        land.step(game->hero,game->location);
    }
    CHECK(land.stage==Landing::Retreat);
    auto& tribe=land.atlas.tribe;
    tribe.accepted=tribe.picker=true;
    tribe.ambientHerman(191,false);
    CHECK(tribe.ambientLine<0);
    for(int i=0;i<7;++i){
        tribe.ambientHerman(288,false);
        CHECK(tribe.ambientLine==i%6&&tribe.ambientTicks>3);
        int duration=tribe.ambientTicks;
        for(int t=1;t<duration;++t){
            tribe.ambientHerman(288,false);
            CHECK(tribe.ambientLine==i%6&&tribe.ambientTicks==duration-t);
        }
    }
}
