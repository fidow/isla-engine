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
int main(){
    alternatives();
    Coast world;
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
