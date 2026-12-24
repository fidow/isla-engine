#pragma once
// Formato de comparación local con research/reloj_pueblo.py. El binario
// de prueba no abre recursos externos ni necesita el ejecutable histórico.
static int traceVillageClock(){
    auto visit=debug::create(debug::destinations[debug::MansionStart]);
    auto& screen=visit->screen;
    screen.camera=0;
    std::array<isla::Color,256> ink{};
    for(unsigned i=0;i<ink.size();++i)ink[i]=0xff000000u|i;
    screen.palette=ink.data();
    auto pages=[&](isla::Dialogue& words,int x,int color,int y=8){
        while(!words.empty()){
            screen.pixels.fill(0);
            auto& current=words.current();
            screen.actorSpeech(current.text,{x,y+80},color);
            std::uint32_t hash=2166136261u;
            int count=0;
            for(unsigned offset=0;offset<screen.pixels.size();++offset){
                if(!screen.pixels[offset])continue;
                auto index=screen.pixels[offset]&255;
                hash=(hash^((index<<16)|offset))*16777619u;
                ++count;
            }
            std::cout<<"texto "<<x<<' '<<color<<' '<<current.duration<<' '<<count<<' '<<hash<<"\n";
            for(int i=current.duration;i>0;--i)words.step();
        }
    };
    governor::Meeting audience;
    audience.phase=governor::Meeting::Portrait;
    audience.excuse=0;
    for(auto key:{"governor","giftEcho","loanEcho","museumEcho","leadersEcho","walkEcho",
                  "relax","first","lookout","pirate","face","sweet","see","farewell"}){
        audience.beginLine(visit->hero,screen,{governor::Meeting::Elaine,key});
        pages(audience.pages,80,13);
    }
    pier::Passers passers;
    for(int i=0;i<12;++i){
        passers.say(i);
        pages(passers.words,160,passers.color());
    }
    pier::Fall questions;
    questions.phase=pier::Fall::Reply;
    questions.player.pos={100,105};
    for(auto key:{"depth","happy","dip","surrender"}){
        questions.say(key);
        pages(questions.pages,89,12,14);
    }
    questions.say("oops",true);
    pages(questions.pages,100,15,25);
    departure::ChurchLights candles;
    std::cout<<"velas";
    for(int i=0;i<72;++i){
        candles.step();
        if(!(i%3))std::cout<<' '<<candles.flames;
    }
    std::cout<<"\n";
    for(bool open:{true,false}){
        InteriorDoor door;
        door.begin(visit->hero,open);
        int slide=0,i=0;
        while(door.active()&&i<100){
            ++i;
            if(door.step(visit->hero).has_value())slide=i;
        }
        std::cout<<"puerta "<<open<<' '<<slide<<' '<<i<<"\n";
    }
    using Air=pier::Air;
    std::cout<<"aire "<<Air::warning<<' '<<Air::blue<<' '<<Air::cyan<<' '<<Air::red<<' '<<Air::expired
             <<' '<<Air::flashes<<' '<<Air::floating<<"\n";
    std::cout<<"altura";
    for(int i=0;i<86;++i)std::cout<<' '<<Air::elevation(Air::floating+i*3);
    std::cout<<"\n";
    auto layers=[&](int suit,const isla::Actor& actor){
        auto cells=actor.sampleLayers(actor.costume);
        std::cout<<"traje "<<suit<<' '<<actor.pose;
        for(int i=0;i<16;++i)if(cells[i]>=0)std::cout<<' '<<i<<' '<<cells[i];
        std::cout<<"\n";
    };
    auto& yard=visit->estateState;
    yard.seasoned=true;
    yard.start(estate::Estate::Phase::Feed);
    for(int tick=0;tick<228;++tick){
        if(tick%3==0&&tick>=54)layers(19,yard.dogPack());
        yard.step(visit->food);
    }
    auto& cell=visit->prison;
    using Escape=jail::Prison::Escape;
    for(auto [stage,duration]:{std::pair{Escape::Hatch,9},{Escape::Raise,3},{Escape::Rust,20},{Escape::Melt,2}}){
        cell.stage(stage);
        for(int i=0;i<duration;++i){
            cell.elapsed=3*i;
            layers(47,cell.pourActor({98,127}));
        }
    }
    // LS 204 aislado, sin sorteos de los otros cinco guiones de reposo.
    yard.ambient={};
    yard.start(estate::Estate::Phase::Bark);
    for(int i=0;i<yard.answers;++i){
        yard.answer();
        std::cout<<"ladrido "<<yard.firstBark+yard.repeat*i<<' '<<yard.answerPosition.x
                 <<' '<<yard.answerPosition.y<<' '<<yard.answerInk<<"\n";
    }
    for(int air:{16206,17109,17562,18015}){
        std::cout<<"paleta";
        for(int ticks=0;ticks<=(air==18015?111:0);ticks+=3){
            auto colors=Air::palette(air,ticks);
            std::cout<<' '<<int(colors[4])<<' '<<int(colors[12]);
        }
        std::cout<<"\n";
    }
    pier::Fall water;
    water.player.pos={150,128};
    water.passers.enter();
    for(int a:{70,80,120})for(int b:{70,80,120})for(int shoal:{0,80})
    for(bool walkers:{false,true})for(bool tied:{false,true}){
        water.fauna.fish[0].pos.y=a;
        water.fauna.fish[1].pos.y=b;
        water.fauna.rest=shoal==0;
        water.fauna.shoal.y=shoal;
        water.phase=tied?pier::Fall::Tied:pier::Fall::Lift;
        water.passers.phase=walkers?pier::Passers::Talk:pier::Passers::Done;
        std::cout<<"orden";
        water.waterOrder().each([](int id){std::cout<<' '<<id;});
        std::cout<<"\n";
    }
    auto movement=[&](Point from,Point to,int vx=8){
        auto actor=visit->hero;
        actor.pos=from;actor.facing=Right;actor.path={to};
        WalkCycle cycle;
        std::cout<<"marcha";
        for(int i=1;i<600&&!actor.path.empty();++i){
            cycle.stepScaled(actor,[]{return 255;},false,{vx,2},[]{return 0;});
            if(i%3==0)std::cout<<' '<<actor.pos.x<<' '<<actor.pos.y<<' '<<int(actor.facing);
        }
        std::cout<<"\n";
    };
    movement({-25,26},{170,26});
    movement({355,26},{190,26});
    movement({150,130},{74,128},4);
    movement({0,122},{100,134});
    movement({150,134},{175,134});
    movement({175,134},{125,134});
    movement({125,134},{0,134});
    movement({15,118},{54,125});
    movement({72,136},{150,136});
    movement({150,136},{200,136});
    movement({150,136},{170,136});
    jail::Prison jail;
    auto& guard=jail.sheriff;
    auto& march=jail.sheriffWalk;
    const auto& jailRoom=lookout::jail::scene;
    for(Point target:std::array<Point,4>{{{262,120},{140,128},{262,120},lookout::jail::approach413}}){
        bool door=target==lookout::jail::approach413;
        if(door)guard.facing=Left;
        march.go(guard,jailRoom,target,door?Right:-1);
        std::cout<<"pasillo";
        for(int i=1;i<500&&march.moving(guard);++i){
            march.step(guard,jailRoom);
            if(i%3)continue;
            auto& area=jail.sheriffArea();
            std::cout<<' '<<guard.pos.x<<' '<<guard.pos.y<<' '<<int(guard.facing)
                     <<' '<<march.area(guard,jailRoom)<<' '<<jailRoom.actorScale(area,guard.pos.y)<<' '<<area.depth;
        }
        std::cout<<"\n";
    }
    for(int x:{200,170}){
        auto& mover=jail.otisExit;
        auto& otis=jail.prisoner;
        otis.pos={x,136};otis.facing=x==200?Front:Left;
        mover.reset(otis,jailRoom);
        mover.go(otis,jailRoom,lookout::jail::approach413,Right);
        std::cout<<"salida";
        for(int i=1;i<500&&mover.moving(otis);++i){
            mover.step(otis,jailRoom);
            if(i%3)continue;
            int zone=mover.area(otis,jailRoom);
            auto& area=jailRoom.map.areas.at(zone);
            std::cout<<' '<<otis.pos.x<<' '<<otis.pos.y<<' '<<int(otis.facing)<<' '<<zone
                     <<' '<<jailRoom.actorScale(area,otis.pos.y)<<' '<<area.depth;
        }
        std::cout<<"\n";
    }
    for(bool sprayed:{false,true}){
        using Prison=lookout::jail::Prison;
        using Flight=Prison::Flight;
        Prison rat;
        auto& animal=rat.neighbour;
        auto samples=[&](int count,auto step,bool corridor=false){
            std::cout<<"rata";
            for(int i=1;i<=count;++i){
                step();
                if(i%3)continue;
                std::cout<<' '<<animal.pos.x<<' '<<animal.pos.y<<' '<<int(animal.facing);
                if(corridor){
                    auto& area=rat.ratArea();
                    std::cout<<' '<<rat.ratExit.area(animal,jailRoom)
                             <<' '<<jailRoom.actorScale(area,animal.pos.y)<<' '<<area.depth;
                }
            }
            std::cout<<"\n";
        };
        rat.sendRat({166,112});
        samples(18,[&]{rat.stepRat();});
        if(sprayed)rat.repel();else rat.sendRat({126,112});
        samples(sprayed?12:15,[&]{rat.stepRat();});
        auto advance=[&]{rat.advanceRat(visit->hero,visit->effects);};
        rat.escape=Prison::Escape::Rat;rat.flight=Flight::Melt;
        rat.elapsed=rat.hissEnd+rat.wait60-1;advance();
        samples(21,advance);
        CHECK(rat.flight==Flight::Turn);
        for(int i=0;i<33;++i)advance();
        samples(9,advance,true);
        for(int i=0;i<24;++i)advance();
        samples(sprayed?42:51,advance,true);
        CHECK(rat.flight==Flight::Reaction);
    }
    {
        using Prison=lookout::jail::Prison;
        using Escape=Prison::Escape;
        Prison cell;
        auto& prisoner=cell.prisoner;
        auto hero=visit->hero;
        hero.path.clear();
        bool met=false;
        auto samples=[&](int count){
            std::cout<<"otis";
            for(int i=1;i<=count*3;++i){
                cell.step(hero,met,visit->effects);
                if(i%3)continue;
                std::cout<<' '<<prisoner.pos.x<<' '<<prisoner.pos.y<<' '<<int(prisoner.facing)
                         <<' '<<int(cell.otisWalk.turnTicks!=0);
            }
            std::cout<<"\n";
        };
        samples(7);samples(7); // LS 200
        prisoner.pos={54,125};prisoner.facing=Right;
        cell.mugs.otisFree=true;cell.pact=2;
        cell.stage(Escape::Open);cell.elapsed=cell.cycle-1;
        auto resume=[&]{cell.pages.clear();cell.advanceEscape(hero,visit->effects);};
        resume();samples(6);CHECK(cell.escape==Escape::Free);
        resume();samples(10);CHECK(cell.escape==Escape::Thanks);
        samples(3);
        resume();samples(7);CHECK(cell.escape==Escape::Laugh);
        samples(3);
        resume();samples(2);CHECK(cell.escape==Escape::Leave);
        prisoner.pos={150,136};prisoner.facing=Left;hero.pos={125,136};
        cell.pact=0;cell.stage(Escape::StepBack);
        resume();samples(3);CHECK(cell.escape==Escape::Turn);
        resume();samples(3);CHECK(cell.escape==Escape::Trick);
        auto spin=[&](Direction from,Direction to){
            hero.facing=from;
            Prison::turn(hero,cell.heroWalk,to);
            std::cout<<"giro";
            for(int i=1;i<=12&&cell.heroWalk.turnTicks;++i){
                Prison::walk(hero,cell.heroWalk);
                if(i%3==0)std::cout<<' '<<int(hero.facing)<<' '<<int(cell.heroWalk.turnTicks!=0);
            }
            std::cout<<"\n";
        };
        spin(Front,Right);spin(Right,Front);spin(Right,Left);spin(Left,Front); // SC 67
        spin(Right,Left);spin(Left,Right);spin(Right,Front);spin(Front,Right); // LS 208
    }
    // LS 212 y 217. Encadenar las órdenes de cada actor sin recalcular la
    // zona inicial en las fronteras de las escaleras.
    using Meeting=governor::Meeting;
    auto hallWalk=[&](Point start,Direction facing,std::initializer_list<std::pair<Point,int>> orders){
        auto actor=visit->hero;
        isla::RoomWalk path;
        Meeting::place(actor,path,start,facing);
        for(auto [dest,face]:orders){
            if(face>=0)actor.facing=Direction(face);
            path.go(actor,Meeting::hall(),dest);
            std::cout<<"recibidor";
            for(int i=1;i<500&&path.moving(actor);++i){
                path.step(actor,Meeting::hall());
                if(i%3==0)std::cout<<' '<<actor.pos.x<<' '<<actor.pos.y<<' '<<int(actor.facing);
            }
            std::cout<<"\n";
        }
    };
    hallWalk({533,59},Front,{{{510,82},-1},{{487,106},-1},{{425,125},Left},{{400,131},-1},
                            {{375,131},-1},{{344,131},Right},{{200,131},-1}});
    hallWalk({460,120},Front,{{{400,125},-1},{{375,131},Right},{{350,131},Right},{{325,131},Right}});
    hallWalk({540,28},Front,{{{400,131},-1},{{300,131},-1}});
    hallWalk({91,97},Back,{{{100,105},-1}});
    hallWalk({325,131},Left,{{{335,131},Right},{{350,131},-1},{{365,131},-1}});
    estate::Estate active;
    for(int tick=0;tick<96;++tick){
        std::cout<<"llamas";
        for(auto light:jail.lights)std::cout<<' '<<light;
        std::cout<<"\n";
        auto idle=active.idleLayers();
        std::cout<<"reposo";
        for(int i=0;i<16;++i)if(idle[i]>=0)std::cout<<' '<<i<<' '<<idle[i];
        std::cout<<"\n";
        for(int sub=0;sub<3;++sub){
            jail.advanceLights();active.step(visit->food);
        }
    }
    return 0;
}
