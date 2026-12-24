// LS 200 de la sala 11. Comparar la imagen completa, incluido el personaje.
static void checkIslandShake(bool trace){
    using namespace departure;
    using namespace debug;
    constexpr int expected[]={0,1,2,1,0,2,3,1};
    for(int phase=0;phase<8;++phase){
        auto game=create(destinations[SummitStart]);
        auto& land=game->landing;
        auto& shot=land.atlas.shot;
        shot.aim=4;shot.used=true;shot.rock=0;
        shot.impact(land.text,land.atlas.home.withHerman,false);
        land.tick=phase;
        for(int i=0;i<9;++i){
            CHECK(shot.phase==BoulderShot::Shake&&shot.tick==i);
            shot.phase=BoulderShot::Drop;
            game->draw();
            auto still=game->screen.pixels;
            shot.phase=BoulderShot::Shake;
            game->draw();
            auto& pixels=game->screen.pixels;
            int rows=0;
            while(rows<=3&&!std::equal(still.begin()+rows*Screen::width,still.end(),pixels.begin()))++rows;
            CHECK(rows==expected[(phase+i)&7]);
            CHECK(std::all_of(pixels.end()-rows*Screen::width,pixels.end(),[&](auto c){return c==game->screen.inkColor(0);}));
            if(trace)std::cout<<rows<<(i==8?'\n':' ');
            game->step();
        }
        CHECK(shot.phase==BoulderShot::Comment&&!land.text.empty());
        CHECK(land.bunch!=Landing::Bunch::OnPalm);
        auto still=game->screen.pixels;
        shot.shakeScreen(game->screen,3);
        CHECK(game->screen.pixels==still);
        land.text.clear();
        shot.impact(land.text,land.atlas.home.withHerman,true);
        CHECK(shot.phase==BoulderShot::Comment&&!land.text.empty());
    }
}
