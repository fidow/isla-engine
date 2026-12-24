// LS 201 de LF 73. Usar el mismo reloj y los mismos objetivos que el ratón.
static bool literas(bool trace){
    using namespace lookout;
    using namespace lookout::debug;
    using namespace lookout::departure;
    constexpr auto room=Location::Bunks;
    auto sample=[](const Coast& game){
        const auto& cargo=game.landing.atlas.cargo;
        auto at=[&](Point p){auto o=cargo.hit(Location::Bunks,p);return o?o->id:0;};
        auto actor=cargo.bunkActor(game.landing.tick);
        int overlay=cargo.bunkOverlay();
        auto layers=actor.sampleLayers(actor.costume,0,false,overlay);
        return std::array<int,6>{at({135,55}),at({72,77}),overlay?overlay:actor.pose,layers[0],layers[1],layers[2]};
    };
    if(trace){
        int n,x;
        while(std::scanf("%d",&n)==1){
            auto game=create(destinations[BunksStart]);
            for(int i=0;i<n;++i){
                if(std::scanf("%d",&x)!=1)return false;
                game->hero.pos.x=x;
                if(i)for(int j=0;j<3;++j)game->step();
                for(int v:sample(*game))std::printf("%d ",v);
                std::printf("\n");
            }
        }
        return true;
    }

    auto game=create(destinations[TickleStart]);
    std::unique_ptr<Coast> copy;
    for(int t=0;t<=219;++t){
        // X 120 no oculta los objetivos. Después de 119 tampoco los devuelve.
        int x=t<6?120:t<9?119:t<=93?120:137;
        for(auto g:{game.get(),copy.get()})if(g){
            g->hero.pos.x=x;
            if(t)g->step();
        }
        const auto& cargo=game->landing.atlas.cargo;
        auto state=sample(*game);
        bool shown=t<6||t>=180;
        int pose=t<6||t>=213?6:t<156?7:9;
        if(state[0]!=(shown?764:0)||state[1]!=(shown?765:0)||state[2]!=pose||cargo.busy())return false;
        if(copy&&sample(*copy)!=state)return false;
        if(t!=2&&t!=8&&t!=93&&t!=155&&t!=156&&t!=179&&t!=180&&t!=212&&t!=214)continue;
        auto data=saveGame(*game);
        auto first=data.find(" BUNKCLOCK "),last=data.find(" MAGNET ");
        if(first==std::string::npos||last==std::string::npos||last<=first)return false;
        copy=loadGame(data);
        if(!copy||saveGame(*copy)!=data||sample(*copy)!=state)return false;
        auto prefix=data.substr(0,first),tail=data.substr(last);
        auto legacy=loadGame(prefix+tail);
        if(!legacy||sample(*legacy)[0]!=(x<120?0:764))return false;
        if(t==8)for(auto bad:{" -1 1"," 4 1"," 0 0"," 0 37"," 1 88"," 2 25"," 3 34"})
            if(loadGame(prefix+" BUNKCLOCK"+bad+tail))return false;
        if(t==179||t==180){
            auto trial=loadGame(data);
            trial->key('u');trial->click({166,165});trial->click({135,55});
            if(trial->landing.pending!=(shown?764:0))return false;
            if(shown){
                for(int i=0;i<180;++i)trial->step();
                auto& c=trial->landing.atlas.cargo;
                if(c.tickles!=2||c.hit(room,{135,55})||c.hit(room,{72,77}))return false;
                auto jug=c.hit(room,{63,95});
                if(!jug||jug->id!=762)return false;
                auto after=saveGame(*trial);
                if(after.empty()||after.find(" BUNKCLOCK ")!=std::string::npos)return false;
                after.insert(after.find(" MAGNET ")," BUNKCLOCK 1 13");
                if(loadGame(after))return false;
            }
        }
    }
    return true;
}
