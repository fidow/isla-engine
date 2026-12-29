#include "game/partida.hpp"
#include <iostream>
#include <iomanip>
#include <cstdlib>
#include <set>
using namespace lookout;
namespace pub=lookout::tavern;
using pub::Line;
using pub::Guest;
using pub::Progress;
#define CHECK(test) do{if(!(test)){std::cerr<<"Error "<<__LINE__<<" "<<#test<<"\n";std::exit(1);}}while(0)

#include "tests/voces_taberna.hpp"

// Recorre cada menú alcanzable en una conversación y verifica todas sus opciones.
static void explore(pub::Session state,std::set<std::string>& visited,std::set<pub::Line>& choices,TavernVoices* voices){
    int ticks=0;
    while(state.active()&&!state.pages.empty()){
        CHECK(++ticks<18000);
        if(voices)voices->capture(state);
        state.step();
    }
    if(!state.active())return;
    std::ostringstream key;
    key<<int(state.guest)<<' '<<int(state.menu);
    state.memory.write(key);
    if(!visited.insert(key.str()).second)return;
    const auto list=state.options();
    CHECK(list.size()>0&&list.size()<=9);
    CHECK(std::set<Line>(list.begin(),list.end()).size()==list.size());
    for(int i=0;i<int(list.size());++i){
        auto branch=state;
        branch.select(i);
        CHECK(!branch.pages.empty());
        CHECK(branch.pages.current().text==pub::script.at(list[i]).front());
        choices.insert(list[i]);
        explore(branch,visited,choices,voices);
    }
}
static void alternatives(TavernVoices* voices=nullptr){
    Town town;
    std::set<std::string> visited;
    std::set<Line> options;
    for(auto guest:{Guest::Mancomb,Guest::Dog,Guest::Vendor,Guest::Estevan,Guest::Leaders}){
        for(int variant=0;variant<5;++variant){
            pub::Session state;
            state.memory.heardChuck=variant>=1;
            state.memory.knowsGovernor=variant>=2;
            state.memory.knowsRejection=variant>=3;
            state.memory.heardDeath=variant>=4;
            if(guest==Guest::Leaders){
                if(variant>0)state.memory.acquire(pub::Trial::Sword);
                if(variant>1)state.memory.acquire(pub::Trial::Idol);
                if(variant>2)state.memory.acquire(pub::Trial::Treasure);
            }
            state.begin(guest,town);
            explore(state,visited,options,voices);
        }
    }
    CHECK(options.contains(Line::whatChuck)&&options.contains(Line::meansChuck));
    CHECK(options.contains(Line::showGold)&&options.contains(Line::showIdol)&&options.contains(Line::showSword));
    if(!voices)std::cout<<visited.size()<<" menu states, "<<options.size()<<" distinct options\\n";
}
static void advertisement(Coast& world){
    Town town;
    pub::Session state;
    auto& screen=world.screen;
    auto render=[&](){
        screen.pixels.fill(0);
        state.drawPortrait(screen);
        state.drawSpeech(screen,{});
    };
    auto label=[&](){
        render();
        auto first=screen.pixels.begin()+320*160;
        return std::vector<Color>(first,first+320*9);
    };
    auto expect=[&](Line line){
        for(const auto& text:pub::script.at(line)){
            CHECK(!state.pages.empty()&&state.pages.current().text==text);
            state.advance();
        }
    };
    state.begin(Guest::Vendor,town);
    for(int t=0;t<9;++t){
        CHECK(state.holding()&&state.options().empty());
        state.advance();state.step();
    }
    expect(Line::yes);
    CHECK(state.options().size()==4);
    for(int id:{855,856,855,858,0})for(int t=0;t<3;++t){
        render();
        auto actual=std::vector<Color>(screen.pixels.begin(),screen.pixels.end());
        screen.background(pub::vendor::scene.background,0);
        if(id)Town::tile(screen,pub::vendor::scene,pub::vendor::tiles,id);
        CHECK(std::equal(actual.begin(),actual.end(),screen.pixels.begin()));
        state.step();
    }
    const auto blank=label();
    state.select(2);expect(Line::game);expect(Line::latest);
    for(int i=0;i<24;++i){CHECK(label()==blank);state.step();}
    const auto visible=label();
    CHECK(visible!=blank);
    for(int i=0;i<18;++i){CHECK(label()==visible);state.step();}
    CHECK(label()==blank);
    expect(Line::adventureGame);expect(Line::screens);expect(Line::more);expect(Line::getIt);
    CHECK(state.pages.empty()&&label()==blank);
    CHECK(state.options()[2]==Line::advert);
    for(int answer:{0,1}){
        auto branch=state;
        branch.select(answer);
        for(int i=0;i<2000&&!branch.pages.empty();++i)branch.step();
        const auto remaining=branch.options();
        CHECK(remaining.size()==2&&remaining[0]==(answer?Line::yourself:Line::hat)
              &&remaining[1]==Line::goodbye);
    }
    for(bool cancel:{false,true}){
        state={};state.begin(Guest::Vendor,town);
        for(int i=0;i<9;++i)state.step();
        expect(Line::yes);state.select(2);expect(Line::game);expect(Line::latest);
        state.advance();
        for(int i=0;i<12;++i){
            CHECK(state.holding()&&label()==blank);
            state.advance();state.step();
        }
        if(cancel){
            state.skip();
            CHECK(state.pages.current().text==pub::script.at(Line::wait).front());
        }
        for(int i=0;i<6;++i)state.step();
        if(cancel)CHECK(label()==visible);
        else{
            CHECK(!state.holding()&&label()==blank);
            CHECK(state.pages.current().text==pub::script.at(Line::screens).front());
            for(int i=0;i<6;++i)state.step();
            CHECK(label()==visible);
        }
    }
    for(bool late:{false,true}){
        state={};state.begin(Guest::Vendor,town);
        for(int i=0;i<9;++i)state.step();
        expect(Line::yes);state.select(2);expect(Line::game);
        if(late){
            expect(Line::latest);
            for(int i=0;i<24;++i)state.step();
            CHECK(label()==visible);
        }
        state.skip();
        if(!late){
            for(int i=0;i<6;++i){CHECK(label()==blank);state.step();}
        }
        CHECK(label()==visible);
        expect(Line::wait);expect(Line::never);expect(Line::getIt);
        CHECK(state.pages.empty()&&label()==blank);
        state.select(2);expect(Line::advert);expect(Line::sorryAd);
        CHECK(state.options().size()==3&&state.options().back()==Line::goodbye);
    }
}
static void portraitMenus(){
    Town town;
    for(auto who:{Guest::Vendor,Guest::Mancomb,Guest::Estevan}){
        pub::Session s;
        isla::ScriptRandom first,random;
        s.begin(who,town);
        while(!s.pages.empty())s.step(&random);
        CHECK(random==first&&!s.options().empty());
        for(int t=0;t<60;++t)s.step(&random);
        CHECK(random.first==0xf048f7f2u&&random.second==0x4ca96459u);
        s.select(0);
        auto after=random;
        for(int i=0;i<9;++i)s.step(&random);
        CHECK(random==after);
    }
}
static void portraitTiming(Coast& world){
    Town town;
    pub::Session state;
    auto& screen=world.screen;
    auto checkFace=[&](int image){
        state.drawPortrait(screen);
        auto actual=std::vector<Color>(screen.pixels.begin(),screen.pixels.end());
        bool left=state.guest==Guest::Mancomb;
        const auto& room=left?pub::mancomb::scene:pub::estevan::scene;
        screen.background(room.background,0);
        if(image)Town::tile(screen,room,left?pub::mancomb::tiles:pub::estevan::tiles,image);
        if(state.estevanLayer)Town::tile(screen,room,pub::estevan::tiles,897);
        CHECK(std::equal(actual.begin(),actual.end(),screen.pixels.begin()));
    };
    auto frames=[&](std::initializer_list<int> ids,int resting=0){
        for(int id:ids)for(int t=0;t<3;++t){
            CHECK(state.holding()&&state.options().empty()&&state.pages.current().pose==id);
            checkFace(id?id:resting);
            const int duration=state.pages.current().duration;
            state.advance();
            CHECK(state.pages.current().duration==duration);
            state.step();
        }
    };
    auto line=[&](Line key,int image=0){
        for(auto& text:pub::script.at(key)){
            CHECK(!state.pages.empty()&&state.pages.current().text==text);
            checkFace(image);
            state.advance();
        }
    };
    auto choose=[&](Line key,int image=0){
        auto list=state.options();
        auto it=std::find(list.begin(),list.end(),key);
        CHECK(it!=list.end());
        state.select(int(it-list.begin()));
        line(key,image);
    };
    auto idle=[&](int image){
        CHECK(!state.options().empty());
        for(int i=0;i<130;++i){state.step();checkFace(image);}
    };
    state.begin(Guest::Mancomb,town);
    frames({0,0,0});line(Line::stranger);frames({838,839,841});
    idle(841);choose(Line::myName,841);line(Line::guybrush,841);frames({837});line(Line::ha,837);
    isla::ScriptRandom seed,initial;
    for(int t=0;t<60;++t)state.step(&seed);
    CHECK(seed==initial);
    idle(837);choose(Line::likeName,837);frames({0},841);line(Line::notYet,841);idle(841);
    state.close();
    state.begin(Guest::Mancomb,town);
    checkFace(0);
    state.close();
    state.memory.knowsGovernor=state.memory.knowsRejection=state.memory.heardChuck=true;
    state.begin(Guest::Estevan,town);
    frames({0,0,0});line(Line::staring);frames({850,851,850,852});
    choose(Line::tellStory);frames({849});line(Line::chuck,849);
    CHECK(!state.estevanLayer);
    state.estevanLayer=true;
    auto skipped=state;
    skipped.skip();
    CHECK(skipped.estevanLayer);
    skipped.close();
    CHECK(!skipped.estevanLayer);
    line(Line::once,849);
    CHECK(!state.estevanLayer&&state.holding()&&state.pages.current().pose==850);
    frames({850,851,850,852});line(Line::love);frames({850,851,850,852});
    line(Line::did);frames({850,851,850,852});
    auto death=state;
    choose(Line::afraid);state.skip();idle(0);
    for(Line question:{Line::afraid,Line::worse,Line::howDied}){
        state=death;
        choose(question);
        if(question!=Line::howDied){line(Line::usedTo);frames({850,851,850,852});}
        line(Line::impress);frames({850,851,850,852});line(Line::rid);line(Line::wrong,849);
        idle(849);
        auto ghost=state;
        for(Line reply:{Line::secret,Line::next,Line::tale}){
            state=ghost;
            choose(reply,849);
            if(reply==Line::secret){line(Line::onlyOne,849);frames({0,850,851,850,852});}
            if(reply==Line::tale)line(Line::notHere,849);
            state.estevanLayer=true;
            auto timed=state;
            timed.skip();
            CHECK(timed.estevanLayer);
            timed=state;
            for(const auto& text:pub::script.at(Line::sails)){
                CHECK(!timed.pages.empty()&&timed.pages.current().text==text);
                for(int ticks=timed.pages.current().duration;ticks>0;--ticks){
                    CHECK(timed.estevanLayer);
                    timed.step();
                }
            }
            CHECK(!timed.estevanLayer&&timed.holding()&&timed.pages.current().pose==0);
            line(Line::sails,reply==Line::secret?0:849);
            CHECK(!state.estevanLayer);
            frames({0});line(Line::stuck);frames({850,851,850,852});
            CHECK(state.menu==pub::Menu::Interview&&!state.options().empty());
        }
    }
}
// LS 207 y 210 aislados, sin el sorteo independiente del fuego.
// El contraste con los guiones reales suministra las dos columnas de cámara.
static void traceDiners(){
    Town::Diners diners;
    isla::ScriptRandom random;
    int camera,target;
    while(std::cin>>camera>>target){
        int base=0,delay=0;
        diners.step(camera,target,[&](int count){
            int result=random(count);
            if(count==9)base=341+3*result;
            else{CHECK(count==19);delay=24+result;}
            return result;
        });
        std::cout<<diners.pirate<<' '<<base<<' '<<delay;
        for(int pose:diners.poses)std::cout<<' '<<pose;
        std::cout<<'\n';
    }
}

// LS 206. Una vuelta en seis vistas del aro y dos de la cadena.
// --lampara emite el RGB realmente compuesto, incluida la unión a Y=24.
static void lampLoop(bool trace){
    auto g=std::make_unique<Coast>();
    g->key('v');
    g->location=Location::Bar;
    g->hero.pos={160,135};
    g->screen.camera=0;
    g->service.reset(900,0);
    auto render=[](Coast& world){
        auto& s=world.screen;
        s.palette=bar::palette;
        s.mask=bar::foreground;
        s.background(bar::scene.background,0);
        world.town.barView(s,false,false);
    };
    auto uninterrupted=loadGame(saveGame(*g));
    CHECK(uninterrupted);
    for(int i=0;i<36;++i)uninterrupted->step();
    for(int tick=1;tick<=37;++tick){
        g->step();
        CHECK(g->town.pirates.tick==tick);
        render(*g);
        auto& s=g->screen;
        auto frame=std::make_unique<decltype(s.pixels)>(s.pixels);
        int cycle=(tick-1)/ScriptClock::cycles(1);
        Town::tile(s,bar::scene,bar::tiles,335+cycle%6);
        Town::tile(s,bar::scene,bar::tiles,370+cycle%3);
        CHECK(*frame==s.pixels);
        if(trace){
            std::cout<<tick<<' '<<std::hex<<std::setfill('0');
            for(int y=0;y<72;++y){
                int left=y<24?176:152,width=y<24?8:64;
                for(int x=left;x<left+width;++x)
                    std::cout<<std::setw(6)<<(s.pixels[y*Screen::width+x]&0xffffff);
            }
            std::cout<<std::dec<<'\n';
        }
        auto saved=saveGame(*g);
        CHECK(!saved.empty());
        if(tick==1){
            auto pos=saved.find(" @BAR28 ");
            CHECK(pos!=std::string::npos);
            auto bad=saved;
            bad.replace(pos+8,1,"-1");
            CHECK(!loadGame(bad));
            bad=saved;
            bad.replace(pos+10,3,"328");
            CHECK(!loadGame(bad));
            // El formato anterior carecía del bloque de animación.
            auto end=pos;
            for(int i=0;i<19;++i){
                end=saved.find_first_of(" \n",end+1);
                if(end==std::string::npos)break;
            }
            auto old=saved;
            old.erase(pos,end-pos);
            auto previous=loadGame(old);
            CHECK(previous&&!previous->town.pirates.tick&&saveGame(*previous)==old);
        }
        auto copy=loadGame(saved);
        CHECK(copy&&saveGame(*copy)==saved);
        render(*copy);
        CHECK(*frame==copy->screen.pixels);
        CHECK(copy->town.pirates.tick==tick);
        for(int i=0;i<36;++i)copy->step();
        uninterrupted->step();
        render(*copy);
        render(*uninterrupted);
        CHECK(copy->screen.pixels==uninterrupted->screen.pixels);
        CHECK(saveGame(*copy)==saveGame(*uninterrupted));
    }
}

static void dinerTiming(){
    // LS 210 inicia la mesa 359 justo cuando LS 208 vuelve a mostrar
    // la 341. La mesa anterior no puede quedarse a medio gesto.
    Town::Diners overlap;
    for(int t=0;t<=5;++t){
        overlap.step(0,0,[&](int count){return count==9&&t==5?6:0;});
        if(t==4)CHECK(overlap.poses[0]==1);
    }
    CHECK(overlap.seat==6&&overlap.frame==1&&overlap.poses[0]==0);
    Town town;
    unsigned seed=town.seed;
    constexpr int cycle=ScriptClock::cycles(1);
    // El paneo impide el inicio hasta el ciclo 4 y retrasa la segunda vuelta
    // del 36 al 49. En cambio, la vuelta a 368 en el ciclo 15 no se aplaza.
    for(int tick=0;tick<3300*cycle;++tick){
        int t=tick/cycle;
        bool moving=t<4||(t>=10&&t<49);
        if(tick%cycle==0){
            isla::drawSeeded(seed,3);
            if(!moving&&town.diners.wait<=1){
                isla::drawSeeded(seed,9);
                isla::drawSeeded(seed,19);
            }
        }
        town.tick(Location::Bar,104,moving?112:111);
        CHECK(town.seed==seed);
        if(t<4)CHECK((town.diners.poses==std::array<int,9>{}));
        bool first=t>=4&&t<15;
        bool later=t>=49&&t<3217&&(t-49)%32<11;
        CHECK(town.diners.pirate==(first||later?369:368));
    }
    CHECK(town.diners.turns==100&&town.diners.pirateWait==0);
    // El paneo de la conversación con el perro tiene un objetivo propio.
    auto scene=std::make_unique<Coast>();
    scene->key('v');
    scene->location=Location::Bar;
    scene->hero.pos={290,137};
    scene->screen.camera=0;
    scene->barTalk.begin(Guest::Dog,scene->town);
    for(int tick=0;tick<10*cycle;++tick){
        scene->step();
        CHECK(scene->town.diners.pirate==368&&!scene->town.diners.wait);
    }
    CHECK(scene->screen.camera==80);
    scene->step();
    CHECK(scene->town.diners.pirate==369&&scene->town.diners.wait>0);
    // El cuadro de 368/369 llega al dibujante, también una vez agotadas las 100 vueltas.
    auto& screen=scene->screen;
    screen.camera=0;
    screen.palette=bar::palette;
    for(const Town* state:{&scene->town,&town}){
        state->barView(screen,false,false);
        auto pixels=screen.pixels;
        Town::tile(screen,bar::scene,bar::tiles,state==&town?368:369);
        CHECK(screen.pixels==pixels);
    }

    // Si la taberna está desierta solo queda LS 200.
    town.diners={};
    for(int t=0;t<120;++t){
        if(t%cycle==0)isla::drawSeeded(seed,3);
        town.tick(Location::Bar,0,0,true);
        CHECK(town.seed==seed&&!town.diners.turns&&!town.diners.wait);
    }
}

// 320 x 144 de la copia en ejecución. La huella usa solo los seis bits
// del DAC por canal. Las muestras se reproducen con partida_web_taberna.py.
static void tableAndKitchenFrames(){
    auto owner=std::make_unique<Coast>();
    auto& g=*owner;
    g.key('v');
    g.location=Location::Bar;
    g.hero.pos={330,137};g.hero.facing=Front;
    g.screen.camera=320;
    g.service.reset(900,0);
    auto hash=[&](int left,int top,int width,int height){
        unsigned value=2166136261u;
        for(int y=top;y<top+height;++y){
            for(int x=left;x<left+width;++x)
                value=(value^(g.screen.pixels[y*320+x]&0xfcfcfc))*16777619u;
        }
        return value;
    };
    constexpr unsigned samples[]={
        0x2dc6ffb1u,0x2dc6ffb1u,0x2dc6ffb1u,0x52bc4a4du,0x0b84d8a9u,0xd969ae15u,
        0xd969ae15u,0xd969ae15u,0x27997d01u,0x0297a53du,0xf971c0d5u,0xf971c0d5u,
        0xf971c0d5u,0x52bc4a4du,0x6cb32589u,0x6cb32589u,0x6cb32589u,0x79468a41u
    };
    for(int t=0;t<134*3;++t)g.step();
    for(auto sample:samples)for(int t=0;t<3;++t){
        g.step();g.draw();
        CHECK(hash(55,74,105,60)==sample);
    }
    // Al volver al reposo el traje reinicia su reloj. La lámpara conserva el suyo.
    const int tick=g.town.pirates.tick;
    g.town.leadersPose(7);
    for(int t=0;t<12;++t)g.step();
    g.town.leadersPose(0);
    CHECK(g.town.pirates.tick==tick+12&&g.town.leadersAt==g.town.barCycle());
    auto data=saveGame(g);
    auto tag=data.find(" @POSE28 ");
    CHECK(tag!=std::string::npos);
    auto restored=loadGame(data);
    CHECK(restored&&saveGame(*restored)==data);
    auto bad=data;
    bad.insert(tag+9,"9999");
    CHECK(!loadGame(bad));
    for(int i=0;i<60;++i){
        g.step();restored->step();
        g.draw();restored->draw();
        CHECK(g.screen.pixels==restored->screen.pixels);
    }
    g.location=Location::Kitchen;
    g.screen.camera=0;
    g.service.open=true;
    g.hero.facing=Back;
    g.hero.pos={75,124};
    g.food.place[Kitchen::Meat]=Kitchen::Bag;
    g.draw();
    CHECK(hash(69,78,13,13)==0xfd3a08ffu);
    g.hero.pos={104,124};
    g.food.place[Kitchen::Pan]=Kitchen::Bag;
    g.draw();
    CHECK(hash(98,78,13,13)==0x83e12cc7u);

    // Al volver del mapa aún no se ha hablado. Una respuesta del
    // protagonista restituye la capa de reposo y persiste tras guardar.
    g.initialHead=true;
    g.draw();
    CHECK(hash(98,78,13,13)!=0x83e12cc7u);
    auto fresh=saveGame(g);
    CHECK(fresh.find(" @HEAD1")!=std::string::npos);
    auto head=loadGame(fresh);
    CHECK(head&&head->initialHead&&saveGame(*head)==fresh);
    head->talk.pages.say(Voice::Player,U"Hola");
    head->step();
    CHECK(!head->initialHead);
    head->talk.pages.clear();
    CHECK(saveGame(*head).find(" @HEAD1")==std::string::npos);
    g.initialHead=false;

    // Al salir en dirección al mar el muelle recorta el ala en (280,120).
    g.hero.pos={237,129};
    g.hero.facing=Front;
    g.food.outside=g.food.gullSeen=true;
    g.food.place[Kitchen::Fish]=Kitchen::Bag;
    g.food.leaving=1;
    g.food.placeBird({267,117});
    g.food.bird.facing=Right;
    g.food.aim({340,95});
    g.food.bird.walkFrame=1;
    g.draw();
    CHECK(hash(266,104,24,21)==0x4b28b4a1u);

    // En el tercer salto la gaviota pasa por delante del poste.
    g.food.place[Kitchen::Fish]=Kitchen::Counter;
    g.food.leaving=0;
    g.food.air=8;
    g.food.placeBird({286,133});
    g.food.elevation=103;
    g.food.aim({310,133});
    g.food.bird.walkFrame=3;
    g.draw();
    CHECK(hash(270,16,37,29)==0x16fbcfb7u);
}

static void barTimingAndDepth(){
    auto game=std::make_unique<Coast>();
    auto& g=*game;
    g.location=Location::Bar;
    auto& s=g.service;
    g.screen.camera=320;
    g.screen.palette=bar::palette;
    g.screen.mask=bar::foreground;
    // LS 204 coloca al actor 3 en (440,132). Las zonas 7 y 5 cruzan
    // la misma mesa por detrás y por delante, respectivamente.
    for(int y:{110,132,140}){
        g.hero.pos={440,y};
        const auto depth=bar::scene.map.areas.at(nearest(bar::scene.map,g.hero.pos).area).depth;
        auto player=[&]{g.hero.render(g.screen,0,255,depth);};
        auto leaders=[&]{g.town.pirates.render(g.screen,0,255,1);};
        g.screen.pixels.fill(0);
        g.drawTownActors(bar::scene,false,player);
        auto actual=std::make_unique<decltype(g.screen.pixels)>(g.screen.pixels);
        g.screen.pixels.fill(0);
        if(y<=132){player();leaders();}else{leaders();player();}
        CHECK(g.screen.pixels==*actual);
        g.screen.pixels.fill(0);
        if(y<=132){leaders();player();}else{player();leaders();}
        CHECK(g.screen.pixels!=*actual);
    }
    s.reset(0,0);
    s.phase=2;
    auto checkLayers=[&](Point chef,Point hero,int depth,bool chefFirst){
        s.cook.pos=chef;g.hero.pos=hero;
        auto player=[&]{g.hero.render(g.screen,0,255,0);};
        auto cook=[&]{s.cook.render(g.screen,0,255,depth);};
        g.screen.pixels.fill(0);
        g.drawTownActors(bar::scene,false,player);
        auto actual=std::make_unique<decltype(g.screen.pixels)>(g.screen.pixels);
        g.screen.pixels.fill(0);
        auto leaders=[&]{g.town.pirates.render(g.screen,0,255,1);};
        if(std::max(hero.y,chef.y)<132){
            if(chefFirst){cook();player();}else{player();cook();}
            leaders();
        }else if(chefFirst){cook();leaders();player();}else{player();leaders();cook();}
        CHECK(g.screen.pixels==*actual);
        g.screen.pixels.fill(0);
        leaders();
        if(chefFirst){player();cook();}else{cook();player();}
        CHECK(g.screen.pixels!=*actual);
    };
    checkLayers({440,140},{440,110},0,false);
    checkLayers({440,110},{440,140},1,true);
    checkLayers({550,120},{550,125},0,true);
    checkLayers({550,125},{550,120},0,false);
    for(int t=0;t<30;t+=3){
        g.town.tick(Location::Bar);
        auto seed=g.town.seed;
        int fire=g.town.fire;
        for(int i=0;i<2;++i){
            g.town.tick(Location::Bar);
            CHECK(g.town.seed==seed&&g.town.fire==fire);
        }
    }
    // El tramo horizontal de la zona 3 dura 23 ciclos en el original.
    g.hero.pos={330,135};
    g.hero.path={{150,135}};
    for(int t=0;t<66;++t)Service::walkStep(g.hero,t);
    CHECK(g.hero.pos.x>150);
    Service::walkStep(g.hero,66);
    CHECK(g.hero.pos.x==150&&g.hero.path.empty());
}
static void kitchenRoute(){
    auto g=std::make_unique<Coast>();
    auto& hero=g->hero;
    auto& service=g->service;
    g->location=Location::Bar;
    g->screen.camera=320;
    hero.pos={550,120};hero.facing=Right;
    // BD0C y B81C con y sin la marca 128 en la zona 10.
    auto walk=[&](const WalkMap& map,std::initializer_list<Point> samples){
        for(auto point:samples){
            auto previous=hero.pos;
            for(int t=0;t<3;++t){
                service.player.step(hero,bar::scene,map);
                CHECK(hero.pos==(t<2?previous:point));
            }
        }
        CHECK(hero.path.empty());
    };
    service.go(hero,bar::approach323);
    walk(bar::walkmap,{{557,121},{565,122},{573,123},{581,125},{589,126},{593,127}});
    service.enterKitchen(hero);
    walk(Service::doorFloor(),{{598,124},{606,122},{614,120},{622,119},{630,117},{638,116}});
    CHECK(service.crossing);
}

static void kitchenTimers(){
    auto g=std::make_unique<Coast>();
    g->key('v');
    g->location=Location::Bar;
    g->hero.pos={550,120};
    g->screen.camera=320; // @RECHECK se prueba en una partida sin barrido en curso.
    auto& service=g->service;
    // LS 211 puede vencer antes o después de LS 212.
    for(int ordinary:{30,306,903}){
        service.reset(ordinary,0);
        service.afterWarning(g->town);
        auto saved=saveGame(*g);
        auto copy=loadGame(saved);
        CHECK(copy&&copy->service.delay==ordinary&&copy->service.shortWait==306);
        CHECK(saveGame(*copy)==saved);
        for(int i=1;i<std::min(ordinary,306);++i)
            CHECK(copy->service.waitForService(copy->town,false));
        CHECK(!copy->service.waitForService(copy->town,false));
        CHECK(!copy->service.shortWait&&!copy->service.delay);
        saved.replace(saved.find("@WAIT212"),12,"@WAIT212 307");
        CHECK(!loadGame(saved));
    }
    service.reset(3,0);
    for(int i=0;i<3;++i)CHECK(service.waitForService(g->town,true,true));
    auto poll=loadGame(saveGame(*g));
    CHECK(poll&&poll->service.restarting);
    for(int i=0;i<6;++i)CHECK(poll->service.waitForService(poll->town,true,true));
    CHECK(poll->service.restarting&&poll->service.delay==3);
    for(int i=0;i<3;++i)CHECK(poll->service.waitForService(poll->town,false));
    CHECK(!poll->service.restarting&&poll->service.delay>=903);
    service.reset(150,0);
    auto old=saveGame(*g);
    auto marker=old.find('\n');
    old.insert(marker==std::string::npos?old.size():marker," @RECHECK");
    auto copy=loadGame(old);
    CHECK(copy&&!copy->service.delay&&copy->service.shortWait==150);
    CHECK(saveGame(*copy)==old);
}
// Las 29 órdenes reales incluyen varias imágenes de una misma mesa.
static void serviceRoute(bool trace){
    auto g=std::make_unique<Coast>();
    g->key('v');
    g->location=Location::Bar;
    g->hero.pos={440,110};
    auto& svc=g->service;
    for(int table=0;table<29;++table){
        svc.reset(0,table);
        bool held=false;
        for(int tick=1;tick<=540;++tick){
            svc.step();
            if(tick==3)CHECK((svc.cook.pos==Point{593,127}));
            if(tick%3==0&&trace)
                std::cout<<table<<' '<<tick/3<<' '<<svc.phase<<' '<<svc.cook.pos.x<<' '
                         <<svc.cook.pos.y<<' '<<int(svc.cook.facing)<<'\n';
            if(svc.pause==1){
                auto at=svc.cook.pos;
                int elapsed=svc.elapsed;
                for(int i=0;i<60;++i){
                    svc.step(true);
                    CHECK(svc.cook.pos==at&&svc.elapsed==elapsed&&svc.phase==2);
                }
                held=true;
            }
            if(tick==3||tick==25||svc.pause==1||(tick==300&&svc.phase)){
                auto saved=saveGame(*g);
                CHECK(saved.find("@WALK28 @TABLE28")!=std::string::npos);
                auto copy=loadGame(saved);
                CHECK(copy&&copy->service.phase==svc.phase&&copy->service.cook.pos==svc.cook.pos);
                CHECK(copy->service.cook.path==svc.cook.path&&copy->service.cook.facing==svc.cook.facing);
                CHECK(saveGame(*copy)==saved);
                if(tick==25){
                    saved.erase(saved.find(" @TABLE28"),9);
                    auto old=loadGame(saved);
                    CHECK(old&&old->service.priorRoute&&saveGame(*old)==saved);
                }
            }
            if(!svc.phase)break;
        }
        CHECK(held&&!svc.phase&&!svc.open&&(svc.cook.pos==Point{660,123}));
    }
    // LS 220 no suspende a un cocinero que todavía camina hacia la mesa.
    svc.reset(0,0);
    for(int i=0;i<18;++i)svc.step();
    Point before=svc.cook.pos;
    g->barTalk.begin(Guest::Leaders,g->town);
    for(int i=0;i<9;++i)g->step();
    CHECK(g->barTalk.active()&&svc.phase==2&&svc.cook.pos!=before);
    for(int i=0;i<240;++i)g->step();
    CHECK(g->barTalk.active()&&svc.phase==2&&svc.pause==1);
    g->barTalk.close();
    g->step();
    CHECK(svc.phase==3);
}
int main(int argc,char** argv){
    if(argc==2&&std::string_view(argv[1])=="--lampara"){
        lampLoop(true);
        return 0;
    }
    if(argc==2&&std::string_view(argv[1])=="--comensales"){
        traceDiners();
        return 0;
    }
    if(argc==2&&std::string_view(argv[1])=="--voces"){
        auto voices=std::make_unique<TavernVoices>();
        alternatives(voices.get());
        voices->extras();
        return 0;
    }
    bool trace=argc==2&&std::string_view(argv[1])=="--servicio";
    serviceRoute(trace);
    if(trace)return 0;
    kitchenRoute();
    kitchenTimers();
    dinerTiming();
    lampLoop(false);
    barTimingAndDepth();
    tableAndKitchenFrames();
    alternatives();
    Coast world;
    portraitTiming(world);
    advertisement(world);
    portraitMenus();
    world.key('v');
    world.location=Location::Bar;
    for(int x:{280,360}){
        world.screen.camera=x<320?0:320;
        world.hero.pos={x,137};
        world.click({x<320?314:6,134});
        CHECK(!world.hero.path.empty());
        CHECK(world.hero.path.back().x==(x<320?330:310));
    }
    world.screen.camera=0;
    world.hero.pos={68,125};
    world.hero.path.clear();
    world.service.start(world.town);
    auto& session=world.barTalk;
    auto& m=session.memory;
    auto step=[&](int count){while(count-->0)world.step();world.draw();};
    auto turn=[&](){
        int n=0;
        while(!session.pages.empty()){
            CHECK(++n<90);
            world.draw();
            if(session.holding()){world.step();continue;}
            CHECK(!session.pages.current().text.empty());
            world.click({-1,-1});
        }
        world.draw();
        return n;
    };
    auto begin=[&](Point point,Guest guest){
        auto prior=world.training.record.scriptRandom;
        world.click(point,true);
        // SC 156 hace un sorteo antes del paso de cada ciclo de marcha.
        // Después se escogen las 90 franjas del retrato al entrar.
        int phase=std::max(0,world.scriptPhase);
        for(int i=0;i<200&&!session.active();++i){
            if(!phase)prior(233);
            phase=(phase+1)%ScriptClock::cycles(1);
            world.step();
        }
        CHECK(world.scriptPhase==phase);
        CHECK(session.guest==guest&&saveGame(world).empty());
        int portrait=guest==Guest::Mancomb?79:guest==Guest::Estevan?81:guest==Guest::Vendor?82:0;
        CHECK(world.activePortrait==portrait&&world.portraitReveal.active()==bool(portrait));
        if(portrait){
            for(int i=0;i<90;++i)prior(50);
            CHECK(world.training.record.scriptRandom==prior);
            world.draw();
            auto& pixels=world.screen.pixels;
            auto black=[](auto value){return value==0xff000000u;};
            CHECK(std::all_of(pixels.begin(),pixels.begin()+320*144,black));
            world.crossing.reduceFlashes=true;
            world.draw();
            CHECK(!std::all_of(pixels.begin(),pixels.begin()+320*144,black));
            CHECK(world.training.record.scriptRandom==prior);
            world.crossing.reduceFlashes=false;
        }
        turn();
    };
    auto choose=[&](Line line){
        auto options=session.options();
        auto it=std::find(options.begin(),options.end(),line);
        CHECK(it!=options.end());
        int index=int(it-options.begin());
        if(index%2==0)world.key(char('1'+index));
        else session.select(index);
        CHECK(!session.pages.empty()&&session.pages.current().voice==Voice::Player);
        CHECK(session.pages.current().text==pub::script.at(line).front());
        return turn();
    };
    auto checkSave=[&](){
        step(20);
        auto data=saveGame(world);
        auto restored=loadGame(data);
        CHECK(restored&&saveGame(*restored)==data);
        CHECK(!loadGame(data+" 1"));
    };
    begin({97,90},Guest::Mancomb);
    choose(Line::myName);choose(Line::likeName);choose(Line::whoAreYou);
    choose(Line::become);choose(Line::whereGovernor);choose(Line::whyNot);choose(Line::pirateName);
    CHECK(!session.active()&&m.finishedMancomb&&m.knowsRejection&&m.heardChuck);
    checkSave();
    begin({184,111},Guest::Estevan);
    choose(Line::tellStory);choose(Line::afraid);choose(Line::secret);
    choose(Line::introduce);choose(Line::target);choose(Line::drinkWhere);
    CHECK(!session.active()&&m.finishedEstevan);
    begin({259,108},Guest::Vendor);
    choose(Line::hat);choose(Line::game);choose(Line::advert);choose(Line::goodbye);
    CHECK(!session.active()&&m.heardPitch);
    {
        // OC 350 y 332 al dar objetos. Las respuestas no consumen el
        // pescado ni las camisetas. LS 220 sí retira el ídolo 586.
        auto run=std::make_unique<Coast>();
        run->key('v');run->location=Location::Bar;
        auto& pubTalk=run->barTalk;
        auto& record=pubTalk.memory;
        auto offer=[&](Point item,Guest guest){
            bool dog=guest==Guest::Dog;
            run->screen.camera=dog?0:320;
            run->hero.pos=dog?Point{290,137}:Point{455,136};
            run->hero.path.clear();
            run->key('g');run->click(item);
            CHECK(run->food.selected>=0);
            run->click(dog?Point{295,116}:Point{120,100});
            for(int i=0;i<220&&!pubTalk.active();++i)run->step();
            CHECK(pubTalk.guest==guest&&run->food.usingItem==-1);
        };
        auto expect=[&](Line line,Voice who=Voice::Other){
            for(auto& text:pub::script.at(line)){
                CHECK(!pubTalk.pages.empty()&&pubTalk.pages.current().text==text&&pubTalk.pages.current().voice==who);
                run->draw();run->click({-1,-1});
            }
        };
        run->food.place[Kitchen::Fish]=Kitchen::Bag;
        offer({160,156+9*(1+Kitchen::Fish)},Guest::Dog);
        CHECK(!pubTalk.dogPan);
        expect(Line::snarl);expect(Line::dogBone,Voice::Player);
        CHECK(!pubTalk.active()&&!record.dogStory&&run->screen.camera==0);
        offer({160,156+9*(1+Kitchen::Fish)},Guest::Leaders);
        CHECK(run->town.pirates.pose==7);expect(Line::wrongProof);
        CHECK(!pubTalk.active()&&!record.applicant&&run->food.place[Kitchen::Fish]==Kitchen::Bag);
        record.acquire(pub::Trial::Sword);
        offer({160,192},Guest::Leaders);
        expect(Line::alreadyKnows);expect(Line::acceptSword);
        CHECK(record.applicant&&record.trials[0]==Progress::Accepted&&pubTalk.menu==pub::Menu::Trials);
        pubTalk.close();offer({160,192},Guest::Leaders);
        expect(Line::shown);pubTalk.close();
        run->prison.idol=run->estateState.showLoot=true;
        record.acquire(pub::Trial::Idol);
        CHECK(run->restoreTownOrder({884})&&!run->restoreTownOrder({586,884}));
        offer({160,182},Guest::Leaders);
        expect(Line::acceptIdol);pubTalk.close();
        CHECK(record.trials[1]==Progress::Accepted&&run->restoreTownOrder({884})&&!run->restoreTownOrder({586}));
        for(auto& slot:run->inventorySlots())CHECK(slot.id!=586&&slot.id!=884);
        run->estateState.showLoot=false;
        record.trials[1]=Progress::Unknown;
        run->excavation.complete=true;
        record.acquire(pub::Trial::Treasure);
        offer({269,192},Guest::Leaders);expect(Line::acceptGold);
        CHECK(record.trials[2]==Progress::Accepted);
    }
    begin({295,116},Guest::Dog);
    CHECK(session.dogPan&&world.screen.camera==80);
    choose(Line::guau);choose(Line::wuf);
    CHECK(m.dogStory&&!session.active());
    checkSave();
    world.click({310,66});step(200);
    CHECK(world.screen.camera==320);
    begin({120,100},Guest::Leaders);
    choose(Line::fireman);
    CHECK(!m.applicant&&!session.active());
    begin({120,100},Guest::Leaders);
    CHECK(choose(Line::pirate)>20);
    CHECK(m.applicant&&session.options().size()==6);
    world.key('1');world.click({-1,-1});world.step();
    CHECK(world.town.pirates.pose!=0);
    world.skip();
    CHECK(world.town.pirates.pose==0&&session.options().front()==Line::repeatSword);
    choose(Line::askIdol);choose(Line::askGold);
    for(auto stage:m.trials)CHECK(stage==Progress::Explained);
    choose(Line::repeatSword);choose(Line::repeatIdol);choose(Line::repeatGold);
    world.key('4');
    CHECK(world.music()==nullptr);
    turn();
    CHECK(world.music()==&barMusic);
    choose(Line::recipe);
    CHECK(session.options().size()==4);
    choose(Line::leave);checkSave();
    begin({120,100},Guest::Leaders);
    CHECK(session.options().front()==Line::repeatSword);
    choose(Line::leave);
    // Esta prueba aísla el diálogo. pueblo.cpp obtiene las dos camisetas jugando.
    // Una prueba de esgrima válida incluye el peaje, la clase y la victoria sobre Carla.
    world.food.outside=true;
    world.food.place[Kitchen::Fish]=Kitchen::Consumed;
    world.toll.paid=true;
    world.shop.blade.held=world.shop.blade.paid=true;
    auto& gym=world.training;
    gym.knocked=gym.challenged=gym.persuaded=gym.paid=gym.trained=true;
    gym.record.known.lesson();
    gym.record.victories=4;
    world.carla.met=true;
    world.carla.attempts=1;
    world.shop.spade.held=world.shop.spade.paid=world.excavation.complete=true;
    for(auto trial:{pub::Trial::Sword,pub::Trial::Idol,pub::Trial::Treasure})m.acquire(trial);
    // Tras las tres pruebas la sala ya no ofrece a los líderes.
    CHECK(world.music()==nullptr);
    world.click({120,100},true);step(140);
    CHECK(!session.active()&&world.cookTalk.active());
    CHECK(world.cookTalk.options().size()==3&&!world.heardAbduction);
    world.skip();
    CHECK(!world.cookTalk.active()&&!world.cookTalk.memory);
    // Con una jarra en curso se conserva la opción de pedir otra.
    CookTalk cook;
    cook.memory=CookTalk::News|CookTalk::Why;
    cook.begin();
    ScriptRandom cookRandom;
    Direction cookFacing=Left;
    for(int t=0;t<18;++t)cook.step(cookRandom,true,cookFacing);
    cook.choose(3);
    cook.pages.advance();
    for(int t=0;t<=12;++t)cook.step(cookRandom,true,cookFacing);
    CHECK(!cook.pages.empty()&&cook.pages.current().text==grog::lines.at("cook0831").front());
    cook.skip(cookRandom,true,cookFacing);
    CHECK(cook.options().size()==4&&!(cook.memory&CookTalk::Drink));
    session.begin(Guest::Leaders,world.town);turn();
    choose(Line::showSword);choose(Line::showIdol);choose(Line::showGold);
    CHECK(session.options()==std::vector<Line>{Line::leave});
    choose(Line::leave);checkSave();
    for(auto stage:m.trials)CHECK(stage==Progress::Accepted);
    std::cout<<"OK tavern\n";
}
