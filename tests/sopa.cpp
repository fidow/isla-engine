#include "game/debug.hpp"
#include <iostream>
#include <memory>
using namespace lookout;
using namespace lookout::departure;
#define CHECK(test) do{if(!(test)){std::cerr<<__LINE__<<" "<<#test<<"\n";return 1;}}while(false)
// voz_barco.py contrasta tinta y contorno antes de componer la escena.
static int checkSpeech(bool trace=false){
    isla::Color indices[256];
    for(int i=0;i<256;++i)indices[i]=i;
    const auto& room=departure::deck::scene;
    isla::Screen words{indices,room.mask,font,prologue::smallFont,9};
    isla::Screen frame{room.colors,room.mask,font,prologue::smallFont,9};
    auto verify=[&](int tick,int duration,const isla::Screen& scene){
        if(trace)std::cout<<tick<<' '<<duration;
        int count=0;
        for(int i=0;i<320*144;++i)if(auto p=words.pixels[i];p!=254){
            if(p>255||scene.pixels[i]!=scene.palette[p])return false;
            if(trace)std::cout<<' '<<i<<' '<<p;
            ++count;
        }
        if(trace)std::cout<<'\n';
        return count>0;
    };
    Voyage seq;
    seq.scene.phase=Voyage::Phase::Deck;
    seq.change(Voyage::Phase::Crossing);
    audio::Effects effects;
    int tick=0,end=0,previous=0;
    while(seq.onDeck()&&tick<4000){
        ++tick;
        seq.step(effects);
        if(seq.pages.empty())continue;
        auto& page=seq.pages.current();
        if(page.duration!=page.initial)continue;
        int batch=seq.deckLine;
        CHECK(tick==end+(previous==batch?0:batch==1?9:batch==6?60:batch==10?36:batch==13?3:0));
        previous=batch;
        end=tick+page.initial;
        auto who=seq.voice;
        int ink=who==Voyage::Speaker::Otis?14:who==Voyage::Speaker::Carla?10:
                who==Voyage::Speaker::Meathook?12:15;
        words.pixels.fill(254);
        words.actorSpeech(page.text,seq.speakerActor(who).pos,ink);
        seq.draw(frame);
        CHECK(verify(tick,page.initial,frame));
    }
    CHECK(seq.mode==Voyage::Mode::EnterCabin&&previous==13&&tick==end+33);
    if(trace)std::cout<<tick<<" 0\n";
    // LS 200 permite adelantar la discusión, pero converge en 03A7.
    Voyage fast;
    fast.scene.phase=Voyage::Phase::Deck;
    fast.change(Voyage::Phase::Crossing);
    for(int t=0;t<12;++t)fast.step(effects);
    fast.skip(effects);
    for(int t=0;t<4;++t)fast.step(effects);
    CHECK(!fast.pages.empty()&&fast.pages.current().text==lines.at("wow").front());
    for(int t=0;t<75;++t)fast.step(effects);
    CHECK(fast.mode==Voyage::Mode::EnterCabin);
    PassageScene scene;
    Supplies stock;
    Actor hero{guybrush,{197,136},Front,{}};
    scene.enter(PassageScene::Sleeping);
    for(auto key:{"sleep1","sleep2","sleep3","sleep4","sleep5"}){
        scene.say(key);
        auto& page=scene.text.current();
        words.pixels.fill(254);
        words.fixedSpeech(page.text,162,105,15);
        scene.draw(frame,hero,stock);
        CHECK(verify(0,page.initial,frame));
    }
    auto visit=debug::create(debug::destinations[debug::Galley]);
    CHECK(visit);
    auto& g=*visit;
    g.draw();g.key('q');
    auto act=[&](char verb,int x,int y){
        g.draw();g.key(verb);g.click({x,y});
        for(int i=0;i<150;++i)g.step();
    };
    act('o',59,64);
    act('p',78,75);
    act('p',96,99);
    CHECK((g.hero.pos==isla::Point{98,130}));
    g.draw();g.key('o');g.key('5');
    CHECK(g.supplies.chewing==84);
    for(tick=1;tick<=84;++tick){
        g.step();
        CHECK(g.supplies.prize==(tick==84));
        CHECK(g.supplies.crunchVisible()==(tick>=6&&tick<66));
        if(tick%6==0&&g.supplies.crunchVisible()){
            words.pixels.fill(254);
            const auto pos=g.supplies.crunchAt;
            words.fixedSpeech(lines.at("crunch").front(),pos.x,pos.y,15);
            g.draw();
            CHECK(verify(tick,6,g.screen));
        }
    }
    CHECK(!g.talk.pages.empty()&&g.talk.pages.current().text==lines.at("found").front());
    for(int i=0;i<5&&!g.talk.pages.empty();++i)g.click({90,38});
    auto copy=loadGame(saveGame(g));
    CHECK(copy&&copy->supplies.prize&&copy->training.record.scriptRandom==g.training.record.scriptRandom);
    Supplies shelf;
    shelf.eat();
    CHECK(shelf.chewing==87);
    // Impresiones sobre actores en la cocina, al avistar tierra y durante
    // el giro de la cámara hacia la tripulación.
    scene.reduceFlashes=true;
    for(auto stage:{PassageScene::Vapour,PassageScene::Dizzy,PassageScene::Awake,PassageScene::Land}){
        hero.pos=stage==PassageScene::Land?isla::Point{326,121}:
                 stage==PassageScene::Vapour?isla::Point{197,126}:isla::Point{197,136};
        frame.camera=words.camera=stage==PassageScene::Land?192:0;
        if(stage==PassageScene::Vapour)scene.start(hero);
        else scene.enter(stage);
        while(!scene.text.empty()){
            const auto& page=scene.text.current();
            words.pixels.fill(254);
            words.actorSpeech(page.text,hero.pos,15);
            scene.draw(frame,hero,stock);
            CHECK(verify(0,page.initial,frame));
            scene.text.advance();
        }
    }
    auto arrival=debug::create(debug::destinations[debug::Land]);
    CHECK(arrival);
    auto& d=*arrival;
    d.draw();d.click({218-d.screen.camera,118},true);
    for(int t=0;t<200&&!d.mutiny.staging();++t)d.step();
    int replies=0;
    for(int t=0;t<800&&d.mutiny.staging();++t){
        auto& pages=d.talk.pages;
        if(!pages.empty()&&pages.current().duration==pages.current().initial){
            const auto& page=pages.current();
            words.pixels.fill(254);words.camera=d.screen.camera;
            words.actorSpeech(page.text,page.pose==8?Mutiny::feet(8):d.hero.pos,page.pose==8?12:15);
            d.draw();
            CHECK(verify(0,page.initial,d.screen));
            ++replies;
        }
        d.step();
    }
    CHECK(replies==4&&!d.mutiny.staging());
    return 0;
}
static int checkArrival(bool trace=false){
    auto visit=debug::create(debug::destinations[debug::Land]);
    CHECK(visit);
    auto& g=*visit;
    auto& crew=g.mutiny;
    auto& pages=g.talk.pages;
    g.draw();
    g.click({218-g.screen.camera,118},true);
    for(int i=0;i<200&&!crew.staging();++i)g.step();
    CHECK(crew.scene==Mutiny::Greeting&&(g.hero.pos==isla::Point{114,125}));
    CHECK(!pages.empty()&&pages.current().text==lines.at("crewHey").front());
    g.click({90,38});
    for(int t=0;t<252;++t){
        if(t==213){g.click({90,38});g.click({90,38});}
        g.step();
        CHECK(crew.staging()&&saveGame(g).empty()&&!(crew.flags&Mutiny::Arrival));
        if(t==48){
            CHECK(crew.scene==Mutiny::Announcement&&g.screen.camera==104);
            CHECK(!pages.empty()&&pages.current().text==lines.at("crewHere").front());
            g.click({90,38});
        }
        if(t==189){
            CHECK(crew.scene==Mutiny::Chair&&pages.remainingPages()==2);
            CHECK(pages.current().text==lines.at("crewChair").front()&&pages.current().pose==8);
        }
        if(t%3)continue;
        g.draw();
        if(!trace)continue;
        std::cout<<t<<" "<<g.screen.camera;
        auto cells=[&](int actor,const isla::Costume& clothes){
            auto frames=isla::Actor{clothes,{},isla::Front}.sampleLayers(
                clothes,0,false,crew.pose(actor),0,{},true,isla::Actor::OverlayTime::script(crew.elapsed));
            for(int i=3;i<6;++i)std::cout<<" "<<frames[i];
        };
        cells(8,hammock);cells(4,resting);cells(5,sun);std::cout<<"\n";
    }
    g.step();
    CHECK(!crew.staging()&&g.screen.camera==0&&(crew.flags&Mutiny::Arrival));
    auto restored=loadGame(saveGame(g));
    CHECK(restored&&restored->mutiny.flags==crew.flags);
    auto& random=g.training.record.scriptRandom;
    random={};
    int replies=0;
    for(int i=0;i<128;++i){
        auto before=random;
        crew.talk(true,pages,random);
        CHECK(crew.scene==Mutiny::Repeat&&pages.current().text==lines.at("crewNoHelp").front());
        g.step();CHECK(random==before);
        g.click({90,38});g.step();
        CHECK(crew.staging()==!pages.empty()&&!(random==before));
        if(trace)std::cout<<random.first<<" "<<random.second<<" "<<!pages.empty()<<"\n";
        if(pages.empty())continue;
        ++replies;
        CHECK(pages.current().text==lines.at("crewTrue").front()&&pages.current().pose==8);
        CHECK(crew.hidesPanel()&&crew.pose(8)==9);
        g.click({90,38});
        g.step();
        CHECK(!crew.staging());
    }
    CHECK(replies>0&&replies<128);
    return 0;
}
// auditoria_mar.py contrasta el estado que producen los clics con LS 204.
static int checkCrewQuestions(){
    auto visit=debug::create(debug::destinations[debug::Recipe]);
    CHECK(visit);
    auto& g=*visit;
    g.location=Location::Deck;
    g.hero.pos=Mutiny::feet(1);g.screen.camera=0;
    auto& crew=g.mutiny;
    auto& pages=g.talk.pages;
    auto ask=[&]{
        g.draw();g.click({218,118},true);
        for(int i=0;i<200&&!crew.choosing&&!crew.staging();++i)g.step();
        return crew.choosing;
    };
    auto line=[&](const char* key,int actor){
        return !pages.empty()&&pages.current().text==lines.at(key).front()&&pages.current().pose==actor;
    };
    auto original=saveGame(g);
    CHECK(!original.empty()&&original.find('~')==original.npos);
    CHECK(ask());
    auto clock=crew.restTick;
    g.click({319,161}); // Fuera del rótulo, a la misma altura.
    CHECK(crew.choosing&&pages.empty());
    g.click({4,161});
    CHECK(line("crewMap",0));
    for(int t=0;t<534;++t){
        CHECK(crew.hidesPanel()&&saveGame(g).empty()&&crew.restTick==clock);
        CHECK(bool(crew.flags&Mutiny::Map)==(t>=105));
        if(t==99||t==104||t==296||t==428||t==510)CHECK(pages.empty());
        if(t==108)CHECK(crew.pose(8)==11);
        if(t==144)CHECK(crew.pose(8)==10);
        if(t==192)CHECK(crew.pose(4)==11&&crew.pose(5)==11);
        if(t==297)CHECK(line("crewSo",8));
        if(t==429)CHECK(line("crewSoToo",4));
        if(t==468)CHECK(!pages.empty()&&pages.current().text==lines.at("crewSoToo")[1]);
        g.step();
    }
    CHECK(!crew.staging()&&pages.empty()&&crew.restTick==clock);
    auto saved=loadGame(saveGame(g));
    CHECK(saved&&saved->mutiny.flags==crew.flags&&saved->mutiny.restTick==clock);
    // Las partidas antiguas permitían quemar el papel 91. Siguen dando
    // acceso a la receta sin ofrecer el papel en cubierta.
    auto old=loadGame(original);
    CHECK(old&&old->mutiny.restState()==0);
    old->supplies.burnt=Supplies::burnBit(91);
    old->supplies.flame=true;
    old->draw();old->click({218,118},true);
    for(int i=0;i<100&&!old->mutiny.choosing;++i)old->step();
    CHECK(old->mutiny.choosing);
    old->key('3');
    CHECK(!old->talk.pages.empty()&&old->talk.pages.current().text==lines.at("crewMutiny").front());
    // SC 18 deja avanzar LS 251, que arrancó con la marca F.
    g.supplies.holdRope=g.supplies.fuse=g.supplies.loaded=true;
    g.supplies.cuts=1;g.stew.portion=false;
    g.supplies.burning=1;
    CHECK(ask()&&g.supplies.burning);
    clock=crew.restTick;
    int remaining=CannonTiming::timeout+1-g.supplies.burning;
    for(int i=0;i<remaining;++i)g.step();
    CHECK(crew.choosing&&crew.restTick==clock);
    CHECK(!g.supplies.burning&&!g.supplies.loaded&&g.supplies.blast);
    g.click({80,60});
    CHECK(line("crewBack",0));
    for(int t=0;t<102;++t)g.step();
    CHECK(!crew.staging()&&pages.empty());
    return 0;
}
static int checkChestMotion(bool trace=false){
    auto visit=debug::create(debug::destinations[debug::Key]);
    CHECK(visit);
    auto& g=*visit;
    auto& stock=g.supplies;
    stock.cupboard=true;
    g.draw();g.key('p');g.click({287,110});
    for(int i=0;i<130&&!stock.carryingBox;++i)g.step();
    CHECK(stock.carryingBox);
    for(int t=0;t<110&&stock.carryingBox;++t){
        CHECK(stock.carryTick==t&&!stock.moved&&saveGame(g).empty());
        if(t%3==0){
            g.draw();
            auto layers=g.hero.sampleLayers(carrying,0,false,stock.carryPose(),0,{},true,stock.carryAge());
            if(trace)std::cout<<t<<" "<<g.hero.pos.x<<" "<<g.hero.pos.y<<" "<<int(g.hero.facing)<<" "<<layers[0]<<"\n";
            CHECK(layers[0]>=0);
            if(t<12){
                CHECK((g.hero.pos==isla::Point{268,130}&&g.hero.facing==isla::Right));
                CHECK(layers[0]==(t<6?14:0));
                auto tile=t<6?departure::cabin::img86:departure::cabin::img87;
                int top=t<6?80:96;
                for(int y=104;y<120;++y)for(int x=290;x<296;++x){
                    const int color=tile.pixels[(y-top)*tile.width+x-280];
                    CHECK(g.screen.pixels[y*320+x]==departure::cabin::palette[color]);
                }
            }
        }
        g.step();
    }
    CHECK(stock.carryTick==84&&stock.moved&&!stock.carryingBox);
    CHECK((g.hero.pos==isla::Point{156,123}&&g.hero.facing==isla::Front));
    CHECK(!g.talk.pages.empty()&&g.talk.pages.current().text==lines.at("jewels").front());
    return 0;
}
// OC 83. Cronometrar desde la primera impresión, con avance natural, clic y Escape.
static int checkChestPickup(bool trace=false){
    for(int manual:{0,1,2}){
        auto visit=debug::create(debug::destinations[debug::Key]);
        CHECK(visit&&visit->location==Location::Cabin);
        auto& g=*visit;
        auto& stock=g.supplies;
        stock.cupboard=stock.moved=stock.open=true;
        g.cargoList=true;
        for(int i=0;i<50;++i)g.key('a');
        int original=g.cargoScroll;
        g.draw();g.key('l');g.click({150,121});
        for(int i=0;i<150&&!stock.paper;++i)g.step();
        CHECK((g.hero.pos==isla::Point{156,123}&&g.hero.facing==isla::Front));
        CHECK(stock.paper&&!stock.hasCinnamon()&&g.cabin.page==3);
        auto& pages=g.talk.pages;
        CHECK(!pages.empty()&&pages.current().text==lines.at("paper").front());
        if(manual==1)g.click({80,45});
        if(manual==2)g.skip();
        int clear=manual?0:72,gesture=clear+3,second=gesture+12;
        for(int t=0;t<=second+66;++t){
            if(t)g.step();
            if(t==gesture){
                g.key('q');g.click({14,130});g.skip();
                CHECK(g.hero.path.empty()&&!g.pending);
            }
            bool both=t>=second;
            auto entries=g.inventorySlots();
            CHECK(entries.size()==6&&g.cargoScroll==original+1+int(both));
            CHECK(entries[5-int(both)].id==91&&(!both||entries.back().id==904));
            CHECK(stock.hasCinnamon()==both&&stock.busy()==!both);
            CHECK(g.hero.pose==(t>=gesture&&!both?11:0));
            int left=t<clear?clear-t:both?second+66-t:0;
            CHECK(pages.empty()==!left);
            if(left){
                CHECK(pages.current().text==lines.at(both?"cinnamon":"paper").front());
                CHECK(pages.current().duration==left);
            }
            if(t<second+66)CHECK(saveGame(g).empty());
            if(trace&&!manual&&t%3==0)
                std::cout<<t<<' '<<entries.back().id<<' '<<(g.hero.pose?g.hero.pose:3)<<' '<<left<<'\n';
        }
        auto saved=saveGame(g);
        CHECK(saved.ends_with(" @CARGO "+std::to_string(g.cargoScroll)+" 2 91 904\n"));
        auto restored=loadGame(saved);
        CHECK(restored&&restored->supplies.hasCinnamon()&&saveGame(*restored)==saved);
        restored->key('l');restored->click({150,121});restored->step();
        CHECK(!restored->talk.pages.empty()&&restored->talk.pages.current().text==lines.at("noLoot").front());
        restored->skip();
        // SC 156 también avanza un paso en la partida que se dejó en reposo.
        g.step();
        CHECK(saveGame(*restored)==saveGame(g)&&!saveGame(g).empty());
    }
    return 0;
}
// LF 7, LS 200. Las órdenes se envían después de observar cada ciclo.
static int checkCabinEntry(bool trace=false){
    for(auto mode:{"natural","tecla","andar","andar_hablando","abrir","salir","escape"}){
        std::string_view action=mode;
        auto game=debug::create(debug::destinations[debug::Boarding]);
        CHECK(game);
        auto& g=*game;
        g.voyage.scene.phase=Voyage::Phase::Deck;
        g.voyage.change(Voyage::Phase::Crossing);
        for(int t=0;t<2000&&g.location!=Location::Cabin;++t)g.step();
        CHECK(g.location==Location::Cabin);
        const auto& h=g.hero;
        for(int cycle=0;cycle<50;++cycle){
            g.draw();
            const auto& words=g.talk.pages;
            const bool spoken=!words.empty();
            const bool look=g.actions.selected==Verb::Look;
            if(trace)std::cout<<mode<<' '<<cycle<<' '<<int(g.location)<<' '<<h.pos.x<<' '
                              <<h.pos.y<<' '<<int(h.facing)<<' '<<spoken<<' '<<look<<' '
                              <<g.cabin.drawer<<' '<<!g.cabin.locked()<<'\n';
            if(spoken)CHECK(!words.blocksInput()&&words.current().text==lines.at("lost").front());
            if(!cycle)CHECK(g.cabin.locked());
            if(cycle<2)CHECK((h.pos==Point{32,134})&&h.facing==Back);
            if(cycle==2)CHECK((h.pos==Point{35,132}));
            if(cycle==6)CHECK((h.pos==Point{59,132})&&h.facing==Right);
            if(action=="salir"){
                if(cycle>=16)CHECK(g.location==Location::Deck&&(h.pos==Point{111,79}));
                CHECK(!spoken);
            }else{
                int start=action=="andar"?25:action=="abrir"?23:19;
                CHECK(spoken==(cycle>=start&&cycle<start+18));
                CHECK(look==(action=="tecla"&&cycle>=6));
                if(action=="abrir"){
                    CHECK(g.cabin.drawer==(cycle>=23));
                    if(cycle>=19&&cycle<=22)CHECK(h.pose==10&&g.cabin.locked());
                    if(cycle>=24)CHECK((h.pos==Point{118,120})&&h.facing==Front);
                }else if(action=="andar"||action=="andar_hablando"){
                    if(cycle>=29)CHECK((h.pos==Point{205,130})&&h.facing==(action=="andar"?Front:Right));
                }else if(cycle>=19)CHECK((h.pos==Point{160,140})&&h.facing==Front);
            }
            if(cycle==5){
                if(action=="tecla")g.key('l');
                if(action=="abrir")g.key('o');
            }
            if(cycle==8){
                if(action=="andar")g.click({205,115});
                if(action=="abrir")g.click({118,104});
                if(action=="salir")g.click({14,130});
                if(action=="escape")g.skip();
            }
            if(cycle==23){
                if(action=="andar_hablando")g.click({205,115});
                if(action=="escape")g.skip();
            }
            for(int t=0;t<isla::ScriptClock::cycles(1);++t)g.step();
        }
        CHECK(!g.cabin.arrival&&!g.cabin.redirected&&!g.cabin.locked()&&!g.pending);
    }
    return 0;
}
static int checkCabinLoot(){
    auto visit=debug::create(debug::destinations[debug::Key]);
    CHECK(visit&&visit->location==Location::Cabin);
    auto& stock=visit->supplies;
    stock.cupboard=stock.moved=stock.open=true;
    auto corner=[](Coast& g,bool taken){
        const auto& room=departure::cabin::scene;
        g.draw();
        if(g.location!=Location::Cabin||g.supplies.paper!=taken)return false;
        for(int y=7;y<=16;++y)for(int x=7;x<=16;++x){
            int i=y*320+x;
            bool inside=x>=8&&x<16&&y>=8&&y<16;
            int index=inside&&taken?69:room.background.pixels[i];
            if(g.screen.pixels[i]!=room.colors[index])return false;
            if(inside&&g.supplies.hit(room,{x,y},g.cabin.pen,g.cabin.ink))return false;
        }
        return true;
    };
    auto act=[](Coast& g,char verb,int x,int y){
        g.draw();g.key(verb);g.click({x-g.screen.camera,y});
        for(int i=0;i<150;++i)g.step();
        for(int i=0;i<12&&!g.talk.pages.empty();++i)g.click({90,38});
    };
    CHECK(corner(*visit,false));
    auto copy=loadGame(saveGame(*visit));
    CHECK(copy&&corner(*copy,false));
    act(*copy,'l',150,121);
    CHECK(corner(*copy,true));
    copy=loadGame(saveGame(*copy));
    CHECK(copy&&corner(*copy,true));
    act(*copy,'c',150,121);
    CHECK(!copy->supplies.open&&corner(*copy,true));
    act(*copy,'w',14,130);
    CHECK(copy->location==Location::Deck);
    copy=loadGame(saveGame(*copy));
    CHECK(copy&&copy->location==Location::Deck&&copy->supplies.paper);
    act(*copy,'w',109,60);
    CHECK(corner(*copy,true));
    return 0;
}
// Fondo y dos planos sin actores, cursor ni texto, para camarote_vga.py.
static void traceCabin(){
    isla::Color indices[256];
    for(int i=0;i<256;++i)indices[i]=i;
    const auto& room=departure::cabin::scene;
    isla::Screen surface{indices,room.mask,font,prologue::smallFont,9};
    Supplies stock;
    stock.pantry=stock.cereal=stock.prize=stock.identified=true;
    stock.cupboard=stock.moved=stock.open=true;
    for(int count:{0,1,2}){
        stock.paper=count>0;
        stock.chestDelay=count==1?stock.chestGesture:0;
        surface.background(room.background,0);
        stock.draw(surface,Location::Cabin,0);
        for(int i=0;i<320*144;++i)std::cout<<surface.pixels[i]<<' ';
        std::cout<<'\n';
        for(int depth:{1,2}){
            auto mask=surface.plane(depth);
            for(int i=0;i<320*144;i+=8){
                int bits=0;
                for(int k=0;k<8;++k)bits=2*bits+(mask[i+k]!=0);
                std::cout<<bits<<' ';
            }
            std::cout<<'\n';
        }
    }
}
static int checkCargo(){
    auto visit=debug::create(debug::destinations[debug::Recipe]);
    CHECK(visit&&visit->location==Location::Galley);
    auto& g=*visit;
    g.draw();
    CHECK(!g.cargoList);
    g.key('a');
    CHECK(g.cargoList&&g.cargoScroll==1);
    g.click({153,157});
    CHECK(g.cargoScroll==0);
    g.click({20,193});
    CHECK(g.cargoList&&!g.cargoScroll);
    g.key('q');
    CHECK(g.cargoList&&g.cargoScroll==0);
    const auto first=g.inventorySlots();
    CHECK(first.size()==6);
    for(int i=0;i<6;++i){
        CHECK(first[i].origin.x==176&&first[i].origin.y==152+8*i);
        CHECK(first[i].contains({176,159+8*i})&&!first[i].contains({176,160+8*i}));
        CHECK(first[i].id>0&&!first[i].name.empty());
    }
    g.key('1');
    CHECK(g.actions.selected==isla::Verb::Walk&&g.food.selected<=0&&g.talk.pages.empty());
    g.click({153,180});
    CHECK(g.cargoScroll==1);
    const auto second=g.inventorySlots();
    CHECK(second.size()==6);
    for(int i=0;i<5;++i)CHECK(second[i].id==first[i+1].id);
    g.click({153,157});
    g.click({153,157});
    CHECK(g.cargoScroll==0);
    g.click({20,193});
    CHECK(g.cargoList&&!g.cargoScroll);
    g.click({20,193});
    CHECK(g.cargoList);
    int cereal=-1;
    for(int i=0;i<40;++i){
        auto rows=g.inventorySlots();
        CHECK(rows.size()==6);
        for(int j=0;j<6;++j)if(rows[j].id==182)cereal=g.cargoScroll+j;
        int before=g.cargoScroll;
        g.key('a');
        if(g.cargoScroll==before)break;
        CHECK(g.cargoScroll==before+1);
    }
    const int limit=g.cargoScroll;
    CHECK(cereal>=5&&cereal<limit);
    g.key('a');g.click({153,180});
    CHECK(g.cargoScroll==limit);
    for(int i=0;i<=limit;++i)g.key('q');
    CHECK(g.cargoScroll==0);
    // El mismo ingrediente ocupa sucesivamente las filas 6 a 1.
    for(int i=0;i<cereal-5;++i)g.key('a');
    for(int row=5;row>=0;--row){
        CHECK(g.inventorySlots().at(row).id==182);
        g.key('u');
        g.key(char('1'+row));
        CHECK(g.food.selected==182&&g.actions.selected==isla::Verb::Use);
        if(row)g.key('a');
        CHECK(g.food.selected==182);
    }
    g.click({153,180});
    CHECK(g.cargoScroll==cereal+1&&g.food.selected==182);
    CHECK(g.commandTitle().starts_with(U"Usar cereal con"));
    g.click({196-g.screen.camera,94});
    for(int t=0;t<200&&!g.stew.added[Stew::Cereal];++t)g.step();
    CHECK(g.stew.added[Stew::Cereal]&&g.stew.added.count()==1);
    return 0;
}
static int checkCargoSave(){
    auto visit=debug::create(debug::destinations[debug::Cabin]);
    CHECK(visit&&visit->location==Location::Cabin);
    auto& g=*visit;
    CHECK(!g.cabin.pen&&!g.cabin.ink&&!g.cabin.book);
    CHECK(saveGame(g).find(" @CARGO ")==std::string::npos);
    g.key('q');
    CHECK(g.cargoList&&g.cargoScroll==0);
    auto act=[&](char verb,int x,int y){
        g.draw();
        g.key(verb);
        g.click({x-g.screen.camera,y});
        for(int i=0;i<120&&(g.pending||!g.hero.path.empty());++i)g.step();
        for(int i=0;i<12&&!g.talk.pages.empty();++i)g.click({90,38});
    };
    auto bottom=[](Coast& scene){
        for(int i=0;i<32;++i){
            int before=scene.cargoScroll;
            scene.key('a');
            if(before==scene.cargoScroll)break;
        }
        return scene.inventorySlots();
    };
    CHECK(bottom(g).size()==6);
    const int start=g.cargoScroll;
    CHECK(start>0);
    for(int i=0;i<start;++i)g.key('q');
    CHECK(g.cargoScroll==0);
    act('p',157,74);
    CHECK(g.cabin.pen&&!g.cabin.ink&&g.cargoList);
    auto rows=g.inventorySlots();
    CHECK(g.cargoScroll==start+1&&rows.size()==6&&rows[5].id==81);
    act('p',149,86);
    CHECK(g.cabin.ink&&g.cargoList);
    rows=g.inventorySlots();
    CHECK(g.cargoScroll==start+2&&rows.size()==6&&rows[4].id==81&&rows[5].id==88);
    act('o',118,104);
    CHECK(g.cabin.drawer&&!g.cabin.book);
    act('l',118,104);
    CHECK(g.cabin.book&&!g.cabin.bookmark&&g.cargoList);
    auto ordered=[](const auto& slots){
        return slots.size()==6&&slots[3].id==81&&slots[4].id==88&&slots[5].id==80;
    };
    CHECK(ordered(g.inventorySlots())&&g.cargoScroll==start+3);
    const auto saved=saveGame(g);
    CHECK(saved.starts_with("ISLA 23 "));
    CHECK(saved.ends_with(" @CARGO "+std::to_string(g.cargoScroll)+" 3 81 88 80\n"));
    auto copy=loadGame(saved);
    CHECK(copy&&copy->cargoList&&copy->cargoScroll==g.cargoScroll&&ordered(copy->inventorySlots()));
    copy->click({20,193});
    CHECK(copy->cargoList&&copy->cargoScroll==g.cargoScroll);
    // Conservar la lectura de los guardados por páginas.
    copy->cargoList=false;
    auto paged=saveGame(*copy);
    CHECK(paged.ends_with(" @CARGO -1 3 81 88 80\n"));
    copy=loadGame(paged);
    CHECK(copy&&!copy->cargoList);
    copy->key('q');
    CHECK(copy->cargoList&&copy->cargoScroll==0);
    CHECK(ordered(bottom(*copy))&&copy->cargoScroll==g.cargoScroll);
    auto prefix=saved.substr(0,saved.rfind(" @CARGO "));
    auto legacy=loadGame(prefix+"\n");
    CHECK(legacy&&!legacy->cargoList&&legacy->cabin.book&&legacy->cabin.pen&&legacy->cabin.ink);
    for(auto invalid:{"0 3 81 88 81","0 3 81 88 9999","-2 3 81 88 80","0 3 81 88"})
        CHECK(!loadGame(prefix+" @CARGO "+invalid+"\n"));
    CHECK(!loadGame(prefix+" @CARGO "+std::to_string(g.cargoScroll+1)+" 3 81 88 80\n"));
    return 0;
}
static int checkLandedBag(){
    auto visit=debug::create(debug::destinations[debug::Land]);
    CHECK(visit&&visit->location==Location::Deck&&visit->stew.seen);
    auto& g=*visit;
    auto& s=g.supplies;
    s.holdRope=s.fuse=s.loaded=s.flame=true;
    s.cuts=1;
    s.burnt=Supplies::burnBit(91);
    // Recorrer la lista desde arriba y dejar a la vista las seis últimas filas.
    auto scan=[](Coast& scene){
        auto& offset=scene.onIsland()?scene.islandScroll:scene.cargoScroll;
        std::vector<int> ids;
        for(int i=0;i<48&&offset;++i)scene.key('q');
        if(offset)return ids;
        for(auto& row:scene.inventorySlots())ids.push_back(row.id);
        for(int i=0;i<48;++i){
            int previous=offset;
            scene.key('a');
            if(offset==previous)break;
            auto rows=scene.inventorySlots();
            if(rows.size()!=6||offset!=previous+1)return std::vector<int>{};
            ids.push_back(rows.back().id);
        }
        return ids;
    };
    g.key('q');
    CHECK(g.cargoList);
    auto aboard=scan(g);
    CHECK(aboard.size()>6&&int(aboard.size())==g.cargoScroll+6);
    const int oldOffset=g.cargoScroll;
    auto bottom=g.inventorySlots();
    auto pan=std::find_if(bottom.begin(),bottom.end(),[](auto& row){return row.id==183;});
    CHECK(pan!=bottom.end());
    g.key('u');
    g.click(pan->origin);
    CHECK(s.burning&&s.launch);
    for(int t=0;t<300&&g.location==Location::Deck;++t)g.step();
    CHECK(g.location==Location::Beach&&g.landing.stage==Landing::Flight);
    for(int t=0;t<4000&&g.landing.stage!=Landing::Buried;++t)g.step();
    CHECK(g.landing.stage==Landing::Buried);
    g.click({160,100});
    for(int t=0;t<60;++t){
        CHECK(g.landing.stage==Landing::Rise);
        g.step();
    }
    CHECK(!g.landing.busy()&&g.islandList);
    const int offset=g.islandScroll;
    CHECK(offset>0&&offset<oldOffset);
    auto beach=scan(g);
    CHECK(int(beach.size())==offset+6&&g.islandScroll==offset);
    // SC 104 retira la carga del viaje sin reordenar lo que se conserva.
    std::vector<int> kept;
    for(int id:aboard)if(std::find(beach.begin(),beach.end(),id)!=beach.end())kept.push_back(id);
    CHECK(kept==beach);
    for(int id:{859,860,861,80,800,683,721,892,940,409,88})
        CHECK(std::find(beach.begin(),beach.end(),id)!=beach.end());
    bool shirt=g.excavation.complete&&!g.stew.discarded(729)&&!(s.burnt&Supplies::burnBit(729));
    CHECK((std::find(beach.begin(),beach.end(),729)!=beach.end())==shirt);
    for(int id:{183,95,951})
        CHECK(std::find(beach.begin(),beach.end(),id)==beach.end());
    auto saved=saveGame(g);
    CHECK(saved.find(" @LANDEDBAG")!=std::string::npos);
    auto restored=loadGame(saved);
    CHECK(restored&&restored->islandList&&restored->islandScroll==offset);
    CHECK(scan(*restored)==beach);
    CHECK(restored->restoreTownOrder({409,940,721,683,800}));
    const std::vector<int> sequence{409,940,721,683,800,859,860,861};
    auto inherited=scan(*restored);
    CHECK(std::search(inherited.begin(),inherited.end(),sequence.begin(),sequence.end())!=inherited.end());
    auto loaded=loadGame(saveGame(*restored));
    CHECK(loaded&&scan(*loaded)==inherited);
    auto visitWithoutBook=loadGame(saved);
    CHECK(visitWithoutBook);
    visitWithoutBook->stew.discardedItems|=Stew::discardBit(80)|Stew::discardBit(940);
    visitWithoutBook->islandScroll=0;
    auto afterPot=loadGame(saveGame(*visitWithoutBook));
    CHECK(afterPot);
    auto reduced=scan(*afterPot);
    CHECK(reduced.size()+2==beach.size());
    for(int id:{80,940})CHECK(std::find(reduced.begin(),reduced.end(),id)==reduced.end());
    return 0;
}
static int checkHermanMints(){
    auto visit=debug::create(debug::destinations[debug::PickerStart]);
    CHECK(visit&&visit->location==Location::Hut);
    CHECK(visit->shop.mintBought||visit->stew.added[Stew::Mint]);
    auto walk=[&](Point point){
        visit->draw();
        visit->click(point);
        for(int i=0;i<120;++i)visit->step();
    };
    visit->key('p');
    walk({130,105});
    CHECK(visit->landing.atlas.tribe.picker);
    walk({230,110});
    CHECK(visit->location==Location::Village);
    walk({307,136});
    walk({310,135});
    auto findRow=[&](int id){
        for(int i=0;i<48&&visit->islandScroll;++i)visit->key('q');
        for(int i=0;i<48;++i){
            for(auto& row:visit->inventorySlots())if(row.id==id)return row.origin;
            auto offset=visit->islandScroll;
            visit->key('a');
            if(offset==visit->islandScroll)break;
        }
        return Point{};
    };
    auto give=[&](int id){
        auto row=findRow(id);
        if(row.x!=176)return false;
        visit->key('g');
        visit->click(row);
        if(visit->landing.selectedItem!=id)return false;
        visit->draw();
        visit->click({520-visit->screen.camera,115});
        return true;
    };
    visit->key('q');
    CHECK(visit->islandList&&!visit->landing.mintsGiven);
    CHECK(give(409));
    for(int i=0;i<180&&!visit->landing.mintTicks;++i)visit->step();
    for(int remaining=6;remaining>0;--remaining){
        CHECK(visit->landing.mintTicks==remaining&&!visit->landing.mintsGiven);
        CHECK(visit->hero.pose==10&&saveGame(*visit).empty());
        visit->step();
    }
    CHECK(!visit->landing.mintTicks&&visit->landing.mintsGiven);
    for(auto& row:visit->inventorySlots())CHECK(row.id!=409);
    for(auto& line:departure::lines.at("hermanMints")){
        auto& text=visit->landing.text;
        CHECK(!text.empty()&&text.current().text==line);
        visit->click({90,38});
    }
    visit->step();
    CHECK(visit->landing.text.empty()&&findRow(409).x==0);
    visit=loadGame(saveGame(*visit));
    CHECK(visit&&visit->islandList&&visit->landing.mintsGiven&&findRow(409).x==0);
    CHECK(visit->landing.atlas.tribe.herman());
    CHECK(give(321));
    for(int i=0;i<1800&&!visit->landing.atlas.tribe.key;++i)visit->step();
    CHECK(visit->landing.atlas.tribe.key&&!visit->landing.atlas.tribe.picker);
    return 0;
}
static int checkPotPetal(){
    for(bool potFirst:{false,true}){
        auto ship=debug::create(debug::destinations[debug::Recipe]);
        CHECK(ship&&ship->location==Location::Galley&&ship->supplies.paper);
        ship->forest.petal=true;
        const auto ingredients=ship->stew.added;
        for(int i=0;i<6&&ship->cabin.page!=2;++i)ship->click({85,193});
        CHECK(ship->cabin.page==2);
        ship->draw();
        const Point pot{196-ship->screen.camera,94},petal{170,174};
        ship->key('u');
        ship->click(potFirst?pot:petal);
        CHECK(ship->food.selected==(potFirst?176:670));
        ship->click(potFirst?petal:pot);
        CHECK(ship->pending&&ship->pending->id==176&&ship->food.usingItem==670);
        for(int i=0;i<200&&(ship->pending||!ship->hero.path.empty());++i)ship->step();
        CHECK(!ship->pending&&ship->hero.path.empty());
        CHECK(ship->talk.pages.empty()==potFirst);
        CHECK(ship->stew.discarded(670)==potFirst&&ship->stew.added==ingredients);
        ship->talk.pages.clear();
        ship=loadGame(saveGame(*ship));
        CHECK(ship&&ship->stew.discarded(670)==potFirst&&ship->stew.added==ingredients);
        ship->key('q');
        bool found=false;
        for(int i=0;i<40;++i){
            for(const auto& item:ship->inventorySlots())if(item.id==670)found=true;
            int previous=ship->cargoScroll;
            ship->key('a');
            if(ship->cargoScroll==previous)break;
        }
        CHECK(found==!potFirst);
    }
    return 0;
}
static int checkPotObjects(){
    auto ship=debug::create(debug::destinations[debug::Recipe]);
    CHECK(ship&&ship->location==Location::Galley&&ship->supplies.paper);
    struct Cargo {int id,page,row;};
    auto put=[&](Cargo item){
        auto& g=*ship;
        g.cargoList=false; // Ejercitar las coordenadas del formato anterior.
        for(int i=0;i<6&&g.cabin.page!=item.page;++i)g.click({85,193});
        g.draw();
        g.key('u');g.click({196-g.screen.camera,94});
        if(g.food.selected!=176)return false;
        g.click({170,157+9*item.row});
        if(!g.pending||g.pending->id!=176||g.food.usingItem!=item.id)return false;
        for(int i=0;i<200&&(g.pending||!g.hero.path.empty());++i)g.step();
        return !g.pending&&g.hero.path.empty();
    };
    unsigned discarded=0;
    for(auto item:std::array<Cargo,6>{{{80,0,3},{81,1,0},{91,3,2},{92,0,4},{175,3,1},{940,2,3}}}){
        CHECK(put(item));
        discarded|=Stew::discardBit(item.id);
        CHECK(!ship->supplies.flame&&ship->stew.discardedItems==discarded);
        CHECK(ship->stew.added.none()&&ship->talk.pages.empty());
        ship=loadGame(saveGame(*ship));
        CHECK(ship&&ship->stew.discardedItems==discarded);
        ship->key('q');
        for(int i=0;i<40;++i){
            for(const auto& row:ship->inventorySlots())CHECK(!ship->stew.discarded(row.id));
            int previous=ship->cargoScroll;
            ship->key('a');
            if(ship->cargoScroll==previous)break;
        }
    }
    // OC 83 dejó activo Bit 531 aunque ya no haya papel en la bolsa.
    CHECK(put({88,1,1})&&ship->stew.added[Stew::Ink]);
    CHECK(!ship->talk.pages.empty()&&ship->talk.pages.current().text==lines.at("drop").front());
    ship->key('l');
    CHECK(ship->actions.selected==isla::Verb::Look&&!ship->talk.pages.empty());
    return 0;
}
static int checkForwarding(){
    auto visit=debug::create(debug::destinations[debug::Hold]);
    CHECK(visit&&visit->location==Location::Hold);
    auto& hold=*visit;
    auto input=[](Coast& g,char key,Point p){
        if(key)g.key(key);
        g.click(p);
        for(int i=0;i<240&&(g.pending||!g.hero.path.empty());++i)g.step();
        return !g.pending&&g.hero.path.empty();
    };
    auto speech=[](isla::Dialogue& pages,const auto& expected){
        for(const auto& line:expected){
            if(pages.empty()||pages.current().text!=line)return false;
            pages.advance();
        }
        return pages.empty();
    };
    struct Sample {Point at;int id;char key;const char* text;};
    // Los dos rectángulos de 8 × 8 existen antes de recoger los objetos,
    // aunque la imagen del objeto esté en el estado cero.
    for(auto sample:std::array<Sample,3>{{
        {{3,18},108,'l',"wineLook"},{{0,16},108,'o',"wineOpen"},{{7,23},108,'c',"wineClose"}}}){
        CHECK(input(hold,sample.key,sample.at));
        CHECK((hold.hero.pos==Point{100,123})&&!hold.supplies.wine);
        CHECK(speech(hold.talk.pages,departure::lines.at(sample.text)));
    }
    CHECK(input(hold,'u',{3,18})&&hold.food.selected==108);
    CHECK(input(hold,0,{104,107})&&!hold.stew.portion&&!hold.supplies.wine);
    CHECK(speech(hold.talk.pages,replies::lines.at("other")));
    // Las trece entradas de la sala 8 en research/respuestas.csv.
    for(auto sample:std::array<Sample,10>{{
        {{104,107},94,'l',"barrels"}, {{150,84},97,'o',"rustLocked"}, {{150,84},97,'l',"rusty"},
        {{275,104},98,'o',"emptyBarrelsOpen"}, {{275,104},98,'l',"emptyBarrelsLook"},
        {{175,109},106,'o',"rustedChestsOpen"}, {{175,109},106,'l',"rustedChestsLook"},
        {{128,68},107,'o',"blackLocked"}, {{128,68},107,'l',"blackChest"},
        {{289,121},96,'l',"oldChest"}}}){
        auto obj=hold.supplies.hit(departure::hold::scene,sample.at,false,false);
        CHECK(obj&&obj->id==sample.id);
        CHECK(input(hold,sample.key,sample.at));
        CHECK(speech(hold.talk.pages,departure::lines.at(sample.text)));
    }
    CHECK(input(hold,'o',{289,121})&&hold.supplies.locker);
    CHECK(input(hold,'l',{289,121})&&hold.supplies.wine);
    CHECK(!hold.supplies.hit(departure::hold::scene,{3,18},false,false));
    CHECK(speech(hold.talk.pages,departure::lines.at("wine")));
    CHECK(input(hold,'l',{289,121})&&speech(hold.talk.pages,departure::lines.at("noWine")));
    CHECK(hold.cabin.page==4);
    for(auto sample:std::array<Sample,3>{{
        {{170,174},108,'o',"wineOpen"},{{170,174},108,'c',"wineClose"},{{170,174},108,'l',"wineLook"}}}){
        auto slots=hold.inventorySlots();
        CHECK(std::any_of(slots.begin(),slots.end(),[&](const auto& row){return row.id==sample.id;}));
        CHECK(input(hold,sample.key,sample.at));
        CHECK(speech(hold.talk.pages,departure::lines.at(sample.text)));
    }
    CHECK(input(hold,'p',{108,107})&&hold.stew.portion);
    hold.talk.pages.clear();
    CHECK(input(hold,'l',{170,183})&&speech(hold.talk.pages,departure::lines.at("powderLook")));
    CHECK(input(hold,'u',{170,174})&&hold.food.selected==108);
    CHECK(input(hold,0,{214,131})&&hold.supplies.holdRope&&hold.supplies.wine);
    CHECK(speech(hold.talk.pages,replies::lines.at("other")));
    auto scene=debug::create(debug::destinations[debug::Recipe]);
    CHECK(scene&&scene->location==Location::Galley);
    auto& pot=*scene;
    CHECK(input(pot,'l',{3,18})&&!pot.supplies.flame);
    CHECK((pot.hero.pos==Point{46,135})&&speech(pot.talk.pages,departure::lines.at("burningMassLook")));
    CHECK(input(pot,'u',{3,18})&&pot.food.selected==951);
    CHECK(input(pot,0,{192,116})&&!pot.supplies.flame);
    CHECK(speech(pot.talk.pages,replies::lines.at("other")));
    pot.supplies.flame=true;
    CHECK(!pot.supplies.hit(departure::galley::scene,{3,18},false,false));
    pot.supplies.flame=false;
    pot.forest.petal=true;
    for(int page:{2,4,1}){
        for(int i=0;i<6&&pot.cabin.page!=page;++i)pot.click({85,193});
        CHECK(pot.cabin.page==page);
        CHECK(input(pot,'u',{170,page==1?165:174}));
        CHECK(pot.food.selected==(page==1?88:page==4?108:670));
        CHECK(input(pot,0,{192,116})&&!pot.supplies.flame&&!(pot.supplies.burnt&Supplies::burnBit(670)));
        if(page==2)CHECK(speech(pot.talk.pages,replies::lines.at("other")));
        else CHECK(speech(pot.talk.pages,departure::lines.at("fireWontLight")));
    }
    // Partida VGA, LF 14. Los cuatro intentos comparten el estado al
    // despertar. Solo el libro y la pluma esperan un segundo objeto.
    for(int id:{91,92,81,80}){
        auto test=debug::create(debug::destinations[debug::Land]);
        CHECK(test);
        auto& copy=*test;
        copy.location=Location::Galley;
        copy.screen.camera=0;
        copy.hero.pos={197,136};
        copy.cabin.page=id==91?3:id==81?1:0;
        int row=id==91?2:id==92?4:id==81?0:3;
        CHECK(input(copy,'u',{170,156+9*row}));
        CHECK(!copy.supplies.flame&&!copy.supplies.burnt);
        if(id==91||id==92){
            CHECK(copy.actions.selected==isla::Verb::Walk&&copy.food.selected<0);
            CHECK(copy.supplies.reading==(id==91));
            if(id==92)CHECK(speech(copy.talk.pages,replies::lines.at("other")));
        }else{
            CHECK(copy.food.selected==id&&!copy.supplies.reading);
            CHECK(input(copy,0,{192,116})&&copy.supplies.flame);
            CHECK(copy.supplies.burnt==Supplies::burnBit(id));
        }
    }
    auto aboard=debug::create(debug::destinations[debug::Land]);
    CHECK(aboard&&aboard->location==Location::Deck);
    auto& deck=*aboard;
    deck.supplies.holdRope=true;
    struct UseCrew {Point at;int id,page;const char* text;};
    for(auto sample:std::array<UseCrew,3>{{
        {{},0,0,"crewAlone"},{{165,193},95,4,"crewRope"},{{165,165},88,1,"crewUse"}}}){
        deck.cabin.page=sample.page;
        deck.key('u');
        if(sample.id)CHECK(input(deck,0,sample.at)&&deck.food.selected==sample.id);
        CHECK(input(deck,0,{218-deck.screen.camera,118}));
        CHECK(speech(deck.talk.pages,departure::lines.at(sample.text)));
        CHECK(deck.supplies.holdRope&&deck.cabin.ink);
    }
    deck.hero.pos={301,108};deck.screen.camera=141;
    deck.cabin.page=4;
    CHECK(input(deck,'u',{272-deck.screen.camera,85})&&deck.food.selected==264);
    CHECK(input(deck,0,{165,193})&&!deck.supplies.fuse);
    CHECK(speech(deck.talk.pages,departure::lines.at("cannonWrong")));
    CHECK(input(deck,'u',{165,193})&&deck.food.selected==95);
    CHECK(input(deck,0,{272-deck.screen.camera,85})&&deck.supplies.fuse);
    for(int t=0;t<6;++t)deck.step();
    CHECK(input(deck,'u',{272-deck.screen.camera,85})&&deck.food.selected==264);
    for(int t=0;t<12;++t)deck.step();
    CHECK(!deck.supplies.burning&&deck.hero.path.empty());
    deck.supplies.flame=true;
    CHECK(input(deck,'u',{242-deck.screen.camera,76})&&deck.food.selected==260);
    CHECK(input(deck,0,{85,193})&&deck.cabin.page==5&&deck.food.selected==260);
    CHECK(input(deck,0,{165,165})&&deck.supplies.burning==1);
    auto river=debug::create(debug::destinations[debug::RiverStart]);
    CHECK(river&&river->location==Location::River&&river->cabin.ink);
    auto& g=*river;
    auto& land=g.landing;
    auto ink=[&]{
        for(int t=0;t<10&&g.cabin.page!=8;++t)g.click({85,193});
        g.key('u');g.click({170,156});
        return land.selectedItem==88&&g.actions.selected==isla::Verb::Use;
    };
    auto start=g.hero.pos;
    g.hero.facing=isla::Back;
    g.actions.selected=isla::Verb::Walk;
    g.click({280,12});
    for(int t=1;t<=6;++t){
        g.step();
        CHECK(g.hero.pos==start&&g.hero.path.empty());
        CHECK(g.hero.facing==(t<3?isla::Back:t<6?isla::Left:isla::Front));
        CHECK(land.text.empty()==(t<3));
    }
    CHECK(speech(land.text,departure::lines.at("sunWalk")));
    land.atlas.water.noticedSun=false;
    for(Point p:{Point{280,12},Point{205,111}}){
        CHECK(ink());
        g.click(p);
        for(int i=0;i<180&&(land.pending||!g.hero.path.empty());++i)g.step();
        CHECK(speech(land.text,replies::lines.at("other")));
        CHECK(!land.selectedItem&&g.cabin.ink&&!land.atlas.water.primed);
        if(p.y==12)CHECK(g.hero.pos==start&&land.atlas.water.noticedSun);
    }
    CHECK(ink());
    g.click({85,193}); // Mantener la tinta al cambiar a otra página de inventario.
    CHECK(land.selectedItem==88&&g.cabin.page==0);
    g.click({170,174});
    CHECK(!land.selectedItem&&speech(land.text,replies::lines.at("other")));
    CHECK(g.cabin.ink);
    auto saved=loadGame(saveGame(g));
    CHECK(saved&&saved->cabin.ink&&saved->location==Location::River&&saved->landing.atlas.water.noticedSun);
    for(bool known:{false,true}){
        land.atlas.water.identified=known;
        CHECK(land.useInk(163,g.hero,g.location,true));
        if(known)CHECK(speech(land.text,departure::lines.at("flintMetal")));
        else CHECK(speech(land.text,replies::lines.at("other")));
    }
    for(int id:{582,842,317,846,321}){
        CHECK(land.useInk(id,g.hero,g.location,false));
        if(id==321){
            CHECK(!land.text.empty()&&land.text.current().text==departure::lines.at("hutPicker")[3]);
            land.text.advance();
        }else CHECK(speech(land.text,replies::lines.at("other")));
    }
    CHECK(land.gap.held==3&&land.atlas.tribe.skull&&land.atlas.tribe.picker&&land.atlas.cannonball);
    // SC 2 y OC 88 con los dos objetos en la bolsa. Se cambian páginas
    // con la orden a medias, sin seleccionar de nuevo Usar.
    auto inkReply=[](auto& scene,int page,int row,const auto& expected){
        auto turn=[&](int goal){
            for(int i=0;i<10&&scene.cabin.page!=goal;++i)scene.click({85,193});
            return scene.cabin.page==goal;
        };
        if(!turn(8))return false;
        scene.key('u');scene.click({170,156});
        if(!turn(page)||scene.landing.selectedItem!=88)return false;
        scene.click({170,156+row*9});
        auto& text=scene.landing.text;
        if(text.empty()||text.current().text!=expected)return false;
        text.advance();
        return text.empty()&&scene.cabin.ink&&!scene.landing.selectedItem&&scene.actions.selected==isla::Verb::Walk;
    };
    for(auto start:{debug::RootStart,debug::BottleStart}){
        auto visit=debug::create(debug::destinations[start]);
        CHECK(visit);
        CHECK(inkReply(*visit,4,2,departure::lines.at("crewJug")[3]));
        CHECK(inkReply(*visit,4,3,departure::lines.at("captainRoom759")[0]));
        CHECK(inkReply(*visit,4,4,departure::lines.at("ratCellar775")[4]));
        CHECK(inkReply(*visit,5,1,departure::lines.at("brig783")[start==debug::RootStart?2:3]));
        const auto& atlas=visit->landing.atlas;
        CHECK(atlas.cargo.jug&&atlas.magnet.key&&atlas.magnet.grease&&atlas.cargo.root);
        CHECK(atlas.home.bottle==(start==debug::BottleStart));
    }
    auto captain=debug::create(debug::destinations[debug::CaptainStart]);
    CHECK(captain&&inkReply(*captain,0,1,shipyard::lines.at("compassIsland").front()));
    CHECK(captain->yard.compass&&!captain->landing.atlas.magnet.key);
    // OC 88 también delega en la entrada comodín del escenario.
    auto inkOn=[](auto& scene,int id,Point target){
        scene.draw();
        for(int i=0;i<10&&scene.cabin.page!=8;++i)scene.click({85,193});
        scene.key('u');scene.click({170,156});
        if(scene.landing.selectedItem!=88)return false;
        scene.click({target.x-scene.screen.camera,target.y});
        if(scene.landing.pending!=id)return false;
        for(int i=0;i<240&&(scene.landing.pending||!scene.hero.path.empty());++i)scene.step();
        return scene.cabin.ink&&!scene.landing.selectedItem&&!scene.landing.pending&&scene.hero.path.empty();
    };
    struct InkTarget {int start,id;Point at;const char* key;};
    for(auto sample:std::array<InkTarget,5>{{
        {debug::BeachStart,272,{224,12},"crackReach"},
        {debug::BowlStart,300,{40,70},"villageHead"},
        {debug::GuideStart,310,{350,104},"favorLook0042"},
        {debug::PondStart,572,{200,20},"crackReach"},
        {debug::PondStart,584,{160,124},"pondDisgust"}}}){
        auto visit=debug::create(debug::destinations[sample.start]);
        CHECK(visit);
        if(sample.id==572)visit->landing.atlas.water.flowing=false;
        CHECK(inkOn(*visit,sample.id,sample.at));
        auto& text=visit->landing.text;
        const auto& expected=departure::lines.at(sample.key);
        if(sample.id==300){
            for(int part:{2,3}){
                CHECK(!text.empty()&&text.current().text==expected[part]);
                text.advance();
            }
            CHECK(text.empty());
        }else CHECK(speech(text,expected));
    }
    for(auto [beach,map]:{std::pair{Location::WestBeach,Location::West},
                          std::pair{Location::EastBeach,Location::East},
                          std::pair{Location::NorthBeach,Location::North}}){
        auto visit=debug::create(debug::destinations[debug::KeyBeach]);
        CHECK(visit);
        visit->location=visit->landing.atlas.dock=beach;
        CHECK(inkOn(*visit,18,{125,113}));
        CHECK(visit->location==map&&visit->landing.gap.rowing&&visit->landing.text.empty());
    }
    return 0;
}
// research/reloj_barco.py contrasta cada píxel con la pantalla VGA y
// cada posición con la marcha de las salas 14 y 19 en la copia de estudio.
static void traceSea(){
    isla::Color indices[256];
    for(unsigned i=0;i<256;++i)indices[i]=i;
    isla::Screen surface{indices,sea::scene.mask,font,prologue::smallFont,9};
    for(std::string key:{"sailing","plan","faint","courseSoup","days"}){
        int x=key=="faint"?10:20;
        surface.pixels.fill(254);
        surface.paragraph(narrationFont,departure::lines.at(key).front(),{x,20},320-x,narrationHeight);
        std::cout<<key;
        for(int i=0;i<320*200;++i)if(surface.pixels[i]!=254)std::cout<<" "<<i<<" "<<surface.pixels[i];
        std::cout<<"\n";
    }
    isla::Actor hero{guybrush,{197,126},isla::Back};
    PassageScene scene;
    Supplies stock;
    for(bool deckView:{false,true}){
        if(deckView){hero.pos={164,79};scene.sight(hero);}
        else scene.start(hero);
        const auto& room=deckView?deck::scene:departure::galley::scene;
        for(int t=1;t<=150;++t){
            scene.step(hero,surface,stock);
            if(scene.stage==PassageScene::Land){std::cout<<"land "<<t<<"\n";break;}
            if(t%3)continue;
            int zone=scene.motion.area(hero,room);
            std::cout<<(deckView?"deck":"galley")<<" "<<t<<" "<<hero.pos.x<<" "<<hero.pos.y
                     <<" "<<int(hero.facing)<<" "<<zone<<" "<<surface.camera<<"\n";
            if(!deckView&&!scene.motion.moving(hero))break;
        }
    }
    for(auto facing:{isla::Left,isla::Right,isla::Front,isla::Back}){
        auto river=debug::create(debug::destinations[debug::RiverStart]);
        river->hero.facing=facing;
        river->actions.selected=isla::Verb::Walk;
        river->click({280,12});
        for(int t=1;t<=9;++t){
            river->step();
            if(t%3==0)std::cout<<"sun "<<int(facing)<<" "<<t<<" "<<river->hero.pos.x<<" "
                                <<river->hero.pos.y<<" "<<int(river->hero.facing)<<"\n";
        }
    }
    auto island=debug::create(debug::destinations[debug::PartThree]);
    for(int count=1;count<=45;++count){
        Supplies fuse;
        fuse.holdRope=fuse.fuse=fuse.loaded=true;
        fuse.cuts=1;fuse.burning=3*count+1;
        fuse.leaveDeck();
        std::cout<<"fuse";
        for(int i=0;i<12;++i){
            int age=fuse.fuseAge()-1;
            bool loop=age>=CannonTiming::spark;
            if(loop)age-=CannonTiming::spark;
            isla::Actor actor{cannonFuse,{252,82},isla::Front,{},5*(age/3),loop?7:6};
            std::cout<<" "<<actor.sampleLayers(cannonFuse)[0];
            for(int j=0;j<3;++j)fuse.resumeFuse();
        }
        std::cout<<"\n";
    }
    while(island->landing.stage==Landing::Flight){
        const auto& state=island->landing;
        std::cout<<"flight "<<state.tick<<" "<<state.flight.y<<" "<<state.flight.scale<<"\n";
        island->step();
    }
}
// Las tres formas de seleccionar una fila se comprueban por separado.
// auditoria_mar_documentos.py contrasta sala, verbo, objeto y texto de SC 3.
static int checkDocuments(bool trace=false){
    using isla::Verb;
    for(Location place:{Location::Cabin,Location::Deck,Location::Galley,Location::Shore})
    for(int id:{449,91}){
        if(place==Location::Shore&&id==91)continue;
        auto trial=[&](std::string_view mode,std::string_view code)->int{
            auto visit=debug::create(debug::destinations[debug::Recipe]);
            CHECK(visit);
            auto& game=*visit;
            game.location=place;
            game.cargoList=place!=Location::Shore;
            game.townList=!game.cargoList;
            int row=-1;
            for(int p=0;row<0&&p<40;++p){
                int i=0;
                for(const auto& item:game.inventorySlots()){
                    if(item.id==id){row=i;break;}
                    ++i;
                }
                if(row<0)game.key('a');
            }
            CHECK(row>=0);
            bool gift=mode=="dar";
            char key=gift?'g':code.front();
            game.key(key);
            if(gift||mode=="tecla")game.key(char('1'+row));
            else game.click({181,156+8*row},mode=="derecho");
            if(gift){
                CHECK(game.food.selected==id&&game.actions.selected==Verb::Give);
                if(code=="fondo")game.click({25,105});
                else game.key(char('1'+(code=="mismo"?row:(row+1)%int(game.inventorySlots().size()))));
            }
            if(game.readingDocument())for(int t=0;t<66;++t)game.step();
            int room=game.vendor.viewing?63:game.supplies.reading?84:int(place);
            int verb=game.actions.selected==Verb::Give?3:game.actions.selected==Verb::Use?8:10;
            int item=std::max(0,game.food.selected);
            auto& pages=game.vendor.pages.empty()?game.talk.pages:game.vendor.pages;
            std::u32string_view text=pages.empty()?U"":std::u32string_view(pages.current().text);
            if(trace){
                std::cout<<int(place)<<' '<<id<<' '<<mode<<' '<<code<<' '<<room<<' '<<verb<<' '<<item;
                for(auto ch:text)std::cout<<' '<<int(ch);
                std::cout<<'\n';
                return 0;
            }
            if(mode=="derecho"&&id==449&&key!='t')key='l';
            bool offer=gift?code=="fondo":key=='g';
            bool combine=key=='u'&&id==449&&place==Location::Galley;
            bool read=(key=='l'||key=='u')&&!combine;
            CHECK(game.actions.selected==(offer?Verb::Give:combine?Verb::Use:Verb::Walk));
            CHECK(item==(offer||combine?id:0));
            CHECK(room==(read&&place!=Location::Shore?(id==449?63:84):int(place)));
            if(read&&place==Location::Shore){
                CHECK(text==merchant::lines.at(merchant::Key::coast).front());
            }else if(gift?code=="distinto":!read&&!combine&&!offer&&key!='w'){
                auto refusal=key=='o'?"open":key=='s'||key=='y'?"move":key=='p'?"take":"other";
                CHECK(text==replies::lines.at(refusal).front());
            }else CHECK(text.empty());
            return 0;
        };
        for(auto mode:{"tecla","izquierdo","derecho"})for(auto& button:isla::verbs)
            CHECK(!trial(mode,std::string_view(&button.key,1)));
        for(auto second:{"mismo","distinto","fondo"})CHECK(!trial("dar",second));
    }
    return 0;
}

int main(int argc,char** argv){
    if(argc==2&&std::string_view(argv[1])=="--documentos")return checkDocuments(true);
    if(checkDocuments())return 1;
    if(argc==2&&std::string_view(argv[1])=="--voz")return checkSpeech(true);
    if(argc==2&&std::string_view(argv[1])=="--entrada-camarote")return checkCabinEntry(true);
    if(checkSpeech()||checkCabinEntry())return 1;
    if(argc==2&&std::string_view(argv[1])=="--mar"){traceSea();return 0;}
    if(argc==2&&std::string_view(argv[1])=="--camarote"){traceCabin();return 0;}
    if(argc==2&&std::string_view(argv[1])=="--baul")return checkChestMotion(true);
    if(argc==2&&std::string_view(argv[1])=="--motin")return checkArrival(true);
    if(argc==2&&std::string_view(argv[1])=="--botin")return checkChestPickup(true);
    if(checkChestPickup()||checkCabinLoot()||checkChestMotion()||checkArrival()||checkCrewQuestions())return 1;
    if(checkCargo()||checkCargoSave()||checkLandedBag()||checkHermanMints()||checkPotPetal()||checkPotObjects()||checkForwarding())return 1;
    Supplies stock;
    {
        Supplies ship;
        const std::string legacy(12,'0');
        CHECK(ship.encode()==legacy);
        auto hit=[&](const isla::Room& room,int x,int y){
            auto obj=ship.hit(room,{x,y},false,false);
            return obj?obj->id:0;
        };
        CHECK(hit(departure::galley::scene,190,116)==179);
        CHECK(hit(departure::deck::scene,296,62)==265);
        CHECK(hit(departure::deck::scene,240,70)==0&&hit(departure::deck::scene,250,80)==264);
        ship.holdRope=true;
        CHECK(ship.encode()==legacy+"1");
        ship.fuse=true;ship.cuts=1;
        CHECK(hit(departure::deck::scene,240,70)==260&&hit(departure::deck::scene,250,80)==260);
        CHECK(hit(departure::deck::scene,280,80)==264);
        ship.burning=1;
        CHECK(!ship.busy());
        ship.blast=1;
        CHECK(ship.busy());
        ship.blast=0;ship.launch=1;
        CHECK(ship.busy());
        CHECK(ship.decode(legacy+"1",true)&&ship.holdRope&&!ship.fuse&&!ship.cuts);
        CHECK(!ship.busy()&&!ship.burning&&!ship.blast&&!ship.launch);
        int mask=0;
        for(int id:{80,81,91,92,449,721,729,670,683}){
            CHECK(Supplies::burnBit(id)==mask+1);
            mask|=Supplies::burnBit(id);
        }
        CHECK(mask==511&&!Supplies::burnBit(0)&&!Supplies::burnBit(182));
        for(int burnt=0;burnt<=mask;++burnt){
            ship.burnt=burnt;ship.flame=burnt!=0;
            ship.loaded=burnt%2==0;ship.cuts=burnt%6;ship.fuse=ship.cuts&&burnt%3;
            auto bits=ship.encode();
            Supplies copy;
            CHECK(!copy.decode(bits,false));
            CHECK(copy.decode(bits,true)&&copy.encode()==bits&&copy.holdRope);
            CHECK(copy.burnt==burnt&&copy.flame==ship.flame&&copy.loaded==ship.loaded);
            CHECK(copy.fuse==ship.fuse&&copy.cuts==ship.cuts);
        }
        CHECK(ship.decode(legacy,false)&&!ship.burnt&&!ship.flame&&!ship.loaded&&!ship.holdRope);
        CHECK(ship.decode(legacy+"@0100000000000",true)&&ship.loaded&&!ship.holdRope);
        CHECK(!ship.decode(legacy+"@0001000000000",true)); // Cortes sin cuerda.
        Supplies fuse;
        fuse.fuse=fuse.holdRope=fuse.loaded=true;
        fuse.cuts=1;
        for(int t=1;t<=135;++t){
            fuse.burning=t;
            fuse.leaveDeck();
            CHECK(!fuse.burning&&fuse.fusePose&&fuse.loaded&&fuse.fuse);
            Supplies copy;
            CHECK(copy.decode(fuse.encode(),true)&&copy.fusePose==fuse.fusePose);
            for(int i=0;i<180;++i)copy.resumeFuse();
            CHECK(copy.fusePose>=72&&copy.fusePose<=105&&!copy.burning&&copy.loaded);
            CHECK(copy.fusePose>72||t<=73);
        }
        for(auto tail:{"F","F0","F01","F106","F-5","F1F"})
            CHECK(!ship.decode(legacy+"1@1101000000000"+tail,true));
        for(auto bad:{"","0000000000000","1000000000000","0006000000000",
                      "0010000000000","0000100000000","010000000000x","01000000000000"})
            CHECK(!ship.decode(legacy+"1@"+bad,true));
    }
    for(bool first:{true,true,true,false,false,false,true,true,true,false,false,false}){
        stock.stepGalley();
        CHECK(stock.firstGalleyFrame()==first);
    }
    {
        // MSVC reserva el marco de main también al ejecutar checkSpeech.
        // Los dos lienzos de esta comparación sumarían otros 512.000 bytes.
        auto buffer=std::make_unique<isla::Screen>(departure::galley::palette,departure::galley::foreground,font,prologue::smallFont,9);
        auto& surface=*buffer;
        isla::Actor hero{guybrush,{197,136},isla::Front};
        PassageScene scene;
        scene.start(hero);
        constexpr int fills[]={2,10,15,2},zeros[]={0,2,10,0};
        for(int step=0;step<12;++step){
            int frame=step/3;
            auto& palette=PassageScene::vapourColors[frame];
            for(int i=0;i<256;++i)CHECK(palette[i]==departure::galley::palette[i?fills[frame]:zeros[frame]]);
            scene.draw(surface,hero,stock);
            CHECK(surface.palette==departure::galley::palette);
            int colored=0;
            for(int i=0;i<320*144;++i){
                auto pixel=surface.pixels[i];
                if(pixel==palette[1])++colored;
                else CHECK(pixel==palette[0]);
            }
            CHECK(colored>0);
            scene.reduceFlashes=true;
            scene.draw(surface,hero,stock);
            CHECK(std::any_of(surface.pixels.begin(),surface.pixels.begin()+320*144,
                [&](auto p){return p!=palette[0]&&p!=palette[1];}));
            scene.reduceFlashes=false;
            scene.step(hero,surface,stock);
        }
        scene.draw(surface,hero,stock);
        auto normal=std::make_unique<decltype(surface.pixels)>(surface.pixels);
        scene.reduceFlashes=true;
        scene.draw(surface,hero,stock);
        CHECK(surface.pixels==*normal);
        scene.start(hero);
        scene.reduceFlashes=false;
        scene.advance(true,stock);
        CHECK(stock.galleyTick==0);
        scene.draw(surface,hero,stock);
        CHECK(scene.stage==PassageScene::Sleeping&&surface.palette==departure::galley::palette);
        stock.galleyTick=3;
        scene.enter(PassageScene::Sea);
        for(int i=0;i<33;++i){
            CHECK(scene.text.empty());
            scene.draw(surface,hero,stock);
            for(int y=62;y<68;++y)for(int x=164;x<174;++x)
                CHECK(surface.pixels[y*320+x]==sea::scene.colors[sea::scene.background.pixels[y*320+x]]);
            scene.step(hero,surface,stock);
        }
        CHECK(!scene.text.empty()&&scene.text.current().text==departure::lines.at("faint").front());
        CHECK(scene.text.current().duration==147);
        auto automatic=scene;
        for(int i=0;i<147;++i)automatic.step(hero,surface,stock);
        CHECK(automatic.text.current().duration==192);
        for(int i=0;i<192;++i)automatic.step(hero,surface,stock);
        CHECK(automatic.stage==PassageScene::Days);
        scene.draw(surface,hero,stock);
        CHECK(std::count(surface.pixels.begin()+320*20,surface.pixels.begin()+320*35,sea::scene.colors[14])>60);
        while(!scene.text.empty())scene.advance(false,stock);
        scene.step(hero,surface,stock);
        CHECK(scene.stage==PassageScene::Days);
        for(int i=0;i<18;++i){CHECK(scene.text.empty());scene.step(hero,surface,stock);}
        for(int i=0;i<122;++i){
            CHECK(!scene.text.empty()&&scene.text.current().duration==123-i);
            scene.advance(false,stock);scene.step(hero,surface,stock);
        }
        scene.step(hero,surface,stock);
        CHECK(scene.stage==PassageScene::Sleeping&&stock.galleyTick==0);
        CHECK(!scene.hidesVerbs()&&!scene.waking());
        isla::ScriptRandom expected;
        int next=18;
        for(int i=0;i<24;++i){
            while(scene.tick+1<next){
                scene.step(hero,surface,stock);
                CHECK(scene.text.empty()&&scene.random==expected);
            }
            scene.step(hero,surface,stock);
            const char* names[]={"sleep1","sleep2","sleep3","sleep4","sleep5"};
            auto name=names[expected(5)];
            CHECK(!scene.text.empty()&&scene.text.current().text==departure::lines.at(name).front());
            CHECK(scene.random==expected);
            while(scene.text.current().duration>1){
                scene.step(hero,surface,stock);
                CHECK(scene.random==expected);
            }
            scene.step(hero,surface,stock);
            next=scene.tick+3+3*((120+16*expected(16))/6+1);
            CHECK(scene.nextSound==next&&scene.random==expected);
        }
        scene.advance(false,stock);
        CHECK(scene.waking()&&!scene.hidesVerbs());
        for(int t=1;t<=48;++t){
            scene.step(hero,surface,stock);
            CHECK(scene.text.empty()==(t<48));
            CHECK(scene.random==expected);
        }
        CHECK(scene.stage==PassageScene::Awake);
        scene.advance(false,stock);scene.step(hero,surface,stock);
        CHECK(!scene.busy());
        hero.pos={164,79};scene.sight(hero);surface.camera=0;
        CHECK(scene.hidesVerbs()&&hero.path.empty());
        for(int t=1;t<=3;++t){
            scene.step(hero,surface,stock);
            CHECK(surface.camera==(t==3?8:0));
        }
        CHECK(hero.pos==(isla::Point{171,79})&&hero.facing==isla::Right);
        for(int t=4;t<=105;++t){
            scene.step(hero,surface,stock);
            CHECK(surface.camera==std::min(192,8*(t/3)));
            CHECK(scene.stage==(t<105?PassageScene::Approach:PassageScene::Land));
        }
        CHECK(hero.pos==(isla::Point{326,121})&&hero.facing==isla::Right);
    }
    stock.cereal=stock.prize=stock.moved=stock.paper=stock.flag=stock.wine=true;
    std::array<int,8> order{88,105,108,182,251,391,409,904};
    int count=0;
    do{
        Stew soup;
        soup.takePortion();
        for(int step=0;step<8;++step){
            int id=order[step];
            auto before=soup.encode();
            CHECK(std::string_view(soup.mix(id,false))=="noRecipe");
            CHECK(soup.encode()==before);
            soup.mix(id,true);
            CHECK(int(soup.added.count())==step+1);
            CHECK(soup.complete()==(step==7));
            auto after=soup.encode();
            soup.mix(id,true);
            CHECK(after==soup.encode());
            Stew restored;
            CHECK(restored.restore(after,Location::Galley,stock,true,true,true));
            CHECK(restored.encode()==after);
            soup=restored;
        }
        CHECK(soup.encode()==1279);
        CHECK(std::string_view(soup.mix(order[0],true))=="done");
        ++count;
    }while(std::next_permutation(order.begin(),order.end()));
    CHECK(count==40320);
    for(unsigned code=0;code<262144;++code){
        Stew value;
        auto accepts=[&](Location room){return value.restore(code,room,stock,true,true,true);};
        const bool finished=(code&255)==255;
        const bool sighted=code&512;
        const bool valid=(!(code&(255|2048|4096|0x1e000))||(code&1024))&&(!sighted||finished);
        const bool quietReturn=code&(1u<<17);
        const bool galley=valid&&(!quietReturn||(finished&&!sighted));
        CHECK(accepts(Location::Galley)==galley);
        if(galley)CHECK(value.encode()==code);
        CHECK(accepts(Location::Deck)==(valid&&!quietReturn&&(!finished||sighted)));
        CHECK(accepts(Location::Lookout)==(code==0));
    }
    Stew extras;
    for(int id:Stew::optionalItems){
        CHECK(!extras.mix(id,true)&&extras.discarded(id)&&extras.added.none());
        Stew restored;
        CHECK(restored.restore(extras.encode(),Location::Galley,stock,true,true,true));
        CHECK(restored.encode()==extras.encode());
        auto lost=stock;
        lost.burnt=lost.burnBit(id);lost.flame=true;
        if(lost.burnt)CHECK(!restored.restore(extras.encode(),Location::Galley,lost,true,true,true));
    }
    CHECK(std::string_view(extras.mix(95,true))=="fibre");
    CHECK(std::string_view(extras.mix(951,true))=="hot");
    CHECK(std::string_view(extras.mix(449,true))=="keepMap"&&extras.keptMap);
    CHECK(!extras.restore(131072,Location::Galley,stock,true,true,true));
    CHECK(!extras.restore(262144|1279,Location::Galley,stock,true,true,true));
    Stew discard;
    CHECK(std::string_view(discard.mix(892,false))=="noRecipe"&&!discard.toolDiscarded);
    CHECK(!discard.mix(892,true)&&discard.toolDiscarded&&discard.added.none());
    CHECK(discard.encode()==3072);
    Stew invalid;
    CHECK(!invalid.restore(4096,Location::Galley,stock,true,true,true));
    CHECK(!invalid.restore(1025,Location::Galley,stock,false,true,true));
    CHECK(!invalid.restore(1088,Location::Galley,stock,true,false,true));
    CHECK(!invalid.restore(1056,Location::Galley,stock,true,true,false));
    stock.paper=false;
    CHECK(!invalid.restore(1024,Location::Galley,stock,true,true,true));
    std::cout<<count<<" órdenes y 262144 estados en tres salas verificados\n";
}
