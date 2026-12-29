#include "game/debug.hpp"
#include <iostream>
#include <cstdlib>
#include <sstream>
#include <set>
using namespace lookout;
#define CHECK(x) do{if(!(x)){std::cerr<<"Error "<<__LINE__<<" "<<#x<<"\n";std::exit(1);}}while(0)
#include "guardado_agua.hpp"
static int findTownRow(Coast& g,int id){
    for(int i=0;i<40&&g.townScroll;++i)g.key('q');
    for(int i=0;i<40;++i){
        auto items=g.inventorySlots();
        for(int n=0;n<int(items.size());++n)if(items[n].id==id)return n;
        int offset=g.townScroll;
        g.key('a');
        if(offset==g.townScroll)break;
    }
    return -1;
}
// EN 36, 000D quita la clase 24 de 968 antes de consultar el sueño.
// En la calle alta los seis cuadros de los perros se solapan con 440.
static void checkDogsOnStreet(bool trace=false){
    using enum Location;
    auto visit=std::make_unique<Coast>();
    visit->key('v');
    visit->location=HighStreet;
    visit->hero.path.clear();
    visit->hero.pos={113,62};
    visit->highArch.enter(113,visit->screen);
    auto sample=[&](Coast& game,int stage){
        auto state=saveGame(game);
        auto restored=loadGame(state);
        CHECK(restored&&saveGame(*restored)==state&&restored->screen.camera==0);
        CHECK((state.find(" @DOGS")!=std::string::npos)==(stage==1));
        CHECK(restored->estateState.yardVisited==(stage>0));
        CHECK(restored->estateState.asleep==(stage==2));
        for(int y=0;y<56;y+=8)for(int x=0;x<88;x+=8){
            int expected=stage&&x>=56&&x<80&&y>=40?968:440;
            restored->click({x+4,y+4});
            CHECK(restored->pending&&restored->pending->id==expected);
            if(trace)std::cout<<stage<<' '<<x<<' '<<y<<' '<<restored->pending->id<<'\n';
        }
        if(stage==1){
            auto at=state.find(" @DOGS");
            auto legacy=loadGame(state.substr(0,at)+state.substr(at+6));
            CHECK(legacy&&!legacy->estateState.yardVisited);
            legacy->click({60,45});
            CHECK(legacy->pending&&legacy->pending->id==440);
            CHECK(!loadGame(state.insert(at," @DOGS")));
        }
        game.click({60,45});
        CHECK(game.pending&&game.pending->id==(stage?968:440));
        for(int i=0;i<180;++i)game.step();
        CHECK(game.location==Mansion&&game.estateState.yardVisited);
    };
    sample(*visit,0);
    for(int stage:{1,2}){
        visit->estateState.asleep=stage==2;
        auto garden=saveGame(*visit);
        CHECK(garden.find(" @DOGS")==std::string::npos);
        visit=loadGame(garden);
        CHECK(visit&&visit->estateState.yardVisited&&saveGame(*visit)==garden);
        visit->click({305,110});
        for(int i=0;i<240;++i)visit->step();
        CHECK(visit->location==HighStreet);
        sample(*visit,stage);
    }
}

// SC 25, 003A. Abrir una puerta con clase 6 no la mueve. El objeto
// 634 consulta antes si todavía conservamos el manual 890.
static void checkLockedDoors(bool trace=false){
    auto answer=[&](int id,int stage,const Dialogue& pages,bool open){
        int result=open?1:0;
        if(!pages.empty()){
            CHECK(!open&&pages.remainingPages()==1&&pages.current().voice==Voice::Player);
            if(pages.current().text==replies::lines.at("lockedDoor").front())result=2;
            else{
                CHECK(id==634&&pages.current().text==jail::lines.at("sheriff").front());
                result=3;
            }
        }
        if(trace)std::cout<<id<<' '<<stage<<' '<<result<<'\n';
        return result;
    };
    for(int id:{303,314}){
        for(char key:std::string(id==303?"ousyr":"our")){
            auto g=debug::create(debug::destinations[id==303?debug::BowlStart:debug::HutStart]);
            auto& land=g->landing;
            auto& tribe=land.atlas.tribe;
            CHECK(!tribe.accepted&&tribe.prefer(id)==Verb::Open);
            if(key!='r')g->key(key);
            g->click(id==303?Point{182,99}:Point{232,95},key=='r');
            CHECK(land.pending==id);
            for(int t=0;t<250&&land.text.empty();++t)g->step();
            CHECK(answer(id,0,land.text,false)==2&&!tribe.accepted);
            land.text.clear();
            for(auto verb:{Verb::Close,Verb::Walk}){
                auto room=g->location;
                tribe.interact(id,verb,g->hero,g->location,land.text,land.visit);
                CHECK(land.text.empty()&&g->location==room);
            }
        }
        auto g=debug::create(debug::destinations[debug::PickerStart]);
        auto& land=g->landing;
        auto& tribe=land.atlas.tribe;
        CHECK(tribe.accepted&&!tribe.hutClosed);
        for(auto verb:{Verb::Close,Verb::Use}){
            tribe.interact(id,verb,g->hero,g->location,land.text,land.visit);
            CHECK(answer(id,1,land.text,!tribe.hutClosed)==(verb==Verb::Use));
        }
    }
    for(int id:{632,634})for(int stage:{0,1,2})for(char key:std::string("our")){
        auto g=debug::create(debug::destinations[debug::MansionStart]);
        auto& yard=g->estateState;
        g->location=Location::Foyer;
        yard.asleep=true;yard.raided=stage>0;g->prison.idol=stage>1;
        g->hero.pos=id==632?Point{140,110}:Point{530,57};
        g->hero.path.clear();g->screen.camera=id==632?0:320;
        if(key!='r')g->key(key);
        g->click(id==632?Point{178,76}:Point{219,25},key=='r');
        CHECK(g->pending&&g->pending->id==id);
        for(int t=0;t<250&&g->pending;++t)g->step();
        CHECK(!g->pending);
        int expected=id==632&&stage==0?1:id==634&&stage==1?3:2;
        CHECK(answer(id,stage,g->talk.pages,id==632?yard.study:yard.upstairs)==expected);
    }
}
static void checkTownList(){
    auto visit=debug::create(debug::destinations[debug::MansionStart]);
    CHECK(visit&&!visit->townList);
    auto& g=*visit;
    for(int i=0;i<=5;++i)debug::grant(g,i);
    g.food.place[Kitchen::Meat]=g.food.place[Kitchen::Pan]=Kitchen::Bag;
    g.food.cooked[Kitchen::Meat]=true;
    g.draw();
    g.key('q');
    CHECK(g.townList&&g.townScroll==0);
    const auto first=g.inventorySlots();
    CHECK(first.size()==6);
    for(int i=0;i<6;++i){
        CHECK(first[i].origin.x==176&&first[i].origin.y==152+8*i);
        CHECK(first[i].contains({176,159+8*i})&&!first[i].contains({176,160+8*i}));
    }
    g.key('a');
    auto second=g.inventorySlots();
    CHECK(g.townScroll==1&&second.size()==6);
    for(int i=0;i<5;++i)CHECK(second[i].id==first[i+1].id);
    g.key('q');
    CHECK(g.townScroll==0);
    g.click({85,193});
    CHECK(g.townList&&!g.townScroll);
    g.click({130,193});
    CHECK(g.townList&&!g.townScroll);
    g.key('a');
    auto saved=saveGame(g);
    auto restored=loadGame(saved);
    CHECK(restored&&restored->townList&&restored->townScroll==1);
    auto rows=restored->inventorySlots();
    CHECK(rows.size()==6);
    for(int i=0;i<6;++i)CHECK(rows[i].id==second[i].id);
    // La carne tiene id cero. Debe seguir seleccionada al cambiar de fila.
    for(bool reverse:{false,true}){
        auto copy=loadGame(saved);
        CHECK(copy);
        auto rowFor=[&](int id){return findTownRow(*copy,id);};
        int one=reverse?estate::Estate::petal:Kitchen::Meat;
        int two=reverse?Kitchen::Meat:estate::Estate::petal;
        int row=rowFor(one);
        CHECK(row>=0&&row<6);
        copy->key('u');
        copy->key(char('1'+row));
        CHECK(copy->food.selected==one&&copy->actions.selected==Verb::Use);
        int offset=copy->townScroll;
        copy->key(offset?'q':'a');
        CHECK(copy->townScroll!=offset&&copy->food.selected==one);
        row=rowFor(two);
        CHECK(row>=0&&row<6&&copy->food.selected==one);
        copy->key(char('1'+row));
        CHECK(copy->estateState.seasoned&&!copy->forest.petal&&copy->food.selected==-1);
        CHECK(rowFor(estate::Estate::petal)==-1&&rowFor(Kitchen::Meat)>=0);
        CHECK(loadGame(saveGame(*copy)));
    }
}
// El fondo de la sala 41 ya incluye los tres objetos. Comprobar el resultado
// antes de superponer a Guybrush y la gaviota, que pueden ocultar el objeto.
static void checkKitchenImages(const Coast& game){
    auto restored=loadGame(saveGame(game));
    CHECK(restored&&restored->food.place==game.food.place);
    const auto& room=galley::scene;
    auto layer=std::make_unique<isla::Screen>(room.colors,room.mask,lookout::font);
    for(const Coast* state:{&game,static_cast<const Coast*>(restored.get())}){
        layer->background(room.background,0);
        state->food.draw(*layer,state->service);
        for(const auto& obj:room.objects){
            int index=Kitchen::item(obj.id);
            if(index<0||(index==Kitchen::Fish&&!state->food.outside))continue;
            const auto& empty=galley::tiles.at(obj.id);
            bool present=state->food.place[index]==Kitchen::Counter;
            bool different=false;
            for(int y=0;y<empty.height;++y)for(int x=0;x<empty.width;++x){
                int pos=(obj.origin.y+y)*room.background.width+obj.origin.x+x;
                int full=room.background.pixels[pos],removed=empty.pixels[y*empty.width+x];
                different|=full!=removed;
                CHECK(layer->pixels[pos]==room.colors[present?full:removed]);
            }
            CHECK(different);
        }
    }
}

static void checkPanAndCoins(const std::string& saved){
    for(bool list:{false,true})for(bool coinsFirst:{false,true}){
        auto run=loadGame(saved);
        CHECK(run&&run->location==Location::Kitchen&&run->townList);
        auto& g=*run;
        const int balance=g.purse.balance;
        CHECK(balance>0&&g.food.place[Kitchen::Pan]==Kitchen::Bag);
        g.draw();
        if(!list){
            // Comprobar la compatibilidad con las partidas sin @MELEELIST.
            g.townList=false;
            auto legacy=loadGame(saveGame(g));
            CHECK(legacy&&!legacy->townList);
        }
        CHECK(g.townList==list);
        auto select=[&](int id){
            if(!list){
                g.click({170,id==497?156:175});
                return;
            }
            int row=findTownRow(g,id);
            CHECK(row>=0&&row<6);
            g.key(char('1'+row));
        };
        int first=coinsFirst?497:Kitchen::Pan;
        g.key('u');
        select(first);
        CHECK(g.actions.selected==Verb::Use&&g.food.selected==first&&g.talk.pages.empty());
        select(coinsFirst?Kitchen::Pan:497);
        for(int tick=0;tick<12;++tick){
            CHECK(g.forwardingUse()&&g.talk.pages.empty()&&saveGame(g).empty());
            if(list&&tick==4)g.key('l');
            if(list&&tick>=4)CHECK(g.actions.selected==Verb::Look);
            g.step();
        }
        CHECK(!g.forwardingUse());
        for(const auto& line:replies::lines.at("other")){
            CHECK(!g.talk.pages.empty()&&g.talk.pages.current().text==line);
            CHECK(g.actions.selected==Verb::Walk&&!g.pending&&!g.talk.pages.blocksInput());
            g.key('l');
            CHECK(g.actions.selected==Verb::Look&&!g.talk.pages.empty());
            g.skip();
        }
        CHECK(g.talk.pages.empty()&&g.actions.selected==Verb::Walk);
        CHECK(g.food.selected==-1&&g.food.usingItem==-1&&g.townList==list);
        CHECK(g.food.place[Kitchen::Pan]==Kitchen::Bag&&g.purse.balance==balance);
    }
}
static void checkTownOrder(){
    auto visit=debug::create(debug::destinations[debug::Tavern]);
    CHECK(visit);
    visit->location=Location::Kitchen;
    visit->hero.pos=nearest(visit->food.map(),galley::approach894).point;
    for(int i=0;i<=5;++i)debug::grant(*visit,i);
    visit=loadGame(saveGame(*visit));
    CHECK(visit);
    auto& g=*visit;
    auto act=[](Coast& scene,Point target,int id){
        scene.draw();
        scene.click(target);
        CHECK(scene.pending&&scene.pending->id==id);
        for(int i=0;i<180&&(scene.pending||!scene.hero.path.empty());++i)scene.step();
        CHECK(!scene.pending&&scene.hero.path.empty());
    };
    g.key('q');
    CHECK(g.townList&&!g.townScroll&&g.inventorySlots().size()==6);
    // Las páginas colocan la carne antes de la cacerola. Recogerlas al revés.
    g.key('p');
    act(g,{111,115},333);
    auto rows=g.inventorySlots();
    CHECK(g.townScroll>0&&rows.size()==6&&rows[5].id==Kitchen::Pan);
    int first=g.townScroll;
    g.key('q');
    g.key('p');
    act(g,{80,100},331);
    auto order=[](Coast& scene){
        auto items=scene.inventorySlots();
        return items.size()==6&&items[4].id==Kitchen::Pan&&items[5].id==Kitchen::Meat;
    };
    CHECK(g.townScroll==first+1&&order(g));
    auto saved=saveGame(g);
    checkPanAndCoins(saved);
    const std::string sequence=" @MELEEORDER 2 333 331";
    CHECK(saved.find(sequence+" @MELEELIST "+std::to_string(g.townScroll))!=std::string::npos);
    auto copy=loadGame(saved);
    CHECK(copy&&copy->townList&&copy->townScroll==g.townScroll&&order(*copy));
    auto replace=[&](const std::string& value){
        auto data=saved;
        data.replace(data.find(sequence),sequence.size(),value);
        return loadGame(data);
    };
    CHECK(replace(""));
    for(auto invalid:{" @MELEEORDER 2 333 333"," @MELEEORDER 2 333 9999"," @MELEEORDER 2 333 378"})
        CHECK(!replace(invalid));
    copy->key('u');
    copy->key('6');
    CHECK(copy->food.selected==Kitchen::Meat);
    act(*copy,{169,94},901);
    CHECK(copy->food.contents()==Kitchen::Meat&&copy->townOffset()==first);
    rows=copy->inventorySlots();
    CHECK(rows.size()==6&&rows[5].id==Kitchen::Pan);
    for(auto& row:rows)CHECK(row.id!=Kitchen::Meat);
    auto boiling=saveGame(*copy);
    CHECK(boiling.find(sequence+" @MELEELIST ")!=std::string::npos);
    copy=loadGame(boiling);
    CHECK(copy&&copy->food.contents()==Kitchen::Meat);
    // LS 213/214 ocultan la carne sin liberar su puesto. Recoger el pescado
    // durante la cocción permite distinguir ese puesto del final de la lista.
    copy->key('o');
    act(*copy,{211,90},324);
    CHECK(copy->food.outside);
    for(int i=0;i<60;++i)copy->step();
    for(int jump=0;jump<3;++jump){
        CHECK(copy->food.jumps==jump);
        copy->click({301,134});
        for(int i=0;i<80&&!copy->food.air;++i)copy->step();
        CHECK(copy->food.air);
        if(jump<2)for(int i=0;i<80&&(copy->food.air||copy->food.landed);++i)copy->step();
    }
    copy->key('p');
    act(*copy,{239,131},378);
    CHECK(copy->food.place[Kitchen::Fish]==Kitchen::Bag);
    rows=copy->inventorySlots();
    CHECK(rows.size()==6&&rows[4].id==Kitchen::Pan&&rows[5].id==Kitchen::Fish);
    for(int i=0;i<90;++i)copy->step();
    auto fish=saveGame(*copy);
    CHECK(fish.find(" @MELEEORDER 3 333 331 378 @MELEELIST ")!=std::string::npos);
    copy=loadGame(fish);
    CHECK(copy);
    copy->key('p');
    act(*copy,{165,94},901);
    CHECK(copy->food.cooked[Kitchen::Meat]);
    while(!copy->talk.pages.empty())copy->talk.pages.advance();
    copy->key('a');
    rows=copy->inventorySlots();
    CHECK(rows.size()==6&&rows[3].id==Kitchen::Pan&&rows[4].id==Kitchen::Meat&&rows[5].id==Kitchen::Fish);
}
static void checkKitchenCrossing(Coast& game,bool afterTrials){
    auto& service=game.service;
    CHECK(game.location==Location::Bar&&game.screen.camera==320&&service.open&&!service.crossing);
    CHECK(game.barTalk.memory.allTrials()==afterTrials);
    CHECK(afterTrials||service.behind());
    // LS 218 permite llegar a la zona 10 únicamente durante el cruce.
    const auto& floor=Service::doorFloor();
    CHECK(bar::scene.map.areas[10].blocked()&&!floor.areas[10].blocked());
    auto dest=nearest(floor,{660,120});
    CHECK(dest.area==10&&nearest(bar::scene.map,{660,120}).point!=dest.point);
    game.key('w');
    game.click({284,92});
    CHECK(game.pending&&game.pending->id==323&&game.pendingAction==Verb::Walk);
    for(int t=0;t<120&&!service.crossing;++t)game.step();
    CHECK(service.crossing&&game.location==Location::Bar);
    CHECK((game.hero.pos==Point{592,126}));
    CHECK(!game.hero.path.empty()&&game.hero.path.back()==dest.point);
    bool entered=false;
    int atWall=0;
    for(int t=0;t<120&&game.location==Location::Bar;++t){
        if(game.hero.pos==Point{638,116})++atWall;
        CHECK(service.crossing&&saveGame(game).empty());
        auto path=game.hero.path;
        auto pos=game.hero.pos;
        entered|=nearest(floor,pos).area==10;
        game.key('l');
        game.click({8,120});
        game.click({284,92},true);
        game.skip();
        CHECK(game.actions.selected==Verb::Walk&&service.open&&service.crossing);
        CHECK(!game.pending&&game.hero.pos==pos&&game.hero.path==path);
        CHECK(game.talk.pages.empty());
        game.step();
    }
    CHECK(entered&&game.location==Location::Kitchen&&!service.crossing);
    CHECK(atWall==3&&(game.hero.pos==Point{51,129}));
    CHECK(bar::scene.map.areas[10].blocked()&&service.open);
    CHECK(!saveGame(game).empty());
    game.draw();
}
static void checkUseDoors(){
    auto visit=debug::create(debug::destinations[debug::DockStart]);
    CHECK(visit);
    auto& game=*visit;
    auto use=[&](Location room,int id){
        const auto& scene=*findRoom(int(room));
        auto obj=std::find_if(scene.objects.begin(),scene.objects.end(),[&](const auto& o){return o.id==id;});
        CHECK(obj!=scene.objects.end());
        game.location=room;
        game.hero.pos=obj->approach;
        game.screen.camera=std::clamp(obj->approach.x-160,0,scene.background.width-320);
        game.key('u');
        CHECK(game.actions.selected==Verb::Use);
        game.click({obj->origin.x+obj->size.x/2-game.screen.camera,obj->origin.y+obj->size.y/2});
        CHECK(game.pending&&game.pending->id==id&&game.pendingAction==Verb::Use);
        for(int t=0;t<60&&game.pending;++t)game.step();
        CHECK(!game.pending&&game.location==room);
    };
    auto toggle=[&](Location room,int id,bool& open){
        open=false;
        const bool animated=id==381||id==401;
        if(animated){
            game.effects.stop(sounds::effect0002);
            game.effects.stop(sounds::effect0003);
        }
        auto locked=[&]{
            CHECK(saveGame(game).empty());
            auto selected=game.actions.selected;
            game.key('l');
            game.click({217,121});
            if(id==401)game.click({75,109},true);
            game.skip();
            CHECK(game.location==room&&game.actions.selected==selected);
            CHECK(!game.pending&&game.hero.path.empty()&&game.talk.pages.empty());
        };
        use(room,id);
        if(animated){
            for(int t=0;t<12;++t){
                CHECK(game.hero.facing==Back&&game.hero.pose==(t<3?0:10));
                CHECK(open==(t>=9)&&game.effects.playing(sounds::effect0002)==open);
                locked();
                game.step();
            }
            CHECK(game.hero.facing==Left&&!game.hero.pose&&!saveGame(game).empty());
        }
        CHECK(open);
        if(id==446)CHECK(!game.suggestedVerb(id));
        if(id==401||id==447)CHECK(game.suggestedVerb(id)==Verb::Close);
        use(room,id);
        if(animated){
            for(int t=0;t<6;++t){
                CHECK(open&&game.hero.pose==10&&!game.effects.playing(sounds::effect0003));
                locked();
                game.step();
            }
            CHECK(!game.hero.pose&&game.effects.playing(sounds::effect0003)&&!saveGame(game).empty());
        }
        CHECK(!open);
        if(id==401||id==446||id==447)CHECK(game.suggestedVerb(id)==Verb::Open);
    };
    game.doorOpen=false;
    CHECK(game.suggestedVerb(437)==Verb::Open);
    game.doorOpen=true;
    CHECK(game.suggestedVerb(437)==Verb::Close);
    game.service.reset(900,0);
    toggle(Location::Bar,322,game.doorOpen);
    use(Location::Bar,323);
    CHECK(game.service.warning&&game.service.open&&game.talk.pages.empty());
    for(int tick=1;tick<18;++tick){
        game.step();
        CHECK(game.talk.pages.empty()&&game.service.open);
    }
    game.step();
    CHECK(game.talk.pages.remainingPages()==2&&game.talk.pages.current().text==U"¡Oiga!");
    game.click({30,90});
    CHECK(game.talk.pages.current().text==U"¡No puedes volver aquí!");
    game.skip();
    game.step();
    CHECK(game.service.warning&&!game.service.open);
    for(int tick=0;tick<3;++tick)game.step();
    CHECK(!game.service.warning&&game.service.shortWait==306&&game.service.delay>306);
    for(int tick=0;tick<306;++tick)CHECK(game.service.waitForService(game.town,true));
    CHECK(game.service.shortWait==153&&game.service.delay>153);
    for(int tick=0;tick<600&&!game.service.behind();++tick)game.step();
    CHECK(game.service.behind()&&game.service.open);
    use(Location::Bar,323);
    CHECK(!game.service.open&&!game.service.warning);
    use(Location::Bar,323);
    CHECK(game.service.open&&!game.service.warning);
    toggle(Location::Kitchen,894,game.service.open);
    toggle(Location::Fortune,381,game.town.shopOpen);
    toggle(Location::Street,452,game.town.shopOpen);
    toggle(Location::Store,401,game.shop.open);
    // EN 30. El tendero puede pasar tras el mostrador, Guybrush se queda delante.
    const auto& publicFloor=store::scene.map;
    const auto& staffFloor=store::Shop::keeperMap();
    for(int i:{2,3,7})CHECK(publicFloor.areas[i].blocked()&&!staffFloor.areas[i].blocked());
    const Point counter{281,131};
    auto playerRoute=route(publicFloor,store::approach401,counter);
    auto ownerRoute=route(staffFloor,store::approach401,counter);
    CHECK((!playerRoute.empty()&&playerRoute.back()==Point{232,131}));
    CHECK(!ownerRoute.empty()&&ownerRoute.back()==counter);
    // OC 401. El clic secundario abre la misma puerta que la fachada 446.
    game.click({75,109},true);
    CHECK(game.pending&&game.pending->id==401&&game.pendingAction==Verb::Open);
    for(int t=0;t<60&&game.pending;++t)game.step();
    for(int t=0;t<12;++t)game.step();
    CHECK(game.location==Location::Store&&game.shop.open&&!game.hero.pose);
    game.key('w');
    game.click({75,109});
    for(int t=0;t<90&&(game.location==Location::Store||!game.hero.path.empty());++t)game.step();
    CHECK(game.location==Location::HighStreet&&game.hero.path.empty());
    CHECK(game.shop.open&&game.suggestedVerb(401)==Verb::Close);
    CHECK(!saveGame(game).empty());
    toggle(Location::HighStreet,446,game.shop.open);
    toggle(Location::HighStreet,447,game.churchOpen);
    game.estateState.asleep=true;
    toggle(Location::Mansion,473,game.estateState.open);
    // OC 592 llama al instructor en lugar de guardar una posición de la puerta.
    use(Location::Gym,592);
    CHECK(game.training.active()&&game.training.knocked);
}
static void checkShopRemarks(const Coast& source){
    using namespace store;
    auto visit=loadGame(saveGame(source));
    CHECK(visit&&visit->location==Location::Store);
    auto& owner=visit->shop;
    CHECK(!owner.away&&!owner.active()&&owner.spade.paid);
    auto advance=[&](int steps){for(int i=0;i<steps;++i)visit->step();};
    auto resumeFor=[&](int steps){
        auto saved=saveGame(*visit);
        CHECK(!saved.empty());
        auto copy=loadGame(saved);
        CHECK(copy&&copy->location==Location::Store&&saveGame(*copy)==saved);
        const auto& other=copy->shop;
        for(int i=0;i<=steps;++i){
            CHECK(owner.greeting==other.greeting&&owner.greetingMessage==other.greetingMessage);
            CHECK(owner.visitSeed==other.visitSeed&&owner.errand==other.errand);
            CHECK(owner.remarkSeed==other.remarkSeed&&owner.waitForRemark==other.waitForRemark);
            CHECK(visit->training.record.scriptRandom==copy->training.record.scriptRandom);
            CHECK(owner.afterBell==other.afterBell);
            CHECK(owner.remarks.remainingPages()==other.remarks.remainingPages());
            if(!owner.remarks.empty()){
                const auto& a=owner.remarks.current();
                const auto& b=other.remarks.current();
                CHECK(a.text==b.text&&a.voice==b.voice&&a.pose==b.pose&&a.cue==b.cue&&a.duration==b.duration);
            }
            if(i<steps){visit->step();copy->step();}
        }
    };
    owner.visitSeed=Shop::initialSeed;
    owner.arrive(false,1);
    advance(15);
    CHECK(owner.greeting==18&&owner.remarks.empty());
    resumeFor(18);
    CHECK(owner.greetingMessage&&!owner.remarks.empty());
    CHECK(owner.remarks.current().text==store::lines.at(Cue::welcome).front());
    advance(owner.remarks.current().duration/2);
    resumeFor(owner.remarks.current().duration);
    CHECK(!owner.greetingMessage&&owner.remarks.empty()&&owner.waitForRemark==453);

    owner.visitSeed=Shop::initialSeed;
    owner.errand=true;
    owner.arrive(false,1);
    advance(33);
    CHECK(!owner.errand&&owner.greetingMessage&&!owner.remarks.empty());
    const auto& greeting=store::lines.at(Cue::whereGone);
    CHECK(owner.remarks.current().text==greeting.at(0));
    advance(owner.remarks.current().duration+5);
    CHECK(!owner.remarks.empty()&&owner.remarks.current().text==greeting.at(1));
    int remaining=0;
    for(auto queued=owner.remarks;!queued.empty();queued.advance())remaining+=queued.current().duration;
    resumeFor(remaining+150);
    CHECK(!owner.greetingMessage&&owner.remarks.empty()&&owner.waitForRemark==303);
    resumeFor(owner.waitForRemark);
    CHECK(!owner.greetingMessage&&!owner.remarks.empty());
    auto seed=visit->training.record.scriptRandom;
    advance(owner.remarks.current().duration/2);
    resumeFor(650);
    CHECK(visit->training.record.scriptRandom!=seed);
    owner.quiet();
    const Point counter{290,110},spade{270,175},coins{170,155};
    auto keeper=owner.hit(counter);
    CHECK(keeper&&keeper->id==408);
    CHECK(visit->suggestedVerb(408)==Verb::Talk);
    CHECK(visit->suggestedVerb(410)==Verb::Look);
    auto title=[&](Point cursor){
        visit->actions.cursor=cursor;
        return visit->commandTitle();
    };
    visit->key('w');
    CHECK(title(spade)==U"Ir a");
    visit->key('t');
    CHECK(title(spade)==U"Hablar a");
    visit->key('g');
    visit->click(spade);
    CHECK(title({120,25})==U"Dar pala a");
    const Point exitDoor{75,109};
    CHECK(owner.hit(exitDoor)&&owner.hit(exitDoor)->id==401);
    CHECK(title(exitDoor)==U"Dar pala a");
    CHECK(title(counter)==U"Dar pala a "+keeper->name);
    visit->key('l');
    CHECK(visit->food.selected==-1&&!visit->spadeSelected);
    CHECK(title(spade)==U"Mirar pala");
    CHECK(title(counter)==U"Mirar "+keeper->name);
    visit->key('u');
    visit->click(spade);
    CHECK(visit->spadeSelected&&title(spade)==U"Usar pala con");
    CHECK(title(counter)==U"Usar pala con "+keeper->name);
    visit->key('l');
    CHECK(!visit->spadeSelected&&title(counter)==U"Mirar "+keeper->name);
    {
        auto aboard=loadGame(saveGame(*visit));
        CHECK(aboard);
        aboard->location=Location::Deck;
        aboard->cabin.page=2;
        aboard->voodoo.chicken=true;
        aboard->key('u');
        aboard->click({165,155});
        CHECK(aboard->commandTitle()==U"Usar pollo de goma en");
        aboard->click({80,193});
        CHECK(aboard->food.selected==-1);
        aboard->location=Location::Galley;
        aboard->shop.mintBought=true;
        aboard->key('u');
        aboard->click({165,193});
        CHECK(aboard->commandTitle()==U"Usar pastillas de menta con");
    }
    CHECK(visit->purse.balance>0);
    visit->key('g');
    visit->click(coins);
    CHECK(visit->food.selected==497);
    CHECK(title(counter)==U"Dar "+visit->purse.name()+U" a "+keeper->name);
    visit->key('w');
    CHECK(visit->food.selected==-1&&title(counter)==U"Ir a "+keeper->name);
    auto visible=[&](Point p,int id){
        auto hit=owner.hit(p);
        return hit&&hit->id==id;
    };
    CHECK(!visible({250,108},412)&&!visible({267,115},932));
    for(int tick=0;tick<452;++tick)visit->step();
    CHECK(owner.remarks.empty());
    visit->step();visit->draw();
    CHECK(!owner.remarks.empty()&&!owner.active()&&!saveGame(*visit).empty());
    visit->key('g');
    visit->click({270,175});
    CHECK(visit->actions.selected==Verb::Give&&visit->food.selected==410);
    visit->click({290,110});
    visit->step();
    CHECK(owner.remarks.empty());
    for(int i=0;i<280&&!owner.active();++i)visit->step();
    CHECK(owner.active()&&owner.pages.current().text==store::lines.at(Cue::returnShovel).front());
    visit->skip();
    owner.away=true;
    CHECK(visible({250,108},412)&&visible({267,115},932));
    for(int i=0;i<700;++i)owner.browseStep(false,visit->training.record.scriptRandom);
    CHECK(owner.remarks.empty());
    owner.away=false;
    owner.blade.paid=true;
    bool warning=false;
    for(int n=0;n<200;++n){
        owner.caughtLeaving=n>=100;
        owner.remarks.clear();owner.waitForRemark=1;
        owner.browseStep(false,visit->training.record.scriptRandom);
        CHECK(!owner.remarks.empty()&&owner.waitForRemark>=303&&owner.waitForRemark<=603&&(owner.waitForRemark-3)%30==0);
        const auto& text=owner.remarks.current().text;
        CHECK(text!=store::lines.at(Cue::sale).front()&&text!=store::lines.at(Cue::bargain).front());
        if(text==store::lines.at(Cue::steal).front()){CHECK(owner.caughtLeaving);warning=true;}
    }
    CHECK(warning);
    auto remembered=loadGame(saveGame(source));
    remembered->shop.caughtLeaving=true;
    auto restored=loadGame(saveGame(*remembered));
    CHECK(restored&&restored->shop.caughtLeaving);
}
static void checkShopArrival(){
    using store::Cue;
    // EN 30 y LS 205 medidos en la puerta 446. La segunda visita usa
    // el mismo código y consume solo el sorteo de presencia.
    {
        store::Shop first;
        isla::ScriptRandom draws{3615332534u,2366430277u};
        first.visit(false,draws);
        CHECK((first.away&&first.safe&&draws==isla::ScriptRandom{223589930u,3388828300u}));
        for(int i=0;i<4;++i)CHECK(first.safe->demonstration(i).count=="2343"[i]-'0');
        first.visit(false,draws);
        CHECK((!first.away&&draws==isla::ScriptRandom{1404447279u,2907805313u}));
        for(int i=0;i<4;++i)CHECK(first.safe->demonstration(i).count=="2343"[i]-'0');
        // LS 212 en la primera ranura toma el comentario y la espera antes de SC 156.
        first.quiet();first.waitForRemark=1;
        draws={4017099298u,2862283017u};
        first.browseStep(false,draws);
        CHECK(!first.remarks.empty()&&first.remarks.current().cue==5&&first.waitForRemark==573);
        draws(233);
        CHECK((draws==isla::ScriptRandom{576921708u,2936740353u}));
    }
    store::Shop shop;
    isla::ScriptRandom random;
    auto read=[&](Cue key){
        for(const auto& line:store::lines.at(key)){
            CHECK(!shop.remarks.empty()&&shop.remarks.current().text==line);
            shop.remarks.advance();
        }
    };
    auto greet=[&]{
        shop.visitSeed=store::Shop::initialSeed;
        shop.arrive(false,1);
        for(int i=0;i<32;++i)shop.browseStep(false,random);
        CHECK(!shop.away&&shop.remarks.empty());
        shop.browseStep(false,random);
        CHECK(!shop.active()&&!shop.errand);
    };
    greet();read(Cue::welcome);
    shop.caughtLeaving=true;
    greet();read(Cue::watching);
    for(int count:{0,1}){
        shop.interceptions=count;shop.errand=true;
        greet();read(Cue::whereGone);read(Cue::goneAgain);
        read(count?Cue::warning:Cue::repeatWarning);
        CHECK(shop.remarks.empty());
    }
    shop.errand=true;shop.arrive(true,1);
    for(int tick=0;tick<600;++tick)shop.browseStep(false,random);
    CHECK(shop.away&&shop.remarks.empty()&&shop.errand);
    bool absent=false,present=false;
    for(int n=0;n<40;++n){
        shop.visit(false,random);
        absent|=shop.away;present|=!shop.away;
    }
    CHECK(absent&&present);
}
static void checkShopBell(Coast& visit,bool skipSpeaking=false,bool skipWalking=false){
    using store::Cue;
    auto& shop=visit.shop;
    auto& pages=shop.pages;
    bool repeated=shop.rang,errand=shop.errand;
    CHECK(shop.away&&!shop.active()&&shop.hasCredit());
    visit.click({268,117},true);
    for(int t=0;t<240&&!shop.active();++t)visit.step();
    CHECK(shop.active()&&!visit.trail.room()&&!visit.trail.music);
    CHECK(visit.effects.playing(sounds::effect0021));
    for(int t=0;t<51;++t){
        if(t==0||t==32||t==33||t==50)visit.skip();
        CHECK(shop.active()&&shop.away==(t<33)&&pages.empty());
        if(t>=33)CHECK((shop.open&&shop.owner.pos==Point{80,126}));
        CHECK(saveGame(visit).empty());
        visit.step();
    }
    auto read=[&](Cue cue){
        for(const auto& text:store::lines.at(cue)){
            CHECK(!pages.empty()&&pages.current().voice==Voice::Other&&pages.current().text==text);
            visit.draw();
            visit.click({15,15});
        }
    };
    auto greeting=repeated?Cue::youAgain:Cue::neverFails;
    CHECK(!pages.empty()&&pages.current().text==store::lines.at(greeting).front());
    if(skipSpeaking)visit.skip();
    else{
        read(greeting);
        for(int t=0;t<10&&shop.owner.path.empty()&&pages.empty();++t)visit.step();
        CHECK(!shop.owner.path.empty());
        if(skipWalking)visit.skip();
        else{
            for(int t=0;t<180&&pages.empty();++t)visit.step();
            CHECK((shop.owner.pos==Point{289,135}));
            if(errand)read(Cue::masterSays);
        }
    }
    for(int t=0;t<10&&pages.empty();++t)visit.step();
    read(Cue::ask);
    CHECK(shop.menu==store::Shop::Menu::Ask&&pages.empty()&&!shop.options(visit.purse).empty());
    CHECK((shop.owner.pos==Point{289,135}&&shop.owner.path.empty()));
    CHECK(!shop.open&&!shop.away&&!shop.errand&&shop.rang&&shop.hasCredit());
    visit.skip();
    auto saved=saveGame(visit);
    CHECK(!saved.empty()&&saved.find("@ERRAND")==std::string::npos);
    auto restored=loadGame(saved);
    CHECK(restored&&!restored->shop.errand&&restored->shop.rang&&restored->shop.hasCredit());
    CHECK(shop.afterBell&&restored->shop.afterBell&&saveGame(*restored)==saved);
}
static void checkShopInterceptions(const Coast& source){
    using store::Cue;
    constexpr Cue warnings[]={Cue::search,Cue::caughtAgain,Cue::keelhaul,Cue::cheap,
                              Cue::heart,Cue::funny,Cue::comeHere};
    auto before=saveGame(source);
    CHECK(!before.empty()&&before.find("@CAUGHT")==std::string::npos);
    // El formato anterior a @MELEEORDER terminaba aquí con @CAUGHT.
    auto old=before.substr(0,before.find(" @MELEEORDER "));
    auto legacy=loadGame(old+" @CAUGHT");
    CHECK(legacy&&legacy->shop.caughtLeaving&&legacy->shop.interceptions==0);
    CHECK(!loadGame(old+" @CAUGHT:8"));
    auto attempt=[&](bool following,int count,bool caught){
        auto visit=loadGame(before);
        CHECK(visit&&visit->shop.spade.due()&&!visit->shop.rang);
        visit->shop.away=visit->shop.open=true;
        visit->shop.caughtLeaving=caught;
        visit->shop.interceptions=count;
        if(following)visit->trail.start();
        auto saved=saveGame(*visit);
        visit=loadGame(saved);
        CHECK(visit&&visit->shop.interceptions==count&&visit->shop.caughtLeaving==caught);
        CHECK(bool(visit->trail.room())==following);
        auto& shop=visit->shop;
        auto tick=[&]{
            visit->step();
            CHECK(visit->location==Location::Store&&!shop.rang&&!visit->effects.playing(sounds::effect0021));
            CHECK(shop.spade.due()&&visit->purse.balance==source.purse.balance);
        };
        auto read=[&](Cue cue){
            for(const auto& line:store::lines.at(cue)){
                for(int t=0;t<360&&shop.pages.empty();++t)tick();
                CHECK(!shop.pages.empty()&&shop.pages.current().voice==Voice::Other);
                CHECK(shop.pages.current().text==line&&saveGame(*visit).empty());
                visit->draw();
                visit->click({15,15});
            }
        };
        visit->click({75,109});
        if(following)read(warnings[std::min(count,6)]);
        else{read(Cue::aha);read(caught?Cue::repeatThief:Cue::thief);}
        int expected=std::min(7,count+int(following));
        read(expected>1?Cue::payNow:Cue::paySingle);
        for(int t=0;t<180&&(shop.menu!=store::Shop::Menu::Ask||!visit->hero.path.empty());++t)tick();
        CHECK(shop.menu==store::Shop::Menu::Ask&&shop.pages.empty());
        CHECK((shop.owner.pos==Point{289,135}&&visit->hero.pos==Point{232,135}));
        CHECK(!shop.away&&!shop.rang&&shop.caughtLeaving&&shop.interceptions==expected);
        CHECK(!visit->trail.room()&&!visit->trail.music&&visit->hero.path.empty());
        CHECK(shop.spade.due()&&visit->purse.balance==source.purse.balance);
        visit->skip();
        auto state=saveGame(*visit);
        auto tag=expected?" @CAUGHT:"+std::to_string(expected):std::string(" @CAUGHT");
        CHECK(state.find(tag+" @MELEEORDER ")!=std::string::npos);
        auto restored=loadGame(state);
        CHECK(restored&&restored->shop.caughtLeaving&&restored->shop.interceptions==expected);
        CHECK(saveGame(*restored)==state);
    };
    attempt(false,0,false);
    attempt(false,0,true);
    attempt(false,2,true);
    for(int count=0;count<=7;++count)attempt(true,count,count>0);
}
static void checkShopGift(const Coast& source,Point item,store::Cue reply){
    using enum store::Cue;
    auto saved=saveGame(source);
    auto visit=loadGame(saved);
    CHECK(visit&&visit->location==Location::Store&&!visit->shop.away);
    auto& shop=visit->shop;
    auto& pages=shop.pages;
    if(reply==ask)CHECK(shop.spade.due());
    if(reply==returnShovel)CHECK(shop.spade.paid&&shop.spade.held);
    if(reply==purpose)CHECK(visit->purse.balance>0);
    if(reply==cash)CHECK(visit->excavation.complete);
    if(reply==fool||reply==refuse){
        if(reply==fool)CHECK(shop.hasCredit());
        else CHECK(shop.mintBought&&!visit->prison.fresh);
        visit->click({82,192});
        CHECK(visit->estateState.showLoot);
    }
    visit->key('g');
    visit->click(item);
    CHECK(visit->actions.selected==Verb::Give);
    visit->click({290,110});
    for(int tick=0;tick<280&&pages.empty();++tick)visit->step();
    auto read=[&](store::Cue cue,Voice speaker){
        for(const auto& line:store::lines.at(cue)){
            CHECK(!pages.empty()&&pages.current().voice==speaker&&pages.current().text==line);
            visit->draw();
            visit->click({15,15});
        }
    };
    if(reply==fool){
        read(fool,Voice::Player);
        CHECK(store::lines.at(retort).size()==2);
        read(retort,Voice::Other);
    }else read(reply,Voice::Other);
    CHECK(pages.empty());
    if(reply==ask){
        CHECK(shop.menu==store::Shop::Menu::Ask);
        auto talk=loadGame(saved);
        CHECK(talk);
        talk->key('t');
        talk->click({290,110});
        for(int tick=0;tick<280&&!talk->shop.active();++tick)talk->step();
        CHECK(talk->shop.menu==store::Shop::Menu::Ask);
        if(!talk->shop.pages.empty())talk->skip();
        auto choices=shop.options(visit->purse);
        CHECK(!choices.empty()&&choices.front()==shovel&&choices==talk->shop.options(talk->purse));
    }
    CHECK(visit->purse.balance==source.purse.balance&&visit->purse.spentFlags==source.purse.spentFlags);
    CHECK(shop.spade.held==source.shop.spade.held&&shop.spade.paid==source.shop.spade.paid);
    CHECK(shop.hasCredit()==source.shop.hasCredit()&&visit->excavation.complete==source.excavation.complete);
    CHECK(shop.mintBought==source.shop.mintBought&&visit->prison.fresh==source.prison.fresh);
}
// Pulsar Escape antes del turno del guion, desde el segundo ciclo hasta la entrega.
static void treasureSkips(bool trace){
    using enum dig::Excavation::Phase;
    auto scene=std::make_unique<Coast>();
    auto& screen=scene->screen;
    auto& effects=scene->effects;
    auto& live=scene->excavation;
    screen.camera=176;
    live.begin(screen);
    const int period=isla::ScriptClock::cycles(1);
    auto step=[&](dig::Excavation& dig){
        for(int i=0;i<period;++i)dig.step(screen,effects);
    };
    int cycle=0;
    while(live.active()){
        CHECK(++cycle<900);
        auto branch=live;
        const int left=screen.camera;
        const bool armed=branch.phase<Return;
        branch.skip(screen,effects);
        if(!armed)step(branch);
        int elapsed=0;
        if(trace)std::cout<<cycle<<" "<<left;
        while(branch.active()){
            CHECK(branch.pages.empty()&&!branch.complete&&elapsed<41);
            CHECK((branch.actor.pos==Point{392,108}));
            int pose=branch.actor.pose;
            if(trace)std::cout<<" "<<screen.camera<<" "<<pose;
            auto phase=branch.phase;
            int camera=screen.camera;
            branch.skip(screen,effects);
            CHECK(branch.phase==phase&&camera==screen.camera);
            step(branch);
            ++elapsed;
        }
        CHECK(branch.complete&&screen.camera==176);
        if(armed)CHECK(elapsed==18+(176-left)/8);
        if(trace)std::cout<<"\n";
        screen.camera=left;
        step(live);
    }
    CHECK(cycle==443);
}
static void checkExcavation(Coast& game){
    treasureSkips(false);
    using Phase=dig::Excavation::Phase;
    auto skipped=loadGame(saveGame(game));
    CHECK(skipped&&skipped->shop.spade.held);
    {
        auto saved=saveGame(game);
        auto tag=saved.find(" @FOLLOW ");
        CHECK(tag!=std::string::npos);
        auto legacy=saved.substr(0,tag);
        CHECK(loadGame(legacy+"\n"));
        CHECK(!loadGame(legacy+" @FOLLOW 7 0 0\n"));
        CHECK(!loadGame(legacy+" @FOLLOW 184 1 1\n"));
        CHECK(!loadGame(legacy+" @FOLLOW 16 1 3\n"));
        auto mid=loadGame(legacy+" @FOLLOW 96 1 2\n");
        CHECK(mid&&mid->screen.camera==96);
        auto resumed=loadGame(saveGame(*mid));
        CHECK(resumed&&resumed->followCamera.tracking&&resumed->followCamera.wait==2);
        for(int tick=0;tick<36;++tick){
            mid->step();resumed->step();
            CHECK(mid->screen.camera==resumed->screen.camera);
        }
        CHECK(mid->screen.camera==176);
    }
    auto run=[](Coast& scene,bool skip){
        auto& dig=scene.excavation;
        auto& effects=scene.effects;
        // En esta prueba no hay dispositivo de audio que consuma las escenas previas.
        effects=audio::Effects{};
        auto acquired=[&]{return scene.barTalk.memory.trials[2]==tavern::Progress::Acquired;};
        scene.click({270,175});
        CHECK(scene.spadeSelected);
        scene.click({392-scene.screen.camera,110});
        for(int i=0;i<120&&!dig.active();++i)scene.step();
        CHECK(dig.active()&&saveGame(scene).empty());
        int finish=0,putAway=0,panTicks=0;
        bool digging=false,search=false,raise=false,lower=false,shovel=false;
        const isla::SoundCostume ladder(shore::ladder);
        for(int cycle=0;cycle<8;++cycle)
            CHECK(ladder.soundAfter(6*4+Front,cycle)==(cycle==1||cycle==5));
        for(int i=0;i<1800&&dig.active();++i){
            CHECK(!dig.complete&&!acquired());
            CHECK(!effects.playing(sounds::effect0059)&&!effects.playing(sounds::effect0060));
            CHECK(!dig.soundRequest());
            if(i%5==0)scene.draw();
            switch(dig.phase){
                case Phase::Dig:
                    if(!digging&&dig.elapsed==12){
                        auto pose=dig.currentPose();
                        CHECK(pose.sampleLayers(pose.costume)[1]==4);
                        digging=true;
                        if(skip){
                            scene.skip();
                            CHECK(dig.phase==Phase::BeforeFinish&&!dig.complete&&!acquired());
                            CHECK(!effects.playing(sounds::effect0059));
                        }
                    }
                    break;
                case Phase::PanLeft:
                    CHECK(scene.screen.camera==176-8*(1+dig.elapsed/3));
                    ++panTicks;
                    break;
                case Phase::Search:CHECK(dig.actor.pose==11);search=true;break;
                case Phase::Raise:CHECK(dig.actor.pose==7);raise=true;break;
                case Phase::Lower:CHECK(dig.actor.pose==8);lower=true;break;
                case Phase::Finish:
                    CHECK(dig.actor.pose==8);
                    ++finish;
                    if(dig.elapsed==27){
                        auto pose=dig.currentPose();
                        CHECK(pose.sampleLayers(pose.costume)[1]==-1);
                        shovel=true;
                    }
                    break;
                case Phase::PutAway:CHECK(dig.actor.pose==7);++putAway;break;
                default:break;
            }
            if(skip&&digging){
                auto phase=dig.phase;
                int elapsed=dig.elapsed;
                scene.skip();
                CHECK(dig.phase==phase&&dig.elapsed==elapsed&&!dig.complete&&!acquired());
            }
            scene.step();
        }
        CHECK(panTicks==(skip?0:66));
        CHECK(digging&&shovel&&finish==30&&putAway==21);
        CHECK(search!=skip&&raise!=skip&&lower!=skip);
        CHECK(!effects.playing(sounds::effect0059)&&!effects.playing(sounds::effect0060));
        CHECK(dig.phase==Phase::Idle&&dig.complete&&acquired());
        scene.draw();
    };
    run(*skipped,true);
    run(game,false);
}
static void checkDockLights(const Coast& source){
    auto visit=loadGame(saveGame(source));
    CHECK(visit&&visit->location==Location::Dock);
    auto& g=*visit;
    auto& s=g.screen;
    CHECK(s.lights==11);
    {
        auto pan=loadGame(saveGame(source));
        CHECK(pan);
        pan->hero.pos={268,132};
        pan->screen.camera=0;
        pan->followCamera={};
        auto& pages=pan->talk.pages;
        pages.say(Voice::Player,U"Primera",0,90);
        pages.say(Voice::Player,U"Segunda",0,90);
        pan->step();
        CHECK(pan->screen.camera==8&&pan->followCamera.moved);
        CHECK(pages.remainingPages()==1&&pages.current().text==U"Segunda");
        for(int i=1;i<39;++i){
            pan->step();
            CHECK(pan->followCamera.moved&&pages.current().duration==90);
        }
        CHECK(pan->screen.camera==104&&!pan->followCamera.tracking);
        pan->step();
        CHECK(!pan->followCamera.moved&&pages.current().duration==90);
        pan->step();
        CHECK(pages.current().duration==89);
        pages.clear();
        pan->screen.camera=0;
        pan->step();
        auto resumed=loadGame(saveGame(*pan));
        CHECK(resumed&&resumed->followCamera.moved);
    }
    auto frame=[&](int lights){
        s.lights=lights;
        g.draw();
        return std::vector<isla::Color>(s.pixels.begin(),s.pixels.begin()+320*144);
    };
    auto normal=frame(11),background=frame(2),actors=frame(8),dark=frame(0);
    CHECK(normal==background&&actors==dark);
    int scenePixels=0,actorPixels=0;
    for(size_t i=0;i<normal.size();++i){
        if(dark[i]!=s.palette[0]){
            CHECK(normal[i]==dark[i]);
            ++actorPixels;
        }else if(normal[i]!=dark[i])++scenePixels;
    }
    CHECK(scenePixels>1000&&actorPixels>20);
    // El índice 12 se traduce con la paleta del traje incluso a oscuras.
    constexpr isla::Byte sample[]={0,12,1};
    constexpr isla::Byte colors[]={0,12,2,3,4,5,6,7,8,9,10,11,1};
    std::fill_n(s.pixels.begin(),3,s.palette[15]);
    s.draw({3,1,sample,colors},{0,0,3,1,0,0},{s.camera,0},false,255,0,0);
    CHECK(s.pixels[0]==s.palette[15]&&s.pixels[1]==s.palette[1]&&s.pixels[2]==s.palette[12]);
    s.resetLights();
    CHECK(s.lights==11);
    g.draw();
    CHECK(std::equal(normal.begin(),normal.end(),s.pixels.begin()));

    auto look=[&](){
        g.key('l');g.click({268-s.camera,117});
        for(int i=0;i<180&&g.talk.pages.empty();++i)g.step();
        CHECK(!g.talk.pages.empty());
        g.draw();
    };
    for(int lights:{0,2,8,11}){
        s.lights=lights;
        look();
        if(lights!=0)CHECK(g.talk.pages.current().text==pier::lines.at("posterElection").front());
        else{
            CHECK(g.talk.pages.current().text==U"Está demasiado oscuro.");
            CHECK(std::count(s.pixels.begin(),s.pixels.begin()+320*144,s.palette[15])>30);
        }
        g.skip();
    }
    s.lights=0;
    for(int i=0;i<5&&s.camera>0;++i){
        g.click({10,137});
        for(int t=0;t<150;++t)g.step();
    }
    CHECK(g.location==Location::Dock&&!s.camera&&!s.lights);
    g.click({15,75});
    for(int i=0;i<480&&g.location==Location::Dock;++i)g.step();
    CHECK(g.location==Location::Lookout&&s.lights==11);
}
// LS 208 y SC 47. Recorrido del actor 5 en partida_web_calle.py.
static void checkStreetDoor(){
    FootTraffic traffic;
    traffic.next=2;traffic.delay=360;
    auto& p=traffic.walkers[1];
    p.actor.facing=Back;
    p.source=453;p.target=452;p.variant=3;p.shirt=11;p.trousers=3;p.hair=16;
    p.begin();
    for(int t=0;t<=58;++t){
        CHECK(p.door(453)==(t<3));
        CHECK(p.door(452)==(55<=t&&t<=57));
        CHECK(p.visible()==(t>0&&t<56));
        if(t==1)CHECK((p.actor.pos==Point{133,82})&&p.actor.facing==Back);
        if(t==3)CHECK((p.actor.pos==Point{133,82})&&p.actor.facing==Left);
        if(t==4)CHECK((p.actor.pos==Point{133,82})&&p.actor.facing==Front);
        if(t==11)CHECK((p.actor.pos==Point{135,86})&&p.actor.facing==Right);
        if(t==23)CHECK((p.actor.pos==Point{162,88})&&p.actor.walkFrame==12);
        if(t==54)CHECK((p.actor.pos==Point{234,88})&&p.actor.walkFrame<0);
        std::stringstream save;
        traffic.write(save);
        FootTraffic restored;
        CHECK(restored.read(save));
        const auto& q=restored.walkers[1];
        CHECK(q.phase==p.phase&&q.actor.facing==p.actor.facing);
        if(p.active())CHECK(q.actor.pos==p.actor.pos&&q.actor.walkFrame==p.actor.walkFrame);
        for(int i=0;i<3;++i)p.step();
    }
    CHECK(!p.active());
    p.source=454;p.target=456;p.begin();
    CHECK(p.actor.facing==Right);
    std::istringstream bad("R 0 168 1 1 0 100 0 H 2 4 2 2 2 -1 -1 -1 -1 -1");
    CHECK(!traffic.read(bad));
}
static void checkFootTraffic(const Coast& streetGame){
    checkStreetDoor();
    auto visit=loadGame(saveGame(streetGame));
    CHECK(visit&&visit->location==Location::Street);
    auto& traffic=visit->town.traffic;
    traffic.reset();
    CHECK(!traffic.started()&&!traffic.visible());
    // SC 47 cede hasta el primer ciclo posterior a los 10..16 segundos.
    traffic.step(true);
    std::array<bool,8> sources{},targets{};
    bool rendered=false;
    visit->draw();
    for(int turn=0;turn<100;++turn){
        int wait=traffic.delay;
        CHECK(wait>=303&&wait<=483&&wait%30==3);
        auto& walker=traffic.walkers[turn%5];
        for(int tick=1;tick<wait;++tick){
            traffic.step(true);
            CHECK(!walker.active());
        }
        traffic.step(true);
        CHECK(walker.active());
        if(turn%5==4){
            // Reconstruir cada relevo, incluso cuando la partida ya lleva varias vueltas.
            std::stringstream data;
            traffic.write(data);
            FootTraffic replay;
            CHECK(replay.read(data));
            CHECK(replay.rolls==traffic.rolls&&replay.next==traffic.next&&replay.delay==traffic.delay);
            const auto& copy=replay.walkers[turn%5];
            CHECK(copy.source==walker.source&&copy.target==walker.target&&copy.variant==walker.variant);
            CHECK(copy.actor.pos==walker.actor.pos&&copy.phase==walker.phase);
        }
        int from=walker.source,to=walker.target;
        CHECK(from>=453&&from<=459&&from!=457);
        CHECK(to>=452&&to<=459&&to!=457&&to!=from);
        sources[from-452]=targets[to-452]=true;
        bool entrance=false,exit=false,seen=false;
        // Las rutas más largas pueden coexistir. Seguir esta hasta la salida.
        auto run=traffic;
        auto& current=run.walkers[turn%5];
        for(int t=0;t<1536&&current.active();++t){
            entrance|=run.door(from);
            exit|=run.door(to);
            if(current.visible()){
                CHECK(run.visible());
                seen=true;
                if(!rendered){
                    auto& screen=visit->screen;
                    screen.camera=isla::FollowCamera::initial(current.actor.pos.x,street::background.width);
                    screen.pixels.fill(0);
                    run.draw(screen);
                    rendered=std::any_of(screen.pixels.begin(),screen.pixels.end(),[](auto p){return p!=0;});
                }
            }
            current.step();
        }
        CHECK(seen&&!current.active());
        CHECK(from>456||entrance);
        CHECK(to>456||exit);
    }
    CHECK(rendered&&targets[0]);
    for(int id:{453,454,455,456,458,459})CHECK(sources[id-452]&&targets[id-452]);

    traffic.reset();
    for(int tick=0;tick<600&&!traffic.visible();++tick)visit->step();
    CHECK(traffic.visible());
    auto data=saveGame(*visit);
    auto tag=data.find(" TRAFFIC");
    CHECK(tag!=std::string::npos);
    CHECK(!loadGame(data.substr(0,tag)+" TRAFFIC 0 1"));
    CHECK(!loadGame(data.substr(0,tag)+" TRAFFIC 168 4800"));
    auto legacy=loadGame(data.substr(0,tag));
    CHECK(legacy&&!legacy->town.traffic.started());
    auto restored=loadGame(data);
    CHECK(restored&&restored->town.traffic.visible());
    auto state=[](const FootTraffic& t){
        std::ostringstream stream;
        t.write(stream);
        return stream.str();
    };
    CHECK(state(traffic)==state(restored->town.traffic));
    visit->draw();
    restored->draw();
    auto drawTraffic=[](Coast& game){
        auto& screen=game.screen;
        screen.camera=std::clamp(game.town.traffic.walkers[0].actor.pos.x-160,0,street::background.width-320);
        screen.pixels.fill(0);
        game.town.traffic.draw(screen);
    };
    drawTraffic(*visit);
    drawTraffic(*restored);
    CHECK(visit->screen.pixels==restored->screen.pixels);
    visit->barTalk.memory.trials.fill(tavern::Progress::Acquired);
    visit->step();
    restored->location=Location::Dock;restored->hero.pos=dock::approach436;
    restored->step();
    for(auto* t:{&traffic,&restored->town.traffic}){
        CHECK(!t->started()&&!t->visible());
        for(auto& walker:t->walkers)CHECK(!walker.active());
        for(int id=452;id<=456;++id)CHECK(!t->door(id));
    }
}
static void checkHighTraffic(const Coast& highStreetGame){
    for(bool avoidAlley:{true,false}){
        auto visit=loadGame(saveGame(highStreetGame));
        CHECK(visit&&visit->location==Location::HighStreet);
        visit->encounter.met=!avoidAlley;
        auto& traffic=visit->town.traffic;
        traffic.reset();
        visit->step();
        CHECK(traffic.started());
        std::array<bool,6> sources{},targets{},exits{};
        // LS 200 reutiliza los cinco actores. Un trayecto largo puede solaparse con el siguiente.
        for(int turn=0;turn<80;++turn){
            int wait=traffic.delay;
            CHECK(wait>=183&&wait<=273&&wait%30==3);
            // Punto de control de calle_alta.py. El registro del navegador
            // se toma con los doce últimos pasos de esta espera pendientes.
            if(!avoidAlley&&turn==19){
                CHECK(wait==183&&traffic.next==4);
                CHECK((traffic.rolls==isla::ScriptRandom{2646784881u,3797711706u}));
            }
            auto& walker=traffic.walkers[turn%5];
            for(int tick=0;tick<wait;++tick){
                CHECK(!walker.active());
                for(auto& other:traffic.walkers){
                    if((other.phase==FootTraffic::Passer::Leaving||other.phase==FootTraffic::Passer::Closing)
                        &&(other.target==4||other.target==5)){
                        CHECK(traffic.door(other.target==4?447:446));
                        exits[other.target]=true;
                    }
                }
                traffic.stepHigh(true,avoidAlley);
            }
            CHECK(walker.active());
            int from=walker.source,to=walker.target;
            CHECK(from>=0&&from<6&&to>=0&&to<6&&from!=to);
            if(!avoidAlley&&turn==19)CHECK(from==5&&to==4);
            CHECK(!avoidAlley||(from!=1&&to!=1));
            sources[from]=targets[to]=true;
            if(from>=4)CHECK(traffic.door(from==4?447:446));
            if(turn==17){
                auto data=saveGame(*visit);
                CHECK(data.find(" TRAFFIC")!=std::string::npos);
                auto restored=loadGame(data);
                CHECK(restored&&restored->location==Location::HighStreet);
                CHECK(restored->encounter.met==!avoidAlley);
                auto& replay=restored->town.traffic;
                CHECK(replay.next==traffic.next&&replay.delay==traffic.delay&&replay.rolls==traffic.rolls);
                for(size_t i=0;i<traffic.walkers.size();++i){
                    auto& original=traffic.walkers[i];
                    auto& copy=replay.walkers[i];
                    CHECK(copy.phase==original.phase);
                    if(!original.active())continue;
                    CHECK(copy.source==original.source&&copy.target==original.target);
                    CHECK(copy.actor.pos==original.actor.pos&&copy.variant==original.variant);
                }
                CHECK(saveGame(*restored)==data);
            }
        }
        for(int i=0;i<6;++i){
            bool allowed=i!=1||!avoidAlley;
            CHECK(sources[i]==allowed&&targets[i]==allowed);
        }
        CHECK(exits[4]&&exits[5]);
        traffic.stepHigh(false,avoidAlley);
        CHECK(!traffic.started()&&!traffic.visible()&&!traffic.door(446)&&!traffic.door(447));
        for(auto& walker:traffic.walkers)CHECK(!walker.active());
    }
}
// LS 204. Un Escape durante el saludo o durante una despedida elegida.
// Repetirlo en cada ciclo hasta que el guion devuelve el control.
static void checkReservationEscape(bool trace=false){
    for(bool farewell:{false,true})for(int repeat=0;repeat<=16;++repeat){
        Reservation r;
        r.begin();
        if(farewell){
            r.pages.advance();
            r.choose(1);
            r.pages.advance();
            for(int t=0;t<3;++t)r.step();
            CHECK(r.pages.current().text==alley::lines.at("reserve094C").front());
            CHECK(r.pages.current().duration==42);
        }
        r.skip();
        for(int tick=0;tick<=48;++tick){
            if(tick>0){
                if(tick==3*repeat)r.skip();
                r.step();
            }
            int left=r.pages.empty()?0:r.pages.current().duration;
            CHECK(left==std::max(0,45-tick));
            if(left)CHECK(r.pages.current().text==alley::lines.at("reserve094C").front());
            CHECK(r.active()==(tick<48)&&r.memory==0&&r.options().empty());
            if(trace&&tick%3==0)
                std::cout<<farewell<<' '<<repeat<<' '<<tick<<' '<<left<<' '<<r.active()<<'\n';
        }
    }
}
static void checkHighArch(const Coast& game){
    checkReservationEscape();
    auto visit=loadGame(saveGame(game));
    CHECK(visit&&visit->location==Location::HighStreet);
    auto advance=[&](int count){while(count-->0)visit->step();visit->draw();};
    auto walk=[&](int x,int y){
        int local=x-visit->screen.camera;
        CHECK(local>=0&&local<320);
        visit->click({local,y});
        advance(200);
        CHECK(visit->location==Location::HighStreet);
    };
    for(int i=0;i<5&&visit->screen.camera>380;++i)walk(visit->screen.camera+18,115);
    walk(380,110);
    CHECK((visit->screen.camera==0&&visit->hero.pos==Point{229,98}));
    CHECK(!visit->town.traffic.started()&&!visit->reservation.active());
    visit=loadGame(saveGame(*visit));
    CHECK(visit&&visit->screen.camera==0);
    walk(270,110);
    CHECK((visit->screen.camera==368&&visit->hero.pos==Point{397,108}));
    CHECK(visit->town.traffic.started());
    debug::trials(*visit);
    auto approach=[&](const char* greeting){
        visit->click({380-visit->screen.camera,110});
        for(int i=0;i<180&&!visit->reservation.active();++i)visit->step();
        visit->draw();
        auto& r=visit->reservation;
        CHECK(r.active()&&!r.pages.empty()&&r.pages.current().text==alley::lines.at(greeting).front());
        CHECK(visit->screen.camera>=368&&!visit->town.traffic.started()&&saveGame(*visit).empty());
        CHECK((visit->hero.pos==Point{413,110}&&visit->highArch.attendant.pos==Point{395,110}));
        CHECK(visit->screen.actorSpeechCenter(visit->hero.pos)==80);
        CHECK(visit->screen.actorSpeechCenter(visit->highArch.attendant.pos)==80);
    };
    auto menu=[&](size_t count,const char* first){
        auto& r=visit->reservation;
        for(int i=0;i<3000&&r.active()&&r.options().empty();++i)visit->step();
        visit->draw();
        CHECK(r.options().size()==count&&r.options().front()==alley::lines.at(first).front());
    };
    auto finish=[&](int memory){
        for(int i=0;i<1500&&visit->reservation.active();++i)visit->step();
        advance(120);
        CHECK(!visit->reservation.active()&&visit->reservation.memory==memory);
        CHECK((visit->hero.pos==Point{479,111}&&visit->screen.camera==368));
        auto saved=saveGame(*visit);
        visit=loadGame(saved);
        CHECK(visit&&visit->reservation.memory==memory&&saveGame(*visit)==saved);
    };
    approach("reserve008F");
    visit->skip();
    CHECK(visit->reservation.pages.current().text==alley::lines.at("reserve094C").front());
    advance(6);
    visit->skip();
    CHECK(visit->reservation.active()&&visit->reservation.pages.current().duration==39);
    advance(41);
    CHECK(visit->reservation.active()&&visit->reservation.pages.empty()&&visit->hero.path.empty());
    CHECK(saveGame(*visit).empty());
    advance(1);
    CHECK(!visit->reservation.active()&&!visit->hero.path.empty());
    CHECK((visit->hero.path.back()==Point{479,111}));
    finish(0);
    approach("reserve008F");
    menu(2,"reserve011E");
    visit->key('1');
    menu(2,"reserve0217");
    visit->key('2');
    finish(1);
    approach("reserve008F");
    menu(2,"reserve00BC");
    visit->key('1');
    menu(3,"reserve036B");
    CHECK(visit->reservation.memory==3);
    visit->key('1');
    menu(2,"reserve03BA");
    visit->key('1');
    menu(3,"reserve0564");
    visit->key('1');
    menu(2,"reserve080F");
    visit->key('2');
    finish(3);
    approach("reserve006D");
    menu(2,"reserve03BA");
    visit->key('2');
    menu(2,"reserve080F");
    visit->key('1');
    finish(7);
    approach("reserve001E");
    finish(7);
}
static void checkFoyerForeground(){
    // LS 200–202 usan el centro de cámara en bloques de ocho píxeles.
    auto check=[](int scroll,std::array<int,5> x){
        constexpr int y[]={0,61,143,157,149};
        for(int i=0;i<5;++i){
            auto p=estate::Estate::foregroundPosition(i,scroll);
            CHECK(p.x==x[i]&&p.y==y[i]);
        }
    };
    check(0,{491,31,16,612,687});
    check(7,{491,31,16,612,687});
    check(8,{486,26,11,606,684});
    check(160,{391,-69,-84,492,627});
    check(320,{291,-169,-184,372,567});
}
static void checkOfficeStopped(const Coast& game){
    const auto& fx=game.office.fx;
    CHECK(!game.office.active()&&!fx.running&&!fx.noisy&&!fx.special);
    CHECK(!fx.pose&&!fx.ticks&&!fx.sound);
    CHECK(!game.effects.playing(sounds::effect0011)&&!game.effects.playing(sounds::effect0026));
    CHECK(!game.effects.playing(sounds::effect0027));
}
static void checkOfficeEffects(){
    audio::Effects audio;
    estate::OfficeEffects fx;
    fx.start();
    fx.step(200,audio);
    CHECK(fx.running&&fx.noisy&&fx.pose>=6&&fx.pose<=14&&fx.ticks>=12&&fx.ticks<=21&&!(fx.ticks%3));
    CHECK(fx.pos.x>=280&&fx.pos.x<=440&&fx.pos.y>=10&&fx.pos.y<=90);
    CHECK(fx.playing&&audio.playing(*fx.playing));
    for(int left=fx.ticks;left>0;--left)fx.step(200,audio);
    CHECK(!fx.pose&&fx.ticks>=18&&fx.ticks<=33&&!(fx.ticks%3));
    // LS 219 interrumpe las imágenes de LS 207 y deja sonar LS 208.
    for(int pose:{13,14,8}){
        fx.burst(pose,200);
        CHECK(fx.special&&!fx.running&&fx.noisy&&fx.pose==pose&&fx.ticks>=12&&fx.ticks<=21&&!(fx.ticks%3));
        CHECK(fx.pos.x>=320&&fx.pos.x<=400&&fx.pos.y>=60&&fx.pos.y<=100);
        for(int left=fx.ticks;left>0;--left)fx.step(200,audio);
        for(int left=33;left>0;--left){
            CHECK(fx.special&&!fx.pose&&fx.ticks==left);
            fx.step(200,audio);
        }
        CHECK(!fx.special&&fx.running&&fx.pose&&fx.noisy);
    }
    fx.stop(audio,true);
    CHECK(!audio.active());
    for(auto effect:{&sounds::effect0011,&sounds::effect0026,&sounds::effect0027}){
        CHECK(audio.play(*effect));
        fx.stop(audio);
        CHECK(!audio.playing(*effect));
    }
}
static void checkBrokenVase(const Coast& foyer){
    Kitchen kitchen;
    isla::ScriptRandom seed,expected;
    int seen=0;
    for(int repeat=0;repeat<64;++repeat){
        const int choice=expected(5);
        const int delay=3*(choice+1);
        CHECK(kitchen.bubble(seed)&&kitchen.bubbleDelay==delay);
        for(int tick=1;tick<delay;++tick)CHECK(!kitchen.bubble(seed));
        seen|=1<<choice;
    }
    CHECK(seen==31);
    auto advanceAudio=[](auto& game){
        for(int i=0;i<isla::audio::sampleRate/30;++i)game.effects.sample();
    };
    // LS 201 y 202, vuelo 2, con los registros iniciales del generador.
    // En el paso 15 se solicitan 67 y 70, en el 48 solo el aleteo.
    {
        auto flight=std::make_unique<Coast>();
        flight->key('v');
        flight->location=Location::Kitchen;
        flight->food.enter();
        flight->food.gullSeen=flight->food.outside=true;
        flight->food.jumps=2;
        flight->hero.path.clear();
        flight->hero.pos=galley::approach902;
        flight->training.record.scriptRandom={};
        for(int tick=0;tick<=51;++tick){
            flight->step();
            if(tick==0)CHECK(flight->effects.playing(sounds::effect0069));
            if(tick==3)CHECK(flight->effects.playing(sounds::effect0067));
            if(tick==15)CHECK(flight->food.flap&&flight->effects.playing(sounds::effect0070));
            if(tick==48)CHECK(flight->food.flap&&flight->effects.playing(sounds::effect0070));
            if(tick==51)CHECK(!flight->food.flap&&flight->effects.playing(sounds::effect0067));
            advanceAudio(*flight);
        }
    }
    auto visit=loadGame(saveGame(foyer));
    CHECK(visit&&visit->location==Location::Foyer&&visit->estateState.vase&&!visit->estateState.raided);
    auto returnPoint=visit->hero.pos;
    visit->location=Location::Kitchen;
    visit->hero.pos=nearest(visit->food.map(),galley::approach894).point;
    visit->screen.camera=0;
    visit=loadGame(saveGame(*visit));
    CHECK(visit&&visit->location==Location::Kitchen);
    visit->step();
    CHECK(visit->effects.playing(sounds::effect0067)&&!visit->effects.playing(sounds::effect0048));
    {
        auto saved=saveGame(*visit);
        auto other=loadGame(saved);
        CHECK(other&&other->food.bubbleDelay==visit->food.bubbleDelay&&saveGame(*other)==saved);
        const auto mask=saved.find(" @BUBBLE ");
        CHECK(mask!=std::string::npos);
        CHECK(!loadGame(saved.substr(0,mask)+" @BUBBLE 16"+saved.substr(mask)));
        auto copy=loadGame(saved);
        CHECK(copy);
        for(int tick=0;tick<90;++tick){
            copy->step();
            other->step();
            CHECK(copy->food.bubbleDelay==other->food.bubbleDelay);
            CHECK(copy->training.record.scriptRandom==other->training.record.scriptRandom);
            CHECK(copy->scriptPhase==other->scriptPhase);
            copy=loadGame(saveGame(*copy));
            CHECK(copy);
        }
    }
    visit->draw();
    visit->key('u');
    visit->click({20,193});
    visit->click({17,124});
    CHECK(visit->pending&&visit->pending->id==380);
    for(int tick=0;tick<150&&visit->pending;++tick){
        advanceAudio(*visit);
        visit->food.bubbleDelay=1; // Fuerza LS 201 en el mismo ciclo que LS 215.
        visit->step();
    }
    CHECK(!visit->pending&&visit->pourTicks==33);
    for(int left=33;left>0;--left){
        CHECK(visit->pourTicks==left&&visit->hero.pose==11&&visit->talk.pages.empty());
        CHECK(visit->effects.playing(sounds::effect0067)==(left>30));
        CHECK(visit->effects.playing(sounds::effect0048));
        advanceAudio(*visit);
        CHECK(saveGame(*visit).empty());
        visit->step();
    }
    CHECK(visit->effects.playing(sounds::effect0067)&&!visit->effects.playing(sounds::effect0048));
    CHECK(!visit->pourTicks&&!visit->hero.pose&&visit->hero.path.empty());
    CHECK(visit->estateState.vaseGone&&!visit->estateState.vase);
    CHECK(!visit->estateState.raided&&!visit->prison.mugs.active());
    const auto& lines=grog::lines.at("shattered");
    CHECK(lines.size()==2);
    for(auto& text:lines){
        CHECK(!visit->talk.pages.empty()&&visit->talk.pages.current().text==text);
        visit->draw();
        visit->click({15,15});
        visit->step();
    }
    CHECK(visit->talk.pages.empty());
    auto saved=saveGame(*visit);
    visit=loadGame(saved);
    CHECK(visit&&saveGame(*visit)==saved);
    CHECK(visit->estateState.vaseGone&&!visit->estateState.vase&&!visit->estateState.raided);
    visit->location=Location::Foyer;
    visit->hero.pos=returnPoint;
    visit=loadGame(saveGame(*visit));
    CHECK(visit&&visit->location==Location::Foyer);
    visit->draw();
    auto target=visit->estateState.foyerHit({215,75});
    CHECK(!target||target->id!=630);
    visit->key('p');
    visit->click({215-visit->screen.camera,75});
    for(int i=0;i<120;++i)visit->step();
    CHECK(visit->estateState.vaseGone&&!visit->estateState.vase);
    visit->click({178-visit->screen.camera,76},true);
    for(int i=0;i<180;++i)visit->step();
    CHECK(visit->estateState.study);
    visit->click({178-visit->screen.camera,76});
    for(int i=0;i<120&&!visit->office.active();++i)visit->step();
    CHECK(visit->office.active());
    bool sawOrder=false;
    for(int i=0;i<800&&visit->office.active();++i){
        auto beat=visit->office.sequence[visit->office.index].beat;
        CHECK(beat!=estate::OfficeBeat::Vase&&beat!=estate::OfficeBeat::Return);
        if(beat==estate::OfficeBeat::Order){sawOrder=true;break;}
        visit->step();
    }
    CHECK(sawOrder&&visit->estateState.vaseGone&&!visit->estateState.vase);
}
static int traceKitchenPoses(){
    for(Direction facing:{Left,Right,Front,Back}){
        Actor actor{guybrush,{17,124},facing};
        for(int tick=0;tick<39;tick+=3){
            actor.tick=tick;
            actor.pose=tick<33?11:0;
            const auto layers=actor.sampleLayers(actor.costume);
            for(int cell:layers)if(cell>=0)std::cout<<cell<<' ';
            std::cout<<'\n';
        }
    }
    return 0;
}
static int traceGull(){
    auto sample=[](const Kitchen& k,int jump,int fish,int t){
        const auto& b=k.bird;
        const int action=b.pose?b.pose:b.path.empty()?3:2;
        std::cout<<jump<<' '<<fish<<' '<<t<<' '<<b.pos.x<<' '<<b.pos.y<<' '
                 <<k.elevation<<' '<<int(b.facing)<<' '<<action<<' '<<k.flap<<' '<<bool(k.air)<<' '
                 <<b.sampleLayers(b.costume,0,false,b.pose,0,{},true,k.poseClock())[0]<<'\n';
    };
    Kitchen arrival;
    Actor hero{galley::gull,{171,130},Left};
    arrival.tick(hero);
    for(int t=0;t<11;++t){
        for(int i=0;i<3;++i)arrival.tick(hero);
        sample(arrival,-1,1,t);
    }
    for(int jump=0;jump<5;++jump)for(int fish:{1,0}){
        Kitchen k;
        k.enter();
        k.outside=k.gullSeen=true;
        k.jumps=jump;
        hero.pos=galley::approach902;
        for(int tick=0;tick<600;++tick){
            k.tick(hero);
            if(!tick&&!fish)k.place[Kitchen::Fish]=Kitchen::Bag;
            if(tick%3==0)sample(k,jump,fish,tick/3);
            if(!k.air&&!k.landed&&!k.leaving)break;
        }
        CHECK(!k.air&&!k.landed&&!k.leaving);
        CHECK(k.birdVisible()==bool(fish));
    }
    return 0;
}
static void checkGullArrival(const Coast& game){
    auto visit=loadGame(saveGame(game));
    CHECK(visit&&visit->location==Location::Kitchen&&!visit->food.outside);
    auto& food=visit->food;
    visit->hero.pos.x=170;
    visit->step();
    CHECK(!food.gullSeen&&!food.arrival);
    visit->hero.pos.x=171;
    visit->step();
    CHECK((food.gullSeen&&food.arrival>0&&food.bird.pos==Point{340,100}));
    constexpr Point approach[]={{340,100},{332,101},{324,103},{316,105},{308,107},{300,109},
                                {292,111},{284,113},{276,115},{268,117},{260,119},{260,120}};
    for(int tick=1;tick<=33;++tick){
        CHECK(saveGame(*visit).empty());
        visit->step();
        CHECK(food.bird.pos==approach[tick/3]);
        visit->draw();
    }
    visit->step();
    CHECK((!food.arrival&&food.bird.pos==Point{252,133}));
    for(int left=18;left>0;--left){
        CHECK(food.landed==left&&food.bird.pose==6);
        visit->step();
    }
    CHECK(!food.landed&&food.bird.pose==8&&!food.jumps);
    visit->hero.pos=game.hero.pos;
    auto saved=saveGame(*visit);
    CHECK(saved.find(" GULL")!=std::string::npos);
    auto back=loadGame(saved);
    CHECK(back&&saveGame(*back)==saved);
    auto perched=[&](){
        auto& bird=back->food;
        CHECK(bird.gullSeen&&!bird.arrival&&!bird.landed&&bird.bird.pose==8);
        CHECK((bird.bird.pos==Point{252,133}));
    };
    perched();
    back->click({37,100});
    for(int i=0;i<120&&back->location==Location::Kitchen;++i)back->step();
    CHECK(back->location==Location::Bar);
    CHECK((back->hero.pos==Point{592,126}&&back->hero.path.empty()));
    for(int i=0;i<600&&(!back->service.behind()||back->screen.camera!=320);++i)back->step();
    CHECK(back->service.behind()&&back->service.open&&back->screen.camera==320);
    back->click({284,92});
    for(int i=0;i<120&&back->location==Location::Bar;++i)back->step();
    CHECK(back->location==Location::Kitchen);
    perched();
    back->click({211,90},true);
    for(int i=0;i<120&&!back->food.outside;++i){
        back->step();
        perched();
    }
    CHECK(back->food.outside);
}
static void checkJailLights(){
    auto visit=debug::create(debug::destinations[debug::Jail]);
    CHECK(visit&&visit->location==Location::Jail);
    auto& cell=visit->prison;
    isla::ScriptRandom random;
    std::array<int,3> expected{random(3),random(3),random(3)};
    std::array<int,3> seen{};
    constexpr isla::Bitmap flame[]={jail::img424,jail::img425,jail::img426,
                              jail::img427,jail::img428,jail::img429,
                              jail::img430,jail::img431,jail::img432};
    auto copy=loadGame(saveGame(*visit));
    for(int tick=0;tick<150;++tick){
        if(tick>0&&tick%3==0){
            for(auto& image:expected){
                int previous=image;
                do{image=random(3);}while(image==previous);
            }
        }
        CHECK(cell.lightTick==tick%3&&cell.lights==expected&&cell.lightRandom==random);
        // Guardar en las tres posiciones del ciclo, antes y después de un sorteo.
        if(tick==16||tick==44||tick==90){
            auto saved=saveGame(*visit);
            auto tag=saved.find(" @TORCHES ");
            CHECK(tag!=std::string::npos);
            auto bad=saved;
            bad[tag+10]='3';
            CHECK(!loadGame(bad));
            bad=saved;
            bad[tag+12]='3';
            CHECK(!loadGame(bad));
            copy=loadGame(saved);
            CHECK(copy&&saveGame(*copy)==saved);
        }
        CHECK(copy&&copy->prison.lightTick==cell.lightTick&&copy->prison.lights==expected);
        CHECK(copy->prison.lightRandom==random);
        visit->draw();copy->draw();
        for(int i=0;i<3;++i){
            seen[i]|=1<<expected[i];
            const auto& image=flame[3*i+expected[i]];
            for(int y=0;y<image.height;++y)for(int x=0;x<image.width;++x){
                int at=(72+y)*320+96+96*i+x;
                auto color=visit->screen.palette[image.pixels[y*image.width+x]];
                CHECK(visit->screen.pixels[at]==color&&copy->screen.pixels[at]==color);
            }
        }
        visit->step();copy->step();
    }
    for(int mask:seen)CHECK(mask==7);
}
static void checkJailVisit(){
    using Visit=jail::Prison::Visit;
    for(int branch=0;branch<5;++branch){
        auto run=std::make_unique<Coast>();
        run->key('v');
        run->location=Location::Jail;
        run->hero.pos={90,128};run->hero.path.clear();
        run->shop.mintUnlocked=run->shop.mintBought=true;
        auto& cell=run->prison;
        cell.fresh=cell.met=true;
        run->encounter.met=cell.knownSheriff=branch==3;
        CHECK(loadGame(saveGame(*run)));
        cell.begin();
        CHECK(cell.options(false).at(2)==(branch==3?"mockSheriff":"askSheriff"));
        run->key('3');cell.skip();
        if(branch!=3){
            CHECK(cell.visit==Visit::Questions&&cell.options(false).size()==4);
            run->key(branch==4?'4':'1'+branch);
        }
        bool chosen=false,pardon=false,returned=false,sawReply=false,sawDoor=false;
        for(int t=0;t<600&&cell.active();++t){
            run->step();run->draw();
            if(cell.visible()&&cell.sheriff.pos==Point{288,117}){
                const auto& area=cell.sheriffArea();
                CHECK(area.depth==1&&jail::scene.actorScale(area,117)==194);
                sawDoor=true;
            }
            if(!cell.pages.empty()){
                const auto& text=cell.pages.current().text;
                if(text==jail::lines.at("pardon").front())pardon=true;
                if(text==jail::lines.at("troubleOtis").front())returned=true;
                if(branch<4&&cell.speaking()){
                    constexpr const char* replies[]={"judge","citizens","privacy","law"};
                    if(text==jail::lines.at(replies[branch]).front())sawReply=true;
                }
                cell.pages.advance();
            }else if(cell.visit==Visit::Answer){
                CHECK(!chosen&&cell.options(false).size()==4&&saveGame(*run).empty());
                CHECK((cell.sheriff.pos==Point{140,128}));
                CHECK(cell.sheriffArea().depth==0&&jail::scene.actorScale(cell.sheriffArea(),128)==242);
                run->key('1'+branch);chosen=true;
            }
        }
        CHECK(!cell.active()&&chosen==(branch<4)&&pardon==(branch<3));
        CHECK(returned==(branch<4)&&sawReply==(branch<4)&&sawDoor==(branch<4));
        auto loaded=loadGame(saveGame(*run));
        CHECK(loaded&&loaded->prison.askedSheriff&&loaded->encounter.met==(branch<4));
        auto toAlley=loaded->encounter;
        toAlley.enter(loaded->hero);
        CHECK(toAlley.busy()==(branch==4));
        CHECK(loaded->prison.introducedBySheriff==(branch<4));
        loaded->prison.begin();
        CHECK(loaded->prison.options(false).at(3)=="leave");
    }
}

static void checkShipyardPassages(){
    auto visit=std::make_unique<Coast>();
    visit->key('v');
    auto title=[&](){
        return island::label(visit->hero,{200,142},false,0,false,visit->shipyardDiscovered).text;
    };
    CHECK(title()==U"luces");
    visit->location=Location::Island;visit->screen.camera=0;
    visit->hero.pos=island::approach870;visit->enterRoad();
    visit->click({204,142});
    for(int t=0;t<180;++t)visit->step();
    CHECK(visit->location==Location::Shipyard&&visit->shipyardDiscovered&&!visit->yard.met);
    visit->click({12,110});
    for(int t=0;t<120;++t)visit->step();
    CHECK(visit->location==Location::Island);
    auto remembered=saveGame(*visit);
    CHECK(remembered.find(" YARD")!=std::string::npos);
    visit=loadGame(remembered);
    CHECK(visit&&title()==U"Stan: Naves Usadas"&&saveGame(*visit)==remembered);
    visit->location=Location::Shipyard;
    visit->screen.camera=320;
    visit->hero.pos={520,115};
    visit->hero.path.clear();
    visit->purse.balance=3;
    auto cross=[&](Point click,int id,Point entry,Point end,bool secondary){
        auto& run=*visit;
        run.click(click,secondary);
        for(int i=0;i<140&&!run.yard.crossing;++i)run.step();
        CHECK(run.yard.crossing==id&&run.yard.delay==18);
        auto start=run.hero.pos;
        CHECK(start==nearest(shipyard::scene.map,id==680?shipyard::approach680:shipyard::approach681).point);
        run.key('o');run.click({5,112});
        for(int i=0;i<17;++i){
            run.step();run.draw();
            CHECK(run.hero.pos==start&&run.yard.locked()&&saveGame(run).empty());
        }
        run.step();
        CHECK(!run.yard.locked()&&run.hero.pos==entry&&!run.hero.path.empty());
        CHECK(run.hero.path.front()==end&&saveGame(run).empty());
        for(int i=0;i<30;++i)run.step();
        CHECK(run.hero.pos==end&&run.hero.path.empty()&&run.screen.camera==320);
        auto data=saveGame(run);
        visit=loadGame(data);
        CHECK(visit&&visit->hero.pos==end&&saveGame(*visit)==data&&visit->purse.balance==3);
    };
    cross({310,111},680,{516,53},{496,54},false);
    cross({185,36},681,{655,115},{600,115},true);
    // OC 681 precede a OC 680 y a OC 675 en la tabla de selección.
    CHECK(shipyard::Yard::hit({480,30})->id==681);
    CHECK(shipyard::Yard::hit({620,40})->id==678);
    cross({300,20},681,{655,115},{600,115},true);
    visit->click({300,40},true);
    for(int i=0;i<350&&visit->talk.pages.empty();++i)visit->step();
    CHECK(!visit->talk.pages.empty()&&visit->talk.pages.current().text==shipyard::lines.at("before_luxury").front());
}
static void checkMachine(){
    auto visit=std::make_unique<Coast>();
    auto& run=*visit;
    run.key('v');
    run.location=Location::Shipyard;
    run.hero.pos={268,97};run.screen.camera=108;
    run.hero.path.clear();run.purse.balance=2;
    auto& yard=run.yard;
    // LS 205. El centro 240 limita la selección a un banderín.
    // 699, 701, 701 (repetida), 699. En la segunda pasada, 700, 701, 700.
    yard.flutterStep(80);
    CHECK(yard.flags[2]==699&&yard.flagDraw.first==0xf788c4bcu&&yard.flagDraw.second==0xed1a4396u);
    for(int i=0;i<2;++i){
        auto before=yard.flagDraw;
        yard.flutterStep(80);
        CHECK(yard.flagDraw==before);
    }
    yard.flutterStep(80);
    CHECK(yard.flags[2]==700&&yard.flagDraw.first==0x9b88a6afu&&yard.flagDraw.second==0x4dcfd72bu);
    for(int camera:{0,31,32,79,80,183,184,268,269,295,296,320}){
        yard.flags.fill(0);
        int start=camera<32?693:camera<80?696:699;
        int end=camera<184?701:camera<269?704:camera<296?707:710;
        for(int i=0;i<80;++i){
            yard.flutter(camera);
            for(int j=0;j<6;++j){
                int value=yard.flags[j];
                if(value)CHECK(value>=start&&value<=end&&(value-693)/3==j);
            }
            if(start==699&&end==701)CHECK(yard.flags[2]);
        }
    }
    auto use=[&](Verb verb,bool pay){
        if(pay){
            run.click({166,156});
            CHECK(run.food.selected==497&&run.actions.selected==Verb::Use);
        }else run.actions.selected=verb;
        run.click({270-run.screen.camera,65});
        for(int i=0;i<150&&!yard.shaking()&&run.talk.pages.empty();++i)run.step();
    };
    auto checkText=[&](const char* key){
        for(const auto& text:shipyard::lines.at(key)){
            CHECK(!run.talk.pages.empty()&&run.talk.pages.current().text==text);
            run.draw();run.click({-1,-1});
        }
        CHECK(run.talk.pages.empty());
    };
    for(auto [verb,key]:{std::pair{Verb::Look,"machine"},{Verb::Open,"machineOpen"},
                        {Verb::TurnOn,"machineOn"},{Verb::TurnOff,"machineOff"},{Verb::Use,"machineCoins"}}){
        use(verb,false);checkText(key);
        CHECK(run.purse.balance==2);
    }
    for(auto verb:{Verb::Push,Verb::Pull,Verb::Use,Verb::Use}){
        int balance=run.purse.balance;
        use(verb,verb==Verb::Use);
        CHECK(yard.shaking()&&saveGame(run).empty());
        CHECK(run.purse.balance==balance-(verb==Verb::Use));
        run.click({170,155});run.key('o');
        for(int i=0;i<39;++i){run.step();run.draw();CHECK(yard.rattle==i+1);}
        run.step();
        CHECK(!yard.shaking());
        checkText("machineEmpty");
        auto loaded=loadGame(saveGame(run));
        CHECK(loaded&&loaded->purse.balance==run.purse.balance&&!loaded->yard.shaking());
    }
    CHECK(!run.purse.balance&&run.purse.name().empty());
}
static void checkCircusHelmet(const Coast& game){
    // LS 210 aislado. Dar y Usar siguen el controlador largo de LS 200.
    circus::Show show;
    auto hero=game.hero;
    const auto origin=hero.pos;
    CHECK(hero.path.empty());
    for(int id:{3,4}){
        int pose=hero.pose,tick=hero.tick;
        CHECK(!show.helmetStep(Kitchen::item(331),id,hero,0));
        CHECK(hero.pose==pose&&hero.tick==tick);
        CHECK(!show.lines.empty()&&show.lines.current().pose==id);
        CHECK(show.lines.current().text==circus::script.at(circus::Cue::invalid).front());
        show.lines.clear();
    }
    for(int elapsed=0;elapsed<=30;++elapsed){
        if(elapsed)hero.step();
        bool accepted=show.helmetStep(Kitchen::item(333),3,hero,elapsed);
        CHECK(accepted==(elapsed==30));
        CHECK(hero.pose==(elapsed<15?6:7));
        CHECK(hero.tick==(elapsed<15?elapsed:elapsed-15));
        CHECK(hero.pos==origin&&hero.path.empty()&&show.lines.empty());
    }
}
static void checkCircusInterrupt(Coast& game){
    using enum circus::Phase;
    auto& show=game.show;
    // LS 201. Tras cada sorteo se esperan seis o nueve pasos de 30 Hz.
    for(int t=0;t<9&&show.flicker;++t)game.step();
    int seen=0;
    for(int turn=0;turn<40;++turn){
        int steps=0;
        do{game.step();++steps;}while(show.flicker&&steps<10);
        CHECK((steps==6||steps==9)&&show.flame>=0&&show.flame<3);
        seen|=1<<show.flame;
    }
    CHECK(seen==7);
    show.argument.clear();show.dispute=0;
    // LS 205. Las frases 22 y 23 tienen el mismo texto y distinto interlocutor.
    constexpr int cycle[]={1,2,3,4,5,6,7,8,9,10,11,12,13,14,22,23,15,16,22,23,17,18,19,20,21,22,23,22,23,1};
    for(int n:cycle){
        if(show.argument.empty())game.step();
        CHECK(show.phase==Interrupt&&!show.argument.empty());
        auto cue=circus::Cue(int(circus::Cue::argument1)+n-1);
        const auto& line=show.argument.current();
        CHECK(line.text==circus::script.at(cue).front());
        CHECK(line.voice==Voice::Other&&line.pose==(n%2&&n!=21?3:4));
        int duration=line.duration;
        for(int i=0;i<duration;++i)game.step();
    }
    // LS 209. Cada respuesta abarca ocho píxeles de alto y solo el ancho de su texto.
    game.draw();
    game.click({0,144});game.click({0,185});
    CHECK(show.phase==Interrupt&&show.lines.empty());
    const auto waiting=show.argument;
    const auto options=show.options();
    CHECK(options.size()==5);
    for(int row=0;row<5;++row){
        const auto& label=circus::script.at(options[row]).front();
        int width=game.screen.textWidth(label),top=145+8*row;
        game.click({width,top});
        CHECK(show.phase==Interrupt&&show.lines.empty());
        for(Point p:{Point{0,top},Point{width-1,top+7}}){
            game.click(p);
            CHECK(show.phase==Approach&&show.argument.empty()&&!show.lines.empty());
            CHECK(show.lines.current().voice==Voice::Player&&show.lines.current().text==label);
            show.lines.clear();show.argument=waiting;show.change(Interrupt);
        }
    }
}
static void checkTrainerKnocks(Coast& game){
    auto expected=std::make_unique<isla::Screen>(gym::palette,gym::foreground,lookout::font,prologue::smallFont,prologue::smallHeight);
    for(int i=1;i<=28;++i){
        game.effects.stop(sounds::effect0049);
        game.step();
        CHECK(game.effects.playing(sounds::effect0049)==(i==1||i==7||i==13||i==16||i==22));
        if(i==28)break;
        CHECK(game.training.menu==gym::Training::Menu::Knocking&&game.training.knockTick==i);
        CHECK(game.training.pages.empty()&&saveGame(game).empty());
        auto visitor=game.hero;
        visitor.pose=(i<=3||(i>=7&&i<=9)||(i>=13&&i<=18)||(i>=22&&i<=24))?10:3;
        visitor.tick=0;
        expected->background(gym::background,0);
        visitor.render(*expected,0,127,false,false);
        game.draw();
        CHECK(std::equal(expected->pixels.begin(),expected->pixels.begin()+320*140,game.screen.pixels.begin()));
    }
}
static void checkTrainerKeys(const Coast& source){
    using G=gym::Cue;
    using M=gym::Training::Menu;
    auto visit=loadGame(saveGame(source));
    CHECK(visit);
    auto& game=*visit;
    auto& t=game.training;
    t.begin();game.skip();
    auto verify=[&](std::initializer_list<G> expected){
        game.draw();
        game.click({1,144});
        CHECK(!t.answerPending);
        auto restore=[&,visible=t.voiceVisible](){
            t.pages.clear();
            t.answerPending.reset();
            t.voiceVisible=visible;
        };
        int n=0;
        for(auto cue:expected){
            int y=145+8*n;
            int width=game.screen.textWidth(gym::lines.at(cue).front());
            CHECK(width>0&&width<=320);
            game.click({width,y});
            CHECK(!t.answerPending);
            game.click({width-1,y+7});
            CHECK(t.answerPending==cue);
            restore();
            game.key(char('1'+n));
            CHECK(t.answerPending==cue);
            restore();
            ++n;
        }
        game.key(char('1'+n));
        CHECK(!t.answerPending);
    };
    CHECK(game.screen.textWidth(gym::lines.at(G::best).front())==300);
    CHECK(game.screen.textWidth(gym::lines.at(G::train).front())==318);
    verify({G::best,G::cold,G::cigar});
    game.barTalk.memory.trials[0]=tavern::Progress::Explained;
    verify({G::train,G::cold,G::where,G::cigar});
    game.key('3');game.skip();
    verify({G::train,G::cold,G::cigar});
    game.key('1');game.skip();
    verify({G::yes,G::right,G::voice});
    game.key('1');game.skip();
    verify({G::insist,G::right});
    game.key('2');game.skip();
    for(int i=0;i<6;++i)game.step();
    CHECK(!t.active());
    t.begin();game.skip();
    verify({G::yes,G::right});
    t.menu=M::Price;
    game.purse.balance=30;
    game.voodoo.chicken=true;
    verify({G::free,G::wait,G::chicken});
    game.purse.balance=31;
    verify({G::pay,G::free,G::wait,G::chicken});
    t.menu=M::Sword;
    game.shop.blade.paid=false;
    verify({G::forgot,G::refuse,G::dead});
    game.shop.blade.paid=true;
    verify({G::inspect,G::refuse,G::dead});
    game.key('3');game.skip();
    verify({G::inspect,G::refuse});
}
static void checkTrainerDoor(const Coast& source){
    using T=gym::Training;
    using M=T::Menu;
    auto visit=loadGame(saveGame(source));
    CHECK(visit);
    auto& game=*visit;
    auto& t=game.training;
    auto& hero=game.hero;
    game.click({135,73});
    for(int i=0;i<120;++i)game.step();
    CHECK(hero.pos==gym::approach592&&!t.knocked&&!t.active());
    game.key('o');game.click({135,73});
    for(int i=0;i<30&&!t.active();++i)game.step();
    CHECK(t.menu==M::Knocking&&t.pages.remainingPages()==2);
    game.click({70,100});game.click({70,100});
    checkTrainerKnocks(game);
    CHECK(t.menu==M::StepAside&&!hero.path.empty());
    game.effects=audio::Effects{};
    const Point target{117,91};
    constexpr Point walk[]={{136,89},{132,89},{128,89},{124,90},{120,90},{117,91}};
    for(int i=1;i<=15;++i){
        game.step();
        CHECK(hero.pos==walk[i/3]);
        CHECK(!game.effects.playing(sounds::effect0002));
    }
    CHECK(hero.pos==target&&hero.path.empty()&&hero.facing==Right);
    game.draw();
    auto doorPixel=[&](){return game.screen.pixels[63*320+126];};
    auto shut=doorPixel();
    for(int i=1;i<6;++i){
        game.step();game.draw();
        CHECK(t.menu==M::StepAside&&hero.facing==Right&&doorPixel()==shut);
        CHECK(!game.effects.playing(sounds::effect0002));
    }
    game.step();game.draw();
    CHECK(t.menu==M::Opening&&doorPixel()!=shut&&game.effects.playing(sounds::effect0002));
    game.effects.stop(sounds::effect0002);
    for(int i=0;i<24;++i){
        CHECK(t.menu==M::Opening);
        CHECK(t.coach.facing==(i<18?Front:Left));
        CHECK(t.pages.empty()&&t.options(game.purse.balance,true,false).empty()&&saveGame(game).empty());
        game.click({80,100});game.step();
        CHECK(!game.effects.playing(sounds::effect0002));
    }
    CHECK(t.menu==M::Request&&!t.pages.empty()&&t.pages.current().text==gym::lines.at(gym::Cue::worm).front());
    game.skip();game.key('2');
    CHECK(t.menu==M::Request&&t.answerPending&&!(t.topics&1));
    game.click({80,100});
    for(int i=0;i<6;++i)game.step();
    CHECK(t.menu==M::Done&&!t.pages.empty()&&(t.topics&1));
    game.click({80,100});game.click({80,100});
    for(int i=0;i<51;++i){
        CHECK(t.action()==(i<18?T::Wait:T::Turn));
        CHECK(t.coach.facing==(i<18?Left:Front));
        game.click({80,100});game.step();
    }
    CHECK(t.pages.current().text==gym::lines.at(gym::Cue::hmm).front());
    for(int i=0;i<12&&!t.pages.empty();++i)game.click({80,100});
    CHECK(t.menu==M::Closing&&t.coach.facing==Back);
    game.skip();
    for(int i=1;i<6;++i){
        game.step();game.draw();
        CHECK(t.menu==M::Closing&&doorPixel()!=shut&&!game.effects.playing(sounds::effect0003));
    }
    game.step();game.draw();
    CHECK(!t.active()&&doorPixel()==shut&&game.effects.playing(sounds::effect0003));
    CHECK(hero.pos==target&&!t.trained&&!t.paid);
    auto restored=loadGame(saveGame(game));
    CHECK(restored&&restored->hero.pos==target&&restored->training.knocked);
    restored->click({135,73},true);
    for(int i=0;i<60&&restored->training.menu!=M::StepAside;++i)restored->step();
    CHECK(restored->training.menu==M::StepAside);
    restored->skip();
    CHECK(restored->training.menu==M::Request&&restored->hero.path.empty());
    CHECK(restored->hero.pos==target&&restored->hero.facing==Right);
}
static void checkTrainerExitClick(Coast& game,gym::Training::Menu menu){
    // OC 713 en la sala 60. SC 57 mantiene SC 14 durante los dos menús.
    const auto& lesson=game.training;
    CHECK(lesson.menu==menu&&lesson.pages.empty()&&lesson.insideGym());
    auto skipped=lesson;
    auto hero=game.hero;
    skipped.skip(hero,game.purse);
    CHECK(skipped.menu==gym::Training::Menu::ReturnOutside);
    CHECK(skipped.record.known.replies.count()==2&&hero.pos==gym::approach592);
    CHECK(game.location==Location::GymInside&&!game.pending&&game.hero.path.empty());
    auto options=lesson.options(game.purse.balance,game.shop.blade.paid,
        game.barTalk.memory.trials[0]!=tavern::Progress::Unknown);
    CHECK(options.size()==4);
    auto pos=game.hero.pos;
    game.click({40,88});
    game.step();
    CHECK(game.location==Location::GymInside&&!game.pending&&game.hero.path.empty()&&game.hero.pos==pos);
    CHECK(lesson.menu==menu&&lesson.pages.empty()&&!lesson.trained);
    CHECK(lesson.options(game.purse.balance,game.shop.blade.paid,
        game.barTalk.memory.trials[0]!=tavern::Progress::Unknown)==options);
}
static void checkTrainerPortrait(Coast& game){
    using G=gym::Cue;
    using T=gym::Training;
    auto& trainer=game.training;
    game.key('1');
    auto line=[&](G cue,int frame,int part=0){
        CHECK(!trainer.pages.empty()&&trainer.action()==T::Speech&&trainer.portraitFrame()==frame);
        CHECK(trainer.pages.current().text==gym::lines.at(cue).at(part));
        if(frame){
            game.draw();
            CHECK(game.screen.palette==gym::portrait::palette&&game.screen.camera==0);
            CHECK(saveGame(game).empty());
            if(frame>=796){
                auto tile=frame==796?gym::portrait::img796:gym::portrait::img797;
                CHECK(game.screen.pixels[44*320+203]==gym::portrait::palette[tile.pixels[12*80+35]]);
            }
        }
        game.click({120,70});
    };
    auto hold=[&](int frame){
        CHECK(trainer.action()==T::FaceHold&&trainer.portraitFrame()==frame);
        game.draw();
        if(frame<=795){
            auto eye=frame==793?gym::portrait::img793:frame==794?gym::portrait::img794:gym::portrait::img795;
            CHECK(game.screen.pixels[52*320+190]==gym::portrait::palette[eye.pixels[4*24+14]]);
        }
        game.click({120,70});
        for(int i=0;i<3;++i){
            CHECK(trainer.portraitFrame()==frame);
            game.step();
        }
    };
    auto blink=[&](){for(int frame:{794,795,794,793})hold(frame);};
    line(G::best,0);
    for(int t=0;t<6;++t){
        CHECK(trainer.action()==T::Deliver&&!trainer.challenged);
        game.click({120,70});
        game.step();
    }
    CHECK(trainer.challenged);
    line(G::except,0);line(G::everyone,0);
    hold(793);
    line(G::better,793);blink();line(G::you,793);
    hold(793);hold(796);
    {
        auto shortened=trainer;
        shortened.skip(game.hero,game.purse);
        CHECK(shortened.portraitFrame()==796&&shortened.pages.current().text==gym::lines.at(G::guts).front());
        shortened.skip(game.hero,game.purse);
        CHECK(shortened.pages.empty()&&shortened.menu==T::Menu::Resolve);
    }
    for(int i=0;i<3;++i)line(G::laugh,796,i);
    hold(797);
    for(auto cue:{G::carla,G::police,G::dancing})line(cue,797);
    hold(793);blink();line(G::digress,793);line(G::guts,793);
    game.draw();
    CHECK(!trainer.portraitFrame()&&trainer.menu==T::Menu::Resolve);
    CHECK(game.screen.palette==gym::palette&&trainer.pages.empty());
}
static void checkHookMechanisms(){
    using Phase=hook::House::Phase;
    for(bool fled:{false,true}){
        auto coast=std::make_unique<Coast>();
        auto& house=coast->house;
        auto& sound=coast->effects;
        coast->location=Location::House;coast->screen.camera=160;
        coast->hero.pos={280,130};house.host.pos={299,130};
        house.fled=fled;house.phase=Phase::Lever;
        int handles=0,rope=0,panels=0;
        bool notice=false;
        for(int i=0;i<350&&house.phase!=Phase::Door;++i){
            // Aislar cada petición de pulso. Solo el bucle 4 debe persistir.
            sound.stop(sounds::effect0005);sound.stop(sounds::effect0006);sound.stop(sounds::effect0007);
            coast->step();
            const auto phase=house.phase;
            const int t=house.tick;
            bool handle=(phase==Phase::Crank&&(t==3||t==9))||
                        (phase==Phase::Rope&&(t==0||t==6))||(phase==Phase::Panels&&t==0);
            bool turn=phase==Phase::Rope&&t>=15&&t<78&&t%3==0;
            bool slide=phase==Phase::Panels&&t>=3&&t<42&&t%3==0;
            CHECK(sound.playing(sounds::effect0004)==(phase==Phase::Crank&&t>=9&&t<66));
            CHECK(sound.playing(sounds::effect0005)==turn);
            CHECK(sound.playing(sounds::effect0006)==slide);
            CHECK(sound.playing(sounds::effect0007)==handle);
            handles+=handle;rope+=turn;panels+=slide;
            if(phase==Phase::Notice){
                CHECK(house.speaking()&&house.pages.current().text==hook::lines.at(fled?"notice":"byWay").front());
                notice=true;
            }
            if(house.speaking())house.skip();
            if(t%3==0)coast->draw();
        }
        CHECK(house.phase==Phase::Door&&handles==5&&rope==21&&panels==13&&notice);
        for(bool repeat:{false,true}){
            house.phase=Phase::Door;house.seen=repeat;house.tick=0;
            house.host.path.clear();house.host.pos={201,129};house.birdDoor.pos.y=100;
            house.pages.clear();
            house.interact(486,Verb::Open,coast->hero);
            const int count=repeat?13:6;
            for(int t=1;t<3+6*count;++t){
                sound.stop(sounds::effect0007);
                coast->step();
                CHECK(house.phase==Phase::Opening&&sound.playing(sounds::effect0007)==(t%3==0));
                int n=std::max(0,t/3-1);
                CHECK(house.birdDoor.pos.y==100-n+(n>=count));
                CHECK(house.speaking()==(t>=(repeat?42:21)));
                if(t==3+3*count)CHECK(house.pages.current().text==hook::lines.at(repeat?"shriek":"scream").front());
            }
        }
    }
}
static void checkHullSounds(){
    using namespace departure;
    for(int skipAt:{9,36,0}){
        Voyage seq;
        audio::Effects effects;
        seq.begin();
        for(int i=0;i<1200&&!seq.hullSteps;++i){
            seq.click();seq.step(effects);
        }
        CHECK(seq.hullSteps==1);
        for(int t=1;t<=81;++t){
            CHECK(seq.hullSteps==t);
            CHECK(effects.playing(sounds::effect0015)==(t>=9&&t<36));
            CHECK(effects.playing(sounds::effect0016)==(t>=36));
            CHECK(seq.hull.pose==(t<9?6:7));
            CHECK(seq.pages.empty()==(t<81));
            if(t==skipAt){
                seq.skip(effects);
                CHECK(seq.options().size()==4);
                break;
            }
            if(t==81){
                CHECK(seq.pages.current().text==departure::lines.at("deal").front());
                CHECK(seq.dealer.facing==Left&&seq.player.facing==Right);
            }
            seq.click();seq.step(effects);
        }
        CHECK(!effects.active()&&!seq.hullSteps);
    }
}
static void checkStanFarewell(){
    using namespace departure;
    using enum Voyage::Farewell;
    audio::Effects effects;
    Voyage seq;
    seq.begin();
    auto step=[&]{seq.click();seq.step(effects);};
    for(int i=0;i<1200&&seq.farewell==Idle;++i)step();
    auto line=[&](const char* key){
        CHECK(!seq.pages.empty()&&seq.pages.current().text==departure::lines.at(key).front());
    };
    for(auto [key,ticks]:{std::pair{"right",12},{"bye",15},{"luck",12},{"enjoy",12}}){
        line(key);
        for(int i=0;i<ticks;++i){
            CHECK(seq.scene.lines.front().key==key&&seq.dealer.pos.x==158);
            step();
        }
    }
    line("leaving");step();
    for(int i=0;i<21;++i){CHECK(seq.player.facing==Right);step();}
    CHECK(seq.player.facing==Left);
    for(int i=0;i<20&&seq.farewell==Return;++i)step();
    CHECK(seq.dealer.pos.x==80);line("manual");
    // Dejar que Stan termine el recorrido sin avanzar el texto del manual.
    auto speaking=seq;
    for(int t=1;t<=18;++t){
        speaking.step(effects);
        CHECK(!speaking.pages.empty()&&speaking.dealer.gesture.action==4);
        auto cells=speaking.dealer.sampleLayers(speaking.dealer.costume,0,true);
        if(t>=3&&t<18){
            CHECK(cells[2]==-1&&cells[3]==-1&&cells[4]==-1&&cells[5]==-1&&cells[6]==-1);
        }else if(t==18){
            CHECK(cells[0]==0&&cells[2]==35&&cells[3]==41&&cells[4]==44&&cells[5]==-1&&cells[6]==5);
        }
    }
    speaking.click();
    CHECK(speaking.dealer.gesture.action==5);
    CHECK(speaking.dealer.sampleLayers(speaking.dealer.costume)[2]==7);
    for(int x:{87,95,103,111,119,120}){
        step();step();step();
        CHECK(seq.dealer.pos.x==x);
        CHECK(seq.dealer.facing==(x==87?Front:Right));
        auto cells=seq.dealer.sampleLayers(seq.dealer.costume);
        CHECK(cells[0]==(x==87?18:x==120?0:12+(x-95)/8));
        CHECK(cells[5]==-1);
    }
    CHECK(seq.dealer.pos.x==120);
    auto skipped=seq;
    skipped.skip(effects);
    CHECK(skipped.options().size()==4&&skipped.player.pose==0&&skipped.farewell==Idle);
    for(int i=0;i<18;++i){CHECK(seq.player.pose==10);step();}
    CHECK(seq.player.pose==0);line("gift");step();
    CHECK(seq.farewell==Approach);
    for(int i=0;i<12&&seq.farewell==Approach;++i)step();
    CHECK(seq.dealer.pos.x==128);line("stans");step();
    for(int i=0;i<60&&seq.farewell==Exit;++i){CHECK(seq.dealer.pos.x>=20);step();}
    CHECK(seq.dealer.pos.x<20&&seq.player.facing==Front);line("warranty");
    for(int i=0;i<15;++i){CHECK(!seq.otisEntering);seq.step(effects);}
    CHECK(seq.otisEntering&&seq.prisoner.pos.x==345);
    seq.step(effects);seq.step(effects);
    CHECK(seq.prisoner.pos.x==345);
    seq.step(effects);
    CHECK(seq.prisoner.pos.x==337);line("warranty");
    for(int i=0;i<80&&seq.voice!=Voyage::Speaker::Otis;++i)step();
    line("otis");
    CHECK(seq.prisoner.pos.x==168&&seq.hull.pose==7);
    auto skippedGreeting=seq;
    skippedGreeting.skip(effects);
    CHECK(skippedGreeting.prisoner.pos.x==169&&skippedGreeting.hull.pose==8);
    for(int i=0;i<3;++i){CHECK(seq.player.facing==Back);seq.step(effects);}
    CHECK(seq.player.facing==Right&&seq.hull.pose==7);
    step();
    CHECK(seq.options().size()==4&&seq.hull.pose==7);
    CHECK(skipped.prisoner.pos.x==169&&skipped.hull.pose==8);
    CHECK(seq.options()==skipped.options()&&seq.options()==skippedGreeting.options());
}
static void checkDockWalk(){
    departure::Voyage seq;
    audio::Effects effects;
    seq.begin();
    for(int i=0;i<63;++i){
        CHECK(seq.wait==63-i&&seq.player.path.empty());
        seq.click();seq.step(effects);
    }
    for(int x:{7,15,23,31,39,47,55,63,71,79,87,95,107,115,123,131,139,143}){
        auto before=seq.player.pos;
        seq.step(effects);seq.step(effects);
        CHECK(seq.player.pos==before);
        seq.step(effects);
        CHECK(seq.player.pos.x==x&&seq.player.pos.y==121&&seq.player.facing==Right);
        CHECK(seq.pages.empty()==(x<79));
    }
    CHECK(seq.player.path.empty());
    seq.skip(effects);
    seq.choose(0);seq.skip(effects);
    CHECK(seq.scene.phase==departure::Boarding::Phase::CarlaArrives);
    for(int x:{-17,-8,0,8,16,24,32,40,48,56,64,72,80,88,96,100,107,115,118}){
        for(int i=0;i<3;++i)seq.step(effects);
        CHECK(seq.master.pos.x==x&&seq.master.pos.y==(x<=100?120:121));
    }
    CHECK(seq.master.path.empty());
}
static void checkCrewArrival(){
    using namespace departure;
    using enum Boarding::Phase;
    for(int i=0;i<4;++i)for(int j=0;j<4;++j){
        Voyage seq;
        audio::Effects effects;
        seq.begin();seq.skip(effects);
        CHECK(seq.menuRandom.first==0x43de35f7u&&seq.menuRandom.second==0x3da4f63eu);
        auto firstDraw=seq.menuRandom;
        seq.step(effects);seq.step(effects);
        CHECK(seq.menuRandom==firstDraw);
        seq.step(effects);
        CHECK(seq.menuRandom.first==0xde35f788u&&seq.menuRandom.second==0x9ec7d1bbu);
        seq.choose(i);
        auto step=[&]{seq.step(effects);};
        auto next=[&]{seq.click();step();};
        auto checkLine=[&](std::string_view key){
            CHECK(!seq.scene.lines.empty()&&seq.scene.lines.front().key==key);
            CHECK(!seq.pages.empty()&&seq.voice==seq.scene.lines.front().speaker);
        };
        auto deliver=[&](){
            auto expected=seq.menuRandom;
            // Adelantar la frase no debe omitir las dos cesiones de SC 14.
            for(int t=0;t<6;++t){
                next();
                CHECK(seq.pages.empty()&&seq.choicePending&&seq.options().empty());
                CHECK(seq.answerDelay==6-t);
                if(t==1||t==4)expected(2);
                CHECK(seq.menuRandom==expected);
                seq.choose(0);
            }
            next();CHECK(!seq.choicePending&&seq.menuRandom==expected);
        };
        step();checkLine(Boarding::otis[i]);
        auto automatic=seq;
        int ticks=automatic.pages.current().duration;
        for(int t=0;t<ticks;++t)automatic.step(effects);
        CHECK(automatic.pages.empty()&&automatic.answerDelay==6);
        for(int t=0;t<6;++t)automatic.step(effects);
        CHECK(!automatic.choicePending&&!automatic.pages.empty());
        deliver();
        if(i==1||i==3){checkLine("stop");CHECK(!seq.carlaEntering);next();}
        checkLine(i%2?"help":"opportunity");
        CHECK(seq.carlaEntering&&seq.master.pos.x==-25);
        for(int t=0;t<6;++t)step();
        CHECK(seq.master.pos.x==-8&&!seq.pages.empty());
        auto skipped=seq;
        skipped.skip(effects);skipped.step(effects);
        CHECK(skipped.master.pos.x==-8&&skipped.voice==Voyage::Speaker::Guybrush);
        next();checkLine("money");
        CHECK(!seq.master.path.empty());
        next();
        for(int t=0;t<60&&!seq.master.path.empty();++t){
            CHECK(seq.pages.empty()&&seq.options().empty());step();
        }
        checkLine("pay");
        CHECK(seq.master.pos.x==118&&seq.player.facing==Right);
        step();step();CHECK(seq.player.facing==Right);step();
        CHECK(seq.player.facing==Left&&seq.options().empty());
        next();CHECK(seq.options().size()==4);
        CHECK(seq.menuRandom.first==0x88c4bc31u&&seq.menuRandom.second==0x4872cdcbu);
        step();step();step();
        CHECK(seq.menuRandom.first==0xc4bc3132u&&seq.menuRandom.second==0x59b97625u);
        seq.choose(j);step();checkLine(Boarding::carla[j]);
        seq.skip(effects);checkLine(Boarding::carla[j]);
        deliver();checkLine(j==3?"retort":"warning");
        auto escape=seq;
        escape.skip(effects);
        CHECK(escape.scene.phase==(j==3?CarlaReply:Title));
        CHECK(escape.pages.empty()==(j!=3));
        next();checkLine("junk");
        CHECK(seq.master.facing==Back);
        for(int t=0;t<9;++t){CHECK(seq.player.facing==Left);step();}
        CHECK(seq.player.facing==Back&&seq.prisoner.facing==Back);
        next();checkLine("berth");
        CHECK(seq.master.facing==Right);
        for(int t=0;t<3;++t){CHECK(!seq.hookEntering);step();}
        CHECK(seq.hookEntering&&seq.player.facing==Left&&seq.prisoner.facing==Left);
        for(int t=0;t<6;++t)step();
        CHECK(seq.sailor.pos.x==-8&&!seq.pages.empty());
        next();
        CHECK(seq.scene.phase==MeathookArrives);
        for(int t=0;t<50&&!seq.sailor.path.empty();++t){CHECK(seq.pages.empty());step();}
        checkLine("boy");
        for(int t=0;t<3;++t){CHECK(seq.master.facing==Right);step();}
        CHECK(seq.master.facing==Left);
        next();checkLine("luggage");
        next();CHECK(seq.master.facing==Right);
        for(int t=0;t<6;++t){CHECK(seq.pages.empty());step();}
        checkLine("happening");
        next();checkLine("whereShip");CHECK(seq.player.facing==Right);
        next();checkLine("whereCrew");CHECK(seq.player.facing==Left);
        next();CHECK(seq.player.facing==Front);
        for(int t=0;t<3;++t){CHECK(seq.pages.empty());step();}
        checkLine("hard");
        next();CHECK(seq.scene.phase==Title);
    }
}
static void checkShipPresentation(){
    using namespace departure;
    Voyage seq;
    audio::Effects effects;
    seq.begin();
    auto step=[&]{seq.click();seq.step(effects);};
    for(int i=0;i<400&&seq.scene.lines.front().key!="moment";++i)step();
    CHECK(seq.scene.lines.front().key=="moment");
    for(int t=1;t<=156;++t){
        step();
        CHECK(seq.splash==(t>=93&&t<156));
        CHECK(seq.pages.empty()==(t<156));
    }
    CHECK(seq.voice==Voyage::Speaker::Narrator&&seq.dealer.gesture.action!=4);
    step();
    for(int t=1;t<=33;++t){step();CHECK(seq.pages.empty()==(t<33));}
    CHECK(seq.voice==Voyage::Speaker::Stan&&seq.dealer.pose==0);
}
static void checkSeaNarration(){
    using namespace departure;
    audio::Effects effects;
    Voyage seq;
    auto frame=std::make_unique<isla::Screen>(sea::scene.colors,sea::scene.mask,lookout::font);
    seq.mode=Voyage::Mode::Dock;
    seq.scene.phase=Boarding::Phase::Crew;
    seq.advance();
    for(int t=0;t<5;++t){
        CHECK(seq.closingPier()&&!seq.titleCard());
        seq.draw(*frame);seq.step(effects);
    }
    CHECK(!seq.closingPier());
    seq.draw(*frame);
    CHECK(std::all_of(frame->pixels.begin(),frame->pixels.end(),[](auto p){return p==0xff000000;}));
    for(int t=0;t<33;++t){CHECK(!seq.titleCard());seq.click();seq.step(effects);}
    CHECK(seq.titleCard());
    seq.draw(*frame);
    CHECK(frame->palette==title::scene.colors);
    for(int t=0;t<Voyage::titleSteps();++t){seq.click();seq.step(effects);}
    seq.step(effects);
    CHECK(seq.scene.phase==Boarding::Phase::Crossing);
    std::set<std::vector<isla::Color>> flags;
    for(int t=0;t<93;++t){
        CHECK(seq.pages.empty()&&seq.wait==93-t);
        seq.draw(*frame);
        std::vector<isla::Color> patch;
        for(int y=62;y<68;++y)for(int x=164;x<174;++x)patch.push_back(frame->pixels[320*y+x]);
        flags.insert(patch);
        seq.click();seq.step(effects);
    }
    CHECK(flags.size()==5);
    CHECK(!seq.pages.empty()&&seq.pages.current().text==departure::lines.at("sailing").front());
    CHECK(seq.pages.current().duration==177);
    seq.draw(*frame);
    CHECK(frame->pixels[20*320+23]==sea::scene.colors[0]);
    CHECK(frame->pixels[21*320+24]==sea::scene.colors[14]);
    auto skip=seq;
    skip.skip(effects);
    CHECK(skip.onDeck()&&skip.pages.empty());
    auto automatic=seq;
    for(int t=0;t<177;++t)automatic.step(effects);
    CHECK(!automatic.pages.empty()&&automatic.pages.current().text==departure::lines.at("plan").front());
    seq.click();seq.step(effects);
    CHECK(!seq.pages.empty()&&seq.pages.current().text==departure::lines.at("plan").front());
    for(int t=0;t<243;++t){
        CHECK(!seq.pages.empty()&&seq.pages.current().duration==243-t);
        seq.click();seq.step(effects);
    }
    CHECK(seq.onDeck()&&seq.pages.empty());
}
static void checkCarlaDeparture(duel::carla::Visit& visit,duel::Record& record,tavern::Memory& memory,bool victory){
    using Visit=duel::carla::Visit;
    using Note=Visit::Note;
    audio::Effects effects;
    auto frame=std::make_unique<isla::Screen>(master::palette,master::foreground,lookout::font);
    frame->camera=144;
    frame->background(master::background,0);
    auto empty=std::make_unique<decltype(frame->pixels)>(frame->pixels);
    frame->tile(duel::carla::door,{360,48},0);
    auto doorway=std::make_unique<decltype(frame->pixels)>(frame->pixels);
    const int pixel=51*320+222;
    auto open=frame->pixels[pixel];
    CHECK(open!=(*empty)[pixel]);
    // SC 113. Camina hasta 722, abre durante delay(30) y se retira durante delay(60).
    // Muestras a escala variable medidas en el tramo del patio con marcha.py.
    constexpr Point steps[]={{384,75},{382,74},{381,73},{380,73},{379,72},{378,72},
        {377,71},{376,71},{375,70},{374,70},{373,69},{372,69},{371,68},
        {370,68},{369,67},{369,67},{368,67}};
    for(int t=0;t<99;++t){
        CHECK(visit.phase==Visit::Phase::Depart&&!visit.recruited&&visit.pages.empty());
        CHECK(Visit::hasShirt(memory)==victory);
        CHECK(visit.note==(t<48?Note::Door:t<66?Note::Close:Note::Finish));
        if(t<48)CHECK(visit.readerPos==steps[t/3]);
        else if(t<66)CHECK(visit.readerPos==master::approach722);
        CHECK(effects.playing(sounds::effect0002)==(t==48));
        CHECK(effects.playing(sounds::effect0003)==(t==66));
        effects.stop(sounds::effect0002);
        effects.stop(sounds::effect0003);
        frame->background(master::background,0);
        visit.exterior(*frame,t);
        CHECK(frame->pixels[pixel]==(t>=48&&t<66?open:(*empty)[pixel]));
        CHECK((frame->pixels==*empty)==(t>=66));
        if(t>=48&&t<66)CHECK(frame->pixels!=*doorway);
        if(t==0||t==48||t==66){
            auto skipped=visit;
            skipped.skip(record,memory);
            CHECK(!skipped.active()&&skipped.inside&&!skipped.recruited&&Visit::hasShirt(memory)==victory);
        }
        visit.step(record,memory,effects);
    }
    CHECK(!visit.active()&&visit.inside&&!visit.recruited&&Visit::hasShirt(memory)==victory);
}
// Las cuatro listas provienen de turnos alcanzados con entradas físicas.
// LS 207, de la primera elección a la oferta. Se toman los pasos de la
// primera presentación de cada pareja y la primera imagen de cada frase.
static void checkTentPitch(bool trace=false){
    using enum circus::Phase;
    using enum circus::Cue;
    auto visit=std::make_unique<Coast>();
    auto& g=*visit;
    g.key('v');g.location=Location::Tent;g.screen.camera=64;
    g.hero.pos={243,135};g.hero.facing=Left;g.hero.path.clear();
    auto& s=g.show;
    s.phase=Interrupt;
    auto hash=[&](int left,int top,int right,int bottom){
        std::uint64_t h=14695981039346656037ull;
        for(int y=top;y<bottom;++y)for(int x=left;x<right;++x)
            h=(h^(g.screen.pixels.at(320*y+x)&0xfcfcfc))*1099511628211ull;
        return h;
    };
    g.key('2');
    constexpr int expected[]={28,29,31,32,33,34,36,37,38,40,41,42,43,45};
    int moves=0,pages=0,pause=0,control=0;
    for(int t=1;t<=1700;++t){
        g.step();
        if(moves<14&&t==expected[moves]){
            ++moves;
            if(trace)std::cout<<"SALTO "<<t<<' '<<s.alfredo.pos.x<<' '<<s.alfredo.pos.y
                              <<' '<<s.bill.pos.x<<' '<<s.bill.pos.y<<'\n';
        }
        CHECK((s.alfredo.pos==Point{100+8*moves,110+2*moves}));
        CHECK((s.bill.pos==Point{115+12*moves,110+2*moves}));
        CHECK(g.hero.facing==(t<50?Left:Front));
        if(t<9)CHECK(s.alfredo.facing==Right&&s.bill.facing==Left);
        if(t>=9&&t<50)CHECK(s.alfredo.facing==Front&&s.bill.facing==Front);
        if(s.phase==Offer&&s.lines.empty()){control=t;break;}
        CHECK(s.options().empty());
        if(s.phase!=Offer)continue;
        const auto& line=s.lines.current();
        if(!line.pose){++pause;continue;}
        if(line.duration!=line.initial)continue;
        ++pages;
        CHECK(line.cue==int(pitch1)+pages-1);
        CHECK(line.pose==(pages<=21?(pages%2?3:4):(pages%2?4:3)));
        if(pages<=19)CHECK(line.initial==(pages==16||pages==17?57:33));
        else CHECK(line.initial==TextSpeed::ticks(line.characters())+3);
        if(trace){
            g.draw();
            std::cout<<"FRASE "<<pages<<' '<<t<<' '<<line.initial<<' '<<hash(32,48,320,82)
                     <<' '<<hash(162,84,198,139)<<'\n';
        }
    }
    CHECK(moves==14&&pages==27&&pause==33&&control==1310);
    CHECK(s.options().size()==3&&s.heard);
    if(trace)std::cout<<"OFERTA "<<control<<'\n';
}

// Las seis filas se alcanzan antes del circo recogiendo el pollo, el pétalo
// y el préstamo de dos doblones. Ver research/recorrido_vga_carpa.py.
static void checkTentInventory(bool trace=false){
    auto visit=std::make_unique<Coast>();
    auto& g=*visit;
    g.key('v');
    g.location=Location::Tent;
    g.screen.camera=64;
    g.hero.pos={243,135};g.hero.facing=Front;g.hero.path.clear();
    g.show.alfredo.pos={212,138};g.show.bill.pos={283,138};
    g.show.phase=circus::Phase::Give;
    g.food.place.fill(Kitchen::Bag);
    g.purse.balance=2;g.voodoo.chicken=true;g.townList=true;
    auto reset=[&]{
        g.show.lines.clear();g.forest.petal=true;g.voodoo.identified=false;
        g.estateState.seasoned=false;g.estateState.topping=0;
        g.actions.selected=Verb::Walk;g.food.selected=g.food.usingItem=-1;
    };
    auto item=[](int id){int n=Kitchen::item(id);return n<0?id:n;};
    auto click=[&](int id){
        for(const auto& s:g.inventorySlots())if(s.id==item(id)){
            g.click({s.origin.x+2,s.origin.y+2});
            return;
        }
        std::cerr<<"Objeto ausente del inventario de la carpa: "<<id<<"\n";
        CHECK(false);
    };
    auto text=[&]{
        CHECK(!g.show.lines.empty()&&g.show.lines.current().pose==1);
        g.draw();
        std::uint64_t hash=14695981039346656037ull;
        for(int y=48;y<82;++y)for(int x=32;x<320;++x)
            hash=(hash^(g.screen.pixels.at(320*y+x)&0xfcfcfc))*1099511628211ull;
        return hash;
    };
    auto label=[&](int food){
        // Aísla el nombre nuevo de las diferencias entre la lista y las páginas.
        g.draw();
        std::fill(g.screen.pixels.begin(),g.screen.pixels.end(),0xff000000);
        g.screen.label(g.estateState.title(g.food,food),{176,160},5);
        std::uint64_t hash=14695981039346656037ull;
        for(int y=160;y<168;++y)for(int x=176;x<320;++x)
            hash=(hash^((g.screen.pixels.at(320*y+x)&0xffffff)!=0))*1099511628211ull;
        return hash;
    };
    const int objects[]={497,331,333,378,391,670};
    for(int a:objects)if(a!=333)for(int b:objects){
        reset();
        g.key('u');click(a);
        CHECK(g.food.selected==item(a)&&g.actions.selected==Verb::Use);
        click(b);
        CHECK(g.show.inventory()&&g.actions.selected==Verb::Walk&&g.food.selected==-1);
        CHECK(g.purse.balance==2&&g.voodoo.chicken);
        CHECK(g.food.place[Kitchen::Pan]==Kitchen::Bag&&g.food.place[Kitchen::Meat]==Kitchen::Bag);
        CHECK(g.food.place[Kitchen::Fish]==Kitchen::Bag);
        int meal=a==670?b:b==670?a:0;
        bool combined=meal==331||meal==378;
        CHECK(g.forest.petal!=combined&&g.estateState.seasoned==(meal==331));
        if(combined)CHECK(g.estateState.title(g.food,item(meal))==estate::lines.at(
            meal==331?"seasoned":"seasonedFish").front());
        bool rejected=!combined&&a!=b;
        CHECK(g.show.lines.empty()!=rejected);
        if(rejected)CHECK(g.show.lines.current().text==replies::lines.at("other").front());
        if(trace)std::cout<<"USO "<<a<<' '<<b<<' '<<g.forest.petal<<' '<<g.estateState.seasoned
                          <<' '<<(rejected?text():0)<<' '<<(combined?label(item(meal)):0)<<'\n';
        if(rejected){
            g.key('u');click(331);click(670);
            CHECK(!g.forest.petal&&g.estateState.seasoned&&g.show.inventory()&&!g.show.lines.empty());
        }
    }
    for(int id:objects){
        reset();
        g.key('l');click(id);
        CHECK(g.show.inventory()==(id!=391));
        CHECK(g.show.lines.remainingPages()==(id==391?3:1));
        g.key('u');
        CHECK(g.actions.selected==(id==391?Verb::Walk:Verb::Use));
        if(id!=391){
            click(331);click(670);
            CHECK(!g.forest.petal&&g.estateState.seasoned&&!g.show.lines.empty());
        }
        for(int page=0;!g.show.lines.empty();++page){
            if(trace)std::cout<<"MIRAR "<<id<<' '<<page<<' '<<text()<<'\n';
            g.show.lines.advance();
        }
    }
}

// research/recorrido_vga_duelos.py compara los resultados de --menus-duelo
// con Var[193], los desplazamientos 237/238 y las frases de SC 76/77.
static void checkDuelControls(bool trace=false,bool imported=false){
    using E=duel::Encounter;
    auto scenario=[&](const char* name,bool attack,bool master,std::vector<int> list){
        // La ruta real puede aprender otras réplicas según sus tiempos de entrada.
        // La sonda externa aporta solo el conjunto observado en cada menú.
        if(imported){
            int count=0;
            CHECK(std::cin>>count);
            CHECK(count>=6&&count<=37);
            list.resize(count);
            for(auto& id:list)CHECK(std::cin>>id);
        }
        auto game=std::make_unique<Coast>();
        auto& g=*game;
        g.freeWalk=true;
        g.location=master?Location::Master:Location::Island;
        if(master)g.carla.phase=duel::carla::Visit::Phase::Duel;
        E& bout=master?g.carla.battle:g.road;
        auto& history=g.training.record;
        for(int id:list){
            CHECK(id>=1&&id<=(attack?37:21));
            if(id<=16)(attack?history.known.attacks:history.known.replies).set(id-1);
            else if(attack&&id<=33)history.known.masterAttacks.set(id-17);
        }
        auto reset=[&]{
            bout.pages.clear();
            bout.selection=-1;
            bout.offset=bout.replyOffset=bout.menuTicks=bout.quiet=0;
            bout.phase=E::Phase::Exchange;
            bout.opponent=0;
            bout.fight=duel::Contest{master};
            bout.fight.playerStarts=attack;
            if(!attack)bout.fight.pending=1;
            bout.advance(history);
            CHECK(bout.ready()&&bout.scroll()==0);
            auto ids=bout.fight.choices(history.known);
            for(auto& id:ids)++id;
            CHECK(ids==list);
        };
        reset();
        auto panel=[&]{
            bout.draw(g.screen,{303,82},history);
            // La paleta VGA tiene seis bits por componente.
            std::uint64_t hash=14695981039346656037ull,raw=hash;
            int text=0,arrows=0;
            for(int y=144;y<200;++y)for(int x=0;x<320;++x){
                unsigned rgb=g.screen.pixels.at(320*y+x)&0xffffff;
                if(rgb){if(x<16)++arrows;else ++text;}
                hash=(hash^(rgb&0xfcfcfc))*1099511628211ull;
                raw=(raw^rgb)*1099511628211ull;
            }
            int expected=(bout.scroll()>0)+(bout.scroll()+6<int(list.size()));
            CHECK(text>0&&arrows==48*expected);
            if(trace)std::cout<<"PANEL "<<name<<' '<<bout.scroll()<<' '<<hash<<' '<<text<<' '<<arrows<<' '<<raw<<'\n';
        };
        panel();
        auto input=[&](int x,int y,int expected){
            int before=bout.scroll();
            auto random=history.scriptRandom;
            if(y<0)g.key(char(x));else g.click({x,y});
            int after=bout.scroll();
            int verb=after<before?109:after>before?110:bout.selection<0?0:120+bout.selection;
            CHECK(verb==expected&&after-before==(verb==109?-1:verb==110?1:0));
            if(verb==109||verb==110)random(2);
            CHECK(history.scriptRandom==random);
            CHECK((attack?bout.replyOffset:bout.offset)==0);
            int chosen=0;
            if(verb>=120){
                CHECK(!bout.ready()&&!bout.pages.empty());
                auto text=bout.pages.current().text;
                for(int id:list)
                    if(text==(attack?bout.fight.attack(id-1):bout.fight.reply(id-1)))chosen=id;
                CHECK(chosen==list.at(after+verb-120));
            }else{
                auto rows=bout.layout(history);
                CHECK(bout.ready()&&rows.size()==6);
                for(int i=0;i<6;++i){
                    auto& row=rows[i];
                    int id=list.at(after+i)-1;
                    CHECK(row.y==145+8*i&&row.rowHeight==8&&row.rows.size()==1);
                    CHECK(row.rows.front()==(attack?bout.fight.attack(id):bout.fight.reply(id)));
                }
            }
            if(trace)std::cout<<"MENU "<<name<<' '<<x<<' '<<y<<' '<<before<<' '<<after<<' '<<verb<<' '<<chosen<<'\n';
        };
        auto key=[&](char c,int expected){input(c,-1,expected);};
        key('7',0);key('8',0);key('q',0);input(0,145,0);
        const int last=int(list.size())-6;
        if(last){
            key('a',110);
            panel();
            key('7',0);key('8',0);
            input(8,144,0);input(8,169,0);input(8,171,0);
            input(8,196,0);input(16,193,0);input(318,198,0);
            input(0,145,109);input(0,172,110);input(15,168,109);input(15,195,110);
            key('q',109);
            for(int i=0;i<last;++i)key('a',110);
            panel();
        }
        key('a',0);input(15,195,0);
        for(int i=0;i<last;++i)key('q',109);
        for(int i=0;i<8;++i){
            reset();
            if(last)key('a',110);
            if(i<6)key(char('1'+i),120+i);
            else if(i==6)input(16,145,120);
            else input(16,192,125);
        }
    };
    scenario("breve",true,false,{2,8,34,35,36,37});
    scenario("ataque",true,false,{1,2,4,8,13,34,35,36,37});
    scenario("respuesta",false,false,{1,2,8,17,18,19,20,21});
    scenario("carla",false,true,{1,2,4,5,7,8,9,11,13,14,16,17,18,19,20,21});
}
static void checkDuelMenus(){
    using E=duel::Encounter;
    duel::Record history;
    history.known.attacks.set();history.known.replies.set();
    history.known.masterAttacks.set();history.victories=3;
    audio::Effects audioFx;
    for(bool attacking:{false,true}){
        E bout;
        bout.opponent=0;bout.phase=E::Phase::Exchange;
        bout.fight.playerStarts=attacking;
        if(!attacking)bout.fight.pending=1;
        auto expected=history.scriptRandom;
        bout.advance(history);expected(2);
        CHECK(history.scriptRandom==expected);
        bout.choose(6,history);
        bout.labels(history);bout.labels(history);
        bout.step(history,audioFx);bout.step(history,audioFx);
        CHECK(history.scriptRandom==expected&&bout.scroll()==0);
        bout.step(history,audioFx);expected(2);
        CHECK(history.scriptRandom==expected);
        bout.choose(7,history);expected(2);
        CHECK(history.scriptRandom==expected&&bout.scroll()==1);
        bout.choose(6,history);expected(2);
        // SC 76/77. Rendición en la última fila.
        while(bout.scroll()+6<int(bout.fight.choices(history.known).size())){
            bout.choose(7,history);expected(2);
        }
        bout.choose(7,history);
        bout.choose(5,history);
        CHECK(!bout.fight.yielded&&!bout.animation&&history.scriptRandom==expected);
        // SC 14 conserva la lista activa hasta la voz y dos cesiones.
        int voiced=bout.pages.current().duration;
        for(int tick=1;tick<=voiced+6;++tick){
            bout.step(history,audioFx);
            if(tick%3==0&&tick<voiced+6)expected(2);
            CHECK(history.scriptRandom==expected&&!bout.animation);
            if(tick<voiced+6)CHECK(!bout.fight.yielded&&!bout.ready());
        }
        CHECK(bout.fight.yielded&&!bout.active());
        bout.skip(history);
        CHECK(!bout.active()&&!history.lostByScore&&history.scriptRandom==expected);
    }
    std::stringstream save;
    history.write(save);
    duel::Record resumed;
    CHECK(resumed.read(save)&&resumed.defeats==2&&!resumed.lostByScore&&resumed.scriptRandom==history.scriptRandom);
    for(bool master:{false,true}){
        E bout;
        bout.phase=E::Phase::Exchange;
        bout.fight=duel::Contest{master};
        bout.fight.rival=bout.fight.target();
        auto expected=resumed.scriptRandom;
        constexpr const char* lines[]={"yieldAgain","uncle","trick","lostSword","monkey"};
        const char* key=master?lines[expected(5)]:"yieldFirst";
        bout.advance(resumed);
        CHECK(bout.pages.current().text==duel::road::lines.at(key).front());
        CHECK(resumed.lostByScore&&resumed.scriptRandom==expected);
        bout.skip(resumed);
        CHECK(!bout.active()&&resumed.defeats==(master?4:3));
    }
    for(int move:{0,16,32,33}){
        E bout;
        bout.opponent=0;bout.phase=E::Phase::Exchange;
        bout.fight.playerStarts=true;
        bout.advance(history);
        while(bout.scroll()+6<=move)bout.choose(7,history);
        // Aislar el consumo de SC 79 y comparar el estado tras SC 97.
        duel::Record reference=history;
        // Final anticipado del texto. Queda una tirada tras la primera cesión.
        reference.scriptRandom(2);
        E point;
        bool win=move>=16&&move<33;
        if(!move){
            win=reference.scriptRandom(11)>=duel::skill[0];
            if(win)reference.scriptRandom(3);
        }else if(move==33)reference.scriptRandom(4);
        point.playerPoint=win;
        point.fence(reference);
        bout.choose(move-bout.scroll(),history);
        bout.pages.advance();
        for(int tick=1;tick<=6;++tick){
            bout.step(history,audioFx);
            if(tick<6)CHECK(!bout.fight.player&&!bout.fight.rival&&!bout.animation);
        }
        CHECK(history.scriptRandom==reference.scriptRandom&&bout.playerPoint==win);
        CHECK(bout.fight.player==int(win)&&bout.fight.rival==int(!win));
        if(move==16||move==32){
            CHECK(bout.pages.current().text==duel::road::lines.at("invalid").front());
        }
    }
}
static void checkSurnames(bool list){
    std::set<std::u32string> names;
    for(int a=0;a<8;++a)for(int b=0;b<6;++b)
    for(int c=0;c<4;++c)for(int d=0;d<4;++d){
        int values[]={a,b,c,d},limits[]={8,6,4,4},i=0;
        auto name=mistakenName([&](int limit){
            CHECK(i<4&&limit==limits[i]);
            return values[i++];
        });
        CHECK(i==4&&name.find(U'@')==name.npos);
        names.insert(name);
        if(list){
            std::cout<<a<<' '<<b<<' '<<c<<' '<<d<<' ';
            for(char32_t letter:name){
                CHECK(letter<=0x7f);
                std::cout<<static_cast<char>(letter);
            }
            std::cout<<'\n';
        }
    }
    CHECK(names.size()==272);
    isla::ScriptRandom draw;
    auto name=mistakenName(draw);
    CHECK(name==U"Threewink");
    std::u32string phrase=U"{apellido} / {apellido}";
    insertSurname(phrase,U"{apellido}",name);
    CHECK(phrase==U"Threewink / Threewink");
}

static int tracePierMeeting(){
    using Fall=pier::Fall;
    {
        tavern::Memory progress;
        ScriptRandom random;
        Fall run;
        run.phase=Fall::Reply;
        run.next(random);
        int page=0,steps=0;
        while(run.sheriff.path.empty()&&steps++<2500){
            run.step(progress,random);
            if(run.pages.empty())continue;
            const auto& text=run.pages.current();
            if(text.initial!=text.duration)continue;
            std::cout<<-1<<' '<<page++<<' '<<run.sheriff.pos.x<<' '<<int(text.voice==Voice::Player)<<' '<<text.duration;
            for(auto c:text.text)std::cout<<' '<<int(c);
            std::cout<<'\n';
        }
        CHECK(page==8&&run.phase==Fall::Farewell&&!run.sheriff.path.empty());
        for(int i=1;i<=22;++i){
            for(int t=0;t<3;++t)run.step(progress,random);
            std::cout<<-2<<' '<<i<<' '<<run.sheriff.pos.x<<' '<<run.sheriff.pos.y<<' '<<int(run.sheriff.facing)<<'\n';
        }
        CHECK(run.phase==Fall::Tied);
    }
    for(int excuse=0;excuse<=4;++excuse){
        tavern::Memory progress;
        ScriptRandom random;
        Fall run;
        run.start(Town{},true,run.player,excuse);
        run.surface(progress);
        CHECK(run.phase==Fall::Reunion&&run.player.pos.x==245&&run.lady.pos.x==-25);
        int page=0,steps=0;
        while(run.phase==Fall::Reunion&&steps++<6000){
            run.step(progress,random);
            if(run.pages.empty())continue;
            const auto& text=run.pages.current();
            if(text.initial!=text.duration)continue;
            bool ego=text.voice==Voice::Player;
            const auto& actor=ego?run.player:run.lady;
            if(page==1)CHECK(text.text==pier::lines.at(excuse==4?"pants":"leaders").front());
            if(page==2)CHECK(!ego&&run.lady.pos.x==20&&text.text==pier::lines.at("alive").front());
            CHECK(bool(run.theme.score())==(run.reunionLine>=15));
            std::cout<<excuse<<' '<<page++<<' '<<actor.pos.x<<' '<<ego<<' '<<text.duration<<' ';
            for(auto c:text.text)std::cout<<int(c)<<' ';
            std::cout<<'\n';
        }
        CHECK(run.phase==Fall::Pier&&run.player.pos.x==185&&run.lady.pos.x==345);
    }
    return 0;
}
static int traceDockSpeech(){
    using namespace departure;
    std::string key;
    int x,level;
    while(std::cin>>key>>x>>level){
        while(TextSpeed::level()!=level)TextSpeed::change(level-TextSpeed::level());
        Voyage seq;
        seq.mode=Voyage::Mode::Dock;
        seq.scene.phase=Boarding::Phase::Handover;
        seq.dealer.pos.x=x;
        seq.say(Voyage::Speaker::Stan,key);
        while(!seq.pages.empty()){
            const auto& page=seq.pages.current();
            std::cout<<page.duration;
            auto span=Screen::fixedSpeechWidth(seq.speechX);
            for(const auto& row:Screen::speechLines(prologue::smallFont,page.text,span))std::cout<<' '<<row.size();
            std::cout<<'\n';
            seq.pages.advance();
        }
    }
    return 0;
}
static int traceDockWalks(bool layers=false,bool speech=false){
    using namespace departure;
    int x,y,tx,ty,direction,direct;
    while(std::cin>>x>>y>>tx>>ty>>direction>>direct){
        int number=1;
        if(layers)std::cin>>number;
        int start=-1,stop=-1;
        if(speech)std::cin>>start>>stop;
        const auto& clothes=number==21?shipyard::seller:number==13?jail::otis:
                            number==25?duel::carla::resident:number==2?hook::owner:guybrush;
        isla::Actor actor{clothes,{x,y},isla::Direction(direction),{}};
        if(direct)actor.path={{tx,ty}};
        else actor.walk(pier::scene.map,{tx,ty});
        isla::WalkCycle motion;
        if(start==0)actor.gesture.start(true,true);
        for(int i=0;i<100&&!actor.path.empty();++i){
            for(int step=0;step<3;++step)motion.step(actor);
            if(i+1==start)actor.gesture.start(true);
            if(i+1==stop)actor.gesture.start(false);
            std::cout<<actor.pos.x<<' '<<actor.pos.y<<' '<<int(actor.facing)<<' ';
            if(layers){
                auto cells=actor.sampleLayers(clothes);
                for(int i=0;i<16;++i)if(cells[i]>=0)std::cout<<i<<' '<<cells[i]<<' ';
                std::cout<<"-1 ";
            }
        }
        std::cout<<'\n';
    }
    return 0;
}
static int traceStrides(){
    isla::Point p,q,s;
    int scale;
    while(std::cin>>p.x>>p.y>>q.x>>q.y>>scale>>s.x>>s.y){
        isla::Stride leg;
        leg.begin(p,q,s);
        std::cout<<leg.velocity.x<<' '<<leg.velocity.y;
        for(int i=0;p!=q&&i<2000;++i){
            p=leg.advance(p,scale);
            std::cout<<' '<<p.x<<' '<<p.y<<' '<<leg.remainder.x<<' '<<leg.remainder.y;
        }
        std::cout<<'\n';
    }
    return 0;
}
static int traceWheels(){
    using T=gym::Training;
    T lesson;
    audio::Effects effects;
    Actor hero{guybrush,{134,123},Right};
    lesson.menu=T::Menu::Farmer;
    Purse coins;
    lesson.sequence(T::RollIn,1);
    lesson.animateLesson(effects);
    for(int t=1;t<=T::rollDelay+26*T::cycle;++t){
        lesson.step(hero,effects,coins);
        if(t<=T::rollDelay||t%T::cycle)continue;
        auto& actor=lesson.device;
        std::cout<<actor.pos.x<<' '<<actor.pos.y<<' '<<int(actor.facing)<<' '<<lesson.rollSound;
        auto cells=actor.sampleLayers(T::rolling().suit);
        for(int i=0;i<16;++i)if(cells[i]>=0)std::cout<<' '<<i<<' '<<cells[i];
        std::cout<<'\n';
    }
    CHECK(lesson.pages.empty()&&lesson.device.pos.x==194);
    return 0;
}
static int traceDrill(){
    using T=gym::Training;
    const auto& calls=gym::lines.at(gym::Cue::drillOrders);
    const audio::Effect* soundsById[]={&sounds::effect0038,&sounds::effect0039,&sounds::effect0040,&sounds::effect0041};
    for(int level=0;level<=9;++level){
        while(TextSpeed::level()!=level)TextSpeed::change(level-TextSpeed::level());
        T lesson;
        audio::Effects effects;
        lesson.sequence(T::Drill,20*T::exchangeSteps);
        for(int t=0;!lesson.pages.empty();++t){
            lesson.animateLesson(effects);
            const auto& page=lesson.orders.current();
            if(t%3==0){
                int call=1+int(std::find(calls.begin(),calls.end(),page.text)-calls.begin());
                int sound=0;
                for(int i=0;i<4;++i)if(effects.playing(*soundsById[i])){
                    sound=i+38;
                    effects.stop(*soundsById[i]);
                }
                auto m=lesson.move;
                std::cout<<level<<' '<<t/3<<' '<<(page.duration==page.initial?call:0)<<' '
                         <<m.feet<<' '<<m.blade<<' '<<m.opponent<<' '<<m.parry<<' '<<sound<<'\n';
            }
            lesson.pages.step();
        }
    }
    return 0;
}
static int traceTreasure(bool layers=false,bool pixels=false){
    using enum dig::Excavation::Phase;
    auto scene=std::make_unique<Coast>();
    auto& dig=scene->excavation;
    scene->screen.camera=176;
    dig.begin(scene->screen);
    for(int tick=0;tick<3500;++tick){
        int pc=-1;
        switch(dig.phase){
            case Intro:pc=0xe;break;
            case Start:pc=0x35;break;
            case Dig:pc=0x40;break;
            case PanLeft:pc=0x48;break;
            case Later:pc=0x54;break;
            case ResumeDig:pc=0x85;break;
            case PanRight:pc=0x8a;break;
            case Bottom:pc=0x96;break;
            case Found:pc=0x9f;break;
            case Search:pc=0xc4;break;
            case Wow:pc=0xcc;break;
            case Inspect:pc=0xd7;break;
            case Shirt:pc=0xde;break;
            case Size:pc=0xf4;break;
            case Raise:pc=0x120;break;
            case Lower:pc=0x128;break;
            case Explain:pc=0x134;break;
            case Fill:pc=0x176;break;
            case Refill:pc=0x181;break;
            case PanAway:pc=0x189;break;
            case MuchLater:pc=0x192;break;
            case Return:pc=0x1ee;break;
            case Finish:pc=0x1f4;break;
            case PutAway:pc=0x202;break;
            case Idle:pc=0x219;break;
            default:break;
        }
        if(pixels){
            if(tick%3==0&&dig.active()){
                auto& view=scene->screen;
                dig.draw(view);
                std::string row;
                constexpr char hex[]="0123456789abcdef";
                // Sector del agujero en coordenadas de sala. Limitar a la parte visible.
                for(int y=70;y<144;++y)for(int x=352;x<std::min(448,view.camera+320);++x){
                    auto color=view.pixels[y*320+x-view.camera];
                    for(int shift=20;shift>=0;shift-=4)row+=hex[(color>>shift)&15];
                }
                std::cout<<tick/3<<" "<<view.camera<<" "<<row<<"\n";
            }
        }else if(layers){
            if(tick%3==0&&dig.usingShovel()){
                auto actor=dig.currentPose();
                auto cells=actor.sampleLayers(actor.costume);
                std::cout<<tick/3<<" "<<actor.pose<<" "<<cells[0]<<" "<<cells[1]<<" "<<dig.soundRequest()<<"\n";
            }
        }else if(pc>=0&&!dig.elapsed)std::cout<<pc<<" "<<tick<<"\n";
        if(dig.complete)return 0;
        dig.step(scene->screen,scene->effects);
    }
    return 1;
}
#include "ruta_comercio.hpp"
#include "reloj_pueblo.hpp"

// LF 58. Entradas y verbos observados con teclado y clic en la copia VGA.
static void checkForestOrders(const Coast& base){
    using enum woods::Line;
    auto save=saveGame(base);
    auto branch=[&]{
        auto scene=loadGame(save);
        CHECK(scene&&scene->location==Location::ForkTrail);
        return scene;
    };
    auto order=[](Coast& scene,char key,int x,int y){
        scene.key(key);
        scene.click({x,y});
        for(int i=0;i<480&&(scene.pending||!scene.hero.path.empty()||scene.signTicks);++i)scene.step();
        CHECK(!scene.pending&&scene.hero.path.empty()&&!scene.signTicks);
    };
    {
        // 218. La primera zancada del tendero pasa detrás del objeto de la
        // izquierda. La marcha fuera de las cajas conserva el primer plano.
        auto scene=branch();
        scene->draw();
        auto before=scene->screen.pixels;
        auto& guide=scene->trail;
        guide.start();
        while(guide.room()!=218)guide.nextLeg();
        for(int i=0;i<3;++i)guide.step(218,scene->forest);
        CHECK((guide.guide.pos==Point{154,91}));
        scene->draw();
        CHECK(scene->screen.pixels[88*320+145]==before[88*320+145]);
        CHECK(scene->screen.pixels!=before);
    }
    {
        auto scene=branch();
        auto light=[&](Point p){
            auto& actor=scene->fireflies.insects[0];
            scene->fireflies.insects[1].glow=woods::Glow::Hidden;
            actor.glow=woods::Glow::Hidden;
            scene->draw();
            auto pixels=scene->screen.pixels;
            actor.pos=p;actor.glow=woods::Glow::Flash;
            actor.elapsed=1;actor.leg.from=p;
            scene->draw();
            int changed=0;
            for(int i=0;i<320*144;++i)changed+=pixels[i]!=scene->screen.pixels[i];
            return changed;
        };
        // En 218 el árbol tapa la luz de (151,105) y la silueta del héroe
        // solo deja ver el píxel izquierdo de la que pasa por (98,85).
        CHECK(light({151,105})==0&&light({219,78})==5);
        order(*scene,'w',89,111);
        CHECK((scene->hero.pos==Point{102,110}));
        CHECK(light({98,85})==1&&scene->screen.pixels[85*320+97]==scene->screen.inkColor(14));
    }
    for(int x:{144,248})for(char key:std::string("ogntplus")){
        auto scene=branch();
        const auto start=scene->hero.pos;
        order(*scene,key,x,40);
        if(key=='g'||key=='t'){
            CHECK(scene->location==Location::ForkTrail&&scene->hero.pos==start);
            CHECK(scene->actions.selected==(key=='g'?Verb::Give:Verb::Talk));
        }else CHECK(int(scene->location)==215&&scene->entryObject==668);
    }
    for(int x:{8,256}){
        auto scene=branch();
        scene->vendor.owns=false;scene->forest.explored=false;
        order(*scene,'w',144,40);
        order(*scene,'w',x,x==8?72:40);
        CHECK(int(scene->location)==215&&!scene->forest.explored);
        CHECK(scene->hero.facing==Front&&scene->hero.pos==(x==8?Point{20,110}:Point{255,80}));
        CHECK(!scene->talk.pages.empty()&&!scene->talk.pages.blocksInput());
        CHECK(scene->talk.pages.current().text==woods::lines.at(x==8?lost:needMap).front());
        order(*scene,'p',272,120);
        CHECK(scene->forest.petal);
        order(*scene,'p',272,120);
        CHECK(!scene->talk.pages.empty()&&scene->talk.pages.current().text==woods::lines.at(already).front());
    }
    auto scene=branch();
    scene->vendor.owns=true;
    for(Point p:{Point{144,40},Point{8,72},Point{308,72},Point{8,72},Point{308,72}})
        order(*scene,'w',p.x,p.y);
    CHECK(int(scene->location)==204&&scene->entryObject==669);
    order(*scene,'l',56,120);
    CHECK(scene->forest.rootSeen&&scene->scriptsFrozen());
    auto& pages=scene->talk.pages;
    for(int i=0;i<1800;++i)scene->step();
    for(auto line:{disk22,disk36,disk114}){
        CHECK(!pages.empty()&&pages.current().text==woods::lines.at(line).front());
        scene->draw();
        auto pixels=scene->screen.pixels;
        for(int y:{80,91})for(int x=0;x<320;++x)
            CHECK(pixels[y*320+x]==scene->screen.inkColor(12));
        auto random=scene->training.record.scriptRandom;
        for(int i=0;i<200;++i)scene->step();
        scene->draw();
        CHECK(scene->screen.pixels==pixels&&scene->training.record.scriptRandom==random);
        if(line==disk22)scene->key('a');
        else scene->click({140,72},line==disk36);
    }
    for(int i=0;i<500;++i)scene->step();
    CHECK(pages.empty()&&!scene->scriptsFrozen());
    auto restored=loadGame(saveGame(*scene));
    CHECK(restored&&restored->forest.rootSeen);
    order(*restored,'l',56,120);
    CHECK(!restored->talk.pages.empty()&&restored->talk.pages.current().text==woods::lines.at(ordinary).front());
}

// Sala 58, variante 209. LS 205 detiene música y giro, LS 203/204
// cambian el puente y restauran el tema al final de la segunda espera.
static void checkRavineSign(const Coast& base){
    for(bool open:{false,true})for(char key:std::string("nsyuocpf")){
        auto scene=loadGame(saveGame(base));
        CHECK(scene);
        scene->forest.ravineOpen=open;
        scene->key(key);scene->click({184,112});
        for(int i=0;i<200&&scene->pending;++i)scene->step();
        CHECK(!scene->pending);
        if(key=='n'||key=='s'||key=='y'||key=='u'){
            CHECK(scene->signTicks&&scene->scriptsFrozen());
            for(int i=0;i<84;++i)scene->step();
            CHECK(!scene->signTicks&&scene->forest.ravineOpen!=open&&!scene->scriptsFrozen());
            if(!open&&key=='n'){
                CHECK((scene->hero.pos==Point{154,126}));
                for(auto& light:scene->fireflies.insects)light.glow=woods::Glow::Hidden;
                scene->draw();
                auto hair=scene->screen.pixels[96*320+148];
                auto& f=scene->fireflies.insects[0];
                // Una luz que llega de la franja anterior aparece sobre el pelo
                // al primer cruce. Si ya compartían la franja, queda tapada.
                f.glow=woods::Glow::Fade;f.pos={148,96};f.elapsed=1;f.leg.from={139,94};
                scene->draw();
                CHECK(scene->screen.pixels[96*320+148]==scene->screen.inkColor(14));
                CHECK(hair!=scene->screen.inkColor(14));
                f.leg.from={141,94};
                f.leg.velocity={9,2};
                scene->draw();
                CHECK(scene->screen.pixels[96*320+148]==hair);
                // En 220, la franja de la luz que llega por la derecha
                // alcanza la del hombro. En 209 mira de frente y no llega.
                scene->hero.pos={89,120};scene->hero.facing=Left;
                f.leg.from={106,94};f.leg.velocity={-8,-1};
                CHECK(scene->fireflies.redrawsHero(scene->hero,255));
                f.leg.velocity={-7,5};
                CHECK(!scene->fireflies.redrawsHero(scene->hero,255));
                scene->hero.pos={202,98};scene->hero.facing=Back;
                f.leg.from={218,70};
                CHECK(!scene->fireflies.redrawsHero(scene->hero,255));
            }
        }else{
            CHECK(!scene->signTicks&&scene->forest.ravineOpen==open&&!scene->talk.pages.empty());
            auto reply=key=='o'?"open":key=='p'?"take":"other";
            CHECK(scene->talk.pages.current().text==replies::lines.at(reply).front());
        }
    }
    using namespace sounds;
    for(int route:{0,1,2,3}){
        auto scene=loadGame(saveGame(base));
        CHECK(scene&&scene->music()==&forestMusic);
        bool guide=route>=2, open=route==1, theme=route==3;
        scene->forest.ravineOpen=open;
        if(guide){
            scene->shop.away=true;
            scene->trail.start();
            scene->trail.index=10;
            scene->trail.music=theme;
            CHECK(scene->trail.room()==209&&scene->music()==(theme?&trailMusic:nullptr));
        }else{
            scene->key('s');
            const auto& objects=scene->forest.get(209).room->objects;
            auto o=std::find_if(objects.begin(),objects.end(),[](auto& obj){return obj.id==662;});
            CHECK(o!=objects.end());
            scene->click({o->origin.x+o->size.x/2,o->origin.y+o->size.y/2});
        }
        for(int i=0;i<200&&!scene->signTicks;++i)scene->step();
        std::vector<Color> waiting;
        for(int i=0;i<=84;++i){
            if(i)scene->step();
            CHECK(scene->signTicks==84-i);
            CHECK(scene->music()==(i<84?nullptr:theme?&trailMusic:&forestMusic));
            CHECK(scene->forest.ravineOpen==(i<66?open:!open));
            CHECK(scene->effects.playing(effect0035)==(i==0||i==18));
            if(i==0||i==18)scene->effects.stop(effect0035);
            CHECK(scene->effects.playing(effect0036)==(21<=i&&i<63));
            CHECK(scene->effects.playing(effect0037)==(i==66));
            if(i==66)scene->effects.stop(effect0037);
            if(i==0||i==66||i==83)CHECK(saveGame(*scene).empty());
            if(guide){
                int elapsed=std::max(0,i-66);
                CHECK(scene->trail.crossing&&scene->trail.steps==elapsed);
                CHECK((scene->trail.guide.pos==Point{154,126-2*(elapsed/3)}));
                if(i>=66&&i<=69){
                    auto& screen=scene->screen;
                    screen.pixels.fill(0);
                    scene->trail.draw(screen,*findRoom(209,scene->forest),209);
                    if(i==66)waiting.assign(screen.pixels.begin(),screen.pixels.end());
                    else CHECK(std::equal(waiting.begin(),waiting.end(),screen.pixels.begin())==(i<69));
                }
            }
        }
        auto restored=loadGame(saveGame(*scene));
        CHECK(restored&&restored->music()==scene->music()&&restored->forest.ravineOpen==!open);
        if(guide)CHECK(restored->trail.guide.pos==scene->trail.guide.pos&&restored->trail.crossing);
    }
}
int main(int argc,char** argv){
    if(argc==2&&std::string_view(argv[1])=="--oferta-carpa"){checkTentPitch(true);return 0;}
    if(argc==2&&std::string_view(argv[1])=="--inventario-carpa"){checkTentInventory(true);return 0;}
    if(argc>=2&&std::string_view(argv[1])=="--menus-duelo"){
        if(argc>3||(argc==3&&std::string_view(argv[2])!="--listas"))return 2;
        checkDuelControls(true,argc==3);return 0;
    }
    if(argc==2&&std::string_view(argv[1])=="--poses-barril")return traceKitchenPoses();
    if(argc==2&&std::string_view(argv[1])=="--gaviota")return traceGull();
    if(argc==2&&std::string_view(argv[1])=="--caniches-calle"){checkDogsOnStreet(true);return 0;}
    if(argc==2&&std::string_view(argv[1])=="--puertas"){checkLockedDoors(true);return 0;}
    if(argc==2&&std::string_view(argv[1])=="--reserva"){checkReservationEscape(true);return 0;}
    if(argc==2&&std::string_view(argv[1])=="--reloj-pueblo")return traceVillageClock();
    if(argc==2&&std::string_view(argv[1])=="--comercio"){
        checkStanObjects();checkMachine();checkShipyardPassages();
        return traceTrade();
    }
    if(argc==2&&std::string_view(argv[1])=="--saltos-tesoro"){treasureSkips(true);return 0;}
    if(argc==2&&std::string_view(argv[1])=="--agujero")return traceTreasure(false,true);
    if(argc==2&&std::string_view(argv[1])=="--pala")return traceTreasure(true);
    if(argc==2&&std::string_view(argv[1])=="--tesoro")return traceTreasure();
    if(argc==2&&std::string_view(argv[1])=="--clase")return traceDrill();
    if(argc==2&&std::string_view(argv[1])=="--ruedas")return traceWheels();
    if(argc==2&&std::string_view(argv[1])=="--muelle-83")return tracePierMeeting();
    if(argc==2&&std::string_view(argv[1])=="--texto-muelle")return traceDockSpeech();
    if(argc==2&&std::string_view(argv[1])=="--habla-muelle")return traceDockWalks(true,true);
    if(argc==2&&std::string_view(argv[1])=="--capas-muelle")return traceDockWalks(true);
    if(argc==2&&std::string_view(argv[1])=="--muelle")return traceDockWalks();
    if(argc==2&&std::string_view(argv[1])=="--pasos")return traceStrides();
    bool list=argc==2&&std::string_view(argv[1])=="--apellidos";
    checkSurnames(list);
    if(list)return 0;
    checkJailLights();
    checkDogsOnStreet();
    checkLockedDoors();
    checkTownList();
    checkTownOrder();
    checkDuelControls();
    checkTentInventory();
    checkTentPitch();
    checkDuelMenus();
    checkHookMechanisms();
    checkHullSounds();
    checkStanFarewell();
    checkDockWalk();
    checkShipPresentation();
    checkCrewArrival();
    checkSeaNarration();
    checkUseDoors();
    checkJailVisit();
    checkShipyardPassages();
    checkMachine();
    checkRestock();
    checkStanObjects();
    using enum Location;
    // Cada Coast contiene su propia pantalla. Dejar la pila para las comparaciones de píxeles.
    auto gameStorage=std::make_unique<Coast>();
    auto& game=*gameStorage;
    game.key('v');
    auto step=[&](int count){
        for(int i=0;i<count;++i){
            game.step();
            if(i%5==0)game.draw();
        }
        const bool interrupted=game.road.active();
        if(interrupted){
            CHECK(game.road.phase==duel::Encounter::Phase::Talk);
            game.skip();
            auto options=game.road.topics();
            CHECK(options.back()=="sorry");
            game.key(char('0'+options.size()));
            game.skip();
            CHECK(!game.road.active());
        }
        game.draw();
        std::cout<<int(game.location)<<" "<<game.hero.pos.x<<","<<game.hero.pos.y<<" camera "<<game.screen.camera<<"\n";
        return interrupted;
    };
    auto walk=[&](int x,int y,bool secondary=false,int ticks=180){
        CHECK(x>=0&&x<320);
        // Al despedir a un viajero en el mapa se vuelve a emitir el destino.
        // Un clic perdido sin encuentro sigue siendo un fallo del recorrido.
        for(int attempts=0;;++attempts){
            CHECK(attempts<16);
            bool map=game.location==Island;
            game.click({x,y},secondary);
            if(!step(ticks)||!map||game.location!=Island)break;
        }
        if(game.location==Bar)
            for(int t=0;t<120&&game.screen.camera!=game.barCameraGoal();++t)game.step();
        CHECK(!game.missingRoom);
    };
    auto save=[&](){
        auto data=saveGame(game);
        auto loaded=loadGame(data);
        CHECK(loaded&&data==saveGame(*loaded));
        CHECK(loaded->screen.camera==game.screen.camera);
        loaded->draw();
    };
    walk(300,72);
    walk(66,124,false,560);
    CHECK(game.location==Dock);
    CHECK(!game.road.count&&!game.road.nameTicks&&game.road.following==-1);
    checkDockLights(game);
    for(int i=0;i<3;++i)walk(305,138);
    walk(715-game.screen.camera,105,true);
    CHECK(game.doorOpen);
    walk(715-game.screen.camera,105);
    CHECK(game.location==Bar&&game.music()==&barMusic);
    CHECK((game.hero.pos==Point{66,126}&&game.hero.path.empty()));
    {
        Town::Diners guests;
        for(int i=0;i<9;++i){
            bool hold=i==1||i==3||i==5||i==8;
            for(int visit=0;visit<2;++visit){
                guests.begin(i,12);
                for(int t=0;t<12;++t){
                    guests.advance();
                    constexpr int normal[]={0,1,2,2,1,0};
                    int expected=hold?(visit?2-std::min(t,2):std::min(t,2)):normal[std::min(t,5)];
                    CHECK(guests.poses[i]==expected);
                }
            }
        }
        auto tavern=loadGame(saveGame(game));
        CHECK(tavern);
        auto& service=tavern->service;
        for(bool old:{false,true}){
            service.reset(0,0);
            service.legacyWalk=old;
            for(int t=0;t<80;++t)service.step();
            auto record=saveGame(*tavern);
            CHECK((record.find("@WALK28")==std::string::npos)==old);
            auto copy=loadGame(record);
            CHECK(copy&&copy->service.legacyWalk==old);
            for(int t=0;t<60;++t){
                CHECK(copy->service.cook.pos==service.cook.pos);
                copy->service.step();service.step();
            }
        }
        for(int table=0;table<29;++table){
            service.reset(0,table);
            for(int i=0;i<60&&service.phase!=2;++i)service.step();
            CHECK(service.phase==2&&!service.cook.path.empty());
            for(int i=0;i<25;++i)service.step();
            auto goal=service.cook.path.back();
            auto before=service.cook.pos;
            service.watchTable({goal.x+5,goal.y},tavern->town);
            CHECK(!service.departure.x);
            service.watchTable({goal.x+4,goal.y},tavern->town);
            CHECK(service.departure==before&&service.cook.pos==before&&service.elapsed==0);
            for(int i=0;i<10;++i)service.step();
            auto record=saveGame(*tavern);
            auto tag=record.find("@DETOUR");
            CHECK(tag!=std::string::npos);
            auto restored=loadGame(record);
            CHECK(restored&&restored->service.table==service.table);
            CHECK(restored->service.cook.pos==service.cook.pos&&restored->service.cook.path==service.cook.path);
            record.replace(tag+8,record.find(' ',tag+8)-tag-8,"999");
            CHECK(!loadGame(record));
        }
    }
    save();
    // LS 201. Clic desde la entrada, 33 ciclos de marcha y 40 franjas.
    game.click({313,65});
    for(int t=1;t<=213;++t){
        game.step();
        CHECK(game.screen.camera==std::max(0,(t-93)/3)*8);
        if(t==93)CHECK((game.hero.pos==Point{325,135}));
        if(t==96)CHECK((game.hero.pos==Point{330,136}));
        if(t>=99)CHECK((game.hero.pos==Point{330,137}&&game.hero.path.empty()));
        if(t>=180&&t<=182){
            auto data=saveGame(game);
            auto copy=loadGame(data);
            CHECK(copy&&data==saveGame(*copy));
            CHECK(copy->screen.camera==232&&copy->followCamera.wait==t-180);
            for(int i=t+1;i<=213;++i){
                copy->step();
                CHECK(copy->screen.camera==(i-93)/3*8);
            }
        }
    }
    CHECK(game.screen.camera==320);
    save();
    game.click({210,69},true);
    for(int t=0;t<180&&game.talk.pages.empty();++t)game.step();
    CHECK(!game.talk.pages.empty()&&game.talk.pages.current().text==U"Acogedor.");
    game.skip();
    // LS 203 y 215. La decisión se toma en el clic, no al llegar al umbral.
    for(int x:{311,519,520,594,650}){
        auto visit=loadGame(saveGame(game));CHECK(visit);
        auto& run=*visit;
        auto& chef=run.service;
        chef.reset(0,0);
        chef.open=true;
        chef.phase=x>595?1:2;
        chef.cook.pos={x,125};
        chef.cook.path.push_back(bar::approach323);
        run.hero.pos={330,137};
        run.screen.camera=320;
        run.click({285,91});
        CHECK(chef.warning&&!run.pending&&chef.cook.path.empty()&&!run.hero.path.empty());
        CHECK(chef.cook.facing==(x<330?Right:Left));
        for(int tick=1;tick<12;++tick){
            run.step();
            CHECK(run.talk.pages.empty()&&chef.cook.pos.x==x&&saveGame(run).empty());
        }
        run.step();
        CHECK(run.talk.pages.remainingPages()==2&&run.talk.pages.current().text==U"¡Oye!");
        run.click({10,100});
        CHECK(run.talk.pages.current().text==U"¡No entres en la cocina!");
        run.skip();
        for(int tick=13;tick<=26;++tick)run.step();
        CHECK(!run.hero.path.empty()&&chef.warning);
        auto stop=run.hero.pos;
        run.step();
        CHECK(run.hero.path.empty()&&run.hero.pos==stop);
        for(int i=0;i<6;++i)run.step();
        CHECK(!chef.warning&&run.hero.facing==(stop.x<x?Right:Left));
        if(x<520){
            CHECK(!chef.returning&&chef.phase==2&&chef.departure.x==x&&chef.elapsed==0);
        }else{
            CHECK(chef.returning&&chef.phase==3&&saveGame(run).empty());
            run.click({285,91});run.key('o');run.skip();
            CHECK(!run.pending&&chef.returning&&run.actions.selected==Verb::Walk);
            for(int i=0;i<120&&chef.returning;++i)run.step();
            CHECK(!chef.blocking()&&!chef.phase&&!chef.open&&chef.delay>=906&&chef.delay<=1506);
            CHECK(run.effects.playing(sounds::effect0003)&&run.location==Location::Bar);
        }
    }
    game.click({285,91},true);
    for(int t=0;t<180&&game.talk.pages.empty();++t)game.step();
    CHECK(game.service.warning&&!game.talk.pages.empty());
    game.skip();
    step(4);
    CHECK(!game.service.open);
    {
        auto afterWarning=saveGame(game);
        CHECK(afterWarning.find("@WAIT212 306")!=std::string::npos);
        auto copy=loadGame(afterWarning);
        CHECK(copy&&copy->service.shortWait&&saveGame(*copy)==afterWarning);
        copy->service.shortWait=2;
        copy->barTalk.guest=tavern::Guest::Leaders;
        copy->barTalk.pages.say(Voice::Other,U"Un momento.");
        copy->step();copy->step();
        CHECK(!copy->service.phase&&copy->service.shortWait==153);
        copy->service.reset(0,0);
        copy->step();
        CHECK(!copy->service.phase&&copy->service.delay==3&&copy->service.restarting);
        copy->barTalk.close();
        for(int i=0;i<3;++i)copy->step();
        CHECK(!copy->service.phase&&copy->service.delay>=903&&copy->service.delay<=1503);
    }
    for(int tick=0;tick<600&&!game.service.behind();++tick)game.step();
    CHECK(game.service.behind()&&game.service.open);
    save();
    {
        // LS 203 detiene al cocinero al señalar la puerta. LS 202 no reinicia
        // su recorrido por el mero hecho de haber terminado de cerrar.
        auto visit=loadGame(saveGame(game));CHECK(visit);
        auto& chef=visit->service;
        auto at=chef.cook.pos;
        CHECK(at.x<=310&&visit->screen.camera==320);
        visit->click({284,92},true);
        CHECK(chef.waiting&&chef.cook.path.empty());
        for(int i=0;i<180;++i)visit->step();
        CHECK(chef.cook.pos==at&&chef.waiting&&!chef.open);
        auto record=saveGame(*visit);
        auto marker=record.find(" @CURTAIN");CHECK(marker!=std::string::npos);
        auto resumed=loadGame(record);
        CHECK(resumed&&resumed->service.waiting&&resumed->service.cook.pos==at);
        CHECK(resumed->service.cook.path.empty()&&saveGame(*resumed)==record);
        record.replace(marker+1,8,"@CURTAIX");
        CHECK(!loadGame(record));
        resumed->click({284,92},true);
        for(int i=0;i<90;++i)resumed->step();
        CHECK(resumed->service.waiting&&resumed->service.open);
        auto seed=resumed->town.seed;
        resumed->click({185,125});
        auto& resumedChef=resumed->service;
        CHECK(!resumedChef.waiting&&resumedChef.departure==at&&resumedChef.elapsed==0);
        CHECK(resumedChef.phase==2&&seed!=resumed->town.seed);
        // El desvío ya puede guardarse antes del primer paso del cocinero.
        resumed->hero.path.clear();resumed->pending=nullptr;
        auto initial=saveGame(*resumed);
        CHECK(initial.find("@DETOUR")!=std::string::npos);
        auto copy=loadGame(initial);
        CHECK(copy&&copy->service.cook.pos==at&&copy->service.cook.path==resumedChef.cook.path);
        CHECK(!copy->service.waiting&&copy->service.elapsed==0);
        for(int i=0;i<8;++i)resumed->step();
        CHECK(resumedChef.cook.pos!=at);
    }
    checkKitchenCrossing(game,false);
    CHECK(game.location==Kitchen);
    save();
    checkKitchenImages(game);
    checkGullArrival(game);
    game.key('p');walk(80,100);
    CHECK(game.food.place[0]==1);
    game.key('p');walk(111,115);
    CHECK(game.food.place[1]==1);
    checkKitchenImages(game);
    walk(161,164);
    walk(169,94);
    CHECK(game.food.contents()==0);
    game.key('p');walk(165,94,false,30);
    CHECK(game.food.cooked[0]&&game.food.place[0]==1);
    game.skip();
    walk(211,90,true);
    CHECK(game.food.outside);
    checkKitchenImages(game);
    game.key('p');walk(239,131,false,48);
    CHECK(game.food.place[2]==0&&!game.talk.pages.empty());
    game.skip();
    // Cinco rutas, luego se vuelve al tercer vuelo. Aislar el reloj de la cocina.
    {
        auto kitchen=game.food;
        auto actor=game.hero;
        for(int count:{0,2,5,8,11,5}){
            actor.path.clear();
            actor.pos=galley::approach902;
            int calls=0,ticks=0;
            do{
                kitchen.tick(actor);
                if(kitchen.flap)++calls;
                CHECK(++ticks<300);
            }while(kitchen.air||kitchen.landed);
            const int cycles[]={11,22,46,68,90};
            CHECK(ticks==1+3*cycles[count?(count+1)/3:0]);
            CHECK(calls==count);
            CHECK(kitchen.bird.pos.x==252&&kitchen.bird.pos.y==133);
        }
        CHECK(kitchen.jumps==3);
        actor.pos=galley::approach902;
        kitchen.tick(actor);
        kitchen.place[lookout::Kitchen::Fish]=lookout::Kitchen::Bag;
        for(int i=0;i<450;++i)kitchen.tick(actor);
        CHECK(!kitchen.leaving&&kitchen.bird.pos.x>=340&&kitchen.jumps==3);
    }
    for(int j=0;j<3;++j){
        CHECK(game.food.jumps==j);
        walk(301,134,false,1);
        for(int i=0;i<35&&!game.food.air;++i)game.step();
        CHECK(game.food.air&&game.effects.playing(sounds::effect0069));
        if(j<2)for(int t=0;t<80&&(game.food.air||game.food.landed);++t)game.step();
    }
    game.key('p');walk(239,131,false,45);
    CHECK(game.food.place[2]==1);
    checkKitchenImages(game);
    save();
    {
        auto taken=loadGame(saveGame(game));
        CHECK(taken);
        taken->click({301,134});
        for(int i=0;i<90&&taken->talk.pages.empty();++i)taken->step();
        CHECK(!taken->talk.pages.empty()&&taken->talk.pages.current().text==U"El tablón está enganchado.");
        CHECK(!taken->food.air&&!taken->food.arrival);
    }
    walk(37,100);
    CHECK(game.location==Bar);
    CHECK((game.hero.pos==Point{592,126}&&game.hero.path.empty()));
    walk(4,64);
    CHECK(game.screen.camera==0);
    game.click({51,85});
    for(int t=0;t<200&&game.interlude.turn<0;++t)game.step();
    CHECK(game.location==Ship&&saveGame(game).empty());
    CHECK(game.interlude.turn==0&&game.music()!=&shipMusic);
    for(int t=0;t<63&&game.interlude.turn==0;++t)game.step();
    CHECK(game.interlude.turn==1&&game.interlude.line.empty()&&game.music()==&shipMusic);
    for(int t=0;t<3;++t)game.step();
    CHECK(!game.interlude.line.empty());
    step(180);
    CHECK(game.music()==&shipMusic);
    int turns=1;
    for(int tick=0;game.location==Ship&&tick<7000;++tick){
        game.step();
        if(tick%8==0)game.draw();
        if(!game.interlude.line.empty())turns|=1<<game.interlude.turn;
    }
    CHECK(turns==131071&&game.location==Dock);
    step(30);
    save();
    walk(715-game.screen.camera,105);
    CHECK(game.location==Bar);
    walk(51,85);
    CHECK(game.location==Dock);
    walk(300,135);
    walk(300,135);
    if(game.location==Dock){
        for(int i=0;i<30&&game.screen.camera<688;++i)game.step();
        walk(310,100);
    }
    for(int i=0;i<300&&(game.town.busy()||!game.hero.path.empty());++i)game.step();
    CHECK(game.location==Street);
    checkFootTraffic(game);
    // LS 201 espera un ciclo para confirmar que la cámara se ha detenido.
    CHECK(game.screen.camera>20);
    game.town.callDelay=1;
    game.step();
    CHECK(!game.town.callTicks&&game.town.citizen.pose!=9);
    for(int t=0;t<isla::ScriptClock::cycles(1);++t)game.step();
    for(int step=0;step<42;++step){
        CHECK(game.town.callTicks==std::max(0,30-step));
        CHECK(game.town.citizen.pose==(step<30?9:0)&&game.town.callText==42-step);
        game.draw();
        auto pixels=game.screen.pixels;
        game.screen.fixedSpeech(U"¡Braaak!",312-game.screen.camera,70,10);
        CHECK(pixels==game.screen.pixels);
        game.step();
    }
    CHECK(!game.town.callText&&!game.town.callTicks&&game.town.citizen.pose==0);
    game.town.callDelay=1;
    game.step();
    game.screen.camera-=2*isla::FollowCamera::strip;
    for(int t=0;t<isla::ScriptClock::cycles(1);++t)game.step();
    CHECK(!game.town.callTicks&&game.town.citizen.pose!=9);
    save();
    walk(5,130);
    walk(10,125);
    CHECK(game.screen.camera==0);
    game.town.callDelay=1;
    game.step();game.step();
    CHECK(!game.town.callTicks&&game.town.citizen.pose!=9);
    auto beforeClock=game.hero.pos;
    game.hero.walk(street::walkmap,{250,130});
    walk(160,34,true,1);
    CHECK(game.hero.pos==beforeClock&&game.hero.path.empty());
    CHECK(game.talk.pages.current().text==U"Las diez.");
    game.skip();
    for(int id=453;id<=456;++id){
        auto point=Town::approach(id);
        if(point.x-game.screen.camera>=320)walk(295,125,false,360);
        if(point.x<game.screen.camera)walk(5,130,false,360);
        walk(point.x-game.screen.camera,id==456?90:70,true,330);
        CHECK(game.town.source==id&&!game.town.busy());
        auto dest=Town::approach(game.town.target);
        CHECK(game.hero.pos==nearest(street::walkmap,dest).point);
        save();
    }
    if(game.screen.camera<145)walk(313,132,false,360);
    walk(437-game.screen.camera,85);
    CHECK(game.location==Dock&&game.town.clockVisits==1);
    save();
    walk(309,96);
    CHECK(game.location==Street);
    walk(160-game.screen.camera,34,true,1);
    CHECK(game.talk.pages.current().text==U"Veamos.  Siguen siendo las diez.");
    game.skip();
    walk(437-game.screen.camera,85);
    for(int i=0;i<8&&game.screen.camera>0;++i)walk(10,137);
    if(game.location==Dock)walk(15,75,false,480);
    CHECK(game.location==Lookout);
    walk(300,72,false,500);
    walk(135,86,false,500);
    walk(0,118,false,450);
    CHECK((game.location==Clearing&&game.hero.pos==Point{210,117}));
    auto waitFor=[&](circus::Phase target){
        for(int i=0;i<8000;++i){
            if(game.location==Tent&&game.show.phase==target&&game.show.lines.empty())return;
            game.step();
            if(i%20==0)game.draw();
        }
        std::cerr<<"phase "<<int(game.show.phase)<<" wanted "<<int(target)<<"\n";
        CHECK(false);
    };
    using enum circus::Phase;
    walk(93,60);
    CHECK(game.music()==&circusMusic);
    waitFor(Interrupt);
    CHECK(game.show.options().size()==5&&saveGame(game).empty());
    CHECK((game.hero.pos==Point{243,135})&&game.hero.facing==Left);
    CHECK(!game.show.argument.empty());
    CHECK(circus::Show::brotherScale(game.show.alfredo)==138&&circus::Show::brotherScale(game.show.bill)==138);
    checkCircusInterrupt(game);
    game.key('2');
    for(int tick=1;tick<=49;++tick){
        game.step();
        CHECK(game.hero.facing==Left);
        if(tick==28)CHECK(!game.show.lines.empty()&&game.show.lines.current().voice==Voice::Player);
    }
    CHECK((game.show.alfredo.pos==Point{212,138}&&game.show.bill.pos==Point{283,138}));
    waitFor(Offer);
    CHECK(game.hero.facing==Front);
    CHECK(circus::Show::brotherScale(game.show.alfredo)==255&&circus::Show::brotherScale(game.show.bill)==255);
    game.key('2');
    waitFor(Price);
    game.key('2');
    step(400);
    CHECK(game.location==Clearing&&game.show.heard&&!game.show.agreed);
    CHECK(!game.show.music&&game.music()!=&circusMusic);
    save();
    walk(93,60);
    CHECK(game.show.music&&game.music()==&circusMusic);
    waitFor(Interrupt);game.key('1');waitFor(Offer);game.key('1');
    waitFor(Helmet);game.key('1');
    step(1200);
    CHECK(game.location==Clearing&&game.show.agreed&&!game.show.paid);
    CHECK(!game.show.music&&game.music()!=&circusMusic);
    save();
    walk(93,60);
    CHECK(game.show.music&&game.music()==&circusMusic);
    waitFor(Interrupt);game.key('1');waitFor(Helmet);
    for(Point outside:{Point{251,153},Point{251,168},Point{0,169}}){
        game.click(outside);
        CHECK(game.show.phase==Helmet&&game.show.lines.empty());
    }
    game.click({250,168});
    CHECK(game.show.phase==Give&&!game.show.lines.empty());
    CHECK(game.show.lines.current().text==U"Claro que tengo un casco.  ¿Qué clase de idiota  creéis que soy?");
    CHECK(game.show.lines.current().characters()==69);
    CHECK(game.show.lines.current().duration==isla::TextSpeed::ticks(69));
    {
        int initial=isla::TextSpeed::level();
        for(int level=0;level<10;++level){
            while(isla::TextSpeed::level()!=level)isla::TextSpeed::change(level-isla::TextSpeed::level());
            circus::Show reading;
            reading.change(Helmet);
            reading.select(1);
            CHECK(reading.lines.current().duration==3*((60+69*(9-level)+5)/6));
        }
        while(isla::TextSpeed::level()!=initial)isla::TextSpeed::change(initial-isla::TextSpeed::level());
    }
    waitFor(Give);
    checkCircusHelmet(game);
    // Mapa completo de LS 200 medido con research/hermanos.py.
    for(int y=0;y<144;++y)for(int x=64;x<384;++x){
        int expected=0;
        if(y>=93&&y<=138){
            if(x>=200&&x<=223)expected=3;
            if(x>=272&&x<=295)expected=4;
        }
        CHECK(game.show.brotherAt({x,y})==expected);
    }
    game.click({170,175},true);
    CHECK(game.show.phase==Give&&!game.show.lines.empty());
    CHECK(game.show.lines.current().text==Kitchen::description(Kitchen::Pan).front());
    game.skip();
    game.key('u');game.click({170,164});
    CHECK(game.show.inventory()&&game.food.place[Kitchen::Meat]==Kitchen::Bag);
    for(int brother:{3,4}){
        game.key('g');game.click({170,164});
        auto foot=brother==3?game.show.alfredo.pos:game.show.bill.pos;
        game.click({foot.x-game.screen.camera,foot.y-12});
        CHECK(game.show.phase==ShowItem&&!game.show.inventory());
        for(int i=0;i<60&&game.show.lines.empty();++i)game.step();
        CHECK(game.show.phase==Give&&!game.show.lines.empty());
        CHECK(game.show.lines.current().pose==brother);
        CHECK(game.show.lines.current().text==circus::script.at(circus::Cue::invalid).front());
        CHECK(game.food.place[Kitchen::Meat]==Kitchen::Bag);
        game.skip();
    }
    // Las dos columnas y las otras páginas deben usar los mismos objetos que el panel.
    {
        const auto balance=game.purse.balance;
        const bool spade=game.shop.spade.held,sword=game.shop.blade.held;
        const bool minutes=game.pirates.minutes,chicken=game.voodoo.chicken;
        game.purse.balance=2;
        game.shop.spade.held=game.shop.blade.held=game.pirates.minutes=game.voodoo.chicken=true;
        const auto kitchen=game.food.place;
        game.click({170,175});
        CHECK(game.actions.selected==Verb::Walk&&game.food.selected==-1);
        game.key('u');game.click({270,175});
        CHECK(game.show.inventory()&&game.food.selected==-1);
        auto rejectGift=[&](Point item,int id,int actor){
            game.key('g');game.click(item);
            CHECK(game.food.selected==id&&game.actions.selected==Verb::Give);
            const auto foot=actor==3?game.show.alfredo.pos:game.show.bill.pos;
            game.actions.cursor={foot.x-game.screen.camera,foot.y-12};
            CHECK(game.commandTitle().ends_with(U" a Fettucini Brothers"));
            game.click(game.actions.cursor);
            CHECK(game.show.phase==ShowItem&&game.show.shownItem==id);
            CHECK(game.food.selected==-1&&game.actions.selected==Verb::Walk);
            for(int i=0;i<60&&game.show.lines.empty();++i)game.step();
            CHECK(game.show.phase==Give&&!game.show.lines.empty());
            CHECK(game.show.lines.current().pose==actor);
            CHECK(game.show.lines.current().text==circus::script.at(circus::Cue::invalid).front());
            CHECK(game.purse.balance==2&&game.food.place==kitchen);
            game.skip();
        };
        // LS 200 en 0128 delega Mirar en SC 4. Las páginas no cierran
        // la entrega, consumen un objeto ni activan el disparo.
        const bool identified=game.voodoo.identified;
        const bool petal=game.forest.petal;
        game.voodoo.identified=false;
        game.forest.petal=true;
        auto inspect=[&](Point p,const auto& pages,bool secondary=false){
            if(!secondary)game.key('l');
            game.click(p,secondary);
            CHECK(game.show.phase==Give&&game.actions.selected==Verb::Walk&&game.food.selected==-1);
            CHECK(game.show.lines.remainingPages()==int(pages.size()));
            for(const auto& text:pages){
                CHECK(game.show.lines.current().text==text&&game.show.lines.current().pose==1);
                if(game.show.lines.current().interruptible)game.skip();else game.click({1,1});
            }
            CHECK(game.show.inventory()&&game.food.place==kitchen);
        };
        for(int coins:{1,2}){
            game.purse.balance=coins;
            inspect({175,155},std::array{game.purse.look()},coins==1);
            CHECK(game.purse.balance==coins);
        }
        inspect({20,192},fortune::lines.at("inspect"));
        CHECK(game.voodoo.identified&&game.voodoo.chicken);
        inspect({270,164},woods::lines.at(woods::Line::petal),true);
        CHECK(game.forest.petal);
        // SC 4, SC 8 y OC 670. La combinación funciona en los dos órdenes
        // y solo consume el pétalo. Los hermanos siguen esperando el casco.
        const bool seasoned=game.estateState.seasoned;
        const auto topping=game.estateState.topping;
        for(int item:{Kitchen::Meat,Kitchen::Fish})for(bool petalFirst:{false,true}){
            const Point flower{270,164},meal{170,item==Kitchen::Meat?164:184};
            game.food.place[item]=Kitchen::Bag;
            game.forest.petal=true;
            game.key('u');
            game.click(petalFirst?flower:meal);
            CHECK(game.food.selected==(petalFirst?estate::Estate::petal:item));
            game.click(petalFirst?meal:flower);
            CHECK(game.show.inventory()&&!game.forest.petal&&game.food.place[item]==Kitchen::Bag);
            CHECK(game.actions.selected==Verb::Walk&&game.food.selected==-1);
            CHECK(game.estateState.title(game.food,item)==estate::lines.at(
                item==Kitchen::Meat?"seasoned":"seasonedFish").front());
            game.food.place=kitchen;
            game.estateState.seasoned=seasoned;
            game.estateState.topping=topping;
        }
        game.forest.petal=true;
        game.key('u');game.click({270,164});game.click({170,175});
        CHECK(game.show.inventory()&&game.forest.petal&&game.food.place==kitchen);
        CHECK(!game.show.lines.empty()&&game.show.lines.current().text==replies::lines.at("other").front());
        inspect({270,175},store::lines.at(store::Cue::shovelLabel));
        inspect({270,182},store::lines.at(store::Cue::swordLabel));
        const auto trial=game.barTalk.memory.trials[0];
        const bool dug=game.excavation.complete;
        game.barTalk.memory.trials[0]=tavern::Progress::Acquired;
        game.excavation.complete=true;
        inspect({175,192},duel::carla::lines.at("read"));
        inspect({270,192},dig::lines.at(dig::Cue::inscription));
        game.barTalk.memory.trials[0]=trial;
        game.excavation.complete=dug;
        game.voodoo.identified=identified;
        game.forest.petal=petal;
        rejectGift({175,155},497,3);
        rejectGift({270,175},410,4);
        rejectGift({270,182},402,3);
        rejectGift({20,192},391,4);
        game.key('g');game.click({170,175});game.click({70,191});
        CHECK(game.estateState.showLoot&&game.food.selected==-1);
        game.click({148,105});
        CHECK(game.show.inventory());
        inspect({270,155},grog::lines.at("minutes0020"),true);
        const auto safe=game.shop.safe;
        const bool vase=game.estateState.vase,redeemed=game.shop.redeemed;
        game.estateState.vase=true;
        game.shop.safe.reset();
        inspect({20,192},estate::lines.at("vase"),true);
        game.shop.safe.emplace(store::CreditPuzzle::Sequence{1,2,3,4},true);
        game.shop.redeemed=false;
        inspect({20,192},store::lines.at(store::Cue::creditLabel));
        game.shop.safe=safe;game.shop.redeemed=redeemed;
        game.estateState.vase=vase;
        rejectGift({270,155},-3,3);
        game.click({70,191});
        CHECK(!game.estateState.showLoot&&game.shop.spade.held&&game.shop.blade.held);
        CHECK(game.pirates.minutes&&game.voodoo.chicken);
        game.purse.balance=balance;
        game.shop.spade.held=spade;game.shop.blade.held=sword;
        game.pirates.minutes=minutes;game.voodoo.chicken=chicken;
    }
    // LS 200 también admite Usar la cacerola directamente en el inventario.
    {
        auto show=game.show;
        auto hero=game.hero;
        auto food=game.food;
        auto town=game.town;
        game.key('u');
        auto actions=game.actions;
        const InventorySlot pan[]={{Kitchen::Pan,U"cacerola",{157,171},255}};
        show.click({170,175},game.screen,actions,food,hero,false,pan);
        CHECK(show.phase==ShowItem&&actions.selected==Verb::Walk);
        for(int i=0;i<60&&show.phase!=Approval;++i)
            show.step(hero,game.screen,town,food,game.purse,game.effects);
        CHECK(show.phase==Approval&&hero.pose==6&&!show.lines.empty());
        CHECK(show.lines.current().pose==4&&show.lines.current().text==circus::script.at(circus::Cue::valid).front());
        CHECK(food.place[Kitchen::Pan]==Kitchen::Bag);
    }
    game.key('g');game.click({170,175});
    game.click({148,105});
    waitFor(TryOn);
    CHECK((game.hero.pos==Point{243,135})&&game.hero.pose==6);
    for(int i=0;i<32;++i)game.step();
    CHECK(game.show.lines.empty()&&game.show.phase==TryOn);
    game.step();
    CHECK(game.show.phase==Approval&&!game.show.lines.empty());
    CHECK(game.show.lines.current().pose==4&&game.hero.pose==6);
    CHECK(game.show.lines.current().text==circus::script.at(circus::Cue::valid).front());
    for(int i=0;i<6;++i)game.step();
    CHECK(game.hero.pose==6&&game.show.phase==Approval);
    game.click({80,60});game.step();
    for(int i=0;i<15;++i){
        CHECK(game.show.phase==RemovePan&&game.hero.pose==7&&game.hero.tick==i);
        game.draw();game.step();
    }
    CHECK(game.show.phase==Follow&&game.hero.pose==0&&game.food.place[Kitchen::Pan]==Kitchen::Bag);
    game.click({80,60});game.step();
    CHECK(game.show.phase==Follow&&game.hero.pose==8&&!game.show.lines.empty()&&game.show.lines.current().pose==4);
    game.click({80,60});game.step();
    CHECK(game.show.phase==WalkAcross&&game.hero.pose==6&&!game.hero.path.empty());
    waitFor(AtCannon);
    CHECK(game.hero.pose==0&&game.hero.facing==Front&&game.show.alfredo.facing==Back&&game.show.bill.facing==Left);
    for(int i=0;i<9;++i){
        CHECK(game.show.phase==AtCannon&&game.show.lines.empty());
        game.step();
    }
    CHECK(game.show.phase==Echo&&game.show.lines.remainingPages()==3);
    {
        auto skipped=game.show;
        skipped.skip();
        CHECK(skipped.phase==Prepare&&skipped.lines.empty()&&skipped.echo.empty());
    }
    for(int i=0;i<3;++i)game.click({80,60});
    for(int i=0;i<100&&game.show.phase==Echo;++i)game.step();
    CHECK(game.show.phase==CallOut&&game.hero.facing==Right&&game.show.lines.remainingPages()==1);
    CHECK(game.show.lines.current().text==U"ECO");
    auto checkEcho=[&](std::u32string_view text,int x,int y){
        game.draw();
        auto pixels=game.screen.pixels;
        game.screen.fixedSpeech(text,x,y,15);
        CHECK(game.screen.pixels==pixels);
    };
    checkEcho(U"ECO",215,41);
    game.click({80,60});game.step();
    for(int i=0;i<12;++i){
        CHECK(game.show.phase==EchoPause&&game.show.echo.empty());
        game.step();
    }
    CHECK(game.show.phase==Prepare&&!game.show.echo.empty()&&game.show.echo.current().text==U"eco");
    checkEcho(U"eco",160,8);
    game.step();
    CHECK(!game.hero.path.empty()&&!game.show.echo.empty());
    waitFor(Perform);
    game.effects=audio::Effects{};
    CHECK((game.hero.pos==Point{317,122})&&game.hero.facing==Front);
    CHECK(game.hero.pose==8&&game.music()==&circusMusic);
    for(int t=1;t<=101;++t){
        game.step();game.draw();
        CHECK(game.show.phase==Perform&&game.hero.pose==(t<87?8:9));
        CHECK(bool(game.music())==(t<87));
        CHECK(game.effects.playing(sounds::effect0061)==(t>=87));
    }
    game.step();
    constexpr Point flightPath[]={
        {239,36},{225,36},{209,39},{188,44},{170,48},{170,48},{170,48},{170,48},
        {170,51},{170,53},{170,56},{170,60},{170,65},{170,70},{170,75},{170,80},
        {170,85},{170,90},{170,95},{170,100},{170,105},{170,105}
    };
    for(int step=0;step<66;++step){
        const int t=step/3;
        CHECK(game.show.phase==Flight&&!game.music());
        CHECK(game.show.airborne.pos==flightPath[t]&&game.show.airborne.pose==(t<21?10:11));
        CHECK(game.effects.playing(sounds::effect0061)==(t<5));
        CHECK(game.effects.playing(sounds::effect0062)==(t>=5));
        CHECK(game.food.place[Kitchen::Pan]==Kitchen::Bag);
        game.draw();game.step();
    }
    CHECK(game.food.place[Kitchen::Pan]==Kitchen::Consumed);
    for(int t=0;t<15;++t){
        CHECK(game.show.phase==Landed&&game.show.lines.empty());
        game.step();
    }
    CHECK(game.show.phase==Relief&&!game.show.lines.empty());
    waitFor(Answer);
    CHECK((game.hero.pos==Point{317,122})&&game.hero.facing==Front&&game.hero.pose==9);
    CHECK(circus::Show::brotherScale(game.show.alfredo)==167&&circus::Show::brotherScale(game.show.bill)==167);
    CHECK(game.food.place[Kitchen::Pan]==Kitchen::Consumed&&game.purse.balance==0);
    game.key('2');
    for(int i=0;i<500&&game.show.phase==Pay&&!game.show.lines.empty()&&game.show.lines.current().pose==1;++i)game.step();
    CHECK(game.show.phase==Pay&&!game.show.lines.empty()&&game.show.lines.current().pose==3);
    CHECK(game.music()==&circusMusic);
    for(int tick=0;tick<2000&&game.location==Tent;++tick)game.step();
    step(90);
    CHECK(game.show.paid&&game.purse.balance==478&&game.location==Clearing);
    CHECK(!game.show.music&&game.music()!=&circusMusic);
    save();
    walk(93,60,false,45);
    CHECK(game.location==Clearing&&game.purse.balance==478&&!game.talk.pages.empty());
    game.skip();
    walk(310,94,false,500);
    walk(300,115,false,500);
    CHECK(game.location==Island);
    walk(66,124,false,560);
    CHECK(game.location==Dock);
    CHECK(!game.road.count&&!game.road.nameTicks&&game.road.following==-1);
    for(int i=0;i<5&&game.screen.camera<688;++i)walk(305,138);
    walk(309,96);
    CHECK(game.location==Street);
    walk(164,93,true,80);
    CHECK(game.vendor.active());
    game.skip();
    CHECK(game.vendor.options(game.purse).size()==4);
    CHECK(game.screen.camera>20);
    game.town.callDelay=1;
    game.step();game.step();
    CHECK(game.vendor.active()&&!game.town.callTicks&&game.town.citizen.pose!=9);
    game.key('4');game.skip();
    CHECK(game.vendor.options(game.purse).size()==3);
    game.key('2');game.skip();
    CHECK(game.vendor.owns&&game.purse.balance==378);
    save();
    walk(164,93,true,50);
    game.skip();
    CHECK(!game.vendor.active()&&game.purse.balance==378);
    game.click({270,155});
    CHECK(game.vendor.read&&!game.vendor.pages.empty());
    auto unfold=[&]{
        int ticks=game.vendor.mapTurn+game.vendor.unfold;
        CHECK(ticks==60||ticks==63);
        for(int i=0;i<ticks;++i){
            CHECK(game.vendor.mapMoving()&&saveGame(game).empty());
            game.draw();game.step();
        }
        CHECK(!game.vendor.mapMoving()&&game.vendor.holdingMap);
    };
    auto reveal=[&]{
        for(int n=3;n>0;--n){
            CHECK(game.vendor.black==n&&saveGame(game).empty());
            game.draw();
            CHECK(std::all_of(game.screen.pixels.begin(),game.screen.pixels.end(),[](auto p){return p==0xff000000;}));
            game.step();
        }
        CHECK(game.vendor.viewing&&!game.vendor.black);
    };
    auto fold=[&]{
        for(int n=15;n>0;--n){
            CHECK(game.vendor.fold==n&&saveGame(game).empty());
            game.draw();game.step();
        }
        CHECK(!game.vendor.active()&&!game.readingDocument());
    };
    unfold();
    game.skip();game.draw();
    CHECK(game.vendor.viewing&&saveGame(game).empty());
    reveal();
    game.click({180,45});
    fold();
    save();
    game.click({270,155});
    unfold();reveal();
    CHECK(game.vendor.viewing);
    game.skip();
    fold();
    CHECK(!game.vendor.active());
    walk(25,132);
    walk(160-game.screen.camera,72,false,300);
    CHECK(game.location==HighStreet);
    checkHighTraffic(game);
    checkHighArch(game);
    {
        // LS 200 de la sala 78 con el estado inicial del generador original.
        departure::ChurchLights candles;
        for(unsigned flames:{170,235,173,175,141,45,180,253,87,83,193,165,45,60,104,209,81,80,101,104,173,168,155,219}){
            for(int sub=0;sub<3;++sub){
                candles.step();
                CHECK(candles.flames==flames&&candles.wait==2-sub);
            }
        }
    }
    for(int side:{9,308}){
        auto early=loadGame(saveGame(game));CHECK(early);
        auto go=[&](int x,int y,bool other=false){
            early->click({x-early->screen.camera,y},other);
            for(int step=0;step<220;++step)early->step();
            early->draw();
            CHECK(!early->missingRoom);
        };
        go(540,93);
        CHECK(early->location==HighStreet&&!early->churchOpen);
        go(540,93,true);
        CHECK(early->churchOpen);
        early=loadGame(saveGame(*early));CHECK(early&&early->churchOpen);
        go(540,93);
        CHECK(early->location==EarlyChurch&&early->music()==&churchMusic);
        CHECK(early->hero.pos.x==145&&early->hero.pos.y==142);
        CHECK(early->landing.atlas.wedding.phase==departure::Wedding::Free);
        auto saved=saveGame(*early);
        CHECK(saved.find(" CHURCH")!=std::string::npos&&!loadGame(saved.substr(0,saved.find(" CHURCH"))));
        auto pos=saved.find(" @CANDLES ");
        CHECK(pos!=std::string::npos);
        auto suffix=saved.substr(saved.find_first_of(" \n",saved.find(' ',pos+10)+1));
        auto legacy=saved.substr(0,pos)+suffix;
        CHECK(loadGame(legacy));
        CHECK(!loadGame(saved.substr(0,pos)+" @CANDLES 256 0"+suffix)
            &&!loadGame(saved.substr(0,pos)+" @CANDLES 4 3"+suffix));
        auto copy=loadGame(saved);CHECK(copy&&copy->location==EarlyChurch);
        for(int i=0;i<36;++i){
            auto& first=early->landing.atlas.wedding.lights;
            auto& restored=copy->landing.atlas.wedding.lights;
            CHECK(first.wait==restored.wait&&first.flames==restored.flames);
            CHECK(early->training.record.scriptRandom==copy->training.record.scriptRandom);
            copy->step();early->step();
        }
        early=std::move(copy);
        auto first=early->landing.atlas.wedding.lights.flames;
        for(int i=0;i<30&&first==early->landing.atlas.wedding.lights.flames;++i)early->step();
        CHECK(early->landing.atlas.wedding.lights.flames!=first);
        go(155,104);
        CHECK(early->location==EarlyChurch&&early->hero.pos.y<=106);
        go(side,118);
        CHECK(early->location==HighStreet&&early->churchOpen&&early->music()!=&churchMusic);
        go(540,93,true);
        CHECK(!early->churchOpen&&early->location==HighStreet);
        auto closed=loadGame(saveGame(*early));
        CHECK(closed&&closed->churchVisited&&!closed->churchOpen);
        CHECK(closed->training.record.scriptRandom==early->training.record.scriptRandom);
    }
    for(int branch=0;branch<3;++branch){
        auto visit=loadGame(saveGame(game));CHECK(visit);
        auto advance=[&](int n){while(n-->0)visit->step();visit->draw();};
        auto go=[&](int x,int y,int ticks=125){
            visit->click({x-visit->screen.camera,y},true);advance(ticks);
        };
        go(604,85);
        CHECK(visit->location==Alley&&visit->encounter.busy()&&saveGame(*visit).empty());
        if(branch==0)advance(1600);else visit->skip();
        CHECK(visit->encounter.options().size()==3);
        if(branch==2)visit->click({40,197});else visit->key(char('1'+branch));
        advance(600);
        CHECK(visit->encounter.phase==alley::Encounter::Name&&visit->encounter.options().size()==3);
        visit->key(char('1'+branch));
        if(branch==2)visit->skip();
        advance(2100);
        CHECK(!visit->encounter.busy()&&visit->encounter.met);
        visit=loadGame(saveGame(*visit));CHECK(visit&&visit->location==Alley&&visit->encounter.met);
        go(145,62,34);
        CHECK(!visit->talk.pages.empty()&&visit->talk.pages.current().text==alley::lines.at("poster0031").front());
        advance(400);
        go(243,60,1);
        for(int i=0;i<200&&visit->talk.pages.empty();++i)advance(1);
        CHECK(!visit->talk.pages.empty()&&visit->talk.pages.current().text==alley::lines.at("sign0027").front());
        advance(250);
        go(45,99,240);
        CHECK((visit->location==HighStreet&&visit->hero.pos==Point{611,102}));
        go(604,85);
        CHECK(visit->location==Alley&&!visit->encounter.busy());
    }
    walk(188,111,true);
    CHECK(game.shop.open);
    walk(188,111);
    CHECK(game.location==Store);
    game.key('p');walk(143,60);
    CHECK(game.shop.spade.due()&&game.hero.pos.y==77);
    save();
    checkShopArrival();
    checkShopInterceptions(game);
    checkShopGift(game,{270,175},store::Cue::ask);
    walk(75,109);
    CHECK(game.location==Store&&game.shop.active()&&saveGame(game).empty());
    if(!game.shop.pages.empty())game.skip();
    for(int i=0;i<180&&(game.shop.menu!=store::Shop::Menu::Ask||!game.hero.path.empty());++i)game.step();
    CHECK(game.shop.menu==store::Shop::Menu::Ask);
    CHECK((game.hero.pos==Point{232,135}));
    game.key('1');game.skip();
    game.key('3');game.skip();
    CHECK(!game.shop.spade.held&&game.purse.balance==378);
    CHECK(game.shop.pages.current().text==store::lines.at(store::Cue::afford).front());
    game.skip();
    game.skip();
    game.key('p');walk(143,60);
    CHECK(game.shop.spade.due());
    walk(290,110,true);
    if(!game.shop.pages.empty())game.skip();
    CHECK(game.shop.options(game.purse).size()==2);
    game.key('1');game.skip();
    game.key('2');game.skip();
    CHECK(game.shop.spade.quoted&&game.shop.options(game.purse).size()==3);
    game.key('1');game.skip();
    CHECK(game.shop.spade.paid&&game.purse.balance==303);
    CHECK(game.shop.menu==store::Shop::Menu::Ask&&game.shop.options(game.purse).back()==store::Cue::browse);
    game.skip();
    game.key('p');walk(226,95);
    CHECK(game.shop.blade.due());
    walk(290,110,true);
    if(!game.shop.pages.empty())game.skip();
    game.key('1');game.skip();
    game.key('1');game.skip();
    CHECK(game.shop.blade.paid&&game.purse.balance==203);
    CHECK(game.shop.menu==store::Shop::Menu::Ask&&game.shop.options(game.purse).back()==store::Cue::browse);
    game.skip();
    checkShopRemarks(game);
    checkShopGift(game,{270,175},store::Cue::returnShovel);
    checkShopGift(game,{170,155},store::Cue::purpose);
    {
        // SC 56 de Stan habilita la pregunta. El resto se juega en la tienda.
        auto run=loadGame(saveGame(game));
        CHECK(run&&run->shop.safe);
        using enum store::Cue;
        auto tick=[&](int count){
            for(int i=0;i<count;++i){run->step();if(i%10==0)run->draw();}
        };
        auto choose=[&](store::Cue cue){
            if(!run->shop.pages.empty())run->skip();
            auto choices=run->shop.options(run->purse);
            auto it=std::find(choices.begin(),choices.end(),cue);
            CHECK(it!=choices.end());
            run->key('1'+int(it-choices.begin()));run->skip();
        };
        run->key('s');run->click({190,66});tick(220);
        CHECK(run->shop.turns=="-");
        if(run->shop.active())run->skip();
        run->click({290,110},true);tick(220);
        if(!run->shop.pages.empty())run->skip();
        auto before=run->shop.options(run->purse);
        CHECK(std::find(before.begin(),before.end(),credit)==before.end());
        run->shop.referred=true;
        choose(credit);choose(yesJob);
        auto observe=[&](){
            std::vector<int> frames;
            int last=404;
            for(int i=0;i<800&&run->shop.motion!=store::Shop::Motion::Waiting;++i){
                tick(1);
                if(run->shop.motion==store::Shop::Motion::Returning)break;
                if(run->shop.display!=last)frames.push_back(last=run->shop.display);
            }
            tick(220);
            CHECK(!frames.empty());
            return frames;
        };
        auto first=observe();
        choose(unemployed);
        CHECK(first==observe());
        CHECK((run->shop.owner.pos==Point{289,135}));
        choose(run->shop.masterKnown?master:practice);
        tick(220);
        CHECK(run->shop.away&&!run->shop.active()&&!run->shop.hit({290,110}));
        CHECK(run->trail.room()==34&&!run->trail.music);
        {
            auto house=loadGame(saveGame(*run));
            CHECK(house);
            using VisitScene=store::Visit;
            auto enter=[&](){
                house->location=Location::Master;
                house->hero.pos={78,129};house->screen.camera=0;
                house->trail.start();house->trail.index=11;
                for(int i=0;i<400&&!house->visitAtHouse.indoors();++i)house->step();
                CHECK(house->visitAtHouse.phase==VisitScene::Pause&&house->visitAtHouse.pages.empty());
                for(int i=1;i<6;++i){
                    house->step();CHECK(house->visitAtHouse.pages.empty());
                }
                house->step();
                CHECK(house->visitAtHouse.phase==VisitScene::Greetings&&!house->trail.room());
                CHECK(saveGame(*house).empty());
                house->draw();
                CHECK(house->screen.palette==duel::carla::scene.colors);
            };
            auto exitHouse=[&](){
                CHECK(house->visitAtHouse.phase==VisitScene::Leaving);
                house->draw();
                CHECK(house->screen.camera==128&&!house->visitAtHouse.blocking());
                auto before=house->hero.pos;
                house->click({110,135});
                CHECK(!house->hero.path.empty());
                for(int step=1;step<=75;++step){
                    house->step();
                    CHECK(house->visitAtHouse.fixedCamera()==(step<66));
                    CHECK(house->visitAtHouse.active()==(step<75));
                }
                CHECK(house->hero.pos!=before);
                CHECK(!house->visitAtHouse.active()&&!house->carla.met);
                CHECK((house->visitAtHouse.keeperAtHouse.pos==Point{475,83}));
                auto saved=saveGame(*house);
                CHECK(!saved.empty());
                bool heard=house->visitAtHouse.heard;
                house=loadGame(saved);
                CHECK(house&&house->visitAtHouse.heard==heard);
            };
            enter();house->skip();exitHouse();
            CHECK(!house->visitAtHouse.heard);
            for(bool repeat:{false,true}){
                enter();
                auto checkLine=[&](const char* key,int actor){
                    for(auto& text:duel::carla::lines.at(key)){
                        auto& pages=house->visitAtHouse.pages;
                        CHECK(!pages.empty()&&pages.current().text==text&&pages.current().pose==actor);
                        house->click({70,88});house->step();
                    }
                };
                checkLine("hello",11);checkLine("goAway",5);
                CHECK(house->visitAtHouse.heard);
                if(repeat){checkLine("boy",11);checkLine("look",5);checkLine("love",11);}
                else{
                    checkLine("business",11);checkLine("excuse",5);checkLine("true",11);
                    checkLine("tired",5);checkLine("loss",11);
                }
                checkLine("really",5);exitHouse();
            }
        }
        {
            auto state=saveGame(*run);
            auto copy=loadGame(state);
            CHECK(copy&&copy->trail.room()==34&&copy->trail.wait==run->trail.wait);
            CHECK(state.find("@ERRAND")!=std::string::npos&&copy->shop.errand);
            auto tag=state.find("@TRAIL 34");
            CHECK(tag!=std::string::npos);
            state.replace(tag+7,2,"99");
            CHECK(!loadGame(state));
            auto& guide=copy->trail;
            guide.order(442,Verb::Walk);
            CHECK(guide.music);
            // SC 64 espera en 85 mientras Guybrush atraviesa 38 desde 33.
            // El controlador mantiene AD 114 durante los tres tramos.
            for(auto here:{Location::Dock,Location::Lookout,Location::Island}){
                copy->location=here;
                CHECK(copy->music()==&trailMusic);
            }
            copy->location=run->location;
            guide.order(442,Verb::Look);
            CHECK(guide.music);
            guide.order(447,Verb::Walk);
            CHECK(!guide.music);
            guide.order(442,Verb::Walk);
            bool sign=false;
            int departures=0;
            for(int here:{34,35,33,85,218,215,203,202,205,217,209,61}){
                int gesture=0;
                CHECK(guide.room()==here);
                CHECK(guide.limit()==((here==33||here==85)?1800:900));
                int frames=0;
                while(guide.room()==here&&frames++<600){
                    if(guide.step(here,copy->forest)){
                        CHECK(here==209&&!sign);
                        sign=true;copy->forest.ravineOpen=true;
                    }
                    if(guide.room()!=here)break;
                    std::stringstream stream;
                    guide.write(stream);
                    if(here==209&&!guide.crossing){
                        CHECK(stream.str().find("@LOAD217")!=std::string::npos);
                        if(guide.steps==3){
                            CHECK((guide.guide.pos==Point{116,111}));
                            std::istringstream old("@PACE @TRAIL 209 0 3");
                            store::Trail previous;
                            CHECK(previous.read(old,copy->forest));
                            CHECK((previous.guide.pos==Point{118,125}));
                            std::ostringstream saved;
                            previous.write(saved);
                            CHECK(saved.str()==" @PACE @TRAIL 209 0 3");
                        }
                    }
                    store::Trail replay;
                    CHECK(replay.read(stream,copy->forest));
                    CHECK(guide.guide.pos==replay.guide.pos&&guide.guide.path==replay.guide.path);
                    CHECK(guide.music==replay.music&&guide.crossing==replay.crossing);
                    CHECK(guide.departing==replay.departing);
                    if(guide.departing){
                        CHECK(guide.atBackExit(here)&&!guide.atBackExit(85)&&guide.guide.path.empty());
                        CHECK(guide.departing==++gesture);
                        auto invalid=stream.str();
                        auto at=invalid.find("@BACK ");
                        CHECK(at!=std::string::npos);
                        invalid.replace(at+6,invalid.find(' ',at+6)-at-6,"13");
                        std::istringstream input(invalid);
                        store::Trail bad;
                        CHECK(!bad.read(input,copy->forest));
                    }
                }
                CHECK(frames>1&&frames<600);
                if(gesture){CHECK(gesture==12);++departures;}
            }
            CHECK(departures>0&&sign&&!guide.room()&&!guide.music);
            guide.start();guide.order(442,Verb::Walk);
            for(int i=0;i<900;++i)guide.step(30,copy->forest);
            CHECK(guide.room()==34&&guide.music);
            guide.step(30,copy->forest);guide.step(30,copy->forest);
            CHECK(guide.room()==34&&guide.music);
            guide.step(30,copy->forest);
            CHECK(!guide.room()&&!guide.music);
            std::istringstream old("@TRAIL 34 0 1");
            store::Trail previous;
            CHECK(previous.read(old,copy->forest)&&previous.legacy);
            CHECK(previous.guide.pos.x==752&&previous.guide.pos.y==127);
            previous.step(34,copy->forest);previous.step(34,copy->forest);
            CHECK(previous.room()==35&&!previous.legacy);
        }
        for(int i=0;i<4;++i){
            auto part=run->shop.safe->demonstration(i);
            for(int j=0;j<part.count;++j){
                run->key(i%2?'s':'y');run->click({190,66});tick(i||j?8:220);
                if(!i&&!j){
                    auto state=saveGame(*run);
                    run=loadGame(state);
                    CHECK(run&&run->shop.turns=="-T"&&run->shop.display==407);
                    CHECK(saveGame(*run)==state);
                }
            }
        }
        CHECK(run->shop.hasCredit());
        if(run->shop.active())run->skip();
        run->draw();
        auto beforeBell=saveGame(*run);
        CHECK(!run->shop.rang&&run->shop.errand);
        for(int mode=0;mode<3;++mode){
            auto copy=loadGame(beforeBell);
            CHECK(copy&&copy->shop.errand);
            if(mode==0){copy->shop.rang=true;copy->shop.errand=false;copy->trail.stop();}
            checkShopBell(*copy,mode==1,mode==2);
        }
        checkShopBell(*run);
        auto restored=loadGame(saveGame(*run));
        CHECK(restored&&restored->shop.hasCredit());
        checkShopGift(*restored,{12,192},store::Cue::fool);
    }
    save();
    walk(75,109);
    CHECK(game.location==HighStreet);
    walk(300,112);
    CHECK(game.location==Street);
    walk(299,130);
    if(game.screen.camera<145)walk(313,132);
    walk(437-game.screen.camera,85);
    for(int i=0;i<8&&game.screen.camera>0;++i)walk(10,137);
    if(game.location==Dock)walk(15,75,false,480);
    CHECK(game.location==Lookout);
    walk(300,72,false,500);
    walk(70,87,false,500);
    CHECK(game.location==ForkTrail);
    CHECK(game.previousRoom==Island&&game.entryObject==668);
    checkForestOrders(game);
    CHECK(game.hero.pos==nearest(game.forest.get(218).room->map,{294,120}).point);
    auto trail=[&](int object,int destination){
        auto origin=game.location;
        auto& current=*game.forest.get(int(game.location)).room;
        for(auto& o:current.objects)if(o.id==object){
            int x=o.origin.x+o.size.x/2,y=o.origin.y+o.size.y/2;
            auto goal=nearest(current.map,o.approach).point;
            CHECK(game.hero.pos==goal||!route(current.map,game.hero.pos,goal).empty());
            walk(x,y,false,280);
            CHECK(int(game.location)==destination);
            if(origin!=game.location&&woods::contains(destination)){
                CHECK(game.previousRoom==origin);
                for(auto& exit:game.forest.get(int(origin)).exits)if(exit.id==object){
                    CHECK(game.entryObject==exit.entry);
                    if(exit.entry==668||exit.entry==669){
                        Point target{exit.entry==668?294:27,120};
                        CHECK(game.hero.pos==nearest(game.forest.get(destination).room->map,target).point);
                    }
                }
            }
            save();
            return;
        }
        CHECK(false);
    };
    trail(666,215);
    game.click({270,155});
    unfold();reveal();
    CHECK(game.vendor.viewing);
    game.skip();
    fold();
    game.key('p');
    trail(659,215);
    CHECK(game.forest.petal);
    trail(669,220);
    trail(668,213);
    trail(669,212);
    trail(666,207);
    CHECK(game.forest.eastBank);
    trail(668,212);
    trail(668,204);
    trail(666,211);
    trail(666,207);
    CHECK(!game.forest.eastBank);
    trail(669,219);
    trail(668,208);
    trail(668,214);
    trail(668,210);
    trail(669,214);
    trail(666,208);
    trail(669,219);
    trail(666,207);
    trail(666,211);
    trail(668,216);
    trail(669,201);
    trail(669,206);
    trail(668,201);
    trail(666,64);
    CHECK(game.entryObject==727&&game.hero.facing==Front);
    walk(300,110);
    for(int id:{410,402}){
        auto scene=loadGame(saveGame(game));
        CHECK(scene);
        auto& g=*scene;
        g.key('u');
        g.click({392-g.screen.camera,110});
        for(int i=0;i<60;++i)g.step();
        CHECK((g.actions.selected==Verb::Use&&g.food.selected==726&&g.hero.pos==Point{300,110}));
        const int row=findTownRow(g,id);
        CHECK(row>=0);
        auto slot=g.inventorySlots().at(row);
        g.click({slot.origin.x+3,slot.origin.y+4});
        for(int i=0;i<180&&!g.excavation.active()&&g.talk.pages.empty();++i)g.step();
        CHECK((g.hero.pos==Point{392,108}&&g.excavation.active()==(id==410)));
        if(id==402){
            CHECK(!g.talk.pages.empty());
            CHECK(g.talk.pages.current().text==woods::lines.at(woods::Line::shovel).front());
        }
    }
    {
        auto scene=loadGame(saveGame(game));
        CHECK(scene);
        scene->key('p');scene->click({449-scene->screen.camera,69});
        for(int i=0;i<180&&scene->talk.pages.empty();++i)scene->step();
        CHECK((scene->hero.pos==Point{432,103}&&scene->hero.facing==Back));
        CHECK(!scene->talk.pages.empty()&&scene->talk.pages.current().text==replies::lines.at("take").front());
    }
    walk(392-game.screen.camera,110,true,100);
    CHECK(!game.talk.pages.empty());
    game.skip();
    save();
    checkExcavation(game);
    save();
    game.click({270,193});
    CHECK(!game.talk.pages.empty());
    game.skip();
    game.click({270,175});
    walk(392-game.screen.camera,110,false,10);
    CHECK(!game.excavation.active()&&!game.talk.pages.empty());
    game.skip();
    for(int i=0;i<5&&game.screen.camera>90;++i)walk(32,120);
    walk(119-game.screen.camera,50);
    CHECK((game.location==Island&&game.hero.pos==Point{72,86}));
    save();
    walk(70,87,false,500);
    CHECK(game.location==ForkTrail);
    trail(666,215);
    trail(666,203);
    trail(668,202);
    trail(668,205);
    trail(669,217);
    trail(666,209);
    CHECK(!game.forest.get(209).room->find({308,60}));
    checkRavineSign(game);
    game.key('s');
    trail(662,209);
    CHECK(game.forest.ravineOpen&&game.forest.get(209).room->find({308,60}));
    trail(668,61);
    walk(8,110);
    CHECK(game.location==Island);
    walk(271,104,false,640);
    CHECK(game.location==Bridge&&!game.toll.paid);
    save();
    {
        auto scene=loadGame(saveGame(game));
        CHECK(scene);
        auto fish=findTownRow(*scene,Kitchen::Fish);
        CHECK(fish>=0);
        auto slot=scene->inventorySlots().at(fish);
        scene->key('g');scene->click({slot.origin.x+3,slot.origin.y+4});
        CHECK(scene->actions.selected==Verb::Give&&scene->food.selected==Kitchen::Fish);
        scene->click({211,60});
        CHECK(scene->actions.selected==Verb::Give&&scene->food.selected==Kitchen::Fish&&!scene->pending);
        scene->key('u');scene->click({211,60});
        CHECK(scene->actions.selected==Verb::Use&&!scene->pending);
        scene->key('w');scene->click({211,60});
        for(int i=0;i<150&&!scene->toll.active();++i)scene->step();
        CHECK((scene->hero.pos==Point{91,125}&&scene->hero.facing==Back));
        CHECK(scene->toll.active()&&scene->toll.pages.current().text==bridge::lines.at(bridge::Cue::stop).front());
        for(int i=0;i<60&&scene->hero.facing==Back;++i)scene->step();
        CHECK(scene->hero.facing==Right&&scene->toll.pages.current().text==bridge::lines.at(bridge::Cue::toll).front());
    }
    {
        auto data=saveGame(game);
        auto at=data.find(" @TROLL ");
        CHECK(at!=std::string::npos);
        auto end=data.find_first_of(" \n",data.find(' ',at+8)+1);
        auto withTimer=[&](std::string timer){
            auto record=data;record.replace(at,end-at,timer);
            return loadGame(record);
        };
        CHECK(withTimer(""));
        for(auto bad:{" @TROLL 0 0"," @TROLL 214 0"," @TROLL 60 -1"," @TROLL 60 103"})
            CHECK(!withTimer(bad));
        auto scene=withTimer(" @TROLL 2 0");
        CHECK(scene);
        scene->step();
        CHECK(scene->toll.idle==1&&!scene->toll.shout);
        scene->step();
        CHECK(scene->toll.shout==54);
        int next=scene->toll.idle;
        CHECK(next>=123&&next<=213&&next%30==3);
        auto resumed=loadGame(saveGame(*scene));
        CHECK(resumed&&resumed->toll.shout==54&&resumed->toll.idle==next);
        for(int i=1;i<=next;++i){
            scene->step();resumed->step();
            CHECK(scene->toll.shout==resumed->toll.shout&&scene->toll.idle==resumed->toll.idle);
            CHECK(scene->toll.shout==(i==next?54:std::max(0,54-i)));
            if(i<=54){
                scene->screen.pixels.fill(0);resumed->screen.pixels.fill(0);
                scene->toll.drawGuard(scene->screen);
                resumed->toll.drawGuard(resumed->screen);
                CHECK(scene->screen.pixels==resumed->screen.pixels);
                if(i==17){resumed=loadGame(saveGame(*scene));CHECK(resumed);}
            }
        }
        scene->toll.begin();
        scene->toll.idle=1;scene->step();
        CHECK(scene->toll.active()&&!scene->toll.shout&&scene->toll.idle>=120);
        // SC 55 y LS 204. Un ciclo sin texto tras WaitForMessage,
        // continuidad en wait() y demora adicional antes de la risa.
        {
            bridge::Toll test;
            auto advance=[&](int n){for(int i=0;i<n;++i)test.step(scene->hero);};
            test.begin();
            advance(41);
            CHECK(test.visiblePage()&&test.pages.remainingPages()==2);
            advance(1);
            CHECK(!test.visiblePage()&&test.options(0,scene->food).empty());
            advance(3);
            CHECK(test.visiblePage()&&test.pages.remainingPages()==1);
            advance(74);
            CHECK(test.options(0,scene->food).empty());
            advance(1);
            CHECK(!test.options(0,scene->food).empty());
            test.say(bridge::Cue::hesitation);
            test.say(bridge::Cue::chuckle);
            for(int i=0;i<4;++i){
                CHECK(test.visiblePage());
                advance(test.pages.current().duration);
            }
            CHECK(test.pause==36&&!test.visiblePage());
            advance(35);
            CHECK(!test.visiblePage());
            advance(1);
            CHECK(test.visiblePage()&&test.pages.remainingPages()==1);
            test.skip();
            CHECK(!test.pause&&test.pages.empty());
        }
        // OC 637 diferencia Usar repelente de Dar repelente.
        for(auto verb:{Verb::Use,Verb::Give}){
            auto test=loadGame(data);CHECK(test);
            test->estateState.raided=test->estateState.showLoot=true;
            test->prison.exchanged=test->prison.idol=false;
            test->key(verb==Verb::Use?'u':'g');test->click({170,181});
            CHECK(test->food.selected==889&&test->actions.selected==verb);
            test->click({135,99});
            for(int i=0;i<100&&!test->toll.active();++i)test->step();
            CHECK(!test->toll.pages.empty()&&!test->toll.paid);
            auto response=verb==Verb::Use?bridge::Cue::squirrel:bridge::Cue::wrong;
            CHECK(test->toll.pages.current().text==bridge::lines.at(response).front());
            CHECK(test->toll.attempts==(verb==Verb::Give?1:0)&&!test->prison.exchanged);
        }
    }
    walk(204,70);
    if(!game.toll.pages.empty())game.skip();
    CHECK(game.toll.menu==bridge::Toll::Menu::First);
    {
        using C=bridge::Cue;
        const int right=game.screen.textWidth(bridge::lines.at(C::price).front());
        game.click({right,161});
        CHECK(game.toll.pages.empty());
        auto saved=game.toll.menu;
        bool heard=game.toll.heardDog;
        game.toll.menu=bridge::Toll::Menu::Challenge;
        CHECK(game.screen.textWidth(bridge::lines.at(C::insult).front())==316);
        game.click({316,153});
        CHECK(game.toll.pages.empty());
        game.click({315,160});
        CHECK(!game.toll.pages.empty()&&game.toll.pages.current().text==bridge::lines.at(C::insult).front());
        game.toll.pages.clear();
        game.toll.menu=saved;
        game.toll.heardDog=heard;
    }
    game.click({0,161});game.skip();
    CHECK(game.toll.menu==bridge::Toll::Menu::Offer);
    game.key('1');game.skip();
    CHECK(game.toll.menu==bridge::Toll::Menu::Guess);
    game.key('5');game.skip();
    CHECK(!game.toll.active());
    game.click({170,155});walk(135,99,false,15);game.skip();
    CHECK(game.purse.balance==203&&!game.toll.paid&&game.toll.attempts==1);
    save();
    walk(9,115);CHECK(game.location==Island);
    walk(166,132,false,360);CHECK(game.location==Bridge);
    game.key('g');game.click({170,181});game.click({135,99});
    for(int t=0;t<100&&!game.toll.paid;++t)game.step();
    CHECK(game.toll.paid&&game.food.place[2]==Kitchen::Consumed&&saveGame(game).empty());
    {
        using Stage=bridge::Toll::Stage;
        auto& toll=game.toll;
        std::array<int,7> duration{};
        int turns=0;
        bool hand=false,walked=false;
        for(int i=0;i<530&&game.location==Bridge;++i){
            CHECK(saveGame(game).empty());
            if(toll.stage==Stage::HandOver){
                if(toll.animation>=6&&toll.animation<12){
                    CHECK(game.hero.pose==10);hand=true;
                }else CHECK(!game.hero.pose);
            }else if(toll.stage==Stage::Walk){
                CHECK(toll.guard.pose==7);walked=true;
            }else if(toll.stage==Stage::Reaction){
                int action=toll.guard.pose-8;
                CHECK(action>=0&&action<7);
                CHECK(toll.guard.tick==duration[action]/3*5);
                ++duration[action];
            }else if(toll.stage==Stage::LookBack){
                ++turns;
                CHECK(game.hero.facing==(turns<=18?Back:turns<=21?Left:turns<=51?Front:turns<=54?Right:Back));
            }
            game.draw();game.step();
        }
        CHECK(hand&&walked&&turns==60);
        CHECK((duration==std::array<int,7>{33,36,51,30,18,27,30}));
        CHECK(!toll.active()&&toll.stage==Stage::None&&!toll.guard.pose&&!game.hero.pose);
    }
    CHECK(game.location==Island);
    save();
    walk(271,104,false,540);
    CHECK(game.location==Gym);
    CHECK((game.entryObject==593&&game.hero.pos==Point{92,143}&&game.hero.facing==Back));
    {
        auto scene=loadGame(saveGame(game));
        CHECK(scene);
        scene->key('t');scene->click({135,73});
        CHECK(scene->actions.selected==Verb::Talk&&!scene->pending);
        scene->key('o');scene->click({135,73});
        for(int i=0;i<140&&!scene->training.active();++i)scene->step();
        CHECK(scene->training.active()&&scene->hero.facing==Back);
    }
    walk(61,101,true,50);
    CHECK(!game.talk.pages.empty());game.skip();
    CHECK(game.training.topics&gym::Training::signRead);
    save();
    checkTrainerDoor(game);
    checkTrainerKeys(game);
    {
        auto visit=loadGame(saveGame(game));
        CHECK(visit);
        visit->training.begin();
        visit->skip();
        for(int i=0;i<9;++i)visit->step();
        CHECK(visit->training.menu==gym::Training::Menu::Request);
        auto state=visit->training.record.scriptRandom;
        visit->skip();
        for(int i=0;i<12;++i)visit->step();
        for(int cycle=0;cycle<4;++cycle)state(233);
        CHECK(!visit->training.active()&&!visit->training.paid);
        auto again=loadGame(saveGame(*visit));
        CHECK(again&&again->training.record.scriptRandom==state);
    }
    walk(135,73,true,90);
    CHECK(game.training.active());
    game.skip();
    auto choose=[&](gym::Cue key){
        auto options=game.training.options(game.purse.balance,game.shop.blade.paid,
            game.barTalk.memory.trials[0]!=tavern::Progress::Unknown);
        auto it=std::find(options.begin(),options.end(),key);
        CHECK(it!=options.end());
        game.key(char('1'+(it-options.begin())));
        if(game.training.insideGym()){
            int pauses=0;
            for(int i=0;i<400&&!game.training.pages.empty();++i){
                auto action=game.training.action();
                if(action==gym::Training::Wait)++pauses;
                if(action==gym::Training::Speech)game.click({100,70});
                else game.step();
            }
            CHECK(pauses==(key==gym::Cue::mother?84:54));
        }else game.skip();
        game.draw();
    };
    using G=gym::Cue;
    checkTrainerPortrait(game);
    choose(G::yes);choose(G::insist);choose(G::insist);
    choose(G::pay);
    CHECK(game.purse.balance==173&&game.training.paid);
    choose(G::inspect);
    CHECK(game.training.insideGym()&&game.location==GymInside&&game.previousRoom==Gym);
    CHECK((game.hero.pos==Point{67,123}&&game.training.coach.pos==Point{140,123}));
    CHECK(saveGame(game).empty());
    for(int t=1;t<=30;++t){
        game.step();
        CHECK(game.location==GymInside&&game.hero.pos==game.training.pupil.pos);
        CHECK(game.hero.pos.x==std::min(134,67+(t/3)*2040/256));
        CHECK(game.training.coach.pos.x==std::min(200,140+(t/3)*2040/256));
        CHECK(game.training.action()==(t==30?gym::Training::Intro:gym::Training::WalkIn));
    }
    {
        using T=gym::Training;
        auto& lesson=game.training;
        game.effects=audio::Effects{};
        int strikes=0,solo=0,last=0,contacts=0;
        int cards=0,black=0;
        int announced=0;
        int rollSteps=0,rollSounds=0,depart=0,shift=0;
        for(int i=0;i<5100&&!lesson.pages.empty();++i){
            auto before=lesson.record.scriptRandom;
            if(game.scriptPhase<=0)before(233);
            game.step();
            if(!lesson.pages.empty()&&lesson.pages.current().pose==3){
                if(lesson.pages.current().text.empty())++black;else ++cards;
            }
            if(lesson.action()==T::Drill&&lesson.age==51){
                auto skipped=lesson;
                auto hero=game.hero;
                skipped.skip(hero,game.purse);
                CHECK(skipped.menu==T::Menu::ReturnOutside&&skipped.orders.empty());
                CHECK(skipped.record.known.replies.count()==2&&hero.pos==gym::approach592);
            }
            if(lesson.action()==T::LastHit){
                // Además de SC 156, solo el sonido del último ataque se sortea.
                if(lesson.age<18&&lesson.age%3==0)before(4);
                CHECK(lesson.record.scriptRandom==before);
            }
            if(lesson.action()==T::Announce){
                CHECK(game.effects.playing(sounds::effect0050));
                if(++announced==1){
                    // Comparar la lección con 1.470 muestras por paso y sin dispositivo.
                    auto mixed=lesson;
                    auto hero=game.hero;
                    auto effects=game.effects;
                    auto purse=game.purse;
                    int steps=0;
                    while(mixed.action()==T::Announce&&steps<150){
                        for(int sample=0;sample<audio::sampleRate/30;++sample)(void)effects.sample();
                        ++steps;
                        CHECK(effects.playing(sounds::effect0050)==(steps<104));
                        mixed.step(hero,effects,purse);
                    }
                    CHECK(steps==104&&mixed.action()==T::Wait);
                }
            }
            if(lesson.action()==T::Reposition){
                CHECK(lesson.coach.pos.x==std::min(210,200+(shift/3)*2040/256));
                ++shift;
            }
            if(lesson.action()==T::Leave){
                CHECK(lesson.coach.pos.x==std::min(400,210+(depart/3)*2040/256));
                ++depart;
            }
            if(lesson.action()==T::RollIn){
                CHECK(lesson.coach.pos.x==400&&lesson.coach.path.empty());
                // Traje 107, acción 8, pista 7. Las marcas 120 no consumen celdas.
                CHECK(lesson.age==rollSteps);
                ++rollSteps;
                constexpr int cells[]={6,6,14,14,15,15,16,16};
                int cycle=(lesson.age-33)/3;
                int expected=lesson.age<33?-1:cells[std::max(0,cycle-2)%8];
                if(lesson.age>=33)CHECK(lesson.device.pos.x==400-8*cycle);
                CHECK(lesson.rollCell==expected);
                constexpr std::array<int,9> marks{42,48,54,66,72,78,90,96,102};
                bool sound=std::find(marks.begin(),marks.end(),lesson.age)!=marks.end();
                CHECK(lesson.rollSound==sound);
                CHECK(game.effects.playing(sounds::effect0023)==sound);
                if(sound){
                    ++rollSounds;
                    game.effects.stop(sounds::effect0023);
                }
            }else{
                CHECK(!lesson.rollSound&&lesson.rollCell==-1);
                CHECK(!game.effects.playing(sounds::effect0023));
            }
            if(lesson.striking()){
                game.draw();
                bool hit=false;
                for(auto sound:{&sounds::effect0038,&sounds::effect0039,&sounds::effect0040,&sounds::effect0041}){
                    if(game.effects.playing(*sound)){
                        CHECK(!hit);
                        hit=true;
                        game.effects.stop(*sound);
                    }
                }
                int phase=lesson.action()==T::LastHit?lesson.age:lesson.age%18;
                CHECK(hit==(phase<18&&phase%3==0));
                if(hit&&lesson.action()!=T::Improving)++contacts;
                if(lesson.action()==T::Drill){
                    CHECK(lesson.age==strikes&&!lesson.orders.empty());
                    auto& calls=gym::lines.at(G::drillOrders);
                    CHECK(std::find(calls.begin(),calls.end(),lesson.orders.current().text)!=calls.end());
                    ++strikes;
                }
                if(lesson.action()==T::Solo||lesson.action()==T::Repeat)++solo;
                if(lesson.action()==T::LastHit){
                    CHECK(lesson.move.feet==11&&lesson.move.blade==16&&lesson.move.opponent==11&&lesson.move.parry==15);
                    ++last;
                }
            }
        }
        CHECK(black==6&&cards==114);
        CHECK(announced==104&&shift==12&&depart>=72&&rollSteps==111&&rollSounds==9&&solo==90&&strikes==360&&last==21&&contacts==156);
    }
    auto checkLastPose=[&]{
        // Tabla de capas VGA del traje 44 en la acción 16 y del 107 en
        // las acciones 11, 15, 4 y 5. Las dos preguntas dejan la misma vista.
        CHECK(game.training.pages.empty());
        game.draw();
        std::uint64_t hash=14695981039346656037ull;
        for(int i=0;i<320*144;++i){
            auto c=game.screen.pixels.at(i);
            unsigned rgb=(((c>>18)&63)<<12)|(((c>>10)&63)<<6)|((c>>2)&63);
            hash=(hash^rgb)*1099511628211ull;
        }
        CHECK(hash==15067056881176781286ull);
    };
    checkLastPose();
    checkTrainerExitClick(game,gym::Training::Menu::Farmer);
    choose(G::mother);
    checkLastPose();
    checkTrainerExitClick(game,gym::Training::Menu::Skewer);
    choose(G::cowAgain);
    {
        using T=gym::Training;
        auto& lesson=game.training;
        CHECK(lesson.menu==T::Menu::ReturnOutside&&!lesson.trained);
        CHECK(game.location==Gym&&game.previousRoom==GymInside&&lesson.doorOpen);
        CHECK(game.hero.pos==gym::approach592&&game.hero.facing==Front&&game.hero.path.empty());
        game.draw();
        auto openPixels=std::make_unique<decltype(game.screen.pixels)>(game.screen.pixels);
        game.effects.stop(sounds::effect0003);
        game.skip();
        for(int i=1;i<3;++i){
            game.step();game.draw();
            CHECK(lesson.menu==T::Menu::ReturnOutside&&!lesson.trained&&lesson.pages.empty());
            CHECK(*openPixels==game.screen.pixels);
            CHECK(!game.effects.playing(sounds::effect0003));
        }
        game.step();game.draw();
        CHECK(lesson.trained&&game.effects.playing(sounds::effect0003));
        CHECK(*openPixels!=game.screen.pixels&&lesson.pages.empty());
        game.effects.stop(sounds::effect0003);
        for(int i=4;i<21;++i){
            game.step();
            CHECK(lesson.menu==T::Menu::ReturnOutside&&lesson.pages.empty()&&!game.effects.playing(sounds::effect0003));
        }
        game.step();
        CHECK(lesson.menu==T::Menu::Done&&!lesson.pages.empty());
        CHECK(lesson.pages.current().text==gym::lines.at(G::feeling).front());
        game.click({100,48});
        CHECK(lesson.pages.current().text==gym::lines.at(G::feeling).back());
    }
    CHECK(game.training.trained);
    auto& record=game.training.record;
    {
        duel::Encounter bout;
        duel::Record history=record;
        audio::Effects audioFx;
        // Primer punto desde la semilla de research/sorteo_duelos.py.
        history.scriptRandom={};
        constexpr int sequence[]={41,38,40,40,41,41,38,41,40,40,38,41,40,39,38,41,40,40,
                                  40,39,38,40,40,41,38,38,40,39,40,39};
        const audio::Effect* hits[]={&sounds::effect0038,&sounds::effect0039,&sounds::effect0040,&sounds::effect0041};
        bout.opponent=0;bout.phase=duel::Encounter::Phase::Exchange;
        for(int point=0;point<4;++point){
            bout.playerPoint=point%2==0;
            bout.fight.score(bout.playerPoint);
            int start=bout.shift;
            int sign=bout.playerPoint?1:-1;
            bout.fence(history);
            CHECK(bout.passCount==(point==0?5:point==1?4:2));
            if(!point){
                CHECK(history.scriptRandom.first==2836606473u&&history.scriptRandom.second==3554616778u);
                constexpr duel::Swordplay::Exchange poses[]={
                    {2,16,2,15},{11,15,11,16},{11,16,11,15},{8,17,6,17},{6,14,7,15}};
                for(int i=0;i<5;++i){
                    auto p=bout.passes.at(i);
                    CHECK(p.feet==poses[i].feet&&p.blade==poses[i].blade);
                    CHECK(p.opponent==poses[i].opponent&&p.parry==poses[i].parry);
                }
            }
            auto finish=bout.passes.at(bout.passCount-1);
            CHECK((bout.playerPoint?finish.feet:finish.opponent)==6);
            CHECK((bout.playerPoint?finish.parry:finish.blade)==15);
            CHECK(bout.animation==35*bout.passCount+20);
            int sounds=0;
            for(int t=0;bout.animation;++t){
                CHECK(bout.position()==start+sign*(t<5?0:t<20?8:16));
                audioFx=audio::Effects{};
                bout.draw(game.screen,{},history);
                bout.step(history,audioFx);
                bool strike=t<35*bout.passCount&&t%35<30&&t%5==0;
                CHECK(audioFx.active()==strike);
                if(!point&&strike)CHECK(audioFx.playing(*hits[sequence[sounds]-38]));
                if(audioFx.active())++sounds;
            }
            CHECK(sounds==6*bout.passCount);
            std::stringstream saveBout;
            history.write(saveBout);
            duel::Record loaded;
            CHECK(loaded.read(saveBout)&&loaded.practice==std::max(1,2-point));
            bout.pages.clear();
        }
        bout.playerPoint=false;bout.fight.score(false);bout.fence(history);
        CHECK(bout.animation==55&&bout.passCount==1&&bout.direction==0&&bout.passes[0].blade==13&&bout.passes[0].parry==16);
        while(bout.animation)bout.step(history,audioFx);
        CHECK(bout.phase==duel::Encounter::Phase::Leave&&history.defeats==1);
        bout.draw(game.screen,{},history);
        bout.skip(history);
        CHECK(!bout.active()&&history.defeats==1);
        bout.begin(10,history);
        // SC 111 y LS 200 dejan pasar SC 156 antes de pronunciar el saludo.
        CHECK(!bout.ready()&&bout.pages.empty());
        history.scriptRandom(233);
        for(int i=0;i<3;++i)bout.step(history,audioFx);
        CHECK(!bout.pages.empty());
        bout.pages.clear();bout.phase=duel::Encounter::Phase::Exchange;
        bout.advance(history);
        int attack=bout.fight.pending;
        CHECK(attack>=0);
        bout.pages.clear();
        bout.choose(5,history);
        CHECK(bout.fight.pending==attack&&bout.animation==0);
        bout.pages.advance();
        for(int i=0;i<6;++i)bout.step(history,game.effects);
        CHECK(!bout.pages.empty()&&bout.pages.current().text==U"He dicho: `"+bout.fight.attack(attack)+U"`");
        std::istringstream bad("130 130 0 0 0:4");
        CHECK(!history.read(bad));
    }
    auto& learned=record.known;
    CHECK(learned.attacks.count()==2&&learned.replies.count()==2);
    using Word=duel::Topic;
    CHECK(learned.attacks.test(int(Word::plumero))&&learned.replies.test(int(Word::granjero)));
    CHECK(duel::pairs.at(int(Word::granjero)).reply.find(U"vaca")!=std::u32string::npos);
    game.skip();
    save();
    // Las versiones antiguas no guardaban el descubrimiento ni la semilla de visitas.
    auto legacyRecord=[&](){
        // Reconstruir los campos antiguos sin /R ni sorteos de los viajeros.
        const auto rng=record.scriptRandom;
        const int visits=game.road.visits,phase=game.scriptPhase;
        record.scriptRandom={};game.road.visits=0;game.scriptPhase=-1;
        auto data=saveGame(game);
        record.scriptRandom=rng;game.road.visits=visits;game.scriptPhase=phase;
        auto history=data.find(" @MELEEORDER ");
        if(history!=std::string::npos)data.erase(history,data.size()-1-history);
        std::string suffix=" @HOUSE";
        if(game.shop.visitSeed!=store::Shop::initialSeed)
            suffix=" @SHOP "+std::to_string(game.shop.visitSeed)+suffix;
        CHECK(data.ends_with(suffix+"\n"));
        data.erase(data.size()-1-suffix.size(),suffix.size());
        return data;
    };
    auto old=legacyRecord();
    // El contador de las ratas puede añadir GANG y tres números. Los campos
    // de las versiones 8 a 13 se cuentan desde el final de la parte fija.
    auto fixedEnd=[&](){return std::min(old.find(" GANG "),old.size()-1);};
    auto endMeeting=fixedEnd();
    for(int i=0;i<102;++i)endMeeting=old.rfind(' ',endMeeting-1);
    auto startMeeting=old.rfind(' ',endMeeting-1);
    startMeeting=old.rfind(' ',startMeeting-1);
    for(int i=0;i<69;++i)startMeeting=old.rfind(' ',startMeeting-1);
    old.erase(startMeeting,endMeeting-startMeeting);
    old.replace(5,2,"13");
    CHECK(loadGame(old));
    auto endJail=fixedEnd();
    for(int i=0;i<92;++i)endJail=old.rfind(' ',endJail-1);
    auto startJail=endJail;
    for(int i=0;i<10;++i)startJail=old.rfind(' ',startJail-1);
    old.erase(startJail,endJail-startJail);
    old.replace(5,2,"12");
    CHECK(loadGame(old));
    auto endOffice=fixedEnd();
    for(int i=0;i<90;++i)endOffice=old.rfind(' ',endOffice-1);
    auto startOffice=old.rfind(' ',old.rfind(' ',endOffice-1)-1);
    old.erase(startOffice,endOffice-startOffice);
    old.replace(5,2,"11");
    CHECK(loadGame(old));
    auto afterYard=fixedEnd();
    for(int i=0;i<83;++i)afterYard=old.rfind(' ',afterYard-1);
    auto beforeYard=afterYard;
    for(int i=0;i<7;++i)beforeYard=old.rfind(' ',beforeYard-1);
    old.erase(beforeYard,afterYard-beforeYard);
    old.replace(5,2,"10");
    CHECK(loadGame(old));
    auto afterCarla=fixedEnd();
    for(int i=0;i<78;++i)afterCarla=old.rfind(' ',afterCarla-1);
    auto beforeCarla=afterCarla;
    for(int i=0;i<5;++i)beforeCarla=old.rfind(' ',beforeCarla-1);
    old.erase(beforeCarla,afterCarla-beforeCarla);
    old.replace(5,2,"9");
    CHECK(loadGame(old));
    auto slot=old.find(" 130 130 0 0 0 ");
    CHECK(slot!=std::string::npos);
    auto damaged=old;
    damaged.replace(slot,14," 130 65536 0 0 0");
    CHECK(!loadGame(damaged));
    old.erase(slot,14);
    old[5]='8';
    auto previous=loadGame(old);
    // ISLA 8 nunca guardaba la combinación. Se genera en la próxima visita.
    CHECK(previous&&!previous->shop.safe&&game.shop.safe);
    auto combination=game.shop.safe;
    game.shop.safe.reset();
    CHECK(!previous->housePath.discovered&&game.housePath.discovered);
    auto upgraded=saveGame(*previous);
    CHECK(upgraded.ends_with("\n"));
    upgraded.insert(upgraded.size()-1," @HOUSE");
    CHECK(previous->shop.visitSeed==store::Shop::initialSeed);
    auto expectedUpgrade=legacyRecord();
    expectedUpgrade.insert(expectedUpgrade.size()-1," @HOUSE");
    CHECK(upgraded==expectedUpgrade);
    game.shop.safe=combination;
    // Entrar al mapa desde la escuela con solo las dos parejas iniciales.
    // Jugar mediante las opciones expuestas en pantalla, sin regalar vocabulario.
    {
        auto& player=*previous;
        player.click({95,139});
        auto& rival=player.road;
        auto& history=player.training.record;
        for(int i=0;i<200&&player.location!=Island;++i)player.step();
        CHECK(player.location==Island&&history.known.replies.count()==2);
        // Tres victorias dan acceso, pero no garantizan cinco réplicas útiles.
        // Practicar por la interfaz hasta tener mayoría de respuestas.
        for(int match=0;match<100&&(!history.eligible()||history.known.replies.count()<10);++match){
            for(int i=0;i<700&&!rival.active();++i){
                if(player.hero.path.empty()&&rival.following<0){
                    for(auto& t:rival.walkers)if(!t.wait){
                        player.click({t.actor.pos.x,t.actor.pos.y-3});break;
                    }
                }
                player.step();
            }
            CHECK(rival.active()&&rival.phase==duel::Encounter::Phase::Talk);
            player.skip();
            auto list=rival.topics();
            auto it=std::find(list.begin(),list.end(),"challenge");
            CHECK(it!=list.end());
            player.key(char('1'+(it-list.begin())));
            player.skip();
            int played=history.victories+history.defeats;
            for(int round=0;round<6&&rival.active();++round){
                auto& duel=rival.fight;
                auto moves=duel.choices(history.known);
                CHECK(!moves.empty());
                auto choice=moves.begin();
                if(duel.playerStarts){
                    auto novel=std::find_if(moves.begin(),moves.end(),[&](int m){
                        return m<16&&!history.known.replies.test(m);
                    });
                    if(novel!=moves.end())choice=novel;
                }else if(history.known.replies.test(duel.pending)){
                    choice=std::find(moves.begin(),moves.end(),duel.pending);
                }
                CHECK(choice!=moves.end());
                int row=int(choice-moves.begin());
                while(rival.scroll()>row)player.key('q');
                while(rival.scroll()+6<=row)player.key('a');
                auto layout=rival.layout(history);
                auto button=layout.at(row-rival.scroll());
                player.click({20,button.y+1});
                CHECK(!rival.pages.empty());
                for(int i=0;i<1500&&rival.active()&&!rival.ready();++i){
                    player.step();
                    if(i%30==0)player.draw();
                }
            }
            CHECK(!rival.active()&&history.victories+history.defeats==played+1);
            auto copy=loadGame(saveGame(player));
            CHECK(copy&&copy->training.record.victories==history.victories
                  &&copy->training.record.known.replies==history.known.replies);
        }
        CHECK(history.eligible()&&history.known.replies.count()>=10);
        int beforeMaster=history.victories;
        std::cout<<"Victorias "<<history.victories<<" derrotas "<<history.defeats
                 <<" respuestas "<<history.known.replies.count()<<"\n";
        auto travel=[&](Point point,int room){
            for(int tryWalk=0;tryWalk<6;++tryWalk){
                player.click(point);
                for(int t=0;t<620;++t)player.step();
                if(rival.active()){
                    player.skip();player.key(char('0'+rival.topics().size()));player.skip();
                }
                if(int(player.location)==room||player.location!=Island)break;
            }
            player.draw();
            std::cout<<"travel "<<int(player.location)<<" "<<player.hero.pos.x<<","<<player.hero.pos.y<<" camera "<<player.screen.camera<<"\n";
            CHECK(int(player.location)==room);
        };
        auto visit=[&](){
            travel({70,87},218);
            for(auto [id,room]:std::array<std::pair<int,int>,7>{{{666,215},{666,203},{668,202},
                    {668,205},{669,217},{666,209},{668,61}}}){
                const auto& objects=player.forest.get(int(player.location)).room->objects;
                auto obj=std::find_if(objects.begin(),objects.end(),[&](auto& o){return o.id==id;});
                CHECK(obj!=objects.end());
                travel({obj->origin.x+obj->size.x/2,obj->origin.y+obj->size.y/2},room);
            }
            travel({315,95},61);
            CHECK(player.screen.camera==144);
            player.click({240,66},true);
            for(int t=0;t<300&&!player.carla.active();++t)player.step();
            CHECK(player.carla.active()&&saveGame(player).empty());
            player.draw();
        };
        auto exitHouse=[&](){
            travel({15,118},61);
            if(player.screen.camera)travel({20,118},61);
            travel({9,119},85);
        };
        auto& carla=player.carla;
        using Visit=duel::carla::Visit;
        for(int tries=0;tries<24&&!Visit::hasShirt(player.barTalk.memory);++tries){
            visit();
            if(!tries){
                player.skip();CHECK(carla.options().size()==3);
                player.key('2');
            }
            player.skip();
            CHECK(carla.phase==Visit::Phase::Duel);
            for(int round=0;round<9&&carla.phase==Visit::Phase::Duel;++round){
                auto& battle=carla.battle;
                player.skip();player.draw();
                int topic=battle.fight.pending;
                CHECK(topic>=0&&topic<=16&&!battle.fight.playerStarts);
                auto moves=battle.fight.choices(history.known);
                int row=0;
                if(topic<16&&history.known.replies.test(topic))
                    row=int(std::find(moves.begin(),moves.end(),topic)-moves.begin());
                for(int j=0;j<20&&battle.scroll()>row;++j)player.key('q');
                for(int j=0;j<20&&battle.scroll()+6<=row;++j)player.key('a');
                player.key(char('1'+row-battle.scroll()));
                CHECK(!battle.pages.empty());
                player.skip();
                if(battle.fight.finished())player.skip();
            }
            CHECK(carla.phase==Visit::Phase::Reward||carla.phase==Visit::Phase::Defeat);
            bool victory=carla.phase==Visit::Phase::Reward;
            player.skip();
            CHECK(saveGame(player).empty());
            checkCarlaDeparture(carla,history,player.barTalk.memory,victory);
            player.draw();
            CHECK(!carla.active()&&carla.inside);
            auto copy=loadGame(saveGame(player));
            CHECK(copy&&saveGame(*copy)==saveGame(player));
            if(!Visit::hasShirt(player.barTalk.memory))exitHouse();
        }
        CHECK(Visit::hasShirt(player.barTalk.memory)&&history.victories==beforeMaster+1);
        CHECK(player.excavation.complete&&player.barTalk.memory.trials[2]==tavern::Progress::Acquired);
        player.click({171,191});
        CHECK(player.talk.pages.current().text==duel::carla::lines.at("read").front());
        player.skip();
        exitHouse();
        travel({66,124},33);
        for(int i=0;i<3;++i)travel({305,138},33);
        if(!player.doorOpen){player.click({715-player.screen.camera,105},true);for(int i=0;i<180;++i)player.step();}
        CHECK(player.doorOpen);
        travel({715-player.screen.camera,105},28);
        travel({313,65},28);
        player.click({120,100},true);
        for(int t=0;t<200;++t)player.step();
        CHECK(player.barTalk.active());
        if(!player.barTalk.pages.empty())player.skip();
        auto menu=player.barTalk.options();
        auto proof=std::find(menu.begin(),menu.end(),tavern::Line::showSword);
        CHECK(proof!=menu.end());
        player.key(char('1'+(proof-menu.begin())));player.skip();
        CHECK(player.barTalk.memory.trials[0]==tavern::Progress::Accepted);
        player.skip();
        CHECK(loadGame(saveGame(player)));
        std::cout<<"Carla vencida y prueba aceptada, derrotas totales "<<history.defeats<<"\n";
    }
    {
        duel::carla::Visit gate;
        duel::Record novice;
        tavern::Memory memory;
        auto approach=[&](bool sword,bool trained,int topic){
            gate.begin(sword,trained,false);
            gate.skip(novice,memory);
            CHECK(gate.options().size()==3);
            gate.choose(topic,novice);
            gate.skip(novice,memory);
        };
        approach(true,false,0);
        CHECK(gate.warned&&!gate.active()&&!gate.inside);
        approach(true,false,2);
        CHECK(!gate.active()&&!gate.attempts);
        approach(false,false,1);
        CHECK(gate.phase==duel::carla::Visit::Phase::Depart);
        gate.skip(novice,memory);
        CHECK(gate.inside&&!gate.active());
        gate.inside=false;
        for(int wins=0;wins<3;++wins){
            novice.victories=wins;
            approach(true,true,1);
            CHECK(!gate.active()&&!gate.attempts);
        }
        novice.victories=3;
        approach(true,true,1);
        CHECK(gate.phase==duel::carla::Visit::Phase::Duel);
        gate.skip(novice,memory);
        gate.choose(4,novice);
        gate.skip(novice,memory);
        CHECK(gate.phase==duel::carla::Visit::Phase::Defeat&&novice.defeats==1);
        CHECK(!gate.hasShirt(memory));
        gate.skip(novice,memory);
        checkCarlaDeparture(gate,novice,memory,false);
    }
    duel::Contest first{false};
    CHECK(first.prompt(learned,[](int){return int(Word::saludo);}));
    CHECK(!first.respond(learned,int(Word::saludo)));
    CHECK(first.respond(learned,19)&&first.pending==0&&first.rival==0);
    CHECK(first.respond(learned,16)&&first.rival==1);
    int attempts=0;
    CHECK(first.prompt(learned,[&](int){return ++attempts==20?1:0;}));
    CHECK(attempts==20&&first.respond(learned,1)&&first.playerStarts);
    CHECK(!first.challenge(learned,0,2,7));
    CHECK(first.challenge(learned,1,2,7)&&!first.challenge(learned,1,2,7));
    CHECK(first.challenge(learned,36,2,7)&&first.commit(record)&&!first.commit(record));
    CHECK(record.defeats==1&&learned.attacks.test(0)&&!learned.replies.test(0));
    save();
    for(int n=0;n<3;++n){
        duel::Contest next{false};
        next.playerStarts=true;
        CHECK(next.challenge(learned,0,2,6)&&learned.replies.test(0));
        CHECK(next.prompt(learned,[](int){return 0;})&&next.respond(learned,0));
        CHECK(next.challenge(learned,1,2,7)&&next.challenge(learned,7,2,7));
        CHECK(next.finished()&&next.commit(record)&&record.eligible()==(n==2));
    }
    {
        duel::Record initial;
        initial.known.attacks.set();initial.known.replies.set();
        initial.victories=3;
        for(int expected:{2,13,16,0,9,11})CHECK(initial.scriptRandom(17)==expected);
        std::stringstream snapshot;
        initial.write(snapshot);
        duel::Record resumed;
        CHECK(resumed.read(snapshot)&&resumed.scriptRandom==initial.scriptRandom);
        for(int i=0;i<200;++i)CHECK(initial.scriptRandom(16)==resumed.scriptRandom(16));
        for(int practice:{1,2,3}){
            std::string legacy=" 65535 65535 0 3 1";
            if(practice!=3)legacy+=":"+std::to_string(practice);
            std::istringstream input(legacy+" 42");
            resumed.scriptRandom(17);
            CHECK(resumed.read(input)&&resumed.practice==practice&&resumed.scriptRandom==isla::ScriptRandom{});
            int following=0;
            CHECK((input>>following)&&following==42);
            std::ostringstream saved;
            resumed.write(saved);
            CHECK(saved.str()==legacy);
        }
        for(auto bad:{"0 0 0 0 0:1:2147483648:1","0 0 0 0 0:1:1:2147483648",
                      "0 0 0 0 0:3","0 0 0 0 0:1:0:1","0 0 0 0 0:1:1:4294967296","0 0 0 0 0:2:1"}){
            std::istringstream input(bad);CHECK(!resumed.read(input));
        }
        for(int reply=0;reply<=20;++reply){
            duel::Contest last{true};
            CHECK(last.prompt(initial.known,[](int n){return n-1;}));
            CHECK(last.pending==16&&initial.known.masterAttacks.test(16));
            CHECK(last.respond(initial.known,reply)&&last.player==0);
            CHECK(last.rival==(reply<19)&&last.yielded==(reply==20));
            if(reply==19)CHECK(last.pending==16);
        }
    }
    duel::Contest master{true};
    int draws=0;
    for(int i=0;i<5;++i){
        CHECK(master.prompt(learned,[&](int maximum){CHECK(maximum==17);++draws;return 7;}));
        CHECK(master.respond(learned,7)&&!master.playerStarts);
    }
    CHECK(draws==81&&master.finished()&&master.commit(record)&&record.victories==4);
    save();
    game.click({135,73},true);
    for(int i=0;i<180&&!game.training.active();++i)game.step();
    CHECK(game.training.menu==gym::Training::Menu::Knocking&&game.training.pages.empty());
    checkTrainerKnocks(game);
    CHECK(game.training.menu==gym::Training::Menu::Done&&!game.training.pages.empty());
    game.skip();CHECK(game.purse.balance==173);
    walk(95,139);
    CHECK(game.location==Island);
    CHECK(game.road.count==3);
    auto visible=[&](){
        for(auto& t:game.road.walkers)if(!t.wait)return &t;
        return static_cast<duel::Encounter::Traveller*>(nullptr);
    };
    for(int i=0;i<130&&!visible();++i)game.step();
    CHECK(visible());
    auto traveler=visible()->actor.pos;
    game.click({traveler.x,traveler.y-3});
    CHECK(game.road.following>=0);
    for(int i=0;i<650&&!game.road.active();++i)game.step();
    std::cout<<"road "<<traveler.x<<","<<traveler.y<<" stopped "<<game.hero.pos.x<<","<<game.hero.pos.y<<"\n";
    CHECK(game.road.active()&&saveGame(game).empty());
    auto stopped=game.hero.pos;
    game.skip();
    auto challenge=game.road.topics();
    auto option=std::find(challenge.begin(),challenge.end(),"challenge");
    CHECK(option!=challenge.end());
    game.key(char('1'+(option-challenge.begin())));
    game.skip();game.draw();
    CHECK(game.road.fight.playerStarts);
    game.key('1');game.draw();
    game.skip();game.draw();
    CHECK(game.road.fight.rival+game.road.fight.player==1);
    game.skip();
    for(int i=0;i<40;++i)game.key('a');
    auto last=game.road.labels(record);
    CHECK(!last.empty()&&last.back()==(game.road.fight.playerStarts?duel::yieldAttack:duel::yieldReply));
    int losses=record.defeats;
    game.key(char('0'+last.size()));game.skip();
    CHECK(!game.road.active()&&record.defeats==losses+1&&game.hero.pos==stopped);
    CHECK(game.road.count==3&&game.road.nameTicks==63&&game.music()==&islandMusic);
    save();
    walk(66,124,false,560);
    CHECK(game.location==Dock);
    CHECK(!game.road.count&&!game.road.nameTicks&&game.road.following==-1);
    for(int i=0;i<3;++i)walk(305,138);
    if(!game.doorOpen)walk(715-game.screen.camera,105,true);
    walk(715-game.screen.camera,105);
    CHECK(game.location==Bar);
    walk(313,65);
    walk(120,100,true);
    if(!game.barTalk.pages.empty())game.skip();
    auto topics=game.barTalk.options();
    auto proof=std::find(topics.begin(),topics.end(),tavern::Line::showGold);
    CHECK(proof!=topics.end());
    game.key(char('1'+(proof-topics.begin())));
    game.skip();
    CHECK(game.barTalk.memory.trials[2]==tavern::Progress::Accepted);
    game.skip();
    save();
    // Las dos ramas parten del inventario ganado en el recorrido del mirador.
    walk(4,64);walk(51,85);
    CHECK(game.location==Dock);
    walk(300,135);walk(300,135);
    for(int i=0;i<30&&game.screen.camera<688;++i)game.step();
    walk(310,100);
    CHECK(game.location==Street);
    walk(5,130);walk(10,125);
    walk(160-game.screen.camera,72,false,300);
    CHECK(game.location==HighStreet);
    for(int i=0;i<6&&game.screen.camera>0;++i)walk(18,115);
    CHECK(!game.screen.camera);
    game.click({60,45});
    CHECK(game.pending&&game.pending->id==440);
    step(180);
    CHECK(game.location==Mansion&&game.forest.petal&&game.food.place[0]==Kitchen::Bag);
    save();
    {
        auto record=saveGame(game);
        auto pos=record.find("/D:");
        CHECK(pos!=std::string::npos);
        auto legacy=record.substr(0,pos)+record.substr(record.find(' ',pos));
        CHECK(loadGame(legacy));
        auto previous=legacy;
        previous.insert(pos,"/D:42:20:-1:0:29:1:-1:0:27:0:23");
        auto migrated=loadGame(previous);
        CHECK(migrated&&migrated->estateState.tracks[1].frame==44);
        auto bad=legacy;
        bad.insert(pos,"/D:42:21:0:1:0:1:0:1:0:1:0");
        CHECK(!loadGame(bad));
        auto a=loadGame(record),b=loadGame(record);
        CHECK(a&&b);
        for(int i=0;i<120;++i){
            a->step();b->step();
            if(i%11==0){b=loadGame(saveGame(*b));CHECK(b);}
            a->draw();b->draw();
            for(int y=100;y<143;++y){
                int first=y*320+35;
                CHECK(std::equal(a->screen.pixels.begin()+first,a->screen.pixels.begin()+first+89,
                                 b->screen.pixels.begin()+first));
            }
        }
        a->key('t');a->click({70,128});
        for(int i=0;i<160&&!a->estateState.active();++i)a->step();
        auto& yard=a->estateState;
        CHECK(yard.phase==estate::Estate::Phase::Bark);
        std::set<int> positions;
        Point anchor{};
        int ink=0;
        CHECK(yard.firstBark==39);
        for(int t=1;t<=129;++t){
            a->step();a->draw();
            if(t<39||t==129)continue;
            if((t-39)%6==0){
                anchor=yard.answerPosition;ink=yard.answerInk;
                CHECK(anchor.x>=54&&anchor.x<=114&&anchor.y>=97&&anchor.y<=111);
                CHECK(ink==7||ink==15);
                positions.insert(anchor.x*200+anchor.y);
            }
            CHECK(yard.answerPosition==anchor&&yard.answerInk==ink);
        }
        CHECK(positions.size()>1&&!yard.active());
    }
    walk(110,90);
    CHECK(game.hero.pos.x>=191&&!game.estateState.open);
    auto raw=loadGame(saveGame(game));
    CHECK(raw);
    raw->click({165,165});raw->click({70,128});
    // Con carne sin pétalo las capas 4, 7 y 10 continúan la acción 11 hasta
    // que lleguen las órdenes de LS 202. Guardar no adelanta esa sustitución.
    constexpr int expected[][3]={{41,22,-1},{42,21,-1},{43,23,-1},{43,21,-1},
                                 {0,20,49},{6,20,50},{7,20,26},{0,20,27}};
    int elapsed=-1;
    for(int i=0;i<310;++i){
        auto& yard=raw->estateState;
        if(yard.phase==estate::Estate::Phase::Feed&&yard.tick==182){
            yard.ambient={};
            elapsed=0;
        }
        raw->step();
        if(elapsed<0||elapsed>21)continue;
        auto layers=yard.idleLayers();
        auto& frame=expected[elapsed/3];
        CHECK(layers[4]==frame[0]&&layers[7]==frame[1]&&layers[10]==frame[2]);
        auto record=saveGame(*raw);
        auto restored=loadGame(record);
        CHECK(restored&&restored->estateState.idleLayers()==layers);
        if(!elapsed){
            auto pos=record.find(":m0");
            CHECK(pos!=std::string::npos);
            record.replace(pos,3,":m21");
            CHECK(!loadGame(record));
        }
        ++elapsed;
    }
    CHECK(elapsed==22);
    CHECK(!raw->estateState.asleep&&raw->food.place[0]==Kitchen::Counter&&!raw->food.cooked[0]);
    CHECK(raw->forest.petal&&loadGame(saveGame(*raw)));
    auto retry=[&](Point point,int count=360){
        raw->click(point);
        for(int i=0;i<count;++i)raw->step();
        raw->draw();
        std::cout<<"retry "<<int(raw->location)<<" "<<raw->hero.pos.x<<" "<<raw->screen.camera<<"\n";
    };
    retry({305,110});
    CHECK(raw->location==HighStreet);
    retry({270,110});
    for(int i=0;i<8&&raw->location==HighStreet;++i)retry({311,138});
    CHECK(raw->location==Street);
    for(int i=0;i<3&&raw->screen.camera<140;++i)retry({313,132});
    retry({437-raw->screen.camera,85});
    CHECK(raw->location==Dock);
    retry({715-raw->screen.camera,105});
    CHECK(raw->location==Bar);
    retry({313,65},180);
    for(int i=0;i<2000&&!raw->service.behind();++i)raw->step();
    CHECK(raw->service.behind());
    raw->click({284,92});
    for(int t=0;t<240&&raw->location==Bar;++t)raw->step();
    CHECK(raw->location==Kitchen);
    raw->key('p');retry({80,100});
    CHECK(raw->food.place[0]==Kitchen::Bag&&raw->forest.petal);
    auto reverse=loadGame(saveGame(game));
    reverse->click({166,165});reverse->click({267,165});
    CHECK(reverse->estateState.seasoned&&!reverse->forest.petal);
    game.click({267,165});game.click({166,165});
    CHECK(game.estateState.seasoned&&!game.forest.petal&&game.food.cooked[0]);
    save();
    game.click({166,165});game.click({70,128});
    for(int t=0;t<120&&!game.estateState.active();++t)game.step();
    CHECK(game.estateState.phase==estate::Estate::Phase::Feed&&saveGame(game).empty());
    CHECK(game.estateState.freezesScripts());
    for(int t=0;t<264;++t){
        CHECK(game.estateState.tick==t&&game.estateState.asleep==(t>=228));
        CHECK(game.food.place[0]==(t<18?Kitchen::Bag:Kitchen::Counter));
        game.draw();game.step();
    }
    CHECK(game.estateState.asleep&&game.estateState.phase==estate::Estate::Phase::Notice);
    CHECK(!game.estateState.freezesScripts());
    // LS 203 oculta el aviso y reenvía el mismo clic a SC 4.
    walk(110,90,true);
    CHECK(!game.estateState.active()&&game.estateState.open);
    save();
    walk(110,90);
    CHECK(game.location==Foyer);
    CHECK((game.hero.pos==Point{91,97}&&game.hero.facing==Front&&game.hero.path.empty()));
    for(auto& channel:game.estateState.tracks)CHECK(!channel.delay&&channel.frame==-1);
    checkFoyerForeground();
    checkOfficeEffects();
    save();
    auto bare=loadGame(saveGame(game));
    CHECK(bare);
    bare->click({178,76},true);
    for(int i=0;i<180;++i)bare->step();
    bare->click({178-bare->screen.camera,76});
    for(int i=0;i<800;++i){
        bare->step();
        if(bare->estateState.vaseGone&&bare->office.fx.running&&bare->office.fx.pose)break;
    }
    CHECK(bare->office.active()&&bare->estateState.vaseGone&&bare->office.fx.running&&bare->office.fx.pose);
    bare->draw();
    bare->skip();
    checkOfficeStopped(*bare);
    for(auto noise:estate::OfficeEffects::noises)CHECK(!bare->effects.playing(*noise.effect));
    CHECK(bare->estateState.raided&&!bare->estateState.vase);
    bare->talk.pages.clear();
    CHECK(loadGame(saveGame(*bare)));
    game.key('p');walk(215,75);
    CHECK(game.estateState.vase);
    save();
    checkBrokenVase(game);
    walk(178-game.screen.camera,76,true);
    CHECK(game.estateState.study);
    auto quick=loadGame(saveGame(game));
    CHECK(quick);
    quick->click({178-quick->screen.camera,76});
    for(int i=0;i<120&&!quick->office.active();++i)quick->step();
    CHECK(quick->office.active()&&saveGame(*quick).empty());
    quick->skip();
    checkOfficeStopped(*quick);
    CHECK(quick->estateState.raided&&quick->estateState.vase&&!quick->estateState.study);
    walk(178-game.screen.camera,76,false,80);
    CHECK(game.office.active());
    bool sawBurst=false,sawPause=false,heardNoise=false;
    for(int i=0;i<6000&&game.office.active();++i){
        game.step();
        if(i%5==0)game.draw();
        const auto& fx=game.office.fx;
        if(fx.running&&!fx.special){
            if(fx.pose){
                CHECK(fx.pose>=6&&fx.pose<=14&&fx.pos.x>=160&&fx.pos.y>=10&&fx.pos.y<=90);
                sawBurst=true;
            }else if(fx.ticks>0)sawPause=true;
        }
        if(fx.noisy&&fx.sound)heardNoise=true;
    }
    CHECK(sawBurst&&sawPause&&heardNoise);
    checkOfficeStopped(game);
    game.draw();
    CHECK(!game.office.active()&&game.estateState.raided&&!game.estateState.vase&&!game.estateState.vaseGone);
    CHECK(game.hero.pos.x>500);
    while(!game.talk.pages.empty())game.click({30,35});
    save();
    {
        auto intact=loadGame(saveGame(game));
        CHECK(intact&&!intact->prison.idol);
        intact->click({552-intact->screen.camera,25});
        CHECK(intact->pending&&intact->pending->id==634);
    }
    game.click({82,192});
    CHECK(game.estateState.showLoot);
    game.click({170,164});
    CHECK(!game.talk.pages.empty());
    game.click({10,10});
    game.click({82,192});
    CHECK(!game.estateState.showLoot);
    walk(50,130,false,400);
    walk(22,130,false,400);
    walk(91-game.screen.camera,75,false,400);
    CHECK(game.location==Mansion);
    walk(305,100,false,340);
    CHECK(game.location==HighStreet);
    save();
    auto visitJail=[&](){
        if(!game.screen.camera)walk(270,110,false,350);
        for(int i=0;i<5&&game.screen.camera>455;++i)walk(18,115,false,350);
        walk(462-game.screen.camera,66,false,400);
        CHECK(game.location==Jail);
    };
    visitJail();
    save();
    {
        auto check=loadGame(saveGame(game));
        CHECK(check);
        auto& cell=check->prison;
        CHECK(cell.hit({178,94})->id==417&&cell.hit({154,109})->id==415);
        check->food.selected=889;
        check->click({178,94},true);
        for(int i=0;i<130&&check->talk.pages.empty();++i)check->step();
        CHECK(!cell.repelled&&!check->talk.pages.empty());
        CHECK((check->hero.pos==Point{180,121})); // OC 417
        check->skip();
        cell.neighbour.pos={166,112};
        check->food.selected=889;
        check->click({154,109},true);
        for(int i=0;i<10&&!cell.repelled;++i){
            cell.neighbour.pos={166,112};cell.neighbour.path.clear();
            check->step();
        }
        CHECK(cell.repelled&&!cell.exchanged);
        CHECK((check->hero.pos==Point{180,121})); // OC 415
        for(int i=1;i<=12;++i){
            check->step();
            CHECK(cell.neighbour.pos.x==166-10*(i/3));
        }
        auto restored=loadGame(saveGame(*check));
        CHECK(restored&&restored->prison.repelled);
        auto door=restored->prison.hit({265,95});
        auto exitArea=restored->prison.hit({296,95});
        CHECK(door&&door->id==413&&exitArea&&exitArea->id==925);
        restored->click({296,95});
        for(int i=0;i<180;++i)restored->step();
        CHECK(restored->location==HighStreet);
        restored->click({462-restored->screen.camera,66});
        for(int i=0;i<180;++i)restored->step();
        CHECK(restored->location==Jail&&!restored->prison.repelled);
        bool moved=false;
        for(int i=0;i<1000;++i){
            restored->step();
            if(restored->prison.neighbour.pos.x!=126)moved=true;
        }
        CHECK(moved);
    }
    walk(53,92,true,100);
    CHECK(game.shop.mintUnlocked&&!game.prison.fresh);
    game.skip();
    game.click({82,192});
    game.click({174,183});
    walk(53,92,false,18);
    CHECK(!game.prison.exchanged);
    game.skip();
    game.click({82,192});
    walk(265,95,false,350);
    CHECK(game.location==HighStreet);
    walk(303,130,false,350);
    walk(668-game.screen.camera,110,false,350);
    CHECK(game.location==Store);
    auto cash=game.purse.balance;
    walk(290,110,true,100);
    if(!game.shop.pages.empty())game.skip();
    {
        using enum store::Cue;
        auto question=game.shop.masterKnown?master:practice;
        CHECK(game.shop.options(game.purse)==std::vector({question,mintOffer,file,browse}));
    }
    game.key('2');game.skip();
    CHECK(game.shop.mintBought&&game.purse.balance==cash-1);
    CHECK(game.shop.menu==store::Shop::Menu::Ask&&game.shop.options(game.purse).back()==store::Cue::browse);
    game.skip();
    save();
    checkShopGift(game,{270,193},store::Cue::cash);
    checkShopGift(game,{170,192},store::Cue::refuse);
    walk(75,109,false,350);
    visitJail();
    game.click({82,192});
    game.click({170,192});
    walk(53,92,false,110);
    CHECK(game.prison.fresh&&game.prison.conversation);
    game.skip();
    CHECK(game.prison.options(true).at(2)=="askFile");
    game.key('3');game.skip();
    CHECK(game.prison.asked&&!game.prison.active());
    save();
    {
        // LS 203. Dar a Otis una segunda menta vuelve a abrir el diálogo.
        // OC 409. Mirar o usar el paquete no cambia su posición en la bolsa.
        auto visit=loadGame(saveGame(game));
        CHECK(visit);
        visit->townList=true;
        for(int i=0;i<30;++i)visit->key('a');
        auto before=visit->inventorySlots();
        CHECK(before.size()==6&&before[4].id==889&&before[5].id==409);
        for(char key:{'u','l'}){
            visit->key(key);visit->key('6');
            auto line=store::lines.at(key=='u'?store::Cue::refreshing:store::Cue::mintLabel).front();
            CHECK(!visit->talk.pages.empty()&&visit->talk.pages.current().text==line);
            CHECK(visit->actions.selected==Verb::Walk&&visit->food.selected==-1);
            visit->skip();
        }
        visit->key('g');visit->key('6');
        CHECK(visit->food.selected==409);
        visit->click({53,92});
        for(int i=0;i<150&&!visit->prison.active();++i)visit->step();
        CHECK(visit->prison.conversation&&!visit->prison.pages.empty());
        CHECK(visit->prison.pages.current().text==jail::lines.at("fresh").front());
        auto after=visit->inventorySlots();
        CHECK(after.size()==before.size());
        for(int i=0;i<6;++i)CHECK(before[i].id==after[i].id);
    }
    {
        // LS 211. Tras preguntar a Otis por la lima y antes del intercambio.
        using enum store::Cue;
        auto original=saveGame(game);
        for(int answer=0;answer<4;++answer){
            auto visit=loadGame(original);
            CHECK(visit);
            auto& shop=visit->shop;
            auto& purse=visit->purse;
            auto choose=[&](int n){
                shop.select(n,purse);
                shop.skip(visit->hero,purse);
            };
            auto talkAgain=[&]{
                visit->prepareShopTopics();
                shop.begin();
                shop.skip(visit->hero,purse);
            };
            talkAgain();
            auto question=shop.masterKnown?master:practice;
            CHECK(shop.options(purse)==std::vector({question,spray,file,browse}));
            if(answer%2==0){
                choose(1);
                CHECK(shop.askedSpray&&!shop.askedFile);
                CHECK(shop.options(purse)==std::vector({question,file,browse}));
            }
            choose(answer%2?2:1);
            CHECK(shop.askedFile&&shop.options(purse)==std::vector({yes,limes,nails,metal}));
            choose(answer);
            if(answer%2){
                CHECK(shop.options(purse)==std::vector({question,spray,browse}));
                choose(1);
            }
            CHECK(shop.options(purse)==std::vector({question,browse}));
            CHECK(visit->prison.inventory(visit->estateState.raided,shop)[3]==889&&purse.balance==game.purse.balance);
            shop.skip(visit->hero,purse);
            auto saved=saveGame(*visit);
            auto pos=saved.find(" @STORETOPICS 3");
            CHECK(pos!=std::string::npos);
            auto restored=loadGame(saved);
            CHECK(restored&&restored->shop.askedSpray&&restored->shop.askedFile);
            CHECK(saveGame(*restored)==saved);
            restored->prepareShopTopics();
            restored->shop.begin();
            restored->shop.skip(restored->hero,restored->purse);
            CHECK(restored->shop.options(restored->purse)==std::vector({question,browse}));
            saved[pos+14]='4';
            CHECK(!loadGame(saved));
        }
    }
    game.click({170,184});
    walk(53,92,false,15);
    CHECK(game.prison.exchanged&&!game.prison.file);
    game.skip();
    game.prepareShopTopics();
    CHECK(!game.shop.needsRepellent&&!game.shop.hasRepellent);
    save();
    {
        auto visit=loadGame(saveGame(game));
        CHECK(visit);
        visit->townList=true;
        for(int i=0;i<30;++i)visit->key('a');
        auto after=visit->inventorySlots();
        CHECK(after.size()==6&&after[4].id==409&&after[5].id==893);
    }
    game.key('o');game.click({170,184});
    CHECK(game.prison.file);
    game.skip();
    save();
    // OC 893 reenvía Usar a la celda. La lima se conserva para el ídolo.
    game.key('u');game.click({170,184});
    CHECK(game.food.selected==893&&game.actions.selected==Verb::Use);
    game.click({76,75});
    for(int t=0;t<140&&game.talk.pages.empty();++t)game.step();
    CHECK(game.prison.file&&!game.talk.pages.empty()&&game.talk.pages.current().text==jail::lines.at("wasteFile").front());
    game.skip();
    walk(265,95,false,350);
    CHECK(game.location==HighStreet);
    for(int i=0;i<6&&game.screen.camera>0;++i)walk(18,115);
    walk(55,40,false,350);
    CHECK(game.location==Mansion);
    walk(110,90,false,350);
    CHECK(game.location==Foyer);
    CHECK((game.hero.pos==Point{91,97}&&game.hero.facing==Front&&game.hero.path.empty()));
    auto reprise=loadGame(saveGame(game));
    CHECK(reprise);
    CHECK((reprise->hero.pos==Point{91,97}&&reprise->hero.facing==Front));
    reprise->click({284,63});
    for(int i=0;i<500&&!reprise->theft.fx.noisy;++i)reprise->step();
    CHECK(reprise->theft.active()&&reprise->theft.fx.noisy);
    reprise->skip();
    CHECK(reprise->theft.active()&&reprise->theft.fx.pose==13&&reprise->effects.playing(sounds::effect0034));
    CHECK(reprise->prison.idol&&!reprise->prison.file&&!reprise->estateState.open&&saveGame(*reprise).empty());
    reprise->skip();
    CHECK((reprise->hero.pos==Point{459,121}));
    CHECK(!reprise->meeting.visibleSheriff);
    CHECK(!reprise->theft.active()&&reprise->meeting.active()&&reprise->prison.idol&&!reprise->prison.file&&!reprise->theft.fx.noisy);
    for(auto noise:estate::OfficeEffects::noises)CHECK(!reprise->effects.playing(*noise.effect));
    walk(284,63,false,130);
    CHECK(game.theft.active()&&saveGame(game).empty());
    bool theftSound=false,theftPan=false;
    int windowFrames=0;
    for(int i=0;i<2000&&game.theft.active();++i){
        int camera=game.screen.camera;
        game.step();
        if(i%5==0)game.draw();
        if(game.theft.index==estate::Theft::windowIndex&&game.theft.fx.pose){
            CHECK(game.theft.fx.pose==13&&game.theft.fx.pos.x==515&&game.theft.fx.pos.y==20);
            CHECK(game.screen.camera==320&&game.prison.idol&&!game.prison.file);
            if(!windowFrames)CHECK(game.effects.playing(sounds::effect0034));
            ++windowFrames;
        }
        if(game.theft.fx.noisy&&game.theft.fx.sound)theftSound=true;
        if(game.screen.camera!=camera&&game.theft.fx.running)theftPan=true;
    }
    CHECK(windowFrames==18);
    CHECK(theftSound&&theftPan&&!game.theft.fx.running&&!game.theft.fx.noisy);
    CHECK(game.prison.idol&&!game.prison.file&&!game.theft.active()&&!game.estateState.open);
    CHECK(game.meeting.active()&&!game.meeting.visibleSheriff&&saveGame(game).empty());
    CHECK((game.hero.pos==Point{459,121}));
    for(int i=0;i<1000&&!game.meeting.visibleSheriff;++i)game.step();
    CHECK(game.meeting.visibleSheriff&&game.meeting.doorOpen&&game.meeting.pages.empty());
    CHECK((game.meeting.sheriff.pos==Point{532,59}&&game.hero.facing==Back));
    for(int t=0;t<6;++t)game.step();
    CHECK(!game.meeting.doorOpen&&game.meeting.speaker==governor::Meeting::Sheriff);
    CHECK(game.meeting.pages.current().text==governor::lines.at("caught").front());
    game.skip();
    CHECK(game.meeting.options().size()==4&&game.meeting.visibleSheriff);
    {
        auto& m=reprise->meeting;
        int opened=-1,closed=-1;
        for(int tick=0;tick<2000&&!m.waiting();++tick){
            reprise->step();
            if(tick%6==0)reprise->draw();
            if(opened<0&&m.doorOpen){opened=tick;CHECK(reprise->effects.playing(sounds::effect0002));}
            if(opened>=0&&!m.doorOpen&&closed<0){closed=tick;CHECK(reprise->effects.playing(sounds::effect0003));}
        }
        CHECK(opened>0&&closed-opened==12&&m.waiting()&&reprise->screen.camera==200);
        CHECK((m.sheriff.pos==Point{375,131}&&reprise->hero.pos==Point{325,131}));
        auto expected=reprise->training.record.scriptRandom;
        for(int tick=1;tick<=7;++tick){
            if(reprise->scriptPhase<=0)expected(233);
            if(tick%3==0)expected(2);
            reprise->step();
            CHECK(reprise->training.record.scriptRandom==expected);
        }
        reprise->key('3');
        int firstSound=-1,secondSound=-1;
        bool arrival=false,separated=false;
        for(int tick=0;tick<2000&&m.phase==governor::Meeting::Defence;++tick){
            reprise->step();
            if(tick%6==0)reprise->draw();
            if(m.visibleLady&&reprise->screen.camera==248&&m.lady.pos==Point{543,57})arrival=true;
            if(m.sheriff.pos==Point{344,131})separated=true;
            if(tick>400&&firstSound<0&&reprise->effects.playing(sounds::effect0002))firstSound=tick;
            if(firstSound>=0&&secondSound<0&&reprise->effects.playing(sounds::effect0003))secondSound=tick;
        }
        CHECK(arrival&&separated&&firstSound>0&&secondSound-firstSound==18);
        CHECK(m.phase==governor::Meeting::Portrait&&!m.visibleSheriff&&m.pause==6);
    }
    for(int i=0;i<5;++i){
        governor::Meeting branch;
        Actor player=game.hero;
        tavern::Memory context;
        if(i==3)context.trials[1]=tavern::Progress::Explained;
        branch.start(context);
        CHECK(branch.freezesScripts());
        branch.skip(player,game.screen);
        CHECK(!branch.freezesScripts());
        CHECK(branch.options().size()==4);
        CHECK(branch.options()[3]==governor::lines.at(i==3?"leaders":"walk").front());
        branch.choose(4);CHECK(branch.excuse==-1);
        branch.choose(std::min(i,3));
        CHECK(branch.excuse==i);
        CHECK(!branch.freezesScripts());
        CHECK(std::string_view(branch.script.at(4).key)==governor::excuses[i].charge);
        CHECK(std::string_view(branch.script.at(5).key)==governor::excuses[i].answer);
        for(int tick=0;tick<600&&!branch.visibleLady;++tick){
            CHECK(!branch.freezesScripts());
            branch.step(player,game.screen,game.effects);
        }
        CHECK(branch.visibleLady&&branch.freezesScripts());
        branch.skip(player,game.screen);
        CHECK(!branch.freezesScripts());
        CHECK(std::string_view(branch.script.at(1).key)==governor::excuses[i].echo);
        branch.skip(player,game.screen);
        branch.skip(player,game.screen);
        CHECK(!branch.active());
    }
    {
        governor::Meeting branch;
        Actor player=game.hero;
        branch.excuse=0;
        branch.smile=true;branch.blink=7;
        branch.portrait(player,game.screen);
        auto advance=[&](){branch.step(player,game.screen,game.effects);};
        CHECK(!branch.smile&&!branch.blink&&!branch.eyeObject());
        for(int i=0;i<6;++i){CHECK(branch.pages.empty());advance();}
        CHECK(branch.pages.current().duration==69);
        CHECK(!branch.pages.empty()&&branch.pages.current().text==governor::lines.at("governor").front());
        branch.pages.clear();advance();
        // Sala 23. Cada imagen de los ojos dura tres pasos antes de la pausa.
        for(int tick=0;tick<30;++tick){
            int eyes=tick<3?0:tick<6?955:tick<9?956:tick<12?955:954;
            CHECK(branch.blink==30-tick&&branch.eyeObject()==eyes);
            CHECK(branch.pages.empty()&&branch.options().empty());
            advance();
        }
        CHECK(!branch.blink&&branch.eyeObject()==954);
        CHECK(!branch.pages.empty()&&branch.pages.current().duration==84);
        auto echo=branch.pages.current().text;
        CHECK(echo==governor::lines.at(governor::excuses[0].echo).front());
        auto rows=game.screen.speechLines(echo,Screen::fixedSpeechWidth(80));
        CHECK(rows.size()==2&&rows[0]==echo.substr(0,24)&&rows[1]==echo.substr(25));
        CHECK(branch.pages.current().characters()==int(echo.size())-1);
        branch.pages.clear();advance();
        for(int tick=0;tick<30;++tick){
            CHECK(branch.blink==30-tick&&branch.options().empty());
            branch.choose(0);
            CHECK(branch.round==0&&branch.script.empty());
            advance();
        }
        CHECK(!branch.blink&&branch.eyeObject()==954&&branch.options().size()==4);
        branch.choose(0);
        CHECK(branch.round==1);
        for(int i=0;i<10&&!branch.blink;++i){branch.pages.clear();advance();}
        CHECK(branch.blink>0);
        branch.skip(player,game.screen);
        CHECK(branch.phase==governor::Meeting::Regret&&!branch.blink);
        branch.skip(player,game.screen);
        branch.portrait(player,game.screen);
        CHECK(!branch.blink&&!branch.smile&&!branch.eyeObject()&&branch.round==0);
        branch.script.clear();
        branch.round=2;
        branch.say(governor::Meeting::Elaine,"face");
        branch.say(governor::Meeting::Elaine,"sweet");
        for(int tick=0;tick<6;++tick)advance();
        branch.pages.clear();advance();
        for(int tick=0;tick<36;++tick){
            CHECK(branch.pages.empty()&&branch.smile==(tick>=33));
            advance();
        }
        CHECK(branch.pages.current().text==governor::lines.at("sweet").front());
        branch.pages.clear();advance();
        for(int tick=0;tick<30;++tick){CHECK(branch.smile&&!branch.waiting());advance();}
        CHECK(branch.waiting()&&branch.smile);
        branch.choose(1);advance();
        CHECK(branch.smile&&branch.speaker==governor::Meeting::Hero);
        branch.pages.clear();advance();
        for(int tick=0;tick<6;++tick){CHECK(!branch.smile&&branch.pages.empty());advance();}
        CHECK(branch.pages.current().text==governor::lines.at("see").front());
    }
    game.key('3');
    CHECK(game.meeting.excuse==2);
    step(3300);
    for(int round=0;round<3;++round){
        CHECK(game.meeting.options().size()==4);
        CHECK(game.meeting.round==round);
        game.key(char('1'+round));
        step(2200);
    }
    CHECK(!game.meeting.active()&&game.meeting.excuse==2);
    CHECK((game.hero.pos==Point{365,131}));
    save();
    {
        auto revisit=loadGame(saveGame(game));
        CHECK(revisit&&revisit->prison.idol&&!revisit->prison.file);
        revisit->click({284-revisit->screen.camera,63});
        CHECK(revisit->pending&&revisit->pending->id==886);
        for(int i=0;i<200&&revisit->talk.pages.empty();++i)revisit->step();
        CHECK(!revisit->talk.pages.empty()&&revisit->talk.pages.current().voice==isla::Voice::Player);
        CHECK(revisit->talk.pages.current().text==U"¡No pienso volver a meterme allí dentro!");
        CHECK(revisit->prison.idol&&!revisit->theft.active());
        revisit->skip();
        CHECK(loadGame(saveGame(*revisit)));
    }
    {
        auto window=loadGame(saveGame(game));
        CHECK(window&&window->prison.idol);
        window->click({305,131});
        for(int i=0;i<180;++i)window->step();
        CHECK(window->screen.camera>232);
        for(char key:std::string("syulw")){
            window->key(key);
            window->click({552-window->screen.camera,25});
            CHECK(window->pending&&window->pending->id==887);
            for(int i=0;i<250&&window->talk.pages.empty();++i)window->step();
            CHECK(window->hero.pos==nearest(estate::foyer::damaged,{543,57}).point);
            CHECK(!window->talk.pages.empty()&&window->talk.pages.current().voice==isla::Voice::Player);
            CHECK(window->talk.pages.current().text==U"Tendré cuidado de no cortarme.");
            window->click({30,35});
        }
        window->click({539-window->screen.camera,25});
        CHECK(window->pending&&window->pending->id==634);
        CHECK(window->prison.idol&&!window->estateState.upstairs);
    }
    auto oldIdol=legacyRecord();
    auto endChoice=std::min(oldIdol.find(" GANG "),oldIdol.size()-1);
    for(int i=0;i<102;++i)endChoice=oldIdol.rfind(' ',endChoice-1);
    auto beginChoice=oldIdol.rfind(' ',endChoice-1);
    beginChoice=oldIdol.rfind(' ',beginChoice-1);
    for(int i=0;i<69;++i)beginChoice=oldIdol.rfind(' ',beginChoice-1);
    oldIdol.erase(beginChoice,endChoice-beginChoice);
    oldIdol.replace(5,2,"13");
    auto migrated=loadGame(oldIdol);
    CHECK(migrated&&migrated->meeting.active());
    using Fall=pier::Fall;
    {
        using Pair=pier::Passers;
        Pair pair;
        isla::ScriptRandom ambient;
        for(int i=1;i<2703;++i)pair.step(ambient);
        CHECK(pair.phase==Pair::Waiting);
        pair.step(ambient);
        CHECK(pair.phase==Pair::Enter&&pair.a.actor.pos.x==-17&&pair.b.actor.pos.x==347);
        {
            // LF 42, partida con semillas 319257268 y 3468851206. Comprobar
            // las 25 posiciones de ambos actores al pasar detrás del muelle.
            auto walk=pair;
            walk.a.variant=2;walk.a.shirt=12;walk.a.trousers=0;walk.a.hair=2;
            walk.b.variant=0;walk.b.shirt=14;walk.b.trousers=2;walk.b.hair=0;
            auto& sea=pier::sea::scene;
            auto frame=std::make_unique<isla::Screen>(sea.colors,sea.mask,lookout::font);
            frame->background(sea.background,0);
            auto clean=frame->pixels;
            int visible=0,hidden=0;
            for(int t=0;t<25;++t){
                frame->pixels=clean;
                for(auto* w:{&walk.a,&walk.b})
                    drawPasser(*frame,w->actor,w->variant,w->shirt,w->trousers,w->hair,255,0);
                auto front=frame->pixels;
                frame->pixels=clean;
                walk.a.draw(*frame);walk.b.draw(*frame);
                for(int p=0;p<29*320;++p){
                    bool masked=sea.mask.pixels[p]!=0;
                    CHECK(frame->pixels[p]==(masked?clean[p]:front[p]));
                    if(front[p]!=clean[p])++(masked?hidden:visible);
                }
                if(t==11){
                    CHECK(walk.b.actor.pos.x==259);
                    CHECK(frame->pixels[254]==sea.colors[216]&&frame->pixels[255]==sea.colors[216]);
                }
                for(int k=0;k<3;++k)walk.step(ambient);
            }
            CHECK(visible>0&&hidden>0);
            // Con el cuerpo entero se ve también el color 14 de la camisa.
            // Los índices 13 y 14 conservan los colores 216 y 210 del traje.
            auto actor=walk.b.actor;
            actor.pos={150,88};
            frame->pixels=clean;
            drawPasser(*frame,actor,0,14,2,0,255,0);
            auto image=frame->pixels;
            frame->pixels=clean;
            std::array<isla::Byte,16> colors;
            std::copy_n(actor.costume.atlas.colors,colors.size(),colors.begin());
            colors[8]=231;colors[9]=230;colors[10]=232;
            actor.renderActions(*frame,0,255,0,actor.costume,0,colors.data());
            CHECK(frame->pixels==image);
        }
        for(int at:{17,18}){
            auto interrupted=pair;
            for(int i=0;i<at;++i)interrupted.step(ambient);
            interrupted.interrupt();
            CHECK(interrupted.phase==Pair::Leave&&interrupted.words.empty());
            CHECK(interrupted.a.actor.path.front().x==(at==17?-25:355));
            for(int i=0;i<150;++i)interrupted.step(ambient);
            CHECK(interrupted.phase==Pair::Done);
        }
        int pause=0;
        std::vector<std::u32string> spoken,expected;
        for(int i=0;i<12;++i){
            auto key=i<10?"pierTalk"+std::to_string(i):"pierBye"+std::to_string(i-10);
            for(auto& text:pier::lines.at(key))expected.push_back(text);
        }
        int previous=-1;
        for(int i=0;i<4000&&pair.phase!=Pair::Done;++i){
            pair.step(ambient);
            if(pair.phase==Pair::Pause){++pause;CHECK(pair.words.empty());}
            if(pair.words.empty())continue;
            CHECK(pair.a.actor.pos.x==170&&pair.b.actor.pos.x==190);
            CHECK(pair.color()==((pair.line%2&&pair.line!=9)?11:13));
            if(previous!=pair.line||spoken.back()!=pair.words.current().text)
                spoken.push_back(pair.words.current().text);
            previous=pair.line;
        }
        CHECK(pair.phase==Pair::Done&&pause==93&&spoken.size()==15&&spoken==expected);
        CHECK(pair.a.actor.pos.x==355&&pair.b.actor.pos.x==-25);
        CHECK(pair.present());
    }
    // Sala 42. Primera entrada de auditoria_vga_pueblo.py. LS 207 conserva
    // los relojes de las capas que no se vuelven a poner en marcha.
    {
        Fall dive;
        dive.phase=Fall::Tied;
        dive.player.pos={150,128};
        dive.player.facing=Front;
        isla::ScriptRandom random{319257268u,3468851206u};
        auto& water=dive.fauna;
        water.start(random);
        dive.enterCloseup();
        dive.leaveCloseup(random);
        CHECK(water.fish[0].age==0&&water.fish[1].age==0);
        CHECK((water.extraStart==std::array<int,5>{0,-1,0,0,-1}));
        tavern::Memory record;
        Actions actions;
        auto& sea=pier::sea::scene;
        auto frame=std::make_unique<isla::Screen>(sea.colors,sea.mask,lookout::font);
        auto expected=std::make_unique<isla::Screen>(sea.colors,sea.mask,lookout::font);
        for(int t=1;t<=390;++t){
            random(233);
            for(int i=0;i<3;++i)dive.step(record,random);
            if(t==103)CHECK((water.extraStart==std::array<int,5>{103,103,0,103,-1}));
            if(t==196)CHECK((water.extraStart==std::array<int,5>{174,196,0,196,-1}));
            if(t==299)CHECK((water.extraStart==std::array<int,5>{299,299,299,299,299}));
            if(t==390)CHECK((water.extraStart==std::array<int,5>{390,390,390,390,299}));
            // Un periodo completo de las tres capas del traje 38 (6, 8 y 11).
            if(t>264)continue;
            auto alone=dive;
            for(auto& fish:alone.fauna.fish)fish.pos.x=-100;
            alone.fauna.shoal.x=-50;
            alone.draw(*frame,actions);
            expected->background(sea.background,0);
            auto hero=dive.player;
            hero.tick=5*t;
            hero.render(*expected,0,255,1,false,&pier::sea::diver);
            for(int y=59;y<93;++y)for(int x=140;x<160;++x)
                CHECK(frame->pixels[y*320+x]==expected->pixels[y*320+x]);
            for(int x=127;x<=131;++x)
                CHECK(frame->pixels[119*320+x]==expected->pixels[119*320+x]);
        }
    }
    // Otras dos entradas en LF 42. En una pendiente se mantiene la capa
    // de nado. Con las dos Y a 97, el actor 5 decide el desempate.
    for(bool slope:{true,false}){
        Fall dive;
        dive.phase=Fall::Tied;
        dive.player.pos={150,128};
        dive.player.facing=Front;
        auto random=slope?isla::ScriptRandom{1122741477u,3879858238u}
                         :isla::ScriptRandom{2238854925u,2862031261u};
        auto& water=dive.fauna;
        water.start(random);
        dive.enterCloseup();
        dive.leaveCloseup(random);
        tavern::Memory record;
        Actions actions;
        for(int t=1;t<=(slope?141:144);++t){
            random(233);
            for(int i=0;i<3;++i)dive.step(record,random);
        }
        auto& sea=pier::sea::scene;
        auto frame=std::make_unique<isla::Screen>(sea.colors,sea.mask,lookout::font);
        dive.draw(*frame,actions);
        CHECK(water.rest>0&&water.shoal.x==-50);
        if(slope){
            CHECK(water.fish[0].facing==Front&&water.fish[0].age==2);
            CHECK(frame->pixels[103*320+168]==sea.colors[117]);
            CHECK(frame->pixels[100*320+188]==sea.colors[114]);
        }else{
            CHECK(water.fish[0].pos.y==97&&water.fish[1].pos.y==97);
            std::vector<int> order;
            dive.waterOrder().each([&](int actor){order.push_back(actor);});
            CHECK((order==std::vector<int>{5,4,3,8,1,11}));
            CHECK(frame->pixels[93*320+204]==sea.colors[114]);
        }
    }
    // Sala 42. Despacho completo de EN, LS 201–210 y SC 2.
    {
        using Pair=pier::Passers;
        Fall surface;
        surface.phase=Fall::Tied;
        surface.player.pos={150,128};
        surface.player.facing=Front;
        tavern::Memory record;
        isla::ScriptRandom random;
        surface.fauna.start(random);
        auto advance=[&](Fall& dive,int cycles){
            for(int i=0;i<isla::ScriptClock::cycles(cycles);++i)dive.step(record,random);
        };
        CHECK(surface.fauna.shoal.x==-46&&surface.fauna.fish[1].pos.x==231);
        advance(surface,2);
        CHECK(surface.fauna.fish[0].pos.x==280&&surface.fauna.fish[1].pose==3);
        advance(surface,894);
        for(auto [at,x]:{std::pair{897,0},{903,16},{904,39},{921,175},{922,170}}){
            auto saved=random;
            Fall dive=surface;
            Actions actions;
            advance(dive,at-897);
            dive.click({127,120},true,actions);
            advance(dive,5);
            CHECK(dive.phase==Fall::Lift&&dive.passers.a.actor.pos.x==x);
            CHECK(dive.passers.phase==(at==897?Pair::Done:at==922?Pair::Bye:Pair::Leave));
            random=saved;
        }
        advance(surface,35);
        CHECK(surface.passers.phase==Pair::Talk&&surface.passers.line==0);
        CHECK(surface.passers.a.variant==1&&surface.passers.b.variant==4);
        auto look=surface;
        Actions actions;
        actions.selected=Verb::Look;
        look.click({127,120},false,actions);
        advance(look,4);
        CHECK(look.player.pos.x==137&&!look.passers.words.empty()&&look.pages.empty());
        advance(look,1);
        CHECK(look.passers.words.empty()&&!look.pages.empty());
        CHECK(look.pages.current().text==pier::lines.at("look586").front());
        advance(look,31);
        CHECK(look.pages.empty()&&look.passers.words.empty());
        advance(look,1);
        CHECK(!look.passers.words.empty()&&look.passers.line==1);
        auto saw=surface;
        actions.selected=Verb::Take;
        saw.click({14,134},false,actions);
        advance(saw,20);
        CHECK(saw.player.pos.x==74&&!saw.pages.empty()&&saw.pages.current().text==replies::lines.at("reach").front());
        auto use=surface;
        actions.selected=Verb::Use;
        use.click({127,120},false,actions);
        CHECK(use.sourceObject==586&&use.player.path.empty());
        use.click({14,134},false,actions);
        advance(use,1);
        CHECK(!use.sourceObject&&!use.pages.empty()&&use.pages.current().text==replies::lines.at("other").front());
        advance(surface,5069);
        CHECK(surface.air==18000);
        for(int delay=0;delay<4;++delay){
            auto dive=surface;
            advance(dive,delay);
            dive.click({127,120},true,actions);
            advance(dive,5-delay);
            CHECK(dive.phase==(delay?Fall::Drowned:Fall::Lift));
            CHECK(dive.player.pos.x==(!delay?137:134+4*delay));
        }
    }
    {
        // Mismo recorrido que muelle.py sin SC 156. El paseo consume
        // once de los 162 pasos entre pulsar la puerta y elegir la excusa.
        Fall dive;
        auto arrival=game.hero;arrival.pos={91,97};
        tavern::Memory record;
        isla::ScriptRandom rng;
        Actions action;
        auto steps=[&](int count){while(count-->0)dive.step(record,rng);};
        auto draws=[&](int count){
            isla::ScriptRandom expected;
            while(count-->0)expected(2);
            return rng==expected;
        };
        dive.start(game.town,false,arrival);
        steps(151);CHECK(dive.phase==Fall::Excuse&&draws(4+15));
        dive.choose(0);steps(24);dive.skip(rng);steps(78);dive.skip(rng);steps(12);dive.skip(rng);
        CHECK(dive.phase==Fall::Tied&&draws(19+29+90));
        steps(30);action.selected=Verb::Walk;dive.click({295,83},false,action);
        steps(39);dive.skip(rng);steps(24);
        action.selected=Verb::Take;dive.click({126,120},false,action);
        steps(225);
        CHECK(dive.phase==Fall::Reunion&&dive.fauna.frame==306&&draws(138+62));
        dive.skip(rng);steps(12);dive.click({315,120},false,action);steps(20);
        CHECK(dive.phase==Fall::Idle&&draws(200+90));
        CHECK((rng==isla::ScriptRandom{1991330159u,3819574638u}));
    }
    {
        // La misma entrada sin equipar la espada que usa tests/muelle.py.
        // Avance de la partida completa, incluida la ranura 2 de SC 156.
        auto scene=std::make_unique<Coast>();
        auto& world=*scene;
        world.meeting.excuse=2;
        world.freeWalk=true;
        world.shop.mintUnlocked=world.shop.mintBought=true;
        world.prison.fresh=world.prison.met=world.prison.asked=true;
        world.prison.exchanged=world.prison.idol=true;
        world.estateState.raided=world.estateState.asleep=true;
        world.location=Location::Foyer;world.screen.camera=0;
        world.hero.pos={114,108};world.hero.path.clear();world.hero.facing=Front;
        auto& rng=world.training.record.scriptRandom;
        auto steps=[&](int count){while(count-->0)world.step();};
        auto draws=[&](int count){
            isla::ScriptRandom expected;
            while(count-->0)expected(2);
            return rng==expected;
        };
        steps(72);CHECK(draws(24));
        world.key('o');steps(12);world.click({87,66});steps(162);
        CHECK(world.plunge.phase==Fall::Excuse&&draws(100));
        world.key('1');steps(24);world.skip();steps(78);world.skip();steps(12);world.skip();
        CHECK(world.plunge.phase==Fall::Tied&&draws(224));
        steps(30);
        checkWaterSave(world);
        world.click({295,83});steps(39);world.skip();
        steps(12);world.key('p');steps(12);world.click({126,120});steps(225);
        CHECK(world.plunge.phase==Fall::Reunion&&world.plunge.fauna.frame==306&&draws(350));
        world.skip();steps(12);world.click({315,120});steps(48);
        CHECK(world.plunge.phase==Fall::Idle&&draws(460)&&world.scriptPhase==0);
        CHECK((rng==isla::ScriptRandom{1654029491u,3653665746u}));
    }
    for(int answer=0;answer<4;++answer){
        Fall run;
        auto scriptRandom=game.training.record.scriptRandom;
        auto predicted=scriptRandom;
        auto expectedName=mistakenName(predicted);
        auto townSeed=game.town.seed;
        tavern::Memory record;
        auto arrival=game.hero;
        arrival.pos={91,97};
        run.start(game.town,answer%2==0,arrival);
        for(int i=0;i<6;++i){
            CHECK(run.phase==Fall::Approach&&run.pages.empty()&&run.player.pos==arrival.pos);
            run.step(record,scriptRandom);
        }
        CHECK(run.phase==Fall::Approach&&!run.player.path.empty()&&run.player.pos==arrival.pos);
        CHECK(scriptRandom==game.training.record.scriptRandom);
        auto interrupted=run;
        interrupted.skip(scriptRandom);
        CHECK(interrupted.phase==Fall::Threat&&interrupted.player.path.empty());
        CHECK(scriptRandom==game.training.record.scriptRandom);
        for(int i=0;i<17;++i)run.step(record,scriptRandom);
        CHECK(run.phase==Fall::Approach&&run.pages.empty());
        run.step(record,scriptRandom);
        CHECK(run.phase==Fall::Door&&(run.player.pos==isla::Point{100,105})&&run.player.facing==Back);
        CHECK(game.town.seed==townSeed&&scriptRandom==predicted);
        CHECK(run.pages.current().text.find(expectedName)!=std::u32string::npos);
        run.pages.advance();run.step(record,scriptRandom);
        predicted(2);
        CHECK(run.options().size()==4&&scriptRandom==predicted);
        for(int i=1;i<=7;++i){
            run.step(record,scriptRandom);
            if(i%3==0)predicted(2);
            CHECK(scriptRandom==predicted);
        }
        auto skipMenu=run;
        skipMenu.skip(scriptRandom);
        CHECK(skipMenu.phase==Fall::Threat&&scriptRandom==predicted);
        run.choose(answer);
        run.pages.advance();
        CHECK(run.pages.current().text==pier::lines.at(answer==0?"depth":answer==1?"happy":"dip").front());
        auto reply=run;
        while(reply.pages.remainingPages()>1)reply.pages.advance();
        if(reply.armed)CHECK(reply.pages.current().text==pier::lines.at("surrender").front());
        reply.pages.advance();reply.step(record,scriptRandom);
        CHECK(reply.turning&&reply.player.facing==Front);
        for(int t=0;t<6;++t){
            CHECK(reply.phase==Fall::Reply&&reply.pages.empty());
            reply.step(record,scriptRandom);
        }
        CHECK(reply.pages.current().text==pier::lines.at("oops").front());
        reply.pages.advance();reply.step(record,scriptRandom);
        CHECK(reply.phase==Fall::Threat&&reply.pages.empty());
        run.skip(scriptRandom);
        CHECK(run.phase==Fall::Threat&&run.pages.empty());
        if(!answer){
            auto advance=[&](int count){while(count-->0)run.step(record,scriptRandom);};
            advance(62);CHECK(run.pages.empty());
            advance(1);CHECK(run.pages.current().text==pier::lines.at("end").front());
            run.pages.clear();advance(1);
            CHECK(run.sheriff.facing==isla::Right);
            advance(5);CHECK(run.pages.empty());
            advance(1);CHECK(run.pages.current().text==pier::lines.at("plans").front());
            run.pages.clear();advance(1);
            CHECK(run.sheriff.facing==isla::Left);
            advance(2);CHECK(run.pages.empty());
            advance(1);CHECK(run.pages.current().text==pier::lines.at("interfere").front());
            run.pages.clear();advance(1);
            advance(14);CHECK(run.phase==Fall::Threat);
            advance(1);CHECK(run.phase==Fall::Throw&&run.sheriff.pose==6);
            advance(11);CHECK(run.player.pose==0);
            advance(1);CHECK(run.player.pose==6&&run.player.tick==0);
            advance(74);CHECK(run.phase==Fall::Throw);
            advance(1);CHECK(run.phase==Fall::Farewell&&run.pages.current().text==pier::lines.at("lucky").front());
            run.pages.clear();advance(1);
            CHECK(!run.sheriff.path.empty()&&run.sheriff.path.back().x==345);
            advance(65);
            CHECK(run.phase==Fall::Farewell&&run.sheriff.pos.x==343);
            advance(1);
            CHECK(run.phase==Fall::Tied&&run.sheriff.pos.x==345);
        }else{
            run.skip(scriptRandom);CHECK(run.phase==Fall::Throw);
            run.skip(scriptRandom);
        }
        CHECK(run.phase==Fall::Tied&&run.player.pos.x==150&&run.player.pos.y==128);
        if(!answer){
            bool left=false,right=false,rest=false,turn=false,forward=false;
            auto& fauna=run.fauna;
            CHECK(!fauna.frame);
            CHECK(pier::Air::warning==14403&&pier::Air::blue==16206&&pier::Air::cyan==17109
                &&pier::Air::red==17562&&pier::Air::expired==18015);
            CHECK(run.air==6&&run.passers.wait==2697);
            for(int i=0;i<14397;++i){
                run.step(record,scriptRandom);
                CHECK(fauna.frame==i+1&&fauna.shoal.y>=65&&fauna.shoal.y<=85);
                CHECK(std::abs(fauna.speed)>=4&&std::abs(fauna.speed)<=8);
                CHECK(fauna.count>=0&&fauna.count<=5&&fauna.rest<=120);
                if(fauna.rest)rest=true;
                else if(fauna.speed<0)left=true;
                else right=true;
                for(auto& f:fauna.fish){
                    CHECK(f.pos.x>=-90&&f.pos.x<=411&&f.pos.y>=70&&f.pos.y<=120);
                    CHECK(f.speed>=4&&f.speed<=10);
                    if(f.pose==3)turn=true;
                    if(f.pose==4)forward=true;
                }
                if(i%53==0)run.draw(game.screen,game.actions);
            }
            CHECK(left&&right&&rest&&turn&&forward);
            CHECK(!run.pages.empty()&&run.pages.current().text==pier::lines.at("air").front());
            CHECK(run.player.tick==0&&run.pages.current().duration==117);
            for(int i=1;i<=3611;++i){
                run.step(record,scriptRandom);
                if(i==116)CHECK(run.player.tick==116&&!run.pages.empty());
                if(i==117)CHECK(run.player.tick==0&&run.pages.empty());
            }
            CHECK(run.phase==Fall::Tied);
            run.step(record,scriptRandom);
            CHECK(run.phase==Fall::Drowned);
            run.click({127,120},true,game.actions);
            CHECK(run.phase==Fall::Drowned);
            CHECK(!pier::Air::panel(run.ticks));
            run.click({70,174},false,game.actions);
            CHECK(!run.choiceTicks);
            for(int i=1;i<=111;++i){
                run.step(record,scriptRandom);run.draw(game.screen,game.actions);
                CHECK(pier::Air::panel(run.ticks)==(i==111));
            }
            CHECK(pier::Air::elevation(111)==1&&pier::Air::elevation(243)==23);
            CHECK(pier::Air::elevation(303)==13&&pier::Air::elevation(363)==23);
            // LS 205. Colores del primer parpadeo y de la cara flotando en
            // 6.033, 6.035 y 6.037 de la primera entrada en la copia VGA.
            {
                auto& sea=pier::sea::scene;
                auto frame=std::make_unique<isla::Screen>(sea.colors,sea.mask,lookout::font);
                auto check=[&](int t,int x,int y,int color){
                    frame->background(sea.background,0);
                    pier::Air::draw(*frame,run.player,pier::Air::expired,t,false);
                    CHECK(frame->pixels[y*320+x]==sea.colors[color]);
                };
                check(0,148,64,0);
                check(6,148,64,242);
                check(114,148,80,253);
                check(120,150,78,2);
                check(126,150,78,237);
            }
            for(int i=0;i<6;++i){
                auto p=Fall::lastOrigin(i);
                run.click(p,false,game.actions);
                CHECK(run.lastChoice==i&&run.choiceTicks==33);
                run.draw(game.screen,game.actions);
            }
            for(int i=0;i<32;++i)run.step(record,scriptRandom);
            CHECK(run.choiceTicks==1&&run.lastChoice==5);
            run.step(record,scriptRandom);
            CHECK(!run.choiceTicks&&!run.lastChoice);
            run.click({210,176},false,game.actions);
            CHECK(!run.choiceTicks);
            continue;
        }
        if(answer==2){
            Actions actions;
            run.click({18,60},false,actions);
            CHECK(run.ropeTarget==18&&run.player.path.front().x==74);
            for(int i=0;i<3;++i)run.step(record,scriptRandom);
            CHECK(run.player.pos.x==146&&run.rope().pose==2&&run.rope().facing==Right);
            for(int i=0;i<60;++i)run.step(record,scriptRandom);
            CHECK(run.player.pos.x==74&&run.rope().pose==8&&run.rope().facing==Left);
            run.click({161,60},false,actions);
            for(int i=0;i<72;++i)run.step(record,scriptRandom);
            CHECK(run.player.pos.x==161&&run.rope().pose==5);
            actions.selected=Verb::Look;
            run.click({100,60},false,actions);
            CHECK(run.ropeTarget==161);
            run.click({295,83},false,actions);
            CHECK(run.ropeTarget==184&&run.pages.empty()&&run.diveObject==585);
            for(int i=0;i<30&&run.pages.empty();++i)run.step(record,scriptRandom);
            CHECK(run.player.pos.x==184&&run.pages.current().text==replies::lines.at("look").front());
            run.skip(scriptRandom);
        }
        if(answer==1){
            for(int i=1;i<=2772;++i){
                run.step(record,scriptRandom);
                if(i==2696)CHECK(!run.passers.entered);
                if(i==2697)CHECK(run.passers.a.actor.pos.x==-17&&run.passers.b.actor.pos.x==347);
                if(i==2771)CHECK(run.passers.words.empty());
            }
            CHECK(run.passers.phase==pier::Passers::Talk&&!run.passers.words.empty());
            CHECK(run.pages.empty()&&run.air==2778);
        }
        if(answer==2){
            record.acquire(tavern::Trial::Sword);
            record.acquire(tavern::Trial::Treasure);
        }
        run.click({127,120},true,game.actions);
        CHECK(run.phase==Fall::Tied&&run.takingIdol);
        CHECK(run.passers.phase==(answer==1?pier::Passers::Talk:pier::Passers::Waiting));
        auto hasRope=[](const Fall& dive){
            bool rope=false;
            dive.waterOrder().each([&](int actor){if(actor==11)rope=true;});
            return rope;
        };
        CHECK(hasRope(run));
        if(answer==1){
            auto late=run;
            late.air=pier::Air::expired-1;
            late.step(record,scriptRandom);
            CHECK(late.phase==Fall::Drowned&&late.air==pier::Air::expired&&late.player.path.empty());
            CHECK(hasRope(late)&&!late.takingIdol&&!late.idolRemoved());
            auto redirect=run;
            redirect.click({18,60},false,game.actions);
            for(int i=0;i<80;++i)redirect.step(record,scriptRandom);
            CHECK(!redirect.takingIdol&&redirect.phase==Fall::Tied&&redirect.player.pos.x==74);
            auto warning=run;
            // Cuando llega el aviso (ciclo 4.801), los paseantes ya se han ido.
            warning.passers.words.clear();
            warning.passers.phase=pier::Passers::Done;
            warning.air=pier::Air::warning-1;
            for(int i=0;i<60&&warning.phase==Fall::Tied;++i)warning.step(record,scriptRandom);
            CHECK(warning.phase==Fall::Lift&&!warning.pages.empty());
            for(int i=0;i<27;++i)warning.step(record,scriptRandom);
            CHECK(warning.idolRemoved()&&warning.phase!=Fall::Lift);
        }
        int airOnClick=run.air;
        // LS 203 y 200. Saltar durante los movimientos no reinicia el reloj.
        auto skipMotion=[&]{
            auto phase=run.phase;
            auto ticks=run.ticks;
            auto pos=run.player.pos;
            run.skip(scriptRandom);
            CHECK(run.phase==phase&&run.ticks==ticks&&run.player.pos==pos);
        };
        auto arriveAt=[&](Fall::Phase phase,int x){
            CHECK(run.phase==phase&&!run.player.path.empty()&&run.player.path.front().x==x);
            for(int i=0;i<144&&run.phase==phase&&!run.player.path.empty();++i){
                if(i==1)skipMotion();
                run.step(record,scriptRandom);
            }
            CHECK(run.player.pos.x==x&&run.player.pos.y==128);
        };
        arriveAt(Fall::Tied,137);
        CHECK(run.phase==Fall::Tied&&run.takingIdol&&run.diveWait==3);
        for(int i=0;i<3;++i)run.step(record,scriptRandom);
        CHECK(run.phase==Fall::Lift&&!run.takingIdol&&!hasRope(run)&&run.air>airOnClick);
        CHECK(run.passers.phase==(answer==1?pier::Passers::Bye:pier::Passers::Done));
        int airOnArrival=run.air;
        for(int t=0;t<27;++t){
            CHECK(run.phase==Fall::Lift&&run.ticks==t&&run.idolRemoved()==(t>=3));
            if(t==2||t==26)skipMotion();
            run.step(record,scriptRandom);
        }
        CHECK(run.idolRemoved()&&run.air==airOnArrival);
        if(run.armed){
            arriveAt(Fall::Sword,252);
            CHECK(run.phase==Fall::Ladder&&!run.pages.empty()&&!run.swordRemoved());
            CHECK(run.pages.current().text==pier::lines.at("replace").front());
            for(int t=0;t<16;++t)run.step(record,scriptRandom);
            CHECK(!run.pages.empty()&&!run.swordRemoved()&&!run.ticks);
            run.skip(scriptRandom);
            CHECK(run.pages.empty());
            for(int t=0;t<36;++t){
                CHECK(run.phase==Fall::Ladder&&run.ticks==t&&run.swordRemoved()==(t>=18));
                if(t==17||t==35)skipMotion();
                run.step(record,scriptRandom);
            }
            CHECK(run.swordRemoved());
        }
        arriveAt(Fall::ToLadder,292);
        arriveAt(Fall::ToRung,297);
        for(int t=0;t<24;++t){
            CHECK(run.phase==Fall::Climb&&run.ticks==t&&run.player.facing==Back);
            CHECK(run.player.pos.x==297&&run.player.pos.y==128);
            if(t==23)skipMotion();
            run.step(record,scriptRandom);
        }
        for(int t=0;t<12;++t){
            CHECK(run.phase==Fall::Emerge&&run.ticks==t);
            CHECK(run.player.pos.x==242&&run.player.pos.y==152&&run.player.facing==Left);
            if(t==11)skipMotion();
            run.step(record,scriptRandom);
        }
        CHECK(run.phase==(answer==2?Fall::Sailing:Fall::Reunion));
        CHECK(run.player.pos.x==245&&run.player.pos.y==121);
        CHECK(run.abducted==(answer==2));
        CHECK(record.trials[1]==tavern::Progress::Acquired);
    }
    walk(12,120);
    walk(86-game.screen.camera,65,true,210);
    CHECK(game.plunge.phase==Fall::Excuse&&saveGame(game).empty());
    game.key('2');
    step(2800);
    CHECK(game.plunge.phase==Fall::Tied);
    walk(297,88,false,30);
    CHECK(!game.plunge.pages.empty()&&game.plunge.pages.current().text==pier::lines.at("tied").front());
    game.skip();
    game.key('p');walk(127,120,false,480);
    CHECK(game.barTalk.memory.trials[1]==tavern::Progress::Acquired);
    if(game.plunge.phase==Fall::News){
        game.skip();CHECK(game.plunge.options().size()==4);game.key('4');
    }
    game.skip();
    CHECK(game.plunge.phase==Fall::Pier&&!game.music());
    {
        Fall transition;
        transition.enterCloseup();
        isla::ScriptRandom draw;
        transition.leaveCloseup(draw);
        auto& effect=transition.reveal;
        CHECK(effect.active()&&effect.next==isla::RoomReveal::Style::Direct);
        CHECK(draw.first==1699101953u&&draw.second==3706557262u);
        auto digest=[](const isla::RoomReveal& reveal){
            std::uint32_t hash=2166136261u;
            for(auto value:reveal.offset)hash=(hash^value)*16777619u;
            for(auto value:reveal.order)hash=(hash^value)*16777619u;
            return hash;
        };
        CHECK(digest(effect)==1153830727u);
        CHECK(effect.offset[0]==8&&effect.offset[1]==39&&effect.order[0]==1&&effect.order[1]==14);
        auto surface=std::make_unique<isla::Screen>(game.screen);
        constexpr auto paint=0xffabcdefu;
        surface->pixels.fill(paint);
        effect.cover(*surface,144);
        for(int i=0;i<320*200;++i)CHECK(surface->pixels[i]==(i<320*144?0xff000000u:paint));
        // 36 bloques de la primera columna tras 17, 34 y 50 pasadas.
        constexpr std::uint64_t visible[]={0x4712980e9ull,0xffd2d90edull,0xfffffffffull};
        for(auto mask:visible){
            CHECK(effect.active());
            effect.step();
            surface->pixels.fill(paint);
            effect.cover(*surface,144);
            for(int y=0;y<144;++y)for(int x=0;x<8;++x)
                CHECK(surface->pixels[320*y+x]==(((mask>>(y/4))&1)?paint:0xff000000u));
        }
        CHECK(!effect.active());
        CHECK(draw.first==1699101953u&&draw.second==3706557262u);
        transition.enterCloseup();
        transition.phase=Fall::Farewell;
        transition.skip(draw);
        CHECK(transition.phase==Fall::Tied&&effect.active()&&effect.next==isla::RoomReveal::Style::Direct);
        CHECK(draw.first==606322804u&&draw.second==3404087546u);
        transition.leaveCloseup(draw);
        CHECK(draw(6)==4&&!effect.active());
        // Registros tras el segundo combate aislado de research/sorteo_duelos.py.
        draw={3327674210u,1041954972u};
        transition.enterCloseup();
        transition.leaveCloseup(draw);
        CHECK(digest(effect)==2211243713u);
        CHECK(draw.first==2886748603u&&draw.second==4184220428u);
        CHECK(draw(6)==1);
    }
    {
        auto dialogueRandom=game.training.record.scriptRandom;
        Fall reunion;
        tavern::Memory progress;
        reunion.surface(progress);
        CHECK(reunion.phase==Fall::Reunion&&!reunion.theme.score());
        Actions actions;
        for(int i=0;i<500&&!reunion.theme.score();++i){
            if(!reunion.pages.empty())reunion.click({120,70},false,actions);
            reunion.step(progress,dialogueRandom);
        }
        CHECK(!reunion.pages.empty()&&reunion.pages.current().text==pier::lines.at("ohGovernor").front());
        CHECK(reunion.theme.score()==&endingMusic);
        reunion.skip(dialogueRandom);
        CHECK(reunion.phase==Fall::Pier&&reunion.theme.score()==&endingMusic);
        Fall oath;
        oath.kidnapping(true);oath.skip(dialogueRandom);oath.choose(1);
        CHECK(oath.phase==Fall::Oath&&!oath.theme.score());
        for(int i=0;i<5000&&!oath.theme.score();++i)oath.step(progress,dialogueRandom);
        CHECK(oath.theme.score()==&endingMusic&&oath.pages.empty());
        CHECK(oath.lookout.pos.x==-25&&oath.player.pos.x==100&&!oath.player.path.empty());
        for(int i=0;i<120&&!oath.player.path.empty();++i){
            CHECK(oath.pages.empty()&&oath.theme.score()==&endingMusic);
            oath.step(progress,dialogueRandom);
        }
        CHECK(oath.player.pos.x==160&&!oath.pages.empty());
        CHECK(oath.pages.current().text==pier::lines.at("risk").front());
        oath.skip(dialogueRandom);
        CHECK(oath.theme.score()==&creditsMusic&&oath.hasLetter);
        oath.phase=Fall::Oath;
        oath.theme.tick+=917;
        oath.skip(dialogueRandom);
        CHECK(oath.theme.tick==pier::PierMusic::loopAt+917);
        Fall dry;
        dry.kidnapping(false);dry.skip(dialogueRandom);dry.choose(1);dry.skip(dialogueRandom);
        CHECK(dry.hasLetter&&!dry.theme.score());
        Fall inland;
        inland.kidnapping(false);inland.skip(dialogueRandom);inland.choose(2);
        for(int i=0;i<5000&&inland.phase==Fall::Oath;++i){
            inland.step(progress,dialogueRandom);
            CHECK(!inland.theme.score());
        }
        CHECK(inland.phase==Fall::Pier&&inland.hasLetter&&inland.lookout.pos.x==-25);
        game.plunge.theme=reunion.theme;
    }
    auto afterRescue=game.training.record.scriptRandom;
    for(int i=0;i<90;++i)afterRescue(50);
    for(int i=0;i<60;++i)afterRescue(233);
    walk(315,120);
    CHECK(game.location==Dock&&!game.plunge.active());
    CHECK(game.training.record.scriptRandom==afterRescue);
    CHECK(game.hero.pos.x==566&&game.screen.camera==552&&game.dockCamera.entry==566);
    save();
    {
        auto record=saveGame(game);
        auto intro=loadGame(record);
        CHECK(intro&&intro->music()==&endingMusic);
        CHECK(intro->training.record.scriptRandom==afterRescue);
        // Otra partida puede recuperar el ídolo antes de la clase y los viajeros.
        auto early=loadGame(record);
        CHECK(early&&early->prison.idol);
        early->training.trained=false;
        early->training.record={};
        early->training.record.scriptRandom=afterRescue;
        early->carla.attempts=0;
        early->road.visits=0;
        auto resumed=loadGame(saveGame(*early));
        CHECK(resumed&&!resumed->training.trained&&resumed->training.record.scriptRandom==afterRescue);
        early->training.record.victories=1;
        CHECK(!loadGame(saveGame(*early)));
        int elapsed=game.plunge.theme.tick;
        CHECK(elapsed>0&&elapsed<pier::PierMusic::loopAt);
        CHECK(record.find(" PIER 117 @CUE "+std::to_string(elapsed)+" DOCK 566")!=std::string::npos);
        CHECK(game.musicOffset()==1470LL*elapsed&&intro->musicOffset()==game.musicOffset());
        auto player=loadPlayerGame(record);
        CHECK(player&&player->music()==&endingMusic&&player->musicOffset()==0);
        for(int i=1;i<pier::PierMusic::loopAt;++i)player->step();
        CHECK(player->music()==&endingMusic);
        player->step();
        CHECK(player->music()==&creditsMusic&&player->musicOffset()==0);
        for(int i=elapsed+1;i<pier::PierMusic::loopAt;++i)intro->step();
        CHECK(intro->music()==&endingMusic);
        intro->step();
        CHECK(intro->music()==&creditsMusic&&intro->musicOffset()==0);
        for(int i=0;i<1400;++i)intro->step();
        CHECK(intro->musicOffset()==1400LL*1470);
        auto loop=loadGame(saveGame(*intro));
        CHECK(loop&&loop->music()==&creditsMusic&&loop->musicOffset()==intro->musicOffset());
        player=loadPlayerGame(saveGame(*intro));
        CHECK(player&&player->music()==&creditsMusic&&player->musicOffset()==0);
        loop->click({310,131});
        for(int i=0;i<240;++i)loop->step();
        CHECK(loop->music()==&creditsMusic);
        loop->click({310,96});
        for(int i=0;i<240;++i)loop->step();
        CHECK(loop->location==Street&&!loop->music()&&!loop->plunge.theme.score());
        auto plain=record.substr(0,record.find(" PIER "));
        CHECK(!loadGame(plain+" PIER 119\n"));
        auto legacy=loadGame(plain+" PIER 117 DOCK 566\n");
        CHECK(legacy&&legacy->music()==&endingMusic&&legacy->musicOffset()==0);
        legacy=loadGame(plain+" PIER 118 DOCK 566\n");
        CHECK(legacy&&legacy->music()==&creditsMusic&&legacy->musicOffset()==0);
        CHECK(!loadGame(plain+" PIER 117 @CUE -1 DOCK 566\n"));
        CHECK(!loadGame(plain+" PIER 117 @CUE 1689 DOCK 566\n"));
        CHECK(!loadGame(plain+" PIER 118 @CUE 1688 DOCK 566\n"));
        CHECK(!loadGame(plain+" PIER 118 @CUE 1000000001 DOCK 566\n"));
        CHECK(!loadPlayerGame(plain+" PIER 118 @CUE 1000000001 DOCK 566\n"));
        player=loadPlayerGame(plain+" PIER 118 DOCK 566\n");
        CHECK(player&&player->music()==&creditsMusic&&player->musicOffset()==0);
        auto silent=loadGame(plain+" DOCK 566\n");
        CHECK(silent&&!silent->music());
        auto follow=record.find(" @FOLLOW 552 ");
        CHECK(follow!=std::string::npos);
        auto invalidCamera=record;
        invalidCamera.replace(follow+9,3,"544");
        CHECK(!loadGame(invalidCamera));
        auto flag=record.find(" DOCK 566");
        CHECK(flag!=std::string::npos);
        auto old=loadGame(record.substr(0,flag)+"\n");
        CHECK(old&&!old->dockCamera.entry&&old->screen.camera==400);
        CHECK(!loadGame(record.substr(0,flag)+" DOCK 308\n"));
        CHECK(!loadGame(record.substr(0,flag)+" DOCK 0\n"));
        CHECK(!loadGame(record+" DOCK 566\n"));
        auto east=loadGame(record);
        CHECK(east);
        east->click({230,130});
        for(int i=0;i<200;++i)east->step();
        CHECK(east->hero.pos.x>726&&!east->dockCamera.entry);
        // Al cruzar la franja del centro se detiene el seguimiento.
        // La meta visible todavía queda dentro de las columnas 10–30.
        CHECK(east->hero.pos.x==782&&east->screen.camera==552&&!east->followCamera.tracking);
        CHECK(saveGame(*east).find(" DOCK ")==std::string::npos);
        pier::DockCamera camera{566};
        CHECK(camera.target(726,566)==566);
        CHECK(camera.target(565,405)==405&&!camera.entry);
        CHECK(camera.target(566,406)==406);
        camera.entry=308;
        CHECK(camera.target(160,0)==0&&camera.entry==308);
        CHECK(camera.target(309,149)==149&&!camera.entry);
        camera.entry=308;
        CHECK(camera.target(159,0)==0&&!camera.entry);
    }
    // Final alternativo con la última prueba lejos de la mansión.
    game.barTalk.memory.acquire(tavern::Trial::Sword);
    game.carla.met=true;game.carla.attempts=1;
    game.training.record.victories=4;
    CHECK(game.barTalk.memory.allTrials()&&!game.plunge.hasLetter);
    {
        auto check=loadGame(saveGame(game));CHECK(check);
        check->voodoo.met=true;check->voodoo.vision=2;
        auto restore=loadGame(saveGame(*check));
        CHECK(restore&&restore->voodoo.vision==2&&!restore->plunge.hasLetter);
        check->barTalk.memory.trials[0]=tavern::Progress::Explained;
        CHECK(!loadGame(saveGame(*check)));
    }
    for(int branch=0;branch<4;++branch){
        Fall scene;
        auto dialogueRandom=game.training.record.scriptRandom;
        auto expected=dialogueRandom;
        scene.kidnapping(branch==0,branch==1);
        for(int tick=0;tick<281;++tick)scene.step(game.barTalk.memory,dialogueRandom);
        CHECK(scene.phase==Fall::Sailing&&scene.pages.empty());
        scene.step(game.barTalk.memory,dialogueRandom);
        CHECK(scene.phase==Fall::News);
        CHECK(scene.player.pos.x==70&&scene.lookout.pos.x==-25);
        bool rescued=false;
        for(int tick=0;tick<500&&scene.phase==Fall::News;++tick){
            if(!scene.pages.empty()){
                rescued|=scene.pages.current().text==pier::lines.at("alone").front();
                scene.pages.advance();
            }
            scene.step(game.barTalk.memory,dialogueRandom);
        }
        CHECK(rescued==(branch==0));
        CHECK(scene.player.pos.x==90&&scene.lookout.pos.x==60);
        expected(2);
        CHECK(scene.options().size()==4&&expected==dialogueRandom);
        for(int i=1;i<=7;++i){
            scene.step(game.barTalk.memory,dialogueRandom);
            if(i%3==0)expected(2);
            CHECK(expected==dialogueRandom);
        }
        scene.choose(branch);
        CHECK(!scene.hasLetter);
        scene.pages.advance();
        CHECK(scene.pages.current().text==pier::lines.at(branch==0?"guard":branch==3?"difficult":"hideout").front());
        if(!branch){
            CHECK(scene.phase==Fall::Guard);
            scene.pages.advance();
            scene.step(game.barTalk.memory,dialogueRandom);
            CHECK(scene.phase==Fall::Ask&&!scene.hasLetter&&scene.options().size()==3);
            for(int i=0;i<3;++i)CHECK(scene.options()[i]==pier::lines.at(Fall::questions[i+1]).front());
            scene.choose(3);
            CHECK(scene.phase==Fall::Ask&&scene.pages.empty());
            scene.choose(0);
            CHECK(scene.phase==Fall::Oath&&scene.pages.current().text==pier::lines.at("destination").front());
        }
        scene.skip(dialogueRandom);CHECK(scene.hasLetter&&scene.phase==Fall::Pier);
    }
    game.location=Lookout;game.hero.pos={244,106};game.screen.camera=0;
    game.resetLookoutPath();
    game.click({242,125});
    for(int i=0;i<100&&!game.plunge.active();++i)game.step();
    CHECK((game.hero.pos==Point{256,166}&&game.plunge.phase==Fall::Sailing));
    for(int i=0;i<310&&game.plunge.phase==Fall::Sailing;++i)game.step();
    CHECK(game.plunge.phase==Fall::News&&saveGame(game).empty());
    game.skip();game.key('3');step(3000);
    CHECK(game.plunge.phase==Fall::Pier&&game.plunge.hasLetter);
    auto afterNews=game.training.record.scriptRandom;
    for(int i=0;i<90;++i)afterNews(50);
    for(int i=0;i<60;++i)afterNews(233);
    game.crossing.reduceFlashes=true;
    walk(4,110);
    game.crossing.reduceFlashes=false;
    CHECK(game.training.record.scriptRandom==afterNews);
    CHECK(game.location==Dock&&game.hero.pos.x==308);
    CHECK(game.screen.camera==0&&game.dockCamera.entry==308);
    save();
    auto withLetter=loadGame(saveGame(game));
    CHECK(withLetter&&withLetter->plunge.hasLetter);
    withLetter->click({87,192});withLetter->click({167,165});
    CHECK(saveGame(*withLetter).empty());
    for(auto key:{"address","warning","signature"})for(auto& page:pier::lines.at(key)){
        CHECK(!withLetter->talk.pages.empty()&&withLetter->talk.pages.current().text==page);
        withLetter->draw();withLetter->click({-1,-1});
    }
    CHECK(withLetter->talk.pages.empty());
    game.location=Lookout;game.hero.pos={244,106};game.screen.camera=0;
    walk(242,125,false,320);
    // El recorrido inicial tomó el mapa, por lo que queda el título de la primera parte.
    CHECK(game.location==Chapter&&!game.plunge.active());
    game.draw();
    CHECK(chapter.width==320&&chapter.height==200);
    for(int i=144*320;i<200*320;++i)
        CHECK(game.screen.pixels[i]==chapterPalette[chapter.pixels[i]]);
    game.skip();step(393);
    CHECK(game.location==Dock&&!game.plunge.active());
    {
        // Tras las pruebas y el secuestro. Se cambia la posición entre zonas,
        // pero se conservan el dinero, los objetos y todos los resultados.
        auto action=loadGame(saveGame(game));
        CHECK(action);
        auto& run=*action;
        auto& market=run.yard;
        auto tick=[&](int count){
            for(int i=0;i<count;++i){run.step();if(i%10==0)run.draw();}
        };
        auto map=[&](){
            run.location=Island;run.screen.camera=0;
            run.hero.pos=island::approach870;run.enterRoad();
            run.click({204,142});tick(180);
            CHECK(run.location==Shipyard&&market.busy()&&saveGame(run).empty());
        };
        auto settle=[&](){
            for(int t=0;t<1000&&market.busy();++t){
                if(market.speaking())run.skip();
                if(!market.speaking()&&!market.menu.empty())return;
                tick(1);
            }
            CHECK(!market.busy());
        };
        auto choose=[&](std::string key){
            settle();
            auto it=std::find(market.menu.begin(),market.menu.end(),key);
            if(it==market.menu.end()){
                std::cerr<<"Falta "<<key<<" en ";
                for(auto& k:market.menu)std::cerr<<k<<" ";
                std::cerr<<"\n";
            }
            CHECK(it!=market.menu.end());
            run.key('1'+int(it-market.menu.begin()));settle();
        };
        int money=run.purse.balance;
        map();settle();
        CHECK((run.hero.pos==Point{370,104}&&market.stan.pos==Point{425,104}&&run.screen.camera==296));
        choose("cheap");
        CHECK((run.hero.pos==Point{428,42}&&market.stan.pos==Point{435,40}&&run.screen.camera==296));
        CHECK(run.hero.facing==Back&&market.stan.facing==Front);
        choose("credit");
        CHECK(run.shop.referred);
        choose("reconsider");choose("leave");
        CHECK(run.location==Island&&market.compass&&market.card&&!market.bought());
        auto saved=saveGame(run);
        auto firstVisit=loadGame(saved);
        CHECK(firstVisit&&saveGame(*firstVisit)==saved&&firstVisit->shop.referred);
        run.location=Store;run.hero.pos={232,135};run.screen.camera=0;
        run.click({290,110},true);tick(18);
        auto ask=[&](store::Cue cue){
            if(!run.shop.pages.empty())run.skip();
            auto list=run.shop.options(run.purse);
            auto it=std::find(list.begin(),list.end(),cue);
            CHECK(it!=list.end());
            run.key('1'+int(it-list.begin()));run.skip();
        };
        ask(store::Cue::credit);ask(store::Cue::yesJob);
        std::vector<char> sequence;
        int previous=404;
        for(int i=0;i<800&&run.shop.motion!=store::Shop::Motion::Waiting;++i){
            tick(1);
            if(run.shop.motion==store::Shop::Motion::Returning)break;
            if(previous!=run.shop.display){
                sequence.push_back((run.shop.display-previous+4)%4==1?'s':'y');
                previous=run.shop.display;
            }
        }
        CHECK(sequence.size()>=4&&sequence.size()<=16);
        tick(240);ask(store::Cue::pirate);tick(670);
        ask(store::Cue::master);tick(220);
        CHECK(run.shop.away);
        for(char key:sequence){
            run.key(key);run.click({190,66});tick(180);
        }
        CHECK(run.shop.hasCredit());
        if(run.shop.active())run.skip();
        map();choose("best");
        CHECK((run.hero.pos==Point{549,108}&&market.stan.pos==Point{574,109}&&run.screen.camera==296));
        choose("creditNote");
        CHECK(run.shop.hasCredit()&&!market.bought());
        choose("cheapAgain");choose("creditNote");
        choose("options");
        for(int i=0;i<5;++i)choose("remove");
        choose("doneOptions");choose("asking");CHECK(market.trade.quote()==8200);
        choose("makeOffer");choose("four");
        choose("forget");
        CHECK((run.hero.pos==Point{377,58}&&run.hero.facing==Back&&run.screen.camera==296));
        choose("leaving");
        CHECK(run.location==Island&&market.trade.quote()==7200);
        auto negotiation=loadGame(saveGame(run));
        CHECK(negotiation&&negotiation->yard.trade.quote()==7200&&negotiation->shop.hasCredit());
        CHECK(negotiation->yard.trade.lastOffer()==4000);
        CHECK(negotiation->yard.trade.current()==shipyard::Bargain::Extra::Elevator);
        CHECK(!negotiation->yard.trade.has(shipyard::Bargain::Extra::Anchor));
        CHECK(negotiation->yard.trade.has(shipyard::Bargain::Extra::Hull));
        map();settle();
        CHECK((run.hero.pos==Point{428,42}&&market.stan.pos==Point{435,40}&&run.screen.camera==296));
        choose("makeOffer");choose("five");
        CHECK(!market.bought()&&market.trade.quote()==6700);
        choose("makeOffer");choose("repeatFive");
        CHECK(run.location==Shipyard&&market.bought()&&!run.shop.hasCredit()&&run.shop.redeemed);
        CHECK(run.purse.balance==money&&market.compass);
        saved=saveGame(run);
        auto sold=loadGame(saved);
        CHECK(sold&&saveGame(*sold)==saved&&sold->yard.bought()&&!sold->shop.hasCredit());
        CHECK(sold->screen.camera==296&&sold->hero.pos==run.hero.pos&&sold->hero.facing==Back);
        sold->draw();
        for(int i=0;i<4&&sold->screen.camera>0;++i){
            sold->click({12,121});
            for(int j=0;j<320;++j)sold->step();
        }
        sold->click({12,121});
        for(int j=0;j<180;++j)sold->step();
        CHECK(sold->location==Island);
        sold->click({204,142});
        for(int j=0;j<180;++j)sold->step();
        CHECK(sold->location==Shipyard&&!sold->yard.busy()&&sold->yard.bought());
        sold->carla.recruited=sold->prison.mugs.otisFree=sold->voodoo.chicken=true;
        sold->house.met=sold->house.named=sold->house.tattoo=sold->house.seen=sold->house.recruited=true;
        sold->location=Lookout;sold->hero.pos={244,106};sold->screen.camera=0;
        auto lookoutSave=saveGame(*sold);
        auto arch=loadGame(lookoutSave);
        CHECK(arch);
        arch->location=Street;
        arch->hero.pos={413,131};
        arch->screen.camera=160;
        arch->click({277,90});
        for(int i=0;i<200&&!arch->voyage.active();++i)arch->step();
        CHECK(arch->voyage.active()&&saveGame(*arch).empty());
        arch->skip();
        CHECK(arch->voyage.options().size()==4);
        auto stairs=loadGame(lookoutSave);
        CHECK(stairs);
        stairs->click({242,125});
        // Tras los 30 ciclos de marcha, SC 2 observa la llegada al iniciar el siguiente.
        for(int i=0;i<90;++i)stairs->step();
        CHECK(!stairs->voyage.active());
        stairs->step();
        CHECK(stairs->voyage.active()&&saveGame(*stairs).empty());
        stairs->skip();stairs->draw();
        CHECK(stairs->voyage.options().size()==4);
        stairs->skip();CHECK(stairs->voyage.options().size()==4);
        // Este segundo recorrido usa el guardado por páginas anterior a las seis
        // filas. El recorrido completo de ruta_barco ejerce la lista de VGA.
        sold->townList=false;
        sold=loadGame(saveGame(*sold));
        CHECK(sold&&!sold->townList);
        sold->location=Island;sold->hero.pos=island::approach872;
        sold->enterRoad();
        sold->click({70,126});
        int prompts=0;
        bool title=false,crossing=false,debate=false;
        for(int i=0;i<6000&&sold->location!=Cabin;++i){
            sold->step();
            auto& seq=sold->voyage;
            if(!seq.active())continue;
            if(i%5==0||seq.titleCard()||!seq.options().empty())sold->draw();
            title|=seq.titleCard()&&sold->music()==&voyageTitleMusic;
            crossing|=seq.scene.phase==departure::Boarding::Phase::Crossing;
            debate|=seq.onDeck()&&!seq.pages.empty()&&sold->music()==&crewMusic;
            if(!seq.options().empty()){sold->key('4');++prompts;}
            else if(!seq.pages.empty()||seq.wait)sold->click({90,38});
        }
        CHECK(prompts==2&&title&&crossing&&debate&&sold->location==Cabin);
        CHECK(sold->supplies.holdRandom==sold->voyage.menuRandom);
        auto settleAboard=[&](){
            for(int i=0;i<150;++i){sold->step();if(i%10==0)sold->draw();}
            while(!sold->talk.pages.empty())sold->click({90,38});
        };
        settleAboard();
        CHECK(!sold->prison.idol&&!sold->shop.blade.held&&!sold->shop.spade.held&&sold->shop.spade.paid);
        sold->click({118,104},true);settleAboard();CHECK(sold->cabin.drawer);
        sold->key('l');sold->click({118,104});settleAboard();CHECK(sold->cabin.book);
        sold->click({166,182});CHECK(sold->cabin.bookmark&&!sold->talk.pages.empty());settleAboard();
        sold->key('p');sold->click({157,74});settleAboard();CHECK(sold->cabin.pen);
        sold->key('p');sold->click({149,86});settleAboard();CHECK(sold->cabin.ink);
        sold->click({50,107},true);settleAboard();CHECK(sold->cabin.chest);
        auto restore=[&](){
            auto record=saveGame(*sold);
            sold=loadGame(record);
            if(!sold)std::cerr<<record<<"\n";
            CHECK(sold&&saveGame(*sold)==record&&sold->cabin.bookmark&&sold->cabin.ink);
        };
        restore();
        sold->click({14,130});settleAboard();CHECK(sold->location==Deck);
        restore();
        auto addressCrew=[&](char verb){
            CHECK(sold->location==Deck&&sold->talk.pages.empty()&&!sold->mutiny.choosing);
            sold->draw();
            if(verb)sold->key(verb);
            sold->click({218-sold->screen.camera,118},!verb);
            for(int i=0;i<200&&sold->talk.pages.empty()&&!sold->mutiny.choosing;++i)sold->step();
            sold->draw();
            CHECK(!sold->talk.pages.empty()||sold->mutiny.choosing);
            CHECK(saveGame(*sold).empty());
        };
        auto crewLine=[&](const char* key,int actor=1){
            auto& pages=sold->talk.pages;
            for(const auto& line:departure::lines.at(key)){
                CHECK(!pages.empty()&&pages.current().text==line);
                CHECK(pages.current().voice==(actor==1?isla::Voice::Player:isla::Voice::Other));
                if(actor!=1)CHECK(pages.current().pose==actor);
                sold->draw();
                if(pages.blocksInput())sold->click({90,38});
                else sold->skip();
            }
            if(!sold->stew.seen)
                for(int i=0;i<210&&pages.empty()&&sold->mutiny.staging();++i)sold->step();
        };
        auto crewMenu=[&](std::initializer_list<const char*> keys){
            auto options=sold->mutiny.topics(sold->supplies.paper);
            CHECK(options.size()==keys.size());
            size_t i=0;
            for(auto key:keys)CHECK(std::string_view(options[i++].key)==key);
        };
        addressCrew('l');
        crewLine("crewLook");crewLine("crewWhat",4);crewLine("crewNothing");
        CHECK(!sold->mutiny.flags);
        addressCrew(0); // El clic secundario de OC 267 selecciona Hablar.
        crewMenu({"crewGuys","crewWeather","crewMutiny","crewBack"});
        sold->key('1');
        crewLine("crewGuys");crewLine("crewEnough",4);
        const auto firstTopic=sold->mutiny.flags;
        CHECK(firstTopic);
        restore();
        CHECK(sold->mutiny.flags==firstTopic);
        sold->click({105,60});settleAboard();CHECK(sold->location==Cabin);
        restore();
        auto aboardClick=[&](int x,int y,char key='w'){
            sold->key(key);sold->click({x-sold->screen.camera,y});settleAboard();
        };
        auto through=[&](int x,int y,Location destination){
            aboardClick(x,y);
            if(sold->location!=destination)std::cerr<<"Paso "<<x<<","<<y<<" desde "<<int(sold->location)<<"\n";
            CHECK(sold->location==destination);
            restore();
        };
        aboardClick(270,89,'o');CHECK(!sold->supplies.cupboard);
        through(14,130,Deck);
        through(192,35,Mast);
        aboardClick(155,20,'p');CHECK(sold->supplies.flag);
        through(145,130,Deck);
        through(158,71,Passage);
        through(205,124,Hold);
        aboardClick(285,123,'o');aboardClick(285,123,'l');CHECK(sold->supplies.wine);
        through(201,56,Passage);
        through(235,78,Galley);
        aboardClick(96,99,'p');CHECK(sold->supplies.pan);
        aboardClick(59,64,'o');CHECK(sold->supplies.pantry);
        aboardClick(78,75,'p');CHECK(sold->supplies.cereal&&!sold->supplies.prize);
        sold->key('o');sold->click({166,156});CHECK(saveGame(*sold).empty());
        settleAboard();CHECK(sold->supplies.prize&&!sold->supplies.identified);
        through(25,92,Passage);
        through(271,55,Deck);
        through(109,60,Cabin);
        auto beforeKey=saveGame(*sold);
        for(bool reveal:{false,true}){
            sold=loadGame(beforeKey);
            CHECK(sold&&sold->supplies.prize);
            for(int i=0;i<3;++i)sold->click({86,193});
            if(reveal){sold->key('l');sold->click({175,165});settleAboard();}
            CHECK(sold->supplies.identified==reveal);
            sold->key('u');sold->click({175,165});CHECK(sold->food.selected==175);
            sold->click({272,92});settleAboard();CHECK(sold->supplies.cupboard);
        }
        aboardClick(287,110,'p');CHECK(sold->supplies.moved);
        aboardClick(150,121,'o');CHECK(sold->supplies.open);
        aboardClick(150,121,'l');CHECK(sold->supplies.paper);
        sold->click({165,174});CHECK(sold->supplies.reading&&saveGame(*sold).empty());
        for(int t=0;t<3;++t){
            sold->draw();
            CHECK(std::all_of(sold->screen.pixels.begin(),sold->screen.pixels.end(),[](auto p){return p==0xff000000;}));
            sold->step();
        }
        CHECK(!sold->supplies.recipeBlack&&sold->supplies.reading);
        sold->draw();sold->skip();restore();
        CHECK(sold->supplies.flag&&sold->supplies.wine&&sold->supplies.paper&&sold->supplies.pan);
        const auto& changed=departure::cabinWithChest().map;
        CHECK(changed.areas[10].blocked()&&!departure::cabin::scene.map.areas[10].blocked());
        for(auto point:{Point{156,123},Point{161,139}}){
            auto path=route(changed,point,point.y<130?Point{161,139}:Point{156,123});
            CHECK(!path.empty());
            for(auto stop:path)CHECK(nearest(changed,stop).area!=10);
        }
        through(14,130,Deck);
        addressCrew('t');
        crewMenu({"crewHelp","crewWeather","crewMap","crewMutiny","crewBack"});
        sold->key('3');
        crewLine("crewMap");crewLine("crewSo",8);crewLine("crewSoToo",4);
        CHECK(sold->mutiny.flags!=firstTopic);
        restore();
        addressCrew(0);
        crewMenu({"crewHelp","crewWeather","crewMutiny","crewBack"});
        sold->key('4');
        crewLine("crewBack");
        addressCrew('t');
        sold->key('1');
        crewLine("crewHelp");crewLine("crewSun",8);
        addressCrew('t');
        sold->key('1');
        crewLine("crewWeather");crewLine("crewTry",4);
        restore();
        const auto beforeMutiny=saveGame(*sold);
        for(char reply:{'1','2'}){
            sold=loadGame(beforeMutiny);
            CHECK(sold);
            addressCrew('t');
            crewMenu({"crewMutiny","crewBack"});
            sold->key('1');
            crewLine("crewMutiny");crewLine("crewBoot");crewLine("crewKeelhaul",8);
            CHECK(sold->mutiny.choosing&&sold->mutiny.options(true).size()==2);
            CHECK(saveGame(*sold).empty());
            sold->draw();
            sold->key(reply);
            crewLine("crewThanks");
        }
        addressCrew(0);
        crewLine("crewNoHelp");crewLine("crewPardon",8);crewLine("crewNothing");
        restore();
        addressCrew('t');
        crewLine("crewNoHelp");
        CHECK(sold->talk.pages.empty());
        through(109,60,Cabin);
        aboardClick(150,121,'l');CHECK(sold->hero.pos.x==156);
        departure::Supplies invalid;
        CHECK(!invalid.decode("000000010000",true)&&!invalid.decode("010000000000",false));
        CHECK(!invalid.decode("000000000002",true)&&!invalid.decode("111",true));
        departure::Stew emptyPot;
        CHECK(std::string_view(emptyPot.mix(88,false))=="noRecipe"&&!emptyPot.stirred);
        CHECK(!emptyPot.restore(2048,Cabin,sold->supplies,true,true,true));
        CHECK(!emptyPot.restore(512,Deck,sold->supplies,true,true,true));
        through(14,130,Deck);
        through(158,71,Passage);
        through(205,124,Hold);
        aboardClick(102,105,'p');CHECK(sold->stew.portion);
        through(201,56,Passage);
        through(235,78,Galley);
        // El recorrido sin SDL no tiene dispositivo que consuma las colas.
        for(int i=0;i<isla::audio::sampleRate*4&&sold->effects.active();++i)sold->effects.sample();
        CHECK(!sold->effects.active());
        auto cook=[&](int page,int row){
            for(int n=0;n<5&&sold->cabin.page!=page;++n)sold->click({85,193});
            sold->key('u');sold->click({176,156+9*row});
            CHECK(sold->food.selected>0);
            sold->click({196,94});
            for(int i=0;i<200&&!sold->crossing.busy();++i)sold->step();
            while(!sold->talk.pages.empty())sold->click({3,6});
        };
        cook(1,1);cook(1,1);CHECK(sold->stew.added.count()==1);
        CHECK(sold->effects.playing(sounds::effect0031));
        cook(4,3);CHECK(!sold->stew.portion);
        cook(4,1);cook(3,0);
        restore();
        CHECK(sold->stew.added.count()==4);
        cook(4,2);cook(3,4);cook(2,0);
        CHECK(sold->stew.added.count()==7&&!sold->crossing.busy());
        auto almost=saveGame(*sold);
        CHECK(!almost.empty());
        using Trip=departure::PassageScene;
        cook(3,3);CHECK(sold->crossing.stage==Trip::Vapour&&saveGame(*sold).empty());
        CHECK(sold->effects.playing(sounds::effect0028));
        CHECK(sold->crossing.hidesVerbs()&&sold->pendingAction==Verb::Walk);
        sold->actions.selected=Verb::Look;
        sold->skip();sold->step();
        CHECK(sold->crossing.stage==Trip::Sleeping&&sold->music()==&mysteryMusic);
        CHECK(sold->actions.selected==Verb::Walk&&!sold->crossing.hidesVerbs());
        sold->actions.selected=Verb::Look;
        sold->click({123,93});
        auto stoveFrame=sold->supplies.galleyTick;
        for(int t=0;t<48;++t){
            sold->key('o');sold->step();
            stoveFrame=stoveFrame%6+1;
            CHECK(sold->supplies.galleyTick==stoveFrame);
            CHECK(sold->music()==&mysteryMusic);
        }
        CHECK(sold->crossing.stage==Trip::Awake&&sold->crossing.waking());
        sold->click({123,93});sold->step();
        CHECK(!sold->crossing.busy()&&sold->actions.selected==Verb::Look);
        for(int jump:{27,90,111,114,174,237}){
            sold=loadGame(almost);CHECK(sold);
            cook(3,3);
            for(int t=0;t<jump;++t)sold->step();
            CHECK((sold->music()==&mysteryMusic)==(jump>=111));
            sold->skip();
            CHECK(sold->crossing.stage==Trip::Sleeping&&sold->music()==&mysteryMusic);
        }
        sold=loadGame(almost);
        CHECK(sold&&!sold->stew.complete());
        cook(3,3);
        bool seaScene=false,days=false,sleeping=false;
        for(int tick=0;tick<1400&&sold->crossing.busy();++tick){
            sold->step();
            if(tick%5==0)sold->draw();
            CHECK((sold->music()==&mysteryMusic)==(tick+1>=111));
            if(sold->crossing.stage==Trip::Sleeping&&!sold->crossing.tick)CHECK(tick+1==755);
            seaScene|=sold->crossing.stage==Trip::Sea&&sold->music()==&mysteryMusic;
            days|=sold->crossing.stage==Trip::Days;
            if(sold->crossing.stage==Trip::Sleeping&&sold->crossing.tick>=20){
                CHECK(!sold->crossing.text.empty()&&saveGame(*sold).empty());
                sold->click({123,93});sleeping=true;
            }
        }
        CHECK(seaScene&&days&&sleeping&&!sold->crossing.busy());
        restore();
        CHECK(sold->stew.complete()&&!sold->stew.seen&&sold->music()==&mysteryMusic);
        // OC 184 detiene el tema. El regreso por OC 111 antes de subir a
        // cubierta solo precarga la partitura, incluso al recuperar la partida.
        auto galleyBeforeExit=sold->stew.encode();
        sold->key('w');sold->click({25,92});
        for(int i=0;i<150&&!sold->crossing.busy();++i)sold->step();
        for(int t=0;t<3;++t){
            CHECK(sold->crossing.stage==Trip::Ladder&&sold->crossing.tick==t&&sold->hero.pose==12);
            CHECK(sold->location==Galley&&sold->music()==&mysteryMusic&&saveGame(*sold).empty());
            sold->draw();sold->step();
        }
        CHECK(sold->location==Passage&&!sold->music()&&!sold->crossing.busy());
        restore();
        aboardClick(235,78);
        CHECK(sold->location==Galley&&!sold->music());
        restore();
        CHECK(!sold->music());
        departure::Stew checkReturn;
        auto quietVisit=sold->stew.encode();
        CHECK(galleyBeforeExit<131072&&quietVisit==(galleyBeforeExit|131072u));
        CHECK(checkReturn.restore(galleyBeforeExit,Galley,sold->supplies,true,true,true));
        CHECK(checkReturn.encode()==galleyBeforeExit);
        CHECK(!checkReturn.restore(quietVisit,Passage,sold->supplies,true,true,true));
        CHECK(!checkReturn.restore(quietVisit|512u,Galley,sold->supplies,true,true,true));
        CHECK(!checkReturn.restore(quietVisit&~1u,Galley,sold->supplies,true,true,true));
        through(25,92,Passage);
        CHECK(!sold->music()&&sold->stew.encode()==galleyBeforeExit);
        sold->click({271,55});
        bool spotted=false;
        for(int tick=0;tick<520;++tick){
            sold->step();
            if(tick%4==0)sold->draw();
            spotted|=sold->crossing.stage==Trip::Land&&sold->screen.camera==192;
        }
        CHECK(spotted&&sold->stew.seen&&sold->location==Deck);
        restore();
        CHECK(sold->stew.complete()&&sold->stew.seen&&sold->screen.camera==192);
        aboardClick(340,36,'l');
        CHECK(!sold->crossing.busy()&&!sold->music());
        addressCrew('t');
        crewLine("crewHey");
        for(int i=0;i<49;++i)sold->step();
        CHECK(sold->screen.camera==104&&saveGame(*sold).empty());
        crewLine("crewHere");
        for(int i=0;i<141;++i)sold->step();
        crewLine("crewChair",8);
        for(int i=0;i<40;++i)sold->step();
        CHECK(!sold->mutiny.staging()&&sold->screen.camera==0);
        restore();
        addressCrew(0);
        crewLine("crewNoHelp");
        sold->step();
        if(!sold->talk.pages.empty()){crewLine("crewTrue",8);sold->step();}
        CHECK(sold->talk.pages.empty()&&!sold->mutiny.choosing);
        std::cerr<<"Sopa: ocho ingredientes, pausa, despertar y avistamiento verificados\n";
        std::cerr<<"Barco: diez accesos, dos usos de llave y lectura de la receta verificados\n";
        std::cerr<<"Viaje: dos accesos, reparto, diario y regreso al camarote verificados\n";
        std::cerr<<"Stan: carta, regateo, compra y regreso verificados\n";
    }
    {
        auto prepared=loadGame(saveGame(game));
        CHECK(prepared);
        auto& run=*prepared;
        auto& mugs=run.prison.mugs;
        run.location=Bar;run.hero.pos=bar::approach322;run.screen.camera=0;
        run.doorOpen=run.town.shipSeen=true;
        auto go=[&](int x,int y,bool secondary=false){
            CHECK(x>=0&&x<320);
            run.click({x,y},secondary);
            int steps=0;
            do{run.step();++steps;}while(steps<500&&(run.pending||run.pourTicks>0||!run.hero.path.empty()||run.town.busy()||(run.location==Bar&&run.screen.camera!=(run.hero.pos.x<320?0:320))));
            run.draw();
            std::cerr<<"grog "<<int(run.location)<<" "<<run.hero.pos.x<<" camera "<<run.screen.camera<<" mug "<<mugs.active()<<" ticks "<<mugs.left()<<"\n";
            CHECK(steps<500);
        };
        go(110,102,true);go(180,118,true);go(270,102,true);
        go(313,65);go(70,110,true);go(160,110,true);
        for(int id=373;id<=377;++id)CHECK(mugs.state(id)==grog::State::Empty);
        if(!run.service.open)go(285,91,true);
        checkKitchenCrossing(run,true);
        auto useMug=[](Coast& game,int id,bool first=true){
            CHECK(game.townList);
            int row=findTownRow(game,id);
            CHECK(row>=0&&row<6);
            if(first)game.key('u');
            game.click({183,156+8*row});
        };
        useMug(run,373);go(17,124);
        CHECK(mugs.active()==373&&mugs.warned);
        CHECK(run.effects.playing(sounds::effect0067)&&!run.effects.playing(sounds::effect0048));
        run.skip();
        auto filled=loadGame(saveGame(run));
        CHECK(filled&&filled->prison.mugs.left()==mugs.left());
        go(37,100);
        CHECK(run.location==Bar&&!run.effects.playing(sounds::effect0067));
        go(4,64);go(51,85);
        CHECK(run.location==Dock);
        auto pour=[&](int row){
            useMug(run,373+row);useMug(run,374+row,false);
            CHECK(mugs.active()==374+row);
        };
        pour(0);
        go(300,135);go(300,135);
        for(int i=0;i<30&&run.screen.camera<688;++i)run.step();
        go(310,100);
        CHECK(run.location==Street);
        go(5,130);go(10,125);
        pour(1);
        go(160-run.screen.camera,72);
        CHECK(run.location==HighStreet);
        for(int i=0;i<5&&run.screen.camera>455;++i)go(18,115);
        pour(2);
        go(462-run.screen.camera,66);
        CHECK(run.location==Jail);
        // Las rutas de Dar y Usar confluyen en SC 67. Solo Dar activa la exclamación.
        for(int variant=0;variant<5;++variant){
            auto freed=loadGame(saveGame(run));CHECK(freed);
            if(variant==3){
                int empty=377;
                CHECK(freed->prison.mugs.state(empty)==grog::State::Empty);
                freed->prison.pour(empty,418,Verb::Give);
                CHECK(freed->prison.offeredMug&&!freed->prison.mugs.otisFree);
                freed->skip();
                auto record=saveGame(*freed);
                CHECK(record.find(" OFFERED")!=std::string::npos);
                freed=loadGame(record);CHECK(freed&&freed->prison.offeredMug);
            }
            auto& cell=freed->prison;
            bool pledged=variant%2,expectOops=variant==2||variant==3;
            cell.pact=pledged?2:0;
            cell.pour(cell.mugs.active(),variant==3?414:418,variant==2?Verb::Give:Verb::Use);
            CHECK(cell.mugs.active()&&cell.offeredMug==expectOops);
            using Escape=jail::Prison::Escape;
            bool drink=false,corroded=false,opened=false,closed=false,oops=false,fooled=false,promised=false;
            int rust=0,hiss=0,melt=0,exitSteps=0;
            for(int t=0;t<2000&&cell.active();++t){
                freed->step();
                freed->draw();
                if(cell.active())CHECK(saveGame(*freed).empty());
                if(cell.escape==Escape::Drink){
                    drink=true;CHECK(cell.mugs.active()&&(freed->hero.pos==Point{98,127}));
                }
                if(variant==4&&cell.escape==Escape::Offer){freed->skip();break;}
                if(cell.escape==Escape::Rust){
                    corroded=true;CHECK(!cell.mugs.active());
                    CHECK(cell.elapsed==rust&&rust<60);
                    CHECK(freed->effects.playing(sounds::effect0047)==(rust>=15));
                    if(freed->effects.playing(sounds::effect0047))++hiss;
                    ++rust;
                }
                if(cell.escape==Escape::Melt){
                    CHECK(rust==60&&cell.elapsed==melt&&!freed->effects.playing(sounds::effect0047));
                    ++melt;
                }
                if(cell.escape==Escape::Cross)opened=freed->effects.playing(sounds::effect0002);
                if(cell.escape==Escape::Free)closed=freed->effects.playing(sounds::effect0003);
                if((cell.escape==Escape::Chase||cell.escape==Escape::Run)&&!cell.prisoner.path.empty()){
                    if(exitSteps==0){
                        const std::deque<Point> expected={{212,126},{265,119},jail::approach413};
                        CHECK(cell.prisoner.path==expected);
                    }
                    if(exitSteps==39)CHECK(cell.otisExit.area(cell.prisoner,jail::scene)==3);
                    ++exitSteps;
                }
                if(cell.escape==Escape::Realize||cell.escape==Escape::Deal)
                    CHECK(cell.prisoner.pos==jail::approach413&&!cell.outsideCell());
                if(!cell.pages.empty()){
                    auto& text=cell.pages.current().text;
                    if(text==grog::lines.at("oops").front())oops=true;
                    if(text==grog::lines.at("distraction").front())fooled=true;
                    if(text==grog::lines.at("deal").front())promised=true;
                    cell.pages.advance();
                }
            }
            CHECK(!cell.active()&&drink&&corroded&&opened&&closed&&hiss==45&&melt==(expectOops?18:63));
            if(variant==4){
                CHECK(!fooled&&!promised&&freed->hero.pos.x==98&&loadGame(saveGame(*freed)));
                continue;
            }
            CHECK(oops==expectOops&&fooled==!pledged&&promised==pledged);
            CHECK(exitSteps==51);
            CHECK((freed->hero.pos==(pledged?Point{128,127}:Point{125,136})));
            CHECK(cell.hit({77,95})->id==416&&cell.hit({54,91})->id==414);
            auto record=saveGame(*freed);
            CHECK(record.find(" OFFERED")==std::string::npos&&loadGame(record));
        }
        auto branch=loadGame(saveGame(run));
        CHECK(branch);
        useMug(*branch,376);branch->click({178,94});
        using Flight=jail::Prison::Flight;
        int pourSteps=0,hiss=0,melt=0,turn=0,look=0,outSteps=0,runSteps=0,reaction=0;
        bool opened=false,closed=false;
        for(int i=0;i<1500;++i){
            branch->step();
            auto& cell=branch->prison;
            if(cell.flight==Flight::Gone)continue;
            branch->draw();
            CHECK(saveGame(*branch).empty());
            if(cell.flight==Flight::Pour){
                CHECK(cell.elapsed==pourSteps&&pourSteps<15&&!branch->effects.playing(sounds::effect0047));
                ++pourSteps;
            }
            if(cell.flight==Flight::Hiss){
                CHECK(pourSteps==15&&cell.elapsed==15+hiss&&cell.elapsed<60);
                ++hiss;
                CHECK(branch->effects.playing(sounds::effect0047));
            }
            if(cell.flight==Flight::Melt){
                CHECK(hiss==45&&cell.elapsed==60+melt&&cell.elapsed<93);
                ++melt;
                CHECK(!branch->effects.playing(sounds::effect0047));
            }
            if(cell.flight==Flight::Out){
                ++outSteps;opened|=branch->effects.playing(sounds::effect0002);
                CHECK(cell.ratOutside());
            }
            if(cell.flight==Flight::Turn){
                ++turn;closed|=branch->effects.playing(sounds::effect0003);
                CHECK((cell.neighbour.pos==Point{173,125}));
            }
            if(cell.flight==Flight::Look){
                CHECK(cell.neighbour.facing==(look<3?Right:look<6?Front:Left));++look;
            }
            if(cell.flight==Flight::Run){++runSteps;CHECK(cell.ratOutside());}
            if(cell.flight==Flight::Reaction){
                ++reaction;CHECK(!cell.ratOutside()&&cell.pages.empty());
            }
        }
        CHECK(pourSteps==15&&hiss==45&&melt==33&&turn==33&&look==33&&opened&&closed);
        CHECK(outSteps==21&&runSteps==51&&reaction==9);
        CHECK(branch->prison.neighbour.pos==jail::approach413);
        CHECK(branch->prison.hit({178,94})->id==417);
        CHECK(branch->prison.mugs.ratFree&&!branch->prison.mugs.otisFree);
        CHECK(loadGame(saveGame(*branch)));
        useMug(run,376);go(77,95);
        CHECK(mugs.otisFree&&!mugs.ratFree&&saveGame(run).empty());
        for(int i=0;i<5000&&run.prison.active();++i){run.step();if(i%10==0)run.draw();}
        CHECK(!run.prison.active()&&loadGame(saveGame(run)));
        go(265,95);CHECK(run.location==Ship&&run.showHideout);
        run.skip();CHECK(run.location==HighStreet&&run.hideoutSeen);
        run.step();CHECK(loadGame(saveGame(run)));
    }
    {
        auto prepared=loadGame(saveGame(game));CHECK(prepared);
        auto& run=*prepared;
        auto& h=run.house;
        auto& v=run.voodoo;
        auto ticks=[&](int count){
            for(int i=0;i<count;++i){run.step();if(i%10==0)run.draw();}
            run.draw();
        };
        auto go=[&](int x,int y,bool secondary=false){
            run.click({x,y},secondary);ticks(190);
            std::cerr<<"hook "<<int(run.location)<<" at "<<run.hero.pos.x<<","<<run.hero.pos.y<<" camera "<<run.screen.camera<<" phase "<<int(h.phase)<<"\n";
        };
        auto verify=[&](){
            auto data=saveGame(run);
            auto copy=loadGame(data);
            CHECK(copy&&data==saveGame(*copy));copy->draw();
        };
        run.location=Street;run.hero.pos={165,131};run.screen.camera=0;
        run.town.shopOpen=false;
        go(231,76,true);CHECK(run.town.shopOpen);
        run.effects.stop(sounds::effect0003);
        run.click({231-run.screen.camera,76});
        for(int t=0;t<120&&run.location==Street;++t)run.step();
        CHECK(run.location==Fortune&&run.town.shopOpen);
        // LS 200. Las dos cesiones preceden al paseo desde la puerta.
        auto entry=run.hero.pos;
        for(int t=0;t<6;++t){
            CHECK(run.hero.pos==entry&&run.hero.path.empty()&&run.music()!=&mysteryMusic);
            run.step();
        }
        CHECK(run.hero.pos==entry&&!run.hero.path.empty());
        for(int t=0;t<60&&!run.hero.path.empty();++t){
            CHECK(run.town.shopOpen&&!run.effects.playing(sounds::effect0003));
            run.step();
        }
        CHECK((run.hero.pos==Point{122,106}&&run.hero.path.empty()));
        CHECK(!run.town.shopOpen&&run.effects.playing(sounds::effect0003)&&v.musicDelay==33);
        ticks(18);
        CHECK(v.musicDelay==15&&run.music()!=&mysteryMusic);
        auto timer=[&](std::string prefix,int delay,int low,int high){
            auto saved=saveGame(run);
            auto marker=prefix+std::to_string(delay);
            auto at=saved.find(marker);
            CHECK(at!=std::string::npos);
            auto copy=loadGame(saved);
            CHECK(copy&&saveGame(*copy)==saved);
            for(int value:{low-1,low,high,high+1}){
                auto changed=saved;
                changed.replace(at,marker.size(),prefix+std::to_string(value));
                CHECK(bool(loadGame(changed))==(value>=low&&value<=high));
            }
            return copy;
        };
        auto waiting=timer(" @VOODOO ",15,0,39);
        CHECK(waiting->voodoo.musicDelay==15&&!loadGame(saveGame(run)+" @VUDUEXIT 12"));
        waiting->click({225,120});
        for(int remaining=15;remaining>0;--remaining){
            CHECK(!waiting->hero.path.empty()&&waiting->voodoo.musicDelay==remaining);
            CHECK(waiting->music()!=&mysteryMusic);
            waiting->step();
        }
        CHECK(!waiting->voodoo.musicDelay&&waiting->music()==&mysteryMusic);
        {
            auto restored=loadGame(saveGame(run));
            CHECK(restored&&restored->voodoo.poseAge==v.poseAge&&v.poseAge>=0);
            auto& shop=restored->voodoo;
            auto& draw=restored->training.record.scriptRandom;
            auto expected=draw;
            int age=shop.poseAge;
            shop.menu={"intro","leave"};
            for(int t=0;t<310;++t){
                if(restored->scriptPhase<=0)expected(233);
                age=(age+1)%306;
                if(age%153==0)expected(1);
                if(t%3==0)expected(2);
                restored->step();
                CHECK(shop.poseAge==age&&shop.lady.pose==(age<153?9:8)&&draw==expected);
            }
            shop.choose(1);
            CHECK(!shop.reply.remaining);
            shop.skip();shop.leave();
            shop.vision=1;shop.enter(false,draw);
            CHECK(shop.poseAge==-1&&draw==expected);
            shop.start(false,false);
            if(restored->scriptPhase<=0)expected(233);
            restored->step();expected(2);
            CHECK(shop.poseAge==-1&&draw==expected);
        }
        ticks(15);
        CHECK(!v.musicDelay&&run.music()==&mysteryMusic);
        run.key('p');go(244,111);CHECK(v.chicken);
        run.skip();verify();
        go(290,116);CHECK(v.inside&&v.active());
        if(v.speaking())run.skip();CHECK(v.menu.size()==4);
        run.key('2');run.skip();CHECK(v.askedPrice);
        run.key('2');run.skip();CHECK(v.menu.front()=="yes");
        run.key('1');CHECK(v.vision==2);run.skip();
        CHECK(v.vision==1);
        ticks(290);
        CHECK(!v.active()&&!v.returning);
        go(18,115);CHECK(!v.inside);
        go(101,76,true);CHECK(run.town.shopOpen);
        run.effects.stop(sounds::effect0003);
        run.click({101,76});
        for(int t=0;t<120&&run.location==Fortune;++t)run.step();
        CHECK(run.location==Street&&run.town.shopOpen&&run.music()!=&mysteryMusic);
        auto outside=timer(" @VUDUEXIT ",33,1,33);
        CHECK(!loadGame(saveGame(run)+" @VOODOO 12"));
        for(int t=0;t<33;++t){
            CHECK(run.town.shopOpen&&outside->town.shopOpen&&!run.effects.playing(sounds::effect0003));
            run.step();outside->step();
        }
        CHECK(!run.town.shopOpen&&!outside->town.shopOpen&&run.effects.playing(sounds::effect0003));
        run.location=Shore;run.hero.pos={22,134};run.screen.camera=0;
        auto start=run.hero.pos;
        go(199,42);
        CHECK(run.hero.pos==start&&run.hero.path.empty());
        run.actions.selected=Verb::Use;run.click({234,28});ticks(1);
        CHECK(run.hero.pos==start&&!run.talk.pages.empty());
        CHECK(run.talk.pages.current().text==fortune::lines.at("shoreCable0").front());
        run.skip();
        run.click({172,52},true);
        CHECK(!run.hero.path.empty()&&run.hero.path.back()==nearest(shore::walkmap,{172,52}).point);
        for(int i=0;i<200&&run.talk.pages.empty();++i)run.step();
        CHECK(run.hero.facing==Back&&!run.talk.pages.empty());
        CHECK(run.talk.pages.current().text==fortune::lines.at("shoreCable1").front());
        run.skip();
        // LS 204, 205 y 206. Solo los clics sobre el escenario pueden iniciar la bajada.
        auto checkPole=[&](bool far){
            auto copy=loadGame(saveGame(run));CHECK(copy);
            auto& pole=copy->pole;
            using Phase=shore::Pole::Phase;
            pole.far=far;
            pole.start(copy->hero,true);
            for(int t=1;t<=78;++t){
                auto before=copy->hero.pos;
                int frame=copy->hero.tick/5,pose=copy->hero.pose;
                copy->step();copy->draw();
                if(t%3)CHECK(copy->hero.pos==before&&copy->hero.pose==pose&&copy->hero.tick/5==frame);
                CHECK(pole.footstep==(t==6||t==18||t==30||t==42||t==54||t==66));
                if(pole.footstep)CHECK(copy->effects.playing(sounds::effect0009));
                CHECK(pole.onTop()==(t>=75&&t<78));
                if(t<78)CHECK(pole.phase==Phase::Up&&saveGame(*copy).empty());
                if(t<72)CHECK(copy->hero.pose==6&&copy->hero.pos.y==(far?66:128)-t/24*(far?4:20));
                else if(t<75)CHECK(copy->hero.pose==4&&copy->hero.facing==Right);
                else CHECK(copy->hero.pos==pole.perch()&&copy->hero.facing==Left);
            }
            CHECK(pole.phase==Phase::Perched);
            auto restored=loadGame(saveGame(*copy));CHECK(restored);
            CHECK(restored->hero.facing==Left);
            CHECK(restored->pole.climbedFar==far);
            restored->key('l');
            restored->click(far?Point{155,62}:Point{264,96});
            CHECK(!restored->talk.pages.empty());
            CHECK(restored->hero.facing==(far?Left:Right));
            restored->skip();
            int limit=far?55:109;
            for(int id:{602,603,604,605,far?598:599})CHECK(!pole.needsDescent(id,143));
            CHECK(pole.needsDescent(far?606:600,0));
            restored->click({132,limit});restored->step();
            CHECK(restored->pole.phase==Phase::Perched&&!restored->pending);
            restored->click({101,164}); // Mirar
            CHECK(restored->pole.phase==Phase::Perched);
            restored->click({132,limit+1});
            CHECK(restored->pole.phase==Phase::Down&&!restored->pole.afterDescent);
            CHECK((restored->hero.pos==(far?Point{153,51}:Point{248,69})));
            for(int t=1;t<=75;++t){
                auto before=restored->hero.pos;
                int frame=restored->hero.tick/5,pose=restored->hero.pose;
                restored->step();restored->draw();
                if(t%3)CHECK(restored->hero.pos==before&&restored->hero.pose==pose&&restored->hero.tick/5==frame);
                CHECK(!restored->pole.footstep);
                if(t<75)CHECK(restored->pole.phase==Phase::Down&&saveGame(*restored).empty());
                if(t<3)CHECK(restored->hero.pose==4);
                else if(t<75){
                    CHECK(restored->hero.pose==7&&restored->hero.tick/5==(t-3)/3%8);
                    CHECK(restored->hero.pos.y==(far?55:89)+(t-3)/24*(far?4:20));
                }
            }
            CHECK(restored->pole.phase==Phase::Ground);
            CHECK((restored->hero.pos==(far?Point{154,67}:Point{264,129})));
            CHECK(!restored->pole.climbedFar);
            CHECK(restored->actions.selected==Verb::Look);
            CHECK(restored->hero.path.empty()&&loadGame(saveGame(*restored)));
            copy->click(far?Point{220,32}:Point{196,135},far);
            CHECK(pole.moving()&&pole.afterDescent);
            copy->skip();copy->click({55,95});
            for(int t=0;t<180;++t)copy->step();
            CHECK(!pole.afterDescent&&!copy->pending&&pole.doorOpen==far);
            CHECK((copy->hero.pos==(far?shore::approach596:Point{196,135})));
        };
        checkPole(false);checkPole(true);
        auto crossCable=[&](bool outbound){
            using Phase=shore::Pole::Phase;
            run.click({17,192});run.click(outbound?Point{234,28}:Point{173,51});
            for(int i=0;i<300&&run.pole.phase!=Phase::Attach;++i)run.step();
            for(int t=0;t<33;++t){
                CHECK(run.pole.phase==Phase::Attach&&run.pole.tick==t&&run.hero.pose==8);
                CHECK(run.hero.tick==5*(t/3)&&run.hero.facing==(outbound?Back:Front));
                CHECK(!run.effects.playing(sounds::effect0010));
                run.step();
            }
            // LS 203 detiene el sonido al llegar. Las cinco cesiones aún mantienen el traje 36.
            // research/cable.py, una fila por ciclo del actor. Primero ida, después regreso.
            static constexpr int samples[][4]={
                {243,24,15,237},{238,28,15,212},{230,34,14,175},{225,36,14,162},{220,39,14,144},
                {216,41,14,131},{210,43,13,119},{205,45,13,106},{201,47,13,94},{197,48,13,88},
                {193,50,13,75},{190,51,13,69},{187,52,13,63},{185,53,13,57},{181,53,12,40},
                {179,53,12,40},{176,53,12,40},{174,53,12,40},{171,53,12,40},{169,53,12,40},
                {166,53,12,40},{164,53,12,40},{161,52,11,40},{160,51,11,40},{159,51,11,40},
                {158,50,11,40},{157,49,11,40},{156,49,11,40},{154,47,10,40},{154,46,10,40},
                {154,46,10,40},{153,45,10,40},{153,44,10,40},{153,44,10,40},{153,43,10,40},
                {153,43,10,40},{153,44,10,40},{153,44,10,40},{153,45,10,40},{154,46,10,40},
                {154,46,10,40},{154,47,10,40},{154,48,10,40},{155,48,11,40},{156,49,11,40},
                {157,49,11,40},{158,50,11,40},{159,51,11,40},{160,51,11,40},{161,52,11,40},
                {162,53,11,40},{165,53,12,40},{168,53,12,40},{170,53,12,40},{173,53,12,40},
                {175,53,12,40},{178,53,12,40},{180,53,12,40},{183,53,12,40},{186,53,13,57},
                {188,52,13,63},{191,51,13,69},{193,50,13,75},{197,49,13,82},{200,47,13,94},
                {204,46,13,100},{208,44,13,113},{213,43,13,119},{219,40,14,137},{223,37,14,156},
                {227,35,14,169},{232,32,14,187},{239,27,15,218},{243,24,15,237},{248,21,15,255},
            };
            const int duration=outbound?105:120;
            for(int t=0;t<duration+15;++t){
                CHECK(run.pole.phase==Phase::Slide&&run.pole.tick==t);
                const auto& [x,y,zone,scale]=samples[(outbound?0:35)+std::min(t,duration-1)/3];
                CHECK((run.hero.pos==Point{x,y}));
                CHECK(run.pole.ride.zone==zone&&run.pole.scale()==scale);
                const bool resting=t>=duration-3;
                CHECK(run.hero.pose==(resting?3:2)&&run.hero.facing==(outbound?Back:Front));
                CHECK(run.hero.tick==5*((resting?t-duration+3:t)/3));
                CHECK(run.effects.playing(sounds::effect0010)==(t<duration));
                if(t<duration)CHECK(!run.effects.playing(sounds::effect0012));
                if(t==duration)CHECK(run.effects.playing(sounds::effect0012)==outbound);
                CHECK(saveGame(run).empty());
                run.draw();
                CHECK(run.screen.camera==0);
                run.step();
            }
            CHECK(run.pole.phase==Phase::Perched&&run.pole.far==outbound);
            CHECK(run.hero.pos==run.pole.perch()&&!run.effects.playing(sounds::effect0010));
        };
        crossCable(true);verify();
        for(char key:{'l','u','o','s','t','g',char(0)}){
            auto first=loadGame(saveGame(run));CHECK(first);
            if(key)first->key(key);else first->click({17,192});
            auto verb=first->actions.selected;
            auto item=first->food.selected;
            CHECK(verb!=Verb::Walk&&(key||item==391));
            first->click({132,55});
            CHECK(first->pole.phase==shore::Pole::Phase::Perched&&first->actions.selected==verb&&first->food.selected==item);
            first->click({132,56});
            for(int i=0;i<75;++i)first->step();
            CHECK(first->pole.phase==shore::Pole::Phase::Ground&&first->actions.selected==verb&&first->food.selected==item);
        }
        // Llegar por cable no ejecuta LS 204 sobre el poste 598. Desde
        // la caja 9 se acepta bajar al suelo o abrir la puerta de la casa.
        for(char key:{'w','l','u','o','s'}){
            auto first=loadGame(saveGame(run));CHECK(first&&!first->pole.climbedFar);
            first->key(key);first->click({155,62});
            CHECK(first->pole.phase==shore::Pole::Phase::Perched&&first->hero.facing==Right);
            CHECK(!first->talk.pages.empty()&&first->talk.pages.current().text==departure::lines.at("mazeTooFar").front());
            CHECK(!first->pending&&first->hero.path.empty()&&first->actions.selected==Verb::Walk);
        }
        go(132,56);CHECK(run.pole.phase==shore::Pole::Phase::Ground);verify();
        // La prueba sin dispositivo no consume por sí sola el sonido 12 del cable.
        for(int i=0;i<2*audio::sampleRate&&run.effects.active();++i)run.effects.sample();
        CHECK(!run.effects.playing(sounds::effect0012));
        go(220,32,true);CHECK(run.pole.doorOpen);
        CHECK(run.suggestedVerb(596)==Verb::Close&&!run.suggestedVerb(477));
        go(220,32,true);CHECK(!run.pole.doorOpen);
        CHECK(run.suggestedVerb(606)==Verb::Open&&run.suggestedVerb(477)==Verb::Open);
        go(238,46);CHECK(run.location==Shore&&!run.pole.doorOpen);
        go(238,46,true);CHECK(run.pole.doorOpen);
        CHECK(run.effects.playing(sounds::effect0002));
        run.effects.stop(sounds::effect0002);
        run.effects.stop(sounds::effect0003);
        go(238,46);CHECK(run.location==House&&h.menu.front()=="news");
        CHECK(run.pole.doorOpen&&!run.suggestedVerb(477));
        run.skip();
        run.key(char('0'+h.menu.size()));run.skip();
        CHECK(h.phase==hook::House::Phase::Exit);
        ticks(1);
        CHECK(!run.hero.path.empty()&&h.phase==hook::House::Phase::WalkOut);
        // El punto de OC 477 (94,107) queda dos píxeles por encima de la zona transitable.
        const auto threshold=nearest(hook::scene.map,hook::approach477).point;
        CHECK((threshold==Point{94,109}));
        for(int i=0;i<60&&!h.exitOpen();++i){
            CHECK(run.pole.doorOpen);
            ticks(1);
        }
        CHECK(h.exitOpen()&&run.hero.pos==threshold&&run.pole.doorOpen);
        CHECK(!run.effects.playing(sounds::effect0002)&&!run.effects.playing(sounds::effect0003));
        ticks(2);
        CHECK(h.exitOpen()&&run.location==House);
        ticks(1);
        CHECK(run.location==Shore&&run.pole.doorOpen&&saveGame(run).empty());
        // EN 48, 0098 y 0099. La puerta sigue abierta durante dos ciclos completos.
        auto closeAfterReturn=[](Coast& coast){
            using Phase=shore::Pole::Phase;
            for(int t=0;t<6;++t){
                CHECK(coast.pole.phase==Phase::Returning&&coast.pole.tick==t);
                CHECK(coast.pole.doorOpen&&saveGame(coast).empty());
                coast.step();
            }
            CHECK(coast.pole.phase==Phase::Ground&&!coast.pole.doorOpen);
            CHECK(coast.effects.playing(sounds::effect0003));
        };
        closeAfterReturn(run);verify();
        go(238,46,true);go(238,46);
        run.skip();run.key('1');run.skip();
        CHECK(h.menu.size()==4);
        run.key('3');
        auto finish=[&](){
            for(int i=0;i<2000&&run.location==House&&h.busy();++i){
                if(h.speaking())run.skip();
                ticks(1);
            }
            CHECK(run.location!=House||!h.busy());
        };
        finish();CHECK(h.phase==hook::House::Phase::Door);verify();
        {
            // LS 207 intercepta el retroceso normal. Aislamos OC 477 desde el umbral.
            auto copy=loadGame(saveGame(run));CHECK(copy);
            copy->hero.pos=threshold;
            copy->screen.camera=0;
            auto order=[&](char key){
                copy->key(key);copy->click({80,80});
                CHECK(copy->pending&&copy->pending->id==477);
                for(int i=0;i<20&&copy->pending;++i)copy->step();
                CHECK(!copy->pending&&!copy->house.fled);
            };
            order('c');CHECK(!copy->pole.doorOpen&&copy->effects.playing(sounds::effect0003));
            order('w');CHECK(copy->location==House&&copy->suggestedVerb(477)==Verb::Open);
            order('o');CHECK(copy->pole.doorOpen&&copy->effects.playing(sounds::effect0002));
            order('w');CHECK(copy->location==Shore&&copy->pole.doorOpen);
            closeAfterReturn(*copy);
        }
        // El cambio de cámara y el túnel arrancan LS 207 en las dos fases de la prueba.
        auto retreat=[&](bool bird){
            using HouseType=hook::House;
            using Retreat=HouseType::Retreat;
            for(int mode=0;mode<3;++mode){
                auto copy=loadGame(saveGame(run));CHECK(copy);
                auto& home=copy->house;
                home.fled=mode==2;
                CHECK(copy->pole.doorOpen);
                CHECK(home.birdPanel()==bird);
                CHECK(home.hit({440,105})->id==488&&home.hit({439,75})->id==482);
                copy->click({305,105});
                CHECK(home.phase==HouseType::Phase::Flee&&!home.birdPanel()&&!copy->pending);
                CHECK(!copy->hero.path.empty()&&copy->hero.path.back().x==450);
                bool reached=false,remembered=false,opened=false;
                for(int t=0;t<500&&copy->location==Location::House;++t){
                    copy->step();copy->draw();
                    if(copy->location!=Location::House)break;
                    CHECK(saveGame(*copy).empty());
                    if(home.retreat==Retreat::Open){
                        opened=copy->pole.doorOpen&&!copy->effects.playing(sounds::effect0002);
                    }
                    if(copy->hero.pos.x==450)reached=true;
                    if(!home.speaking())continue;
                    if(mode==0){copy->skip();continue;}
                    if(home.retreat==Retreat::Accuse){
                        CHECK(home.pages.current().text==hook::lines.at(mode==2?"always":"first").front());
                        remembered=true;
                    }
                    if(home.retreat==Retreat::Last)CHECK(copy->hero.pos.x==94&&copy->screen.camera==0);
                    home.pages.advance();
                }
                CHECK(opened&&copy->location==Shore&&copy->pole.doorOpen&&!home.recruited);
                CHECK(home.fled==(mode!=0)&&remembered==(mode!=0));
                if(mode)CHECK(reached);
                CHECK(saveGame(*copy).empty());
                closeAfterReturn(*copy);
                CHECK(loadGame(saveGame(*copy)));
            }
        };
        retreat(false);
        go(50,130);finish();
        CHECK(run.location==Shore&&h.fled&&!h.recruited);
        ticks(6);CHECK(!run.pole.doorOpen);verify();
        go(238,46,true);go(238,46);finish();CHECK(h.phase==hook::House::Phase::Door);
        go(215,80,true);finish();CHECK(h.phase==hook::House::Phase::Bird&&h.seen);verify();
        retreat(true);
        {
            auto saved=saveGame(run);
            auto first=loadGame(saved);
            CHECK(first&&saved.find(" @HOOK ")!=std::string::npos);
            auto broken=saved;
            broken.replace(broken.find(" @HOOK ")+7,3,"494");
            CHECK(!loadGame(broken));
            auto second=loadGame(saved);
            for(int step=0;step<330;++step){
                first->step();second->step();
                if(step%17==0)second=loadGame(saveGame(*second));
                CHECK(second&&second->house.animation.image==first->house.animation.image
                      &&second->house.animation.birdWait==first->house.animation.birdWait
                      &&second->training.record.scriptRandom==first->training.record.scriptRandom);
            }
        }
        for(int i=0;i<12;++i){
            auto copy=loadGame(saveGame(run));CHECK(copy&&copy->house.birdPanel());
            copy->click(Actions::origin(i));CHECK(copy->house.birdVerb==i);
            copy->skip();CHECK(copy->house.birdVerb==-1);
            auto wrongTarget=[&](Point point,int id){
                auto& home=copy->house;
                auto target=home.hit({point.x+copy->screen.camera,point.y});
                CHECK(target&&target->id==id);
                bool fled=home.fled;
                copy->key(h.birdKeys[i]);CHECK(home.birdVerb==i);
                copy->click(point);
                auto& pages=copy->talk.pages;
                CHECK(!pages.empty()&&pages.current().voice==Voice::Player);
                CHECK(pages.current().text==U"Creo que conseguiría mejores resultados con el loro.");
                CHECK(home.birdPanel()&&!copy->pending&&!home.recruited&&home.fled==fled);
                copy->draw();
                const int duration=pages.current().duration;
                copy->click(Actions::origin(i));
                CHECK(home.birdVerb==i&&!pages.empty()&&pages.current().duration==duration);
                copy->skip();
                copy->step();
                CHECK(pages.empty()&&home.pages.empty()&&home.birdPanel());
                CHECK(copy->location==House&&!copy->pending&&!home.recruited&&home.fled==fled);
            };
            wrongTarget({305,105},488);
            wrongTarget({432-copy->screen.camera,75},482);
            copy->key(h.birdKeys[i]);CHECK(copy->house.birdVerb==i);
            copy->click({215,80});
            for(int t=0;t<60&&copy->house.testing();++t)copy->step();
            CHECK(copy->house.phase==hook::House::Phase::Join&&!copy->house.birdPanel());
        }
        go(215,80,true);
        bool crossedRoom=false,taught=false,replied=false;
        for(int t=0;t<500&&run.location==House;++t){
            using Phase=hook::House::Phase;
            if(h.phase==Phase::ReturnToDoor&&run.screen.camera>0&&run.screen.camera<160)crossedRoom=true;
            if(h.speaking()){
                if(h.pages.current().text==hook::lines.at("teach").front()){
                    // LS 205 espera a Meathook y a la cámara antes de hablar.
                    CHECK(run.screen.camera==0&&!run.hero.path.empty());
                    CHECK((h.host.pos==Point{137,0}));
                    taught=true;
                }
                if(h.pages.current().text==hook::lines.at("better").front()){
                    CHECK(taught&&run.hero.pos==threshold&&run.hero.path.empty());
                    replied=true;
                }
                h.pages.advance();
            }
            ticks(1);
        }
        CHECK(crossedRoom&&taught&&replied&&run.location==Shore&&h.recruited);
        closeAfterReturn(run);verify();
        crossCable(false);
        CHECK(!run.pole.far&&run.pole.returned);run.skip();verify();
        {
            // LS 203 no modifica la clase en un segundo viaje. LS 205 la retira.
            auto again=loadGame(saveGame(run));CHECK(again&&again->pole.climbedFar);
            again->click({17,192});again->click({234,28});
            for(int i=0;i<300&&again->pole.moving();++i)again->step();
            CHECK(again->pole.far&&again->hero.facing==Front&&again->pole.climbedFar);
            again->key('l');again->click({155,62});
            CHECK(again->hero.facing==Front&&!again->talk.pages.empty());
            CHECK(again->talk.pages.current().text==fortune::lines.at("shorePole").front());
            again->skip();again->click({155,62});
            for(int i=0;i<75;++i)again->step();
            CHECK(!again->pole.climbedFar&&again->pole.phase==shore::Pole::Phase::Ground);
        }
        go(264,122);go(8,138);
        CHECK(run.location==Ship&&run.showHideout);
        run.skip();ticks(2);CHECK(run.location==Island&&run.hideoutSeen);verify();
    }
    // Las dos rutas de reclutamiento parten del mismo guardado con nota.
    for(bool direct:{false,true}){
        auto team=loadGame(saveGame(game));
        CHECK(team&&team->plunge.hasLetter&&!team->carla.recruited);
        auto& run=*team;
        run.location=Master;run.hero.pos={370,75};run.screen.camera=144;
        auto move=[&](Point point,int count){
            run.click(point);
            for(int i=0;i<count&&run.location!=Ship;++i)run.step();
            run.draw();
        };
        if(direct){
            int row=findTownRow(run,940);
            CHECK(row>=0&&row<6);
            run.key('g');run.click({183,156+8*row});
            CHECK(run.food.selected==940);
        }
        move({240,66},10);
        if(!direct){
            run.skip();
            CHECK(run.carla.options().size()==4);
            run.key('1');run.skip();run.key('1');run.skip();
            CHECK(run.carla.options()==std::vector<std::string>({"abducted","go"}));
            run.key('1');
        }
        using Note=duel::carla::Visit::Note;
        auto& visit=run.carla;
        CHECK(visit.recruited==!direct&&saveGame(run).empty());
        if(direct){
            CHECK(visit.note==Note::Show&&visit.pages.empty());
            auto skipped=visit;
            skipped.skip(run.training.record,run.barTalk.memory);
            CHECK(skipped.note==Note::Leave&&!skipped.recruited);
            skipped.skip(run.training.record,run.barTalk.memory);
            CHECK(!skipped.active()&&skipped.inside&&skipped.recruited);
            run.click({90,112});
            CHECK(visit.note==Note::Show&&visit.pages.empty());
        }else CHECK(visit.pages.current().text==duel::carla::lines.at("abducted").front());
        int pause=0,fold=0,yard=0,approach=0,door=0,finish=0;
        bool asked=false,spoke=false;
        for(int t=0;t<2200&&visit.active();++t){
            if(visit.note==Note::Question){
                asked=true;
                CHECK(visit.pages.current().text==duel::carla::lines.at("show").front());
                CHECK((visit.readerPos==Point{153,118}));
            }
            if(visit.note==Note::Reply)spoke=true;
            if(visit.note==Note::Pause)++pause;
            if(visit.note==Note::Show||visit.note==Note::Fold){
                auto frame=visit.noteFrame();
                auto cells=frame.sampleLayers(pier::reader);
                constexpr int opening[]={0,6,7,7,6,6,7,8,8,6,9,9,2,2,2,2,2,2,2,2};
                constexpr int closing[]={2,2,9,9,6};
                int cycle=visit.elapsed/3;
                if(visit.note==Note::Fold){CHECK(cells[0]==closing[cycle]);++fold;}
                else CHECK(cells[0]==opening[cycle]);
            }
            if(visit.note==Note::Yard){
                ++yard;CHECK(run.hero.pos==master::approach720&&run.hero.facing==Right);
            }
            if(visit.note==Note::Door)++approach;
            if(visit.note==Note::Close){
                if(!door)CHECK(run.effects.playing(sounds::effect0002));
                ++door;CHECK((visit.readerPos==(direct?master::approach722:Point{376,73})));
                auto& frame=run.screen;
                frame.background(master::background,0);
                frame.tile(duel::carla::door,{360,48},0);
                auto empty=std::make_unique<decltype(frame.pixels)>(frame.pixels);
                visit.exterior(frame,t);
                CHECK((frame.pixels!=*empty)==direct);
            }
            if(visit.note==Note::Finish){
                if(!finish)CHECK(run.effects.playing(sounds::effect0003));
                ++finish;
            }
            CHECK(visit.recruited==!direct);
            if(t%5==0)run.draw();
            run.step();
        }
        CHECK(asked==direct&&spoke&&pause==33&&fold==15&&yard==18&&door==18&&finish==33);
        CHECK(approach==(direct?33:0));
        CHECK(visit.recruited&&run.plunge.hasLetter);
        CHECK(!run.carla.active()&&run.carla.inside);
        auto recruited=loadGame(saveGame(run));
        CHECK(recruited&&recruited->carla.recruited&&!recruited->hideoutSeen);
        move({15,118},250);
        if(run.screen.camera)move({20,118},250);
        move({9,119},250);
        CHECK(run.location==Ship&&run.showHideout&&run.hideoutSeen&&saveGame(run).empty());
        CHECK(run.music()==&shipMusic);
        if(direct)run.skip();
        else{
            for(int t=0;t<128&&run.hideout.turn<1;++t)run.step();
            for(int t=0;t<36;++t){
                CHECK(run.hideout.turn==1&&run.hideout.line.empty());
                run.step();
            }
            CHECK(!run.hideout.line.empty()&&run.hideout.remaining==243);
            run.skip();
            run.step();
            CHECK(run.location==Ship&&run.hideout.turn==2);
            int last=-1;
            for(int t=0;t<8500&&run.location==Ship;++t){
                run.step();
                if(run.hideout.turn!=last){last=run.hideout.turn;run.draw();}
            }
            CHECK(last==int(ship::hideout.size()));
        }
        CHECK(run.location==Island&&!run.showHideout);
        auto after=loadGame(saveGame(run));
        CHECK(after&&after->carla.recruited&&after->hideoutSeen);
        run.location=Master;run.hero.pos={370,75};run.screen.camera=144;
        move({240,66},40);
        CHECK(!run.carla.active());
        move({15,118},250);
        if(run.screen.camera)move({20,118},250);
        move({9,119},250);
        CHECK(run.location==Island&&!run.showHideout);
    }
    auto lostStorage=std::make_unique<Coast>();
    auto& lost=*lostStorage;
    lost.key('v');
    auto go=[&](Point point,int expected){
        lost.click(point);
        for(int i=0;i<400;++i)lost.step();
        CHECK(int(lost.location)==expected);
    };
    go({300,72},85);go({70,87},218);go({240,55},215);
    go({7,62},215);
    CHECK(!lost.forest.explored&&!lost.vendor.owns);
    go({307,50},218);go({307,50},85);
    for(auto& [key,clearing]:woods::clearings){
        const auto& room=*clearing.room;
        for(auto& a:room.objects)for(auto& b:room.objects){
            if(a.id<666||b.id<666)continue;
            Point from=nearest(room.map,a.approach).point,to=nearest(room.map,b.approach).point;
            CHECK(from==to||!route(room.map,from,to).empty());
        }
    }
    {
        using M=gym::Training::Menu;
        for(auto menu:{M::Request,M::Resolve,M::Price,M::Sword,M::Farmer,M::Skewer}){
            gym::Training prompt;
            prompt.menu=menu;
            Actor student{guybrush,{134,123},Right};
            audio::Effects audio;
            isla::ScriptRandom expected;
            Purse coins;
            prompt.advance(student);
            for(int t=0;t<30;++t){
                if(t%3==0)expected(2);
                CHECK(prompt.record.scriptRandom==expected);
                prompt.step(student,audio,coins);
            }
            prompt.select(0,coins,true,true);
            CHECK(!prompt.pages.empty()&&prompt.answerPending);
            auto chosen=prompt.record.scriptRandom;
            prompt.step(student,audio,coins);
            CHECK(prompt.record.scriptRandom==chosen);
        }
    }
    gym::Training tuition;
    Purse savings;
    savings.balance=30;
    tuition.knocked=tuition.challenged=tuition.persuaded=true;
    tuition.begin();tuition.skip(game.hero,savings);
    CHECK(tuition.options(30,false,false).front()==G::free);
    CHECK(tuition.options(30,false,false,true).back()==G::chicken);
    tuition.select(2,savings,false,false,true);
    CHECK(tuition.answerPending==G::chicken);
    tuition.skip(game.hero,savings);
    CHECK(!tuition.paid&&savings.balance==30&&tuition.options(30,false,false,true).back()==G::chicken);
    savings.balance=31;
    tuition.select(0,savings,false,false);
    auto draw=tuition.record.scriptRandom;
    const int duration=tuition.pages.current().duration+6;
    for(int t=1;t<=duration;++t){
        CHECK(!tuition.paid&&savings.balance==31);
        tuition.step(game.hero,game.effects,savings);
        if(t%3==0&&t<duration)draw(2);
        CHECK(tuition.record.scriptRandom==draw);
    }
    CHECK(tuition.paid&&!tuition.answerPending&&savings.balance==1);
    tuition.skip(game.hero,savings);
    CHECK(savings.balance==1&&tuition.options(1,false,false).front()==G::forgot);
    tuition.select(0,savings,false,false);tuition.skip(game.hero,savings);
    CHECK(tuition.menu==gym::Training::Menu::Closing);
    for(int t=0;t<gym::Training::turnSteps;++t)tuition.step(game.hero,game.effects,savings);
    CHECK(!tuition.active());
    tuition.begin();tuition.skip(game.hero,savings);
    CHECK(tuition.options(1,true,false).front()==G::inspect);
    CHECK(tuition.options(1,true,false,true).back()==G::dead);
    tuition.select(2,savings,true,false,true);
    CHECK(tuition.answerPending==G::dead);
    tuition.skip(game.hero,savings);
    CHECK(tuition.options(1,true,false,true).size()==2&&tuition.shownChicken);
    for(int attempt=0;attempt<2;++attempt){
        tuition.select(1,savings,true,false);
        CHECK(tuition.answerPending&&tuition.menu==gym::Training::Menu::Sword);
        tuition.skip(game.hero,savings);
        CHECK(tuition.refused&&tuition.paid&&savings.balance==1);
    }
    CHECK(tuition.menu==gym::Training::Menu::Closing);
    for(int t=0;t<gym::Training::turnSteps;++t)tuition.step(game.hero,game.effects,savings);
    tuition.begin();tuition.skip(game.hero,savings);
    CHECK(!tuition.refused&&tuition.options(1,true,false,true).back()==G::dead);
    store::Shop broke;
    Purse wallet;
    wallet.balance=74;
    broke.spade.held=true;
    broke.begin();broke.skip(game.hero,wallet);broke.select(0,wallet);broke.skip(game.hero,wallet);
    broke.select(0,wallet);broke.skip(game.hero,wallet);
    CHECK(broke.options(wallet).size()==2&&!broke.spade.paid);
    broke.select(0,wallet);
    CHECK(broke.spade.due()&&broke.menu==store::Shop::Menu::Restock);
    broke.skip(game.hero,wallet);
    CHECK(!broke.spade.held&&wallet.balance==74);
    wallet.balance=100;broke.blade.held=true;broke.skip(game.hero,wallet);
    broke.select(0,wallet);broke.skip(game.hero,wallet);broke.select(0,wallet);
    CHECK(wallet.balance==100&&broke.blade.due());
    broke.skip(game.hero,wallet);
    CHECK(broke.blade.paid&&wallet.balance==0&&!broke.owes());
    merchant::Seller poor;
    Purse empty;
    poor.begin();poor.skip();poor.select(3,empty);poor.skip();
    CHECK(poor.options(empty).size()==2);
    poor.select(1,empty);poor.skip();
    CHECK(!poor.owns&&!empty.balance);
}
