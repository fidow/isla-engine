#include "game/partida.hpp"
#include <iostream>
#include <cstdlib>
#include <set>
using namespace lookout;
namespace pub=lookout::tavern;
using pub::Line;
using pub::Guest;
using pub::Progress;
#define CHECK(test) do{if(!(test)){std::cerr<<"Error "<<__LINE__<<" "<<#test<<"\n";std::exit(1);}}while(0)

// Recorre cada menú alcanzable en una conversación y verifica todas sus opciones.
static void explore(pub::Session state,std::set<std::string>& visited,std::set<pub::Line>& choices){
    int ticks=0;
    while(state.active()&&!state.pages.empty()){
        CHECK(++ticks<18000);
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
        explore(branch,visited,choices);
    }
}
static void alternatives(){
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
            explore(state,visited,options);
        }
    }
    CHECK(options.contains(Line::whatChuck)&&options.contains(Line::meansChuck));
    CHECK(options.contains(Line::showGold)&&options.contains(Line::showIdol)&&options.contains(Line::showSword));
    std::cout<<visited.size()<<" menu states, "<<options.size()<<" distinct options\\n";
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
    for(int i=0;i<21;++i){CHECK(label()==blank);state.step();}
    const auto visible=label();
    CHECK(visible!=blank);
    for(int i=0;i<15;++i){CHECK(label()==visible);state.step();}
    CHECK(label()==blank);
    expect(Line::adventureGame);expect(Line::screens);expect(Line::more);expect(Line::getIt);
    CHECK(state.pages.empty()&&label()==blank);
    CHECK(state.options()[2]==Line::advert);
    for(bool late:{false,true}){
        state={};state.begin(Guest::Vendor,town);
        for(int i=0;i<9;++i)state.step();
        expect(Line::yes);state.select(2);expect(Line::game);
        if(late){
            expect(Line::latest);
            for(int i=0;i<21;++i)state.step();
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
    auto frames=[&](std::initializer_list<int> ids){
        for(int id:ids)for(int t=0;t<3;++t){
            CHECK(state.holding()&&state.options().empty()&&state.pages.current().pose==id);
            checkFace(id);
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
    idle(0);choose(Line::myName);line(Line::guybrush);frames({837});line(Line::ha,837);
    idle(837);choose(Line::likeName,837);frames({0});line(Line::notYet);idle(0);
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
static void barTimingAndDepth(){
    auto game=std::make_unique<Coast>();
    auto& g=*game;
    g.location=Location::Bar;
    auto& s=g.service;
    g.screen.camera=320;
    g.screen.palette=bar::palette;
    g.screen.mask=bar::foreground;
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
        if(chefFirst){cook();player();}else{player();cook();}
        CHECK(g.screen.pixels==*actual);
        g.screen.pixels.fill(0);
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
int main(){
    barTimingAndDepth();
    alternatives();
    Coast world;
    portraitTiming(world);
    advertisement(world);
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
        world.click(point,true);
        for(int i=0;i<200&&!session.active();++i)world.step();
        CHECK(session.guest==guest&&saveGame(world).empty());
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
    begin({295,116},Guest::Dog);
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
    cook.choose(3,true);
    cook.pages.advance();
    CHECK(!cook.pages.empty()&&cook.pages.current().text==grog::lines.at("cook0831").front());
    cook.skip();
    CHECK(cook.options().size()==4&&!(cook.memory&CookTalk::Drink));
    session.begin(Guest::Leaders,world.town);turn();
    choose(Line::showSword);choose(Line::showIdol);choose(Line::showGold);
    CHECK(session.options()==std::vector<Line>{Line::leave});
    choose(Line::leave);checkSave();
    for(auto stage:m.trials)CHECK(stage==Progress::Accepted);
    std::cout<<"OK tavern\n";
}
