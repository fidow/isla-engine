#include "game/debug.hpp"
#include <iostream>
#include <cstdlib>
using namespace lookout;
#define CHECK(x) do { if(!(x)){std::cerr<<"Error linea "<<__LINE__<<" "<<#x<<"\n";std::exit(1);} } while(0)
void run(Coast& game,int steps){
    for(int i=0;i<steps;++i)game.step();
    game.draw();
}
// Estas ramas de LS 202 y 216 no congelan la ranura 2. Intercalar sus
// sorteos con los del guion local sin depender del contenido de los menús.
void runWithClock(Coast& game,int steps,isla::ScriptRandom& expected){
    int phase=std::max(0,game.scriptPhase);
    for(int tick=0;tick<steps;++tick){
        if(!phase)expected(233);
        phase=(phase+1)%3;
        game.step();
    }
    CHECK(game.scriptPhase==phase);
    game.draw();
}
void finishReply(Coast& game){
    auto& talk=game.talk;
    while(!talk.pages.empty()){talk.pages.advance();talk.step(game.training.record.scriptRandom);}
}
void select(Coast& game, Topic topic){
    auto& talk=game.talk;
    auto list=talk.options();
    auto index=std::find(list.begin(),list.end(),topic);
    CHECK(index!=list.end());
    game.key(char('1'+(index-list.begin())));
    CHECK(talk.pages.current().text==phrases.at(topic).front());
    finishReply(game);
}
void lookoutTurn(){
    auto game=debug::create(debug::destinations[debug::LookoutStart]);
    CHECK(game);
    game->hero.pos={154,106};
    game->hero.facing=Right;
    game->resetLookoutPath();
    game->click({110,164});
    CHECK(game->actions.selected==Verb::Look);
    game->click({103,88});
    for(int tick=1;tick<=9;++tick){
        // Repetir la misma interacción en cada paso no aplaza el giro.
        game->click({110,164});
        game->click({103,88});
        game->step();
        CHECK((game->hero.pos==Point{154,106}));
        CHECK(game->hero.facing==(tick<3?Right:tick<6?Front:Left));
        CHECK(game->pending&&game->talk.pages.empty());
    }
    CHECK(!game->lookoutMoving());
    // SC 2 observa el final de la acción en su siguiente consulta.
    game->step();
    CHECK(!game->pending&&!game->talk.pages.empty());
    finishReply(*game);
    game->hero.facing=Right;
    game->click({110,164});
    game->click({103,88});
    game->step();
    // Una orden a los pies cancela la descripción, pero sigue el giro.
    game->click({154,106});
    CHECK(!game->pending&&game->hero.path.empty());
    CHECK(game->lookoutMoving()&&saveGame(*game).empty());
    for(int tick=1;tick<9;++tick)game->step();
    CHECK(!game->lookoutMoving()&&game->hero.facing==Left);
    CHECK(game->talk.pages.empty()&&!saveGame(*game).empty());
}
// LS 202, sala 38. Las opciones 1, 3 y 3 llevan al giro a ambos lados.
void lookoutDialogueClock(){
    using enum Topic;
    Conversation talk;
    isla::ScriptRandom draw;
    auto cycles=[&](int count){
        for(int i=0;i<isla::ScriptClock::cycles(count);++i)talk.step(draw);
    };
    auto choose=[&](Topic topic){
        const auto options=talk.options();
        auto it=std::find(options.begin(),options.end(),topic);
        CHECK(it!=options.end());
        talk.select(it-options.begin(),draw);
    };
    auto menu=[&]{
        for(int i=0;i<260&&talk.options().empty();++i)cycles(1);
        CHECK(!talk.options().empty());
    };
    talk.begin();
    CHECK(talk.facing()==Left&&talk.options().size()==4);
    choose(party);
    cycles(32);
    CHECK(talk.facing()==Left&&talk.paused()&&talk.options().empty());
    cycles(2);CHECK(talk.facing()==Left&&talk.paused());
    cycles(1);
    CHECK(!talk.paused()&&talk.facing()==Front&&talk.faceAge()==0);
    CHECK(talk.pages.current().text==phrases.at(help).front());
    cycles(15);CHECK(talk.paused());
    cycles(1);CHECK(!talk.paused()&&talk.pages.current().text==phrases.at(frightened).front());
    cycles(22);CHECK(!talk.paused()&&talk.pages.current().text==phrases.at(frightened).back());
    menu();choose(here);
    cycles(18);CHECK(talk.facing()==Front);
    cycles(1);CHECK(talk.facing()==Right);
    menu();choose(profession);
    cycles(45);CHECK(talk.facing()==Front);
    cycles(1);CHECK(talk.facing()==Left&&talk.faceAge()==0);
    cycles(57);CHECK(talk.facing()==Front);
    cycles(1);CHECK(talk.facing()==Right&&talk.faceAge()==0);
    menu();choose(blind);
    CHECK(talk.pages.current().characters()==76);
    cycles(47);CHECK(!talk.paused());
    cycles(1);CHECK(talk.paused());
    menu();choose(farewell);
    cycles(45);CHECK(talk.facing()==Right&&talk.paused());
    cycles(1);CHECK(talk.facing()==Front&&talk.paused());
    cycles(1);CHECK(!talk.active());
}
// OC 402 y 410 durante la marcha. Las huellas proceden de los dos
// recorridos de research/partida_web_calle.py, con los mismos relojes.
void streetGearWalk(){
    for(const int id:{402,410})for(bool overlap:{false,true}){
        auto game=debug::create(debug::destinations[debug::StreetStart]);
        CHECK(game);
        auto& g=*game;
        g.hero.pos={overlap?315:235,130};g.hero.facing=Right;
        g.town.path.reset(g.hero,street::scene);
        g.screen.camera=overlap?72:0;
        g.shop.blade.held=g.shop.blade.paid=g.shop.spade.held=g.shop.spade.paid=true;
        g.townList=true;
        for(const auto& item:g.inventorySlots())if(item.id==id){
            g.click({111,165});g.click(item.origin);
            break;
        }
        CHECK(!g.talk.pages.empty()&&!g.talk.pages.blocksInput()&&g.talk.pages.current().cue==id);
        g.town.citizen.tick=overlap?36:9;g.town.rodent.tick=overlap?426:222;
        g.town.gang.tick=overlap?42:36;
        g.town.lights[0]=g.town.lights[overlap?1:3]=true;
        auto image=[&]{
            g.draw();
            unsigned hash=2166136261u;
            for(int i=0;i<320*144;++i)hash=(hash^(g.screen.pixels[i]&0xfcfcfcu))*16777619u;
            return hash;
        };
        run(g,12);
        if(overlap){
            CHECK(image()==(id==402?0xf2a07859u:0xac85c4d9u));
            run(g,id==402?9:6);g.click({319,131});run(g,3);
            CHECK((g.hero.pos==Point{322,130})&&g.screen.camera==80&&g.talk.pages.empty());
            CHECK(image()==(id==402?0xf082a1cdu:0xffa2e28du));
            continue;
        }
        CHECK(image()==(id==402?0x26687215u:0x0f80c105u));
        run(g,9);g.click({319,131});run(g,3);
        CHECK((g.hero.pos==Point{242,130})&&!g.screen.camera&&!g.talk.pages.empty());
        CHECK(image()==(id==402?0xecc5fc31u:0xe09cc245u));
        run(g,3);
        CHECK((g.hero.pos==Point{250,130})&&g.screen.camera==8&&g.talk.pages.empty());
        CHECK(image()==0xdbe52569u);
        run(g,24);CHECK((g.hero.pos==Point{314,130})&&g.screen.camera==72);
        CHECK(image()==0xa53ff589u);
        run(g,30);CHECK((g.hero.pos==Point{319,131})&&g.screen.camera==152);
        CHECK(image()==0xee5cc1a9u);
    }
}
static void openingSave(){
    auto compare=[](Coast& g){
        auto data=saveGame(g);
        CHECK(data.find(" @OPENING ")!=std::string::npos);
        auto copy=loadGame(data);
        CHECK(copy&&copy->location==g.location&&saveGame(*copy)==data);
        CHECK(copy->hero.pos==g.hero.pos&&copy->hero.facing==g.hero.facing);
        CHECK(copy->hero.walkFrame==g.hero.walkFrame&&copy->guard.facing==g.guard.facing);
        CHECK(copy->line==g.line&&copy->speechTicks==g.speechTicks);
        CHECK(copy->fire.tick==g.fire.tick&&copy->chapterTicks==g.chapterTicks);
        CHECK(copy->training.record.scriptRandom==g.training.record.scriptRandom);
        CHECK(copy->scriptPhase==g.scriptPhase&&copy->music()==g.music());
        g.draw();copy->draw();
        CHECK(copy->screen.pixels==g.screen.pixels);
        auto player=loadPlayerGame(data);
        CHECK(player&&player->location==g.location);
        if(g.location==Location::Chapter){
            CHECK(player->chapterTicks==276&&player->music()==&chapterMusic);
            run(*player,275);
            CHECK(player->location==Location::Chapter);
            player->step();
            CHECK(player->location==Location::Dock&&!player->music());
        }
    };
    for(bool alterSpeed:{false,true}){
        auto game=std::make_unique<Coast>();
        auto& g=*game;
        size_t pages=0;
        for(int tick=0;tick<8000&&g.location==Location::Lookout;++tick){
            if(tick==0||tick==48||tick==108||tick==158)compare(g);
            if(g.speaker&&pages!=g.openingDurations.size()){
                ++pages;
                if(alterSpeed)isla::TextSpeed::change(pages%2?1:-1);
                int wait=g.remaining;
                g.click({150,90},pages%2==1);
                g.click({-1,-1}); // Intro
                CHECK(g.remaining==wait&&g.location==Location::Lookout);
                compare(g);
                auto both=loadGame(saveGame(g));
                CHECK(both);
                both->click({150,90},false);
                both->click({150,90},true);
                CHECK(both->location==Location::Chapter);
                both->click({150,90},true);
                CHECK(both->location==Location::Chapter);
                both->click({150,90},false);
                CHECK(both->location==Location::Dock);
            }
            g.step();
        }
        if(alterSpeed)isla::TextSpeed::change(-1);
        CHECK(pages==25&&g.location==Location::Chapter);
        run(g,127);
        compare(g);
        run(g,148);
        compare(g);
        g.step();
        CHECK(g.location==Location::Dock);
    }
    for(const char* record:{
        "ISLA 23 38 @OPENING -1 0 0 0",
        "ISLA 23 96 @OPENING 0 1 277 0",
        "ISLA 23 96 @OPENING 0 0 90 0",
        "ISLA 23 38 @OPENING 0 0 0 1 6",
        "ISLA 23 38 @OPENING 0 0 1 0",
        "ISLA 23 38 @OPENING 0 0 0 0 extra",
        "ISLA 23 33 @OPENING 0 0 0 0"
    })CHECK(!loadGame(record));
}
void lookoutAfterTrials(){
    auto scene=debug::create(debug::destinations[debug::LookoutStart]);
    CHECK(scene);
    debug::trials(*scene);
    CHECK(scene->barTalk.memory.allTrials());
    scene->plunge.hasLetter=false;
    auto guardVisible=[&]{
        scene->draw();
        auto bare=std::make_unique<Screen>(scene->screen.palette,scene->screen.mask,font);
        auto& room=*findRoom(int(Location::Lookout));
        bare->background(room.background,0);
        scene->fire.render(*bare,0,128,false);
        for(int y=64;y<105;++y)for(int x=88;x<112;++x)
            if(scene->screen.pixels[y*320+x]!=bare->pixels[y*320+x])return true;
        return false;
    };
    CHECK(!guardVisible());
    scene->click({103,83},true);
    for(int tick=0;tick<120;++tick){
        scene->step();
        CHECK(!scene->talk.active()&&scene->talk.pages.empty());
    }
    CHECK(!scene->talk.memory.governorAsked);

    scene=debug::create(debug::destinations[debug::LookoutStart]);
    CHECK(scene);
    debug::trials(*scene);
    CHECK(scene->plunge.hasLetter&&guardVisible());
    auto approach=[&](bool secondary){
        if(!secondary)scene->key('t');
        scene->click({103,83},secondary);
        if(!secondary){
            // El último ciclo de marcha aún no contiene la pregunta a 498.
            CHECK(scene->lookoutMoving());
            for(int tick=0;tick<120&&scene->lookoutMoving();++tick)scene->step();
            CHECK(!scene->lookoutMoving()&&scene->hero.pos==(Point{154,106}));
            CHECK(!scene->talk.active()&&scene->talk.pages.empty());
        }
        scene->step();
        CHECK(!scene->talk.pages.empty());
    };
    auto reply=[&](Topic topic,Voice speaker){
        auto& pages=scene->talk.pages;
        for(const auto& line:phrases.at(topic)){
            CHECK(!pages.empty()&&pages.current().voice==speaker&&pages.current().text==line);
            scene->draw();
            scene->click({15,15});
            scene->step();
        }
    };
    approach(false);
    reply(Topic::askGovernor,Voice::Player);
    reply(Topic::lostGovernor,Voice::Other);
    CHECK(!scene->talk.active()&&scene->talk.pages.empty()&&scene->talk.memory.governorAsked);
    scene=loadGame(saveGame(*scene));
    CHECK(scene&&scene->plunge.hasLetter&&scene->talk.memory.governorAsked);
    approach(true);
    reply(Topic::alreadyAnswered,Voice::Other);
    CHECK(!scene->talk.active()&&scene->talk.pages.empty());
}
#include "cocinero.hpp"

void cookAfterTrials(std::unique_ptr<Coast>& scene){
    auto before=saveGame(*scene);
    auto nextLine=[&](){
        for(int tick=0;tick<120&&scene->cookTalk.active()&&scene->cookTalk.pages.empty()&&
            scene->cookTalk.options().empty();++tick)scene->step();
    };
    auto approach=[&](){
        scene->click({108,100},true);
        for(int tick=0;tick<120&&!scene->cookTalk.active();++tick)scene->step();
        CHECK(scene->cookTalk.active()&&saveGame(*scene).empty());
        nextLine();
        scene->draw();
    };
    auto menu=[&](std::initializer_list<const char*> keys){
        auto choices=scene->cookTalk.options();
        CHECK(choices.size()==keys.size());
        for(auto& c:scene->cookTalk.choices(scene->screen))CHECK(c.y==145+8*c.index&&c.rowHeight==8&&c.rows.size()==1);
        size_t i=0;
        for(auto key:keys)CHECK(choices[i++]==grog::lines.at(key).front());
        scene->draw();
    };
    auto reply=[&](const char* key,Voice voice=Voice::Other){
        for(const auto& line:grog::lines.at(key)){
            auto& pages=scene->cookTalk.pages;
            CHECK(!pages.empty()&&pages.current().text==line&&pages.current().voice==voice);
            scene->draw();
            scene->click({15,15});
            scene->step();
            nextLine();
        }
    };
    auto reload=[&](int memory){
        CHECK(!scene->cookTalk.active()&&scene->cookTalk.memory==memory);
        auto saved=saveGame(*scene);
        scene=loadGame(saved);
        CHECK(scene&&scene->location==Location::Bar&&scene->cookTalk.memory==memory);
        CHECK(scene->heardAbduction&&!scene->plunge.hasLetter&&saveGame(*scene)==saved);
    };
    for(char choice:{'1','3'}){
        scene=loadGame(before);CHECK(scene);
        approach();
        menu({"cook003D","cook008D","cook00DE"});
        scene->key(choice);
        reply(choice=='1'?"cook003D":"cook00DE",Voice::Player);
        if(choice=='3')reply("cook018A");
        CHECK(scene->heardAbduction&&!scene->reservation.memory);
        scene->skip();
        reply("cook0393");reply("cook0422");
        menu({"cook0470","cook04C2","cook051B","cook055E","cook05BB"});
        scene->key('4');
        reply("cook055E",Voice::Player);reply("cook0793");reply("cook07B7");reply("cook07F4");
        reload(35);
        approach();
        menu({"cook04C2","cook051B","cook055E","cook05BB"});
        scene->key('3');
        reply("cook055E",Voice::Player);reply("cook0793");
        CHECK(!scene->cookTalk.active());
    }
    scene=loadGame(before);CHECK(scene);
    approach();
    menu({"cook003D","cook008D","cook00DE"});
    CHECK(!scene->heardAbduction&&!scene->reservation.memory);
    scene->click({315,157});
    CHECK(scene->cookTalk.options().size()==3);
    scene->click({15,157});
    CHECK(!scene->heardAbduction&&!scene->reservation.memory);
    reply("cook008D",Voice::Player);
    CHECK(scene->heardAbduction&&scene->reservation.memory==1);
    for(auto key:{"cook01E3","cook0203","cook0284","cook030C"})reply(key);
    reply("cook035B",Voice::Player);reply("cook0393");reply("cook0422");
    menu({"cook0470","cook04C2","cook051B","cook055E","cook05BB"});
    scene->key('1');
    reply("cook0470",Voice::Player);reply("cook0605");reply("cook0663");
    menu({"cook04C2","cook051B","cook055E","cook05BB"});
    scene->key('4');
    reply("cook05BB",Voice::Player);reply("cook085A");
    menu({"cook04C2","cook051B","cook055E"});
    scene->key('1');
    reply("cook04C2",Voice::Player);reply("cook068B");
    menu({"cook051B","cook055E"});
    scene->key('1');
    reply("cook051B",Voice::Player);reply("cook071B");reply("cook0745");reply("cook0766");
    menu({"cook055E"});
    scene->key('1');
    reply("cook055E",Voice::Player);reply("cook0793");reply("cook07B7");reply("cook07F4");
    reload(63);
    CHECK(scene->reservation.memory==1);
}
void dockPoster(){
    auto scene=debug::create(debug::destinations[debug::DockStart]);
    CHECK(scene);
    auto inspect=[&](const char* key,bool secondary){
        auto saved=saveGame(*scene);
        CHECK(!saved.empty());
        scene=loadGame(saved);
        if(!scene)std::cerr<<"No se pudo recuperar el estado del cartel para "<<key<<"\n";
        CHECK(scene&&scene->location==Location::Dock);
        scene->draw();
        if(!secondary)scene->key('l');
        scene->click({268-scene->screen.camera,100},secondary);
        auto& pages=scene->talk.pages;
        for(int tick=0;tick<150&&pages.empty();++tick)scene->step();
        const auto& expected=pier::lines.at(key);
        CHECK(expected.size()==(std::string_view(key)=="posterElection"?2u:1u));
        for(const auto& line:expected){
            CHECK(!pages.empty()&&pages.current().voice==Voice::Player);
            CHECK(pages.current().text==line);
            CHECK(saveGame(*scene).empty());
            scene->draw();
            scene->click({15,15});
            scene->step();
        }
        CHECK(pages.empty()&&!scene->talk.active());
    };
    inspect("posterElection",true);
    scene->barTalk.memory.knowsGovernor=true;
    inspect("posterElection",false);
    scene->barTalk.memory.knowsRejection=true;
    inspect("posterPirate",true);
    scene->barTalk.memory.heardChuck=true;
    inspect("posterChuck",false);
    scene->barTalk.memory.heardChuck=false;
    debug::trials(*scene);
    scene->plunge.hasLetter=false;
    scene->barTalk.memory.trials.at(int(tavern::Trial::Idol))=tavern::Progress::Explained;
    inspect("posterChuck",true);
    CHECK(!loadGame(saveGame(*scene)+" NEWS"));
    scene->barTalk.memory.acquire(tavern::Trial::Idol);
    inspect("posterLove",true);
    auto dock=scene->hero.pos;
    scene->location=Location::Bar;
    scene->hero.pos={473,140};
    scene->screen.camera=320;
    cookAfterTrials(scene);
    scene->location=Location::Dock;
    scene->hero.pos=dock;
    scene->screen.camera=scene->followCamera.initial(dock.x,1008);
    inspect("posterRescue",false);
    scene->heardAbduction=false;
    debug::trials(*scene);
    CHECK(scene->plunge.hasLetter);
    inspect("posterRescue",false);
}
void streetPirates(){
    auto scene=debug::create(debug::destinations[debug::StreetStart]);
    CHECK(scene&&scene->location==Location::Street&&!scene->screen.camera);
    scene->town.shipSeen=false;
    auto initial=saveGame(*scene);
    CHECK(!initial.empty()&&initial.find(" GANG")==std::string::npos);
    CHECK(!loadGame(initial+" GANG 128 0 0"));
    CHECK(!loadGame(initial+" GANG 32 2 0"));
    CHECK(!loadGame(initial+" GANG 0 0 6"));
    // LS 214 consulta la distancia por ejes una vez por ciclo. Requiere
    // ver el cursor fuera de la rata después de acabar LS 215.
    scene->hero.pos={172,111};
    scene->actions.cursor={64,128};
    run(*scene,3);
    CHECK(!scene->ratBusy());
    scene->hero.pos={171,111};
    run(*scene,1);
    CHECK(scene->town.ratCount==1&&scene->ratBusy()&&saveGame(*scene).empty());
    scene->skip();
    run(*scene,11);
    CHECK(scene->ratBusy()&&scene->town.rodent.facing==Right&&saveGame(*scene).empty());
    CHECK(scene->town.ratPose().frame==3);
    run(*scene,1);
    CHECK(!scene->ratBusy()&&scene->town.rodent.facing==Left&&scene->town.ratPose().frame==0);
    scene->actions.cursor={140,90};
    run(*scene,5);
    scene->actions.cursor={64,128};
    run(*scene,4);
    CHECK(scene->town.ratCount==1&&!scene->ratBusy());
    scene->actions.cursor={140,90};
    run(*scene,3);
    scene->actions.cursor={64,128};
    run(*scene,3);
    CHECK(scene->town.ratCount==2&&scene->ratBusy());
    for(int count=1;count<=5;++count){
        scene=loadGame(initial);
        CHECK(scene);
        scene->hero.pos={150,132};
        scene->actions.cursor={64,128};
        scene->town.ratCount=count-1;
        scene->step();
        CHECK(scene->town.ratCount==count&&scene->ratBusy());
        constexpr int durations[]={75,87,132,111,108};
        int total=durations[count-1];
        if(count==5){
            CHECK(scene->town.ratVisible()&&!scene->town.onRat({64,128}));
            run(*scene,3);
            CHECK(scene->town.ratPose().action==1&&scene->town.ratPose().frame==1);
            run(*scene,3);
            CHECK(scene->town.rodent.pos.x==81&&scene->town.ratPose().action==6);
            CHECK(scene->town.ratPose().frame==0);
            run(*scene,26);
            CHECK(scene->ratPages.current().text.empty());
            run(*scene,1);
            CHECK(scene->ratPages.current().text==grog::lines.at("rat0196").front());
            CHECK(scene->hero.facing==Left);
            run(*scene,68);
            CHECK(scene->town.ratVisible());
            run(*scene,1);
            CHECK(!scene->town.ratVisible()&&scene->town.rodent.pos.x==400);
            total-=102;
        }
        run(*scene,total-1);
        CHECK(scene->ratBusy()&&saveGame(*scene).empty());
        run(*scene,1);
        CHECK(!scene->ratBusy());
        scene=loadGame(saveGame(*scene));
        CHECK(scene&&scene->town.ratCount==count&&scene->town.ratVisible()==(count<5));
    }
    // LS 216, 0B12. El loro se mueve antes de que cambie el texto.
    scene=loadGame(initial);
    CHECK(scene);
    auto& gang=scene->pirates;
    gang.begin(false,false,false);
    gang.choose(0);
    gang.skip();
    gang.choose(2);
    gang.pages.advance();
    auto& random=scene->training.record.scriptRandom;
    auto expected=random;
    runWithClock(*scene,29,expected);
    CHECK(gang.poses(scene->ratPages,-1).n==3);
    runWithClock(*scene,1,expected);
    CHECK(gang.poses(scene->ratPages,-1).n==4);
    runWithClock(*scene,17,expected);
    CHECK(gang.pages.current().pose==6&&random==expected);
    runWithClock(*scene,1,expected);
    std::u32string letters=U"-- aak --";
    letters[3]+=expected(26);
    letters[4]+=expected(26);
    CHECK(gang.squawkText==letters&&random==expected);
    runWithClock(*scene,44,expected);
    CHECK(!StreetPirates::silent(gang.pages.current()));
    runWithClock(*scene,1,expected);
    CHECK(gang.active()&&StreetPirates::silent(gang.pages.current()));
    runWithClock(*scene,3,expected);
    CHECK(!gang.active()&&gang.squawkText.empty()&&random==expected);
    // LS 216 y SC 156 comparten el generador también al retirarse.
    // Es posible guardar tras retirarse sin haber marcado ningún tema.
    scene=loadGame(initial);
    CHECK(scene);
    scene->pirates.begin(false,false,false);
    run(*scene,7);
    scene->skip();
    auto untouched=saveGame(*scene);
    auto marker=untouched.find(" GANG 0 0 0");
    CHECK(marker!=std::string::npos);
    auto rng=scene->training.record.scriptRandom;
    CHECK(rng!=isla::ScriptRandom{});
    scene=loadGame(untouched);
    CHECK(scene&&scene->training.record.scriptRandom==rng&&saveGame(*scene)==untouched);
    untouched.erase(marker,std::string(" GANG 0 0 0").size());
    // SC 156 explica los sorteos previos aunque no haya hablado con la banda.
    CHECK(loadGame(untouched));
    auto phase=untouched.find("/"+std::to_string(scene->scriptPhase)+" ");
    CHECK(phase!=std::string::npos);
    untouched.erase(phase,2);
    CHECK(!loadGame(untouched));
    // Guardado antiguo con memoria y actas, sin sorteos de estos piratas.
    auto legacy=loadGame(initial);
    CHECK(legacy);
    legacy->pirates.memory=StreetPirates::Maps;
    legacy->pirates.minutes=true;
    auto old=saveGame(*legacy);
    legacy=loadGame(old);
    CHECK(legacy&&legacy->pirates.minutes&&legacy->pirates.memory==StreetPirates::Maps);
    CHECK(legacy->training.record.scriptRandom==isla::ScriptRandom{}&&saveGame(*legacy)==old);
    auto approach=[&](){
        scene->click({45,99},true);
        CHECK(scene->pending&&scene->pending->id==460);
        for(int i=0;i<150&&!scene->pirates.active();++i)scene->step();
        CHECK(scene->pirates.active()&&saveGame(*scene).empty());
        scene->draw();
    };
    auto menu=[&](std::initializer_list<const char*> keys){
        auto choices=scene->pirates.options();
        const auto rows=layoutChoices(scene->screen,choices,145,8,320);
        CHECK(rows.size()==choices.size()&&!rows.empty()&&rows.front().y==145);
        CHECK(rows.front().rowHeight==8&&!rows.front().overText(scene->screen,{319,145}));
        CHECK(choices.size()==keys.size());
        size_t i=0;
        for(auto key:keys)CHECK(choices[i++]==grog::lines.at(key).front());
        scene->draw();
    };
    auto reply=[&](const char* key,Voice voice=Voice::Other){
        auto& pages=scene->pirates.pages;
        for(auto& text:grog::lines.at(key)){
            CHECK(!pages.empty()&&pages.current().text==text&&pages.current().voice==voice);
            scene->draw();
            scene->click({15,15});
            scene->step();
        }
    };
    auto finishPages=[&](){
        for(int i=0;i<60&&!scene->pirates.pages.empty();++i){
            scene->pirates.pages.advance();
            scene->step();
        }
        CHECK(scene->pirates.pages.empty());
    };
    for(bool declineFirst:{false,true}){
        scene=loadGame(initial);CHECK(scene);
        int cash=scene->purse.balance;
        approach();
        menu({"gang0166","gang01AA","gang028B","gang03CF","gang047B"});
        scene->key('3');
        CHECK(scene->pirates.memory==32&&!scene->pirates.minutes);
        if(declineFirst)scene->skip();
        finishPages();
        menu({"gang07E2","gang0820","gang086C"});
        if(declineFirst){
            scene->key('1');
            reply("gang07E2",Voice::Player);reply("gang08EF");
            CHECK(!scene->pirates.minutes&&scene->purse.balance==cash);
            menu({"gang0166","gang01AA","gang02FD","gang03CF","gang047B"});
        }
        scene->key('3');
        reply(declineFirst?"gang02FD":"gang086C",Voice::Player);
        reply("gang0915");
        CHECK(scene->pirates.minutes&&scene->purse.balance==cash+2);
        menu({"gang0166","gang01AA","gang03CF","gang047B"});
        scene->key('4');
        reply("gang047B",Voice::Player);
        CHECK(!scene->pirates.active());
        auto saved=saveGame(*scene);
        CHECK(saved.find(" GANG 32 1 ")!=std::string::npos);
        scene=loadGame(saved);
        CHECK(scene&&saveGame(*scene)==saved&&scene->pirates.minutes&&scene->pirates.memory==32);
        CHECK(scene->purse.balance==cash+2);
        scene->click({87,193});scene->click({272,156});
        CHECK(!scene->talk.pages.empty()&&scene->talk.pages.current().text==grog::lines.at("minutes0020").front());
        scene->skip();
        approach();
        menu({"gang0166","gang01AA","gang03CF","gang047B"});
    }
    scene=loadGame(initial);CHECK(scene);
    approach();
    scene->key('1');
    reply("gang0166",Voice::Player);reply("gang0953");
    menu({"gang0980","gang09CD","gang0A17","gang0A71"});
    scene->key('3');
    reply("gang0A17",Voice::Player);reply("gang0B12");
    CHECK(!scene->pirates.pages.empty()&&scene->pirates.pages.current().pose==16);
    finishPages();
    CHECK(!scene->pirates.active()&&scene->pirates.memory==16);
    scene=loadGame(saveGame(*scene));
    CHECK(scene&&scene->pirates.memory==16&&!scene->pirates.minutes);
    approach();
    menu({"gang0041","gang028B","gang03CF","gang047B"});
    scene->key('1');scene->skip();
    reply("gang0DBC");
    menu({"gang0DF8","gang0E35","gang0E7F","gang0EED"});
    scene->key('2');finishPages();
    menu({"gang028B","gang03CF","gang047B"});
    scene->key('2');scene->skip();
    reply("gang11F4");
    menu({"gang1220","gang1335","gang138B"});
    scene->key('1');finishPages();
    menu({"gang028B","gang036F","gang047B"});
    scene->key('2');finishPages();
    menu({"gang1335","gang138B"});
    scene->key('2');finishPages();
    CHECK(!scene->pirates.active()&&scene->pirates.memory==31);
    scene=loadGame(saveGame(*scene));CHECK(scene&&scene->pirates.memory==31);
    approach();
    menu({"gang028B","gang047B"});

    scene=loadGame(initial);CHECK(scene);
    scene->pirates.begin(true,true,true);
    menu({"gang0166","gang01AA","gang0213","gang03CF","gang0420","gang047B"});
    scene->pirates.choose(2);
    reply("gang0213",Voice::Player);reply("gang0565");
    finishPages();
    scene->pirates.choose(0);finishPages();
    scene->pirates.choose(4);finishPages();
    menu({"gang17D7","gang185A","gang18E4"});
    CHECK(scene->pirates.memory==(StreetPirates::Maps|StreetPirates::Rescue));
}
enum class Seasoning { Pot,Raw,Cooked };
void testSeasoning(int first,Seasoning method,bool spicy){
    int second=first==Kitchen::Meat?Kitchen::Fish:Kitchen::Meat;
    auto scene=debug::create(debug::destinations[debug::DockStart]);
    CHECK(scene);
    scene->location=Location::Kitchen;
    scene->hero.pos={51,129};
    scene->forest.petal=true;
    scene->food.place[Kitchen::Meat]=scene->food.place[Kitchen::Fish]=Kitchen::Bag;
    scene->food.outside=true;
    if(method==Seasoning::Raw&&!spicy){
        auto old=saveGame(*scene);
        CHECK(!old.empty()&&!loadGame(old+" TOPPING 4")&&!loadGame(old+" TOPPING 1"));
        scene->estateState.fishSeasoned=true;
        auto migrated=loadGame(saveGame(*scene));
        CHECK(migrated&&!migrated->estateState.fishSeasoned);
        CHECK(migrated->estateState.title(migrated->food,Kitchen::Fish)==estate::lines.at("seasonedFish").front());
        CHECK(saveGame(*migrated).find(" TOPPING 2")!=std::string::npos);
        scene->estateState.fishSeasoned=false;
    }
    scene->draw();
    auto pot=[&]{
        scene->click({169,94});
        for(int tick=0;tick<120&&scene->pending;++tick)scene->step();
        CHECK(!scene->pending);
    };
    auto add=[&](int item){
        scene->click({166,165+9*item});
        CHECK(scene->food.selected==item);
        pot();
    };
    auto take=[&](int item){
        CHECK(scene->food.contents()==item);
        scene->key('p');
        pot();
        CHECK(scene->food.contents()<0&&scene->food.place[item]==Kitchen::Bag);
        CHECK(scene->food.cooked[item]);
        CHECK(scene->estateState.title(scene->food,item)==scene->food.title(item));
        scene->skip();
    };
    auto reload=[&](int topping=0){
        auto saved=saveGame(*scene);
        CHECK(!saved.empty()&&(saved.find(" SPICE")!=std::string::npos)==spicy);
        if(topping)CHECK(saved.find(" TOPPING "+std::to_string(topping))!=std::string::npos);
        else CHECK(saved.find(" TOPPING")==std::string::npos);
        scene=loadGame(saved);
        CHECK(scene&&scene->location==Location::Kitchen&&scene->food.spicy==spicy&&!scene->forest.petal);
        CHECK(saveGame(*scene)==saved);
    };
    CHECK(!scene->food.spicy);
    if(method==Seasoning::Pot){
        for(char action:{'s','y'}){
            scene->key(action);
            pot();
            CHECK(!scene->talk.pages.empty()&&scene->talk.pages.current().text==U"Está hirviendo.");
            scene->skip();
        }
    }
    if(method==Seasoning::Cooked){
        add(first);
        take(first);
        CHECK(!scene->estateState.seasoned&&!scene->estateState.fishSeasoned);
    }
    if(spicy){
        scene->click({267,165});
        pot();
        CHECK(scene->food.spicy&&!scene->forest.petal);
        scene->skip();
        reload();
    }
    if(method!=Seasoning::Pot){
        if(spicy)scene->forest.petal=true;
        scene->click({267,165});
        scene->click({166,165+9*first});
        auto checkTopping=[&]{
            CHECK(!scene->forest.petal&&scene->food.cooked[first]==(method==Seasoning::Cooked));
            CHECK(scene->estateState.seasoned==(first==Kitchen::Meat)&&!scene->estateState.fishSeasoned);
            auto key=first==Kitchen::Meat?"seasoned":"seasonedFish";
            CHECK(scene->estateState.title(scene->food,first)==estate::lines.at(key).front());
        };
        checkTopping();
        reload(first==Kitchen::Fish?2:1);
        checkTopping();
        add(first);
        take(first);
        reload();
        CHECK(scene->estateState.title(scene->food,first)==scene->food.title(first));
        CHECK(scene->estateState.seasoned==(first==Kitchen::Meat));
        CHECK(scene->estateState.fishSeasoned==(spicy&&first==Kitchen::Fish));
        return;
    }
    add(first);
    CHECK(scene->food.contents()==first);
    add(second);
    CHECK(!scene->talk.pages.empty());
    CHECK(scene->talk.pages.current().text==U"No creo que necesite carne Y pescado.");
    CHECK(scene->food.contents()==first&&scene->food.place[second]==Kitchen::Bag);
    CHECK(!scene->estateState.seasoned&&!scene->estateState.fishSeasoned);
    scene->skip();
    take(first);
    CHECK(scene->estateState.seasoned==(first==Kitchen::Meat));
    CHECK(scene->estateState.fishSeasoned==(first==Kitchen::Fish));
    reload();
    add(second);
    take(second);
    reload();
    CHECK(scene->estateState.seasoned&&scene->estateState.fishSeasoned);
}
void seasonStew(){
    for(int first:{Kitchen::Meat,Kitchen::Fish}){
        testSeasoning(first,Seasoning::Pot,true);
        for(bool spicy:{false,true}){
            if(first==Kitchen::Fish)testSeasoning(first,Seasoning::Raw,spicy);
            testSeasoning(first,Seasoning::Cooked,spicy);
        }
    }
}
static void dockOverlap(){
    auto game=debug::create(debug::destinations[debug::DockStart]);
    CHECK(game);
    auto& hero=game->hero;
    hero.pos={750,136};
    game->dockPath.reset(hero,dock::scene);
    game->previewDock(true);
    auto& passer=game->dockPasser;
    passer.phase=DockPasser::Walking;
    for(int y:{132,136,140}){
        passer.walker.actor.pos={750,y};
        game->draw();
        auto layer=std::make_unique<isla::Screen>(game->screen);
        layer->pixels.fill(0);
        hero.render(*layer,0,210,1);
        auto player=layer->pixels;
        layer->pixels.fill(0);
        passer.draw(*layer,dock::scene);
        int overlaps=0;
        for(int i=0;i<320*144;++i){
            auto a=player[i],b=layer->pixels[i];
            if(!a||!b||a==b)continue;
            ++overlaps;
            CHECK(game->screen.pixels[i]==(hero.pos.y>y?a:b));
        }
        CHECK(overlaps>0);
    }
}
static void lookoutEntrance(bool map,bool trace){
    auto game=debug::create(debug::destinations[map?debug::Map:debug::DockStart]);
    CHECK(game);
    game->screen.camera=0;
    game->hero.pos=map?island::approach868:Point{9,76};
    if(!map)game->dockPath={};
    game->click(map?Point{76,115}:Point{15,75});
    for(int t=0;t<180&&game->location!=Location::Lookout;++t)game->step();
    CHECK(game->location==Location::Lookout);
    CHECK(game->entryObject==(map?496:494));
    CHECK((game->hero.pos==(map?Point{312,73}:Point{256,166})));
    CHECK(game->hero.facing==(map?Left:Back));
    int cycles=0;
    for(;;){
        if(trace)std::cout<<game->hero.pos.x<<' '<<game->hero.pos.y<<' '<<int(game->hero.facing)<<' ';
        if(!game->lookoutMoving())break;
        CHECK(++cycles<=32);
        for(int i=0;i<3;++i)game->step();
    }
    if(trace)std::cout<<'\n';
    CHECK(cycles==(map?32:30));
    CHECK((game->hero.pos==(map?Point{242,134}:Point{244,106})));
    if(trace)return;
    const auto entry=saveGame(*game);
    for(int id:{494,496,498}){
        auto visit=loadGame(entry);
        CHECK(visit);
        if(id==498)visit->click({111,165});
        visit->click(id==494?Point{247,131}:id==496?Point{313,90}:Point{103,83});
        const int steps=id==494?(map?17:30):id==496?(map?32:19):(map?19:11);
        for(int i=0;i<isla::ScriptClock::cycles(steps);++i){
            visit->step();
            CHECK(visit->location==Location::Lookout&&visit->talk.pages.empty());
        }
        CHECK(!visit->lookoutMoving());
        CHECK((visit->hero.pos==(id==494?Point{256,166}:id==496?Point{312,73}:Point{154,106})));
        visit->step();
        if(id==498){
            CHECK(!visit->talk.pages.empty()&&visit->talk.pages.current().voice==Voice::Player);
        }else CHECK(visit->location==(id==494?Location::Dock:Location::Island));
    }
}
int main(int argc,char** argv){
    if(argc==2&&std::string_view(argv[1])=="--cocinero"){testCookClock(true);return 0;}
    if(argc==1)testCookClock(false);
    if(argc==2&&std::string_view(argv[1])=="--camara-muelle"){
        std::cin.tie(nullptr);
        int entry,left,active,x;
        while(std::cin>>entry>>left>>active>>x){
            pier::DockCamera dock{entry};
            isla::FollowCamera camera;
            camera.tracking=active!=0;
            dock.follow(camera,left,x,1008);
            std::cout<<left<<' '<<camera.tracking<<' '<<dock.entry<<'\n';
            int before=left;
            for(int i=1;i<isla::FollowCamera::period;++i){
                dock.follow(camera,left,x,1008);
                CHECK(left==before);
            }
        }
        return 0;
    }
    bool trace=argc==2&&std::string_view(argv[1])=="--entradas";
    lookoutEntrance(false,trace);
    lookoutEntrance(true,trace);
    if(trace)return 0;
    dockOverlap();
    {
        auto dockGame=debug::create(debug::destinations[debug::DockStart]);
        CHECK(dockGame);
        auto& hero=dockGame->hero;
        hero.pos={787,133};
        dockGame->screen.camera=624;
        auto& movementAtEdge=dockGame->dockPath;
        movementAtEdge.reset(hero,dock::scene);
        movementAtEdge.go(hero,dock::scene,{787,131});
        for(int i=0;i<6;++i)dockGame->step();
        CHECK((hero.pos==Point{787,131}&&!movementAtEdge.moving(hero)));
        CHECK(movementAtEdge.area(hero,dock::scene)==9&&movementAtEdge.trail.destination==10);
        auto saved=saveGame(*dockGame);
        auto at=saved.find(" @DOCKAREA 9 10");
        CHECK(at!=std::string::npos);
        auto restored=loadGame(saved);
        CHECK(restored&&restored->dockPath.trail.current==9&&saveGame(*restored)==saved);
        auto legacy=loadGame(saved.substr(0,at)+"\n");
        CHECK(legacy&&legacy->dockPath.trail.current==10);
        CHECK(!loadGame(saved.substr(0,at)+" @DOCKAREA 0 10\n"));
        CHECK(!loadGame(saved.substr(0,at)+" @DOCKAREA 9 13\n"));
        // Al cambiar de meta antes de un giro, la zancada en curso continúa.
        for(int tick=1;tick<=5;++tick){
            isla::Actor walker{guybrush,{9,76},Right};
            isla::RoomWalk path;
            path.reset(walker,dock::scene);
            path.go(walker,dock::scene,{990,113});
            for(int i=0;i<tick;++i)path.step(walker,dock::scene);
            path.go(walker,dock::scene,{48,124});
            for(int i=tick;i<6;++i)path.step(walker,dock::scene);
            CHECK((walker.pos==Point{11,76}&&walker.sampleLayers(guybrush)[0]==7));
        }
        // La última zancada cruza el borde y termina con un giro hacia el fondo.
        isla::Actor actor{guybrush,{566,132},Front};
        isla::RoomWalk movement;
        movement.reset(actor,dock::scene);
        movement.go(actor,dock::scene,{782,130});
        for(int i=0;i<99;++i)movement.step(actor,dock::scene);
        CHECK((actor.pos==Point{782,130}&&actor.facing==Back&&movement.moving(actor)));
        auto walking=actor.sampleLayers(guybrush);
        CHECK(walking[0]==18&&walking[1]==-1);
        for(int i=0;i<3;++i)movement.step(actor,dock::scene);
        auto idle=actor.sampleLayers(guybrush);
        CHECK(!movement.moving(actor)&&idle[0]==4&&idle[1]==5);
    }
    {
        Purse purse;
        purse.change(10,0);
        purse.spentFlags.fill(true);
        purse.change(1,4);
        CHECK(purse.balance==7&&std::count(purse.spentFlags.begin(),purse.spentFlags.end(),true)==7);
        purse.change(3,2);
        CHECK(purse.balance==8&&std::count(purse.spentFlags.begin(),purse.spentFlags.end(),true)==0);
        purse.change(0,8);
        CHECK(purse.balance==0&&purse.name().empty());
    }
    lookoutTurn();
    lookoutDialogueClock();
    streetGearWalk();
    openingSave();
    lookoutAfterTrials();
    dockPoster();
    streetPirates();
    seasonStew();
    for(int tick:{0,32,33,45,165,580}){
        auto start=std::make_unique<Coast>();
        run(*start,tick);
        CHECK(start->location==Location::Lookout);
        CHECK((start->music()==&openingMusic)==(tick>=33));
        start->skip();
        CHECK(start->location==Location::Chapter&&start->chapterShown);
        CHECK(!start->speaker&&start->line.empty()&&start->hero.path.empty());
        CHECK(start->music()==&chapterMusic);
        auto title=loadGame(saveGame(*start));
        CHECK(title&&title->location==Location::Chapter&&title->chapterTicks==276);
        start->skip();
        CHECK(start->location==Location::Dock&&!start->music());
        // El ciclo de entrada usa 8/2. LS 202 cambia la velocidad a
        // 12/4 desde el segundo ciclo sin alterar el primer tramo.
        CHECK((start->hero.pos==Point{10,76}&&start->hero.facing==Right));
        CHECK((start->dockPath.speed==Point{8,2}));
        for(int x=11;x<=21;++x){
            run(*start,3);
            CHECK((start->hero.pos==Point{x,76}));
            CHECK((start->dockPath.speed==Point{12,4}));
        }
        run(*start,(89-11)*3-1);
        CHECK(!start->hero.path.empty());
        start->step();
        CHECK(start->hero.path.empty());
        CHECK(start->location==Location::Dock&&(start->hero.pos==Point{346,133}));
        CHECK(start->screen.camera==136);
        CHECK(start->chapterShown&&loadGame(saveGame(*start)));
    }
    using enum Topic;
    Coast game;
    CHECK(loadGame(saveGame(game)));
    CHECK(!loadGame("ISLA 1 38"));
    for(int i=0;i<2300&&game.location==Location::Lookout;++i)game.step();
    CHECK(game.location==Location::Chapter);
    game.draw();
    CHECK(game.music()==&chapterMusic);
    CHECK(game.chapterTicks==276);
    unsigned chapterHash=2166136261u;
    for(auto color:game.screen.pixels)chapterHash=(chapterHash^(color&0xfcfcfc))*16777619u;
    CHECK(chapterHash==0x153a11cdu); // 320 x 200 de la cartela en la copia VGA.
    for(int tick=0;tick<275;++tick){
        if(tick==15||tick==138||tick==261){
            game.click({160,80},tick==138);
            game.click({-1,-1}); // Intro
            CHECK(game.location==Location::Chapter&&game.music()==&chapterMusic);
            CHECK(game.chapterTicks==276-tick);
        }
        game.step();
    }
    CHECK(game.location==Location::Chapter&&game.music()==&chapterMusic);
    game.step();
    CHECK(game.location==Location::Dock&&!game.music());
    run(game,450);
    CHECK(game.location==Location::Dock);
    CHECK((game.hero.pos==Point{346,133}));
    CHECK(game.screen.camera==184);
    game.click({268-game.screen.camera,100},true);
    run(game,60);
    CHECK(game.talk.pages.current().text==U"Re-eliga a la Gobernadora Marley.");
    finishReply(game);
    for(int i=0;i<3;++i){
        game.click({305,138});
        run(game,90);
    }
    CHECK(game.screen.camera>450);
    game.click({715-game.screen.camera,105},true);
    run(game,100);
    CHECK(game.doorOpen);
    game.key('c');
    game.click({715-game.screen.camera,105});
    run(game,50);
    CHECK(!game.doorOpen);
    for(int i=0;i<5&&game.screen.camera>0;++i){
        game.click({10,137});
        run(game,180);
    }
    if(game.location==Location::Dock)game.click({15,75});
    run(game,480);
    CHECK(game.location==Location::Lookout);
    CHECK((game.hero.pos==Point{244,106}));
    game.click({110,164});
    CHECK(game.actions.selected==Verb::Look);
    game.click({103,88});
    run(game,60);
    CHECK(game.talk.pages.current().text.find(U"dormido")!=std::u32string::npos);
    finishReply(game);
    auto& random=game.training.record.scriptRandom;
    auto expectedRandom=random;
    CHECK(!game.talk.memory.met&&!game.training.trained);
    game.click({103,83},true);
    runWithClock(game,5,expectedRandom);
    auto& t=game.talk;
    CHECK(t.options().size()==4);
    game.key('1');
    CHECK(t.pages.current().text==phrases.at(party).front());
    CHECK(random==expectedRandom);
    finishReply(game);
    expectedRandom(2); // Primer ciclo del menú de identidad.
    CHECK(random==expectedRandom);
    runWithClock(game,2,expectedRandom);CHECK(random==expectedRandom);
    runWithClock(game,1,expectedRandom);expectedRandom(2);CHECK(random==expectedRandom);
    for(auto option:{alias,correctName,complain,here,profession,visitorsQuestion}){
        select(game,option);
        expectedRandom(2);
        CHECK(random==expectedRandom);
    }
    select(game,farewell);
    CHECK(t.memory.met&&!t.memory.busy&&!t.active());
    CHECK(random==expectedRandom);
    auto known=saveGame(game);
    game.key('t');
    game.click({102,80});
    runWithClock(game,5,expectedRandom);
    CHECK(t.options().size()==5);
    CHECK(random==expectedRandom&&t.options().back()==joke);
    auto cancelPending=[&]{
        auto cancelled=t;
        auto draw=random;
        cancelled.cancel();
        for(int i=0;i<500&&cancelled.active();++i)cancelled.step(draw);
        CHECK(!cancelled.active()&&cancelled.pages.empty()&&draw==random);
    };
    auto waitLastTick=[&](Topic topic){
        CHECK(!t.pages.empty()&&t.pages.current().text==phrases.at(topic).back());
        runWithClock(game,t.pages.current().duration-1,expectedRandom);
        CHECK(!t.pages.empty()&&t.pages.current().duration==1&&random==expectedRandom);
    };
    game.key('5');
    CHECK(random==expectedRandom&&!t.pages.empty()&&t.pages.current().text==phrases.at(joke).front());
    game.click({120,70});
    CHECK(random==expectedRandom&&!t.pages.empty()&&t.pages.current().text==phrases.at(help).front());
    cancelPending();
    waitLastTick(help);
    // SC 141 se sortea al aparecer la respuesta, tanto por clic como por tiempo.
    auto clicked=t;
    runWithClock(game,3,expectedRandom);
    CHECK(t.paused()&&t.pages.empty()&&t.options().empty()&&random==expectedRandom);
    auto clickedRandom=random;
    if(game.scriptPhase<=0)clickedRandom(233);
    clicked.advance(clickedRandom);
    runWithClock(game,1,expectedRandom);
    for(int count:{8,6,4,4})expectedRandom(count);
    CHECK(random==expectedRandom&&clickedRandom==expectedRandom);
    CHECK(!t.pages.empty()&&!clicked.pages.empty()&&t.pages.current().text==clicked.pages.current().text);
    CHECK(t.pages.current().text.find(U"{apellido}")==std::u32string::npos);
    while(!t.pages.empty()){
        auto text=t.pages.current().text;
        game.draw();game.draw();
        CHECK(random==expectedRandom&&t.pages.current().text==text);
        t.pages.advance();t.step(random);
    }
    expectedRandom(2); // Primer ciclo del menú de ocupación.
    CHECK(random==expectedRandom);
    {
        // Despedirse al abrir el menú conserva los cuatro sorteos del apellido y uno de espera.
        auto again=loadGame(known);
        CHECK(again&&again->talk.memory.met&&!again->training.trained&&again->road.visits<4);
        auto replay=again->training.record.scriptRandom;
        for(int count:{8,6,4,4,2})replay(count);
        again->talk.begin();
        select(*again,party);
        select(*again,farewell);
        CHECK(again->training.record.scriptRandom==replay);
        auto data=saveGame(*again);
        auto restored=loadGame(data);
        CHECK(restored&&!restored->training.trained&&restored->training.record.scriptRandom==replay);
        CHECK(saveGame(*restored)==data);
    }
    runWithClock(game,2,expectedRandom);CHECK(random==expectedRandom);
    runWithClock(game,1,expectedRandom);expectedRandom(2);CHECK(random==expectedRandom);
    CHECK(!t.options().empty()&&t.options().front()==spellName);
    game.key('1');
    CHECK(random==expectedRandom&&!t.pages.empty()&&t.pages.current().text==phrases.at(spellName).front());
    cancelPending();
    t.advance(random);
    CHECK(random==expectedRandom&&!t.pages.empty()&&t.pages.current().text==phrases.at(oh).front());
    cancelPending();
    waitLastTick(oh);
    // Los dos primeros sorteos binarios desde el estado inicial son 0 y 1.
    // Si hay réplica, el sondeo del menú espera a que termine.
    for(bool reply:{false,true}){
        auto branch=t;
        isla::ScriptRandom draw;
        if(reply)draw(2);
        auto expectedDraw=draw;
        CHECK(bool(expectedDraw(2))==reply);
        for(int i=0;i<4;++i)branch.step(draw);
        if(reply){
            CHECK(draw==expectedDraw&&!branch.pages.empty()&&branch.pages.current().text==phrases.at(saidThat).front());
            branch.pages.advance();branch.step(draw);
        }
        expectedDraw(2);
        CHECK(draw==expectedDraw&&branch.pages.empty()&&!branch.options().empty());
    }
    runWithClock(game,4,expectedRandom);
    if(expectedRandom(2)){
        CHECK(random==expectedRandom&&!t.pages.empty()&&t.pages.current().text==phrases.at(saidThat).front());
        finishReply(game);
    }else CHECK(t.pages.empty());
    expectedRandom(2); // Vuelve a abrirse el menú.
    CHECK(random==expectedRandom);
    select(game,blind);
    expectedRandom(2);
    select(game,farewell);
    CHECK(t.memory.busy&&random==expectedRandom);
    t.begin();
    CHECK(t.pages.current().text==phrases.at(busy).front());
    finishReply(game);
    t.begin(true);
    CHECK(t.pages.current().text==phrases.at(askGovernor).front());
    finishReply(game);
    t.begin(true);
    CHECK(t.pages.current().text==phrases.at(alreadyAnswered).front());
    finishReply(game);
    game.click({245,128});
    for(int i=0;i<160&&game.location==Location::Lookout;++i)runWithClock(game,1,expectedRandom);
    CHECK(game.location==Location::Dock);
    for(int i=0;i<393&&!game.hero.path.empty();++i)runWithClock(game,1,expectedRandom);
    CHECK((game.hero.path.empty()&&game.hero.pos==Point{346,133}));
    game.draw();
    CHECK(game.chapterShown);
    game.purse.change(2,0);
    CHECK(game.purse.look()==U"Tengo 2 doblones.");
    CHECK(Purse{}.look()==U"Tengo 0 doblones.");
    auto encoded=saveGame(game);
    auto loaded=loadGame(encoded);
    CHECK(loaded&&loaded->location==Location::Dock&&loaded->hero.pos==game.hero.pos);
    CHECK(loaded->talk.memory.busy&&loaded->talk.memory.governorAsked);
    CHECK(!loaded->training.trained&&loaded->training.record.scriptRandom==expectedRandom);
    CHECK(saveGame(*loaded)==encoded);
    CHECK(!loadGame(encoded+"x"));
    CHECK(!loadGame("ISLA 99 "+encoded.substr(7)));
    game.purse.change(0,1);
    CHECK(game.purse.look()==U"Tengo un doblón.");
    game.purse.change(0,1);
    CHECK(game.purse.name().empty());
    std::cout<<"OK: mirador, capitulo, muelle, regreso, vigia y doblones\n";
}
