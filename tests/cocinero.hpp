#pragma once

// SC 59 y SC 14. Los mensajes se dejan caducar sin ayuda del ratón.
static void testCookClock(bool trace){
    std::array<Color,256> indices{};
    for(int i=0;i<256;++i)indices[i]=0xff000000u|i;
    auto screen=std::make_unique<Screen>(indices.data(),Bitmap{},font,prologue::smallFont,prologue::smallHeight);
    const int priorSpeed=TextSpeed::level();
    auto speed=[](int level){
        while(TextSpeed::level()!=level)TextSpeed::change(level-TextSpeed::level());
    };
    for(int level:{6,9,0}){
        speed(level);
        for(int route=0;route<10;++route){
            CookTalk cook;
            Actor seated{bar::seated,{428,125},Front,{}};
            ScriptRandom rng;
            Direction facing=Left;
            if(route>=3)cook.memory=CookTalk::News;
            if(route==9)cook.memory|=CookTalk::Farewell|CookTalk::Why|CookTalk::Ship|CookTalk::Companion;
            const int selection[]={0,1,2,0,1,2,3,4,4,0};
            const bool jar=route==8;
            cook.begin();
            int cycle=0,news=-1;
            for(;cycle<1500;++cycle){
                if(cycle){
                    for(int step=0;step<3;++step){
                        cook.stepPose();
                        cook.step(rng,jar,facing);
                    }
                }
                if(cycle==8){
                    cook.choose(selection[route]);
                    CHECK(!cook.pages.empty()&&cook.pages.current().voice==Voice::Player);
                }
                if(news<0&&(cook.memory&CookTalk::News))news=cycle-8;
                if(trace){
                    int who=0,length=0,ticks=0;
                    if(!cook.pages.empty()){
                        const auto& p=cook.pages.current();
                        who=p.voice==Voice::Player?1:p.pose;
                        length=p.characters();
                        ticks=p.duration;
                    }
                    std::cout<<level<<' '<<route<<' '<<cycle<<' '<<cook.memory<<' '<<cook.learnedRaid
                        <<' '<<cook.topics().size()<<' '<<who<<' '<<length<<' '<<ticks
                        <<' '<<rng.first<<' '<<rng.second<<' '<<cook.active();
                    if(level==6){
                        auto layers=seated.sampleLayers(seated.costume,0,false,0,0,{},true,-1,cook.layers);
                        for(int i=2;i<=7;++i)std::cout<<' '<<layers[i];
                    }
                    if(level==6&&who&&ticks==cook.pages.current().initial){
                        screen->pixels.fill(indices[254]);
                        cook.drawPage(*screen);
                        const Color ink=indices[who==255?4:who==1?15:11];
                        for(int i=0;i<320*144;++i)if(screen->pixels[i]==ink)std::cout<<' '<<i;
                    }
                    std::cout<<'\n';
                }
                if(cycle>8&&(cook.phase==CookTalk::Menu||!cook.active()))break;
            }
            CHECK(cycle<1500);
            if(level==6&&route<3){
                int expected[]={37,38,69};
                CHECK(news==expected[route]);
            }
            CHECK(cook.learnedRaid==(route==1));
            CHECK((cook.phase==CookTalk::Idle)==(route==6||route==9));
            if(route==7||route==8)CHECK(bool(cook.memory&CookTalk::Drink)!=jar);
            if(route==3)CHECK(facing==Left);
            if(route<3)CHECK(cook.firstMenu&&cook.topics().size()==5);
        }
    }
    speed(priorSpeed);

    // La primera pulsación aún no es el salto de 01DB. La tercera
    // opción pronuncia su reprimenda y entra en el mismo bloque.
    for(int choice:{0,1,2}){
        CookTalk cook;
        ScriptRandom rng;
        Direction facing=Left;
        cook.begin();
        cook.choose(choice);
        CHECK(!cook.memory&&!cook.learnedRaid);
        cook.skip(rng,false,facing);
        CHECK(cook.phase==CookTalk::Introduction&&cook.memory==CookTalk::News);
        CHECK(cook.pages.current().text==grog::lines.at("cook01E3").front());
        cook.skip(rng,false,facing);
        CHECK(cook.phase==CookTalk::Advice&&cook.pages.current().text==grog::lines.at("cook0393").front());
        cook.skip(rng,false,facing);
        CHECK(cook.phase==CookTalk::Menu&&cook.memory==3&&cook.learnedRaid==(choice==1));
    }
}
