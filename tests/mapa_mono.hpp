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
}

static void checkTinySave(){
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
