// SC 99 y LS 210. La partida aporta las posiciones al imprimirse cada
// página y en las pausas entre órdenes. A velocidad máxima se ven las ocho.
static void checkVillageEscape(){
    using namespace departure;
    using namespace debug;
    struct Sample {int tick,x,page;Direction face=Left;}; // 0 pausa, -1 final del diálogo.
    constexpr Sample normal[]={
        {216,356,1},{291,385,2},{375,418,0},{378,419,3},{435,441,0},{438,442,4},
        {504,468,0},{507,469,5},{600,509,0},{603,511,6},{675,559,6}};
    constexpr Sample fast[]={
        {216,356,1},{246,368,2},{276,379,0},{279,380,3},{309,392,0},{312,393,4},
        {342,405,0},{345,406,5},{375,418,0},{378,419,6},{408,431,0},{411,433,7},
        {441,443,0},{444,444,0,Front},{447,446,0,Right},{450,447,8,Right},
        {480,459,-1,Right},{675,559,-1,Right}};
    const int speed=TextSpeed::level();
    auto setSpeed=[](int level){
        while(TextSpeed::level()!=level)TextSpeed::change(TextSpeed::level()<level?1:-1);
    };
    auto play=[&](int level,const auto& samples){
        setSpeed(level);
        auto game=create(destinations[VillageStart]);
        auto& land=game->landing;
        auto& tribe=land.atlas.tribe;
        tribe.escape(game->hero,game->location);
        int tick=0;
        for(auto [when,x,page,face]:samples){
            while(tick<when){game->step();++tick;}
            CHECK(game->location==Location::Village&&game->hero.pos.x==x);
            CHECK(tribe.hostFacing(0)==Right&&tribe.hostFacing(1)==face&&tribe.hostFacing(2)==Left);
            if(page<0){CHECK(land.text.empty());continue;}
            CHECK(!land.text.empty());
            const auto& line=land.text.current();
            if(!page){CHECK(line.text.empty()&&line.pose==-1);continue;}
            CHECK(line.text==lines.at("villageEscape")[page-1]);
            CHECK(line.pose==(page==3||page==5||page>=7?4:5));
        }
        for(int i=0;i<3;++i)game->step();
        CHECK(game->location==Location::North&&game->hero.pos.x==126&&game->hero.pos.y==64);
        CHECK(land.text.empty()&&!tribe.busy());
    };
    play(6,normal);
    play(9,fast);
    setSpeed(speed);
}

// SC 93, LS 203, OC 972, SC 102 y OC 311 de los discos 7 y 8.
// Entradas reales de inventario. Los puntos de depuración preparan cada caso.
static void checkIslandGifts(){
    checkVillageEscape();
    using namespace departure;
    using namespace debug;
    auto item=[](Coast& game,Verb verb,int page,int row){
        game.cabin.page=page;
        game.actions.selected=verb;
        game.click({166,157+9*row});
    };
    auto phrase=[](Dialogue& text,const char* key,int actor){
        for(auto& page:lines.at(key)){
            CHECK(!text.empty()&&text.current().pose==actor);
            CHECK(text.current().text==page);
            text.advance();
        }
        CHECK(text.empty());
    };
    // OC 312 y SC 138. El nombre y el propietario visible cambian al terminar.
    for(auto facing:{Left,Right,Front,Back})for(bool boundary:{false,true}){
        auto game=create(destinations[CliffStart]);
        auto& land=game->landing;
        auto& nav=land.atlas.navigatorTalk;
        auto& ghost=land.atlas.ghosts;
        land.atlas.caves.equipped=false;
        nav.memory=nav.Met|nav.Asked;nav.pleas=4;
        game->hero.facing=facing;
        game->hero.pos={110,boundary?84:96};
        item(*game,Verb::Use,4,0);
        int turn=facing==Left?0:6;
        for(int i=0;i<turn+(boundary?0:60);++i){
            CHECK(ghost.busy()&&!ghost.hidesPanel(Location::Cliff));
            CHECK(!nav.worn&&land.text.empty()&&land.controlsBusy());
            if(!i){
                CHECK(saveGame(*game).empty());
                game->key('l');game->click({211,77});
                CHECK(game->actions.selected==Verb::Walk&&!land.pending&&game->hero.path.empty());
            }
            if(i==turn)game->draw();
            game->step();
        }
        CHECK(nav.worn&&!ghost.busy()&&!ghost.flash);
        CHECK(game->hero.facing==(facing==Left?Left:Right));
        CHECK(!land.text.empty()&&land.text.current().voice==Voice::Player);
        CHECK(land.text.current().text==lines.at("ghostWear").at(1));
        CHECK(!land.controlsBusy());
        game->key('l');
        CHECK(game->actions.selected==Verb::Look&&!land.text.empty());
        land.text.advance();
        CHECK(!land.controlsBusy());
        item(*game,Verb::Use,4,0);
        CHECK(!nav.worn&&!ghost.busy()&&land.text.empty());
        ghost.board(game->hero,game->location);
        nav.worn=true;
        for(int i=0;i<183;++i){
            CHECK(ghost.busy()&&ghost.hidesPanel(Location::GhostDeck));
            CHECK(nav.worn&&land.text.empty()&&land.controlsBusy());
            if(i==114||i==120||i==180){
                CHECK(ghost.phase==(i==180?GhostVisit::Reveal:GhostVisit::Wear));
                CHECK(game->hero.facing==Right&&ghost.clock==(i==114?-6:0));
                game->draw();
            }
            game->step();
        }
        CHECK(nav.worn&&!ghost.busy()&&land.text.empty()&&!land.controlsBusy());
    }
    struct Offer{int page,row,id;const char* answer;};
    for(auto offer:{
            Offer{1,4,497,"hermanGiftMoney"},Offer{2,3,292,"hermanGiftNotes"},
            Offer{2,2,253,"hermanGiftOars"},Offer{6,0,843,"hermanGiftScope"},
            Offer{6,0,843,"hermanGiftOther"},Offer{1,0,859,"hermanGiftOther"}}){
        auto game=create(destinations[HermanStart]);
        auto& land=game->landing;
        auto& atlas=land.atlas;
        atlas.notes=1;game->purse.balance=5;land.gap.oars=true;
        atlas.optic=std::string_view(offer.answer)=="hermanGiftScope"?Atlas::Spyglass:Atlas::Lens;
        auto optic=atlas.optic;
        game->draw();
        item(*game,Verb::Give,offer.page,offer.row);
        CHECK(land.selectedItem==offer.id);
        game->click({521-game->screen.camera,115});
        for(int i=0;i<100&&!land.giftTicks;++i)game->step();
        CHECK(land.giftTicks==12&&land.text.empty()&&saveGame(*game).empty());
        game->key('u');game->click({111,47});
        CHECK(game->actions.selected==Verb::Walk&&!land.pending);
        for(int i=0;i<12;++i){
            CHECK(land.text.empty()&&(game->hero.pose==10)==(i>=6));
            game->step();
        }
        game->draw();
        phrase(land.text,offer.answer,7);
        CHECK(!land.busy()&&atlas.tribe.picker&&!atlas.tribe.key);
        CHECK(atlas.notes==1&&game->purse.balance==5&&land.gap.oars&&atlas.optic==optic);
    }
    {
        // Playa norte. La prueba se repite por ambos lados mientras SC 95 espera.
        for(int from:{213,278,296}){
            auto game=create(destinations[FortStart]);
            auto& land=game->landing;
            auto& visitor=land.atlas.visitor;
            game->location=Location::NorthBeach;
            game->screen.camera=0;
            game->hero.pos={from,from==278?115:from==213?117:123};
            land.atlas.dock=Location::NorthBeach;
            land.atlas.tribe.picker=true;
            visitor.phase=HermanVisit::Remain;visitor.delay=420;visitor.pos={248,115};
            game->islandList=false;
            item(*game,Verb::Give,3,1);
            game->click({248,100});
            CHECK(land.pending==7&&!land.giftTicks);
            std::vector<Point> steps;
            auto start=game->hero.pos;
            for(int i=0;i<120&&!land.giftTicks;++i){
                game->step();
                if(game->hero.pos!=(steps.empty()?start:steps.back()))steps.push_back(game->hero.pos);
            }
            if(from==296)CHECK((steps==std::vector<Point>{{293,121},{290,119},{287,117},{284,115}}));
            else CHECK(steps.size()==1);
            CHECK((game->hero.pos==Point{from<248?212:284,115}));
            CHECK(land.giftTicks==12&&land.atlas.tribe.picker);
            for(int i=0;i<12;++i)game->step();
            CHECK(!land.atlas.tribe.picker&&!land.atlas.tribe.key&&land.waitingForKey);
            for(int i=0;i<3;++i){
                CHECK(!land.text.empty()&&land.text.current().text==lines.at("villageExchange")[i]);
                land.text.advance();
            }
            game->step();
            for(int i=0;i<6;++i){
                CHECK(game->hero.pose==10&&!land.atlas.tribe.key);
                game->step();
            }
            CHECK(land.atlas.tribe.key&&!land.atlas.tribe.picker);
            CHECK(land.text.remainingPages()==2&&land.text.current().text==lines.at("villageExchange")[3]);
            land.text.clear();game->step();
            CHECK(visitor.phase==HermanVisit::Leaving);
        }
    }
    {
        // OC 312 toma la orden antes de SC 93. SC 93 sí consume el paquete
        // de mentas, a diferencia de LS 203 cuando se ofrece una a Otis.
        for(int id:{312,409,497,846}){
            auto game=create(destinations[FortStart]);
            auto& land=game->landing;
            auto& visitor=land.atlas.visitor;
            game->location=Location::NorthBeach;
            game->screen.camera=0;
            game->hero.pos={278,115};
            land.atlas.dock=Location::NorthBeach;
            land.atlas.tribe.guide=true;land.atlas.cannonball=true;
            game->shop.mintBought=true;game->purse.balance=172;
            visitor.phase=HermanVisit::Remain;visitor.delay=420;visitor.pos={248,115};
            game->islandList=false;
            if(id==312)item(*game,Verb::Give,4,0);
            if(id==409)item(*game,Verb::Give,8,1);
            if(id==497)item(*game,Verb::Give,1,4);
            if(id==846)item(*game,Verb::Give,6,2);
            game->click({248,100});
            CHECK(land.pending==7);
            bool gesture=false;
            for(int i=0;i<120&&land.text.empty();++i){
                game->step();
                gesture|=land.giftTicks>0;
            }
            CHECK(gesture==(id!=312)&&land.mintsGiven==(id==409));
            CHECK((game->hero.pos==Point{284,115})&&game->purse.balance==172);
            phrase(land.text,id==312?"neck017A":id==409?"hermanMints":id==497?"hermanGiftMoney":"hermanGiftOther",id==312?0:7);
        }
    }
    {
        // Playa oeste, SC 94. Un clic sobre Herman cuando ya se marcha
        // conserva Dar y el objeto, incluso al terminar el recorrido.
        auto game=create(destinations[FortStart]);
        auto& land=game->landing;
        auto& visitor=land.atlas.visitor;
        game->location=Location::WestBeach;
        game->hero.pos={273,120};game->screen.camera=0;
        land.atlas.dock=Location::WestBeach;
        land.banana=true;land.visit.extra=2;
        visitor.pos={243,120};visitor.beachSeen=true;
        visitor.depart(game->location,&Atlas::mask(game->location,Atlas::Foot));
        for(int i=0;i<3;++i)game->step();
        game->islandList=true;
        auto select=[&](int id){
            for(int n=0;n<40;++n){
                auto slots=game->inventorySlots();
                for(int i=0;i<int(slots.size());++i)if(slots[i].id==id){
                    game->key('g');game->key(char('1'+i));
                    CHECK(game->actions.selected==Verb::Give&&land.selectedItem==id);
                    return;
                }
                game->key('a');
            }
            CHECK(false);
        };
        select(273);
        game->click({243,99});
        for(int i=0;i<143;++i)game->step();
        CHECK(visitor.phase==HermanVisit::Waiting&&land.selectedItem==273);
        CHECK((game->hero.pos==Point{273,120})&&land.heldFruit()==7&&!land.giftTicks);
        game->key('w');select(274);
        game->click({195,120});
        CHECK(game->actions.selected==Verb::Give&&land.selectedItem==274&&!land.pending);
    }
    {
        auto game=create(destinations[FortStart]);
        auto& visitor=game->landing.atlas.visitor;
        visitor.phase=HermanVisit::Remain;visitor.delay=99;visitor.pos={179,129};
        game->draw();item(*game,Verb::Give,1,0);
        game->click({179,111});
        CHECK(visitor.phase==HermanVisit::GiftReply);
        for(int i=0;i<12;++i)game->step();
        game->draw();
        phrase(game->landing.text,"hermanGiftOther",7);
        game->step();
        CHECK(visitor.phase==HermanVisit::Remain);
    }
    for(bool opened:{false,true}){
        auto game=create(destinations[GuideStart]);
        auto& atlas=game->landing.atlas;
        auto& tribe=atlas.tribe;
        atlas.gate.opened=atlas.gate.mushrooms=tribe.visitedHall=opened;
        CHECK(tribe.key&&!tribe.keyReturned);
        game->draw();item(*game,Verb::Give,3,3);
        CHECK(game->landing.selectedItem==277);
        game->click({355-game->screen.camera,116});
        for(int i=0;i<160&&tribe.phase!=VillageVisit::ShowingGift;++i)game->step();
        CHECK(tribe.phase==VillageVisit::ShowingGift);
        for(int i=0;i<12;++i){
            CHECK(tribe.key&&!tribe.keyReturned&&game->landing.text.empty());
            CHECK((game->hero.pose==10)==(i<6));
            if(i>=6)CHECK(tribe.gesturing==-1);
            game->step();
        }
        CHECK(tribe.key!=opened&&tribe.keyReturned==opened&&!tribe.guide);
        phrase(game->landing.text,opened?"villageTakeKey":"villageKeepKey",5);
        game->step();
        auto state=saveGame(*game);
        CHECK(!state.empty()&&(state.find(" KEYGIFT ")!=std::string::npos)==opened);
        auto copy=loadGame(state);
        CHECK(copy&&saveGame(*copy)==state);
        auto& restored=copy->landing.atlas.tribe;
        CHECK(restored.key!=opened&&restored.keyReturned==opened);
        if(opened){
            auto missing=state;
            missing.erase(missing.find(" KEYGIFT "),8);
            CHECK(!loadGame(missing));
            for(auto& obj:hut::scene.objects)if(obj.id==321){
                auto* hit=restored.hit(Location::Hut,obj.origin);
                CHECK(!hit||hit->id!=321);
            }
            copy->draw();item(*copy,Verb::Give,1,1);
            copy->click({355-copy->screen.camera,116});
            for(int i=0;i<3000&&!restored.guide;++i)copy->step();
            CHECK(restored.guide&&!restored.key&&restored.keyReturned);
            CHECK(loadGame(saveGame(*copy)));
        }else{
            state.insert(state.find(" MAZE ")," KEYGIFT");
            CHECK(!loadGame(state));
        }
    }
    {
        auto game=create(destinations[OfferingStart]);
        auto& t=game->landing.atlas.tribe;
        game->hero.path.clear();t.begin(VillageVisit::WaitGift);
        game->draw();
        game->click({450-game->screen.camera,100});
        phrase(game->landing.text,"villageBlock",5);
        CHECK(t.offering()&&t.warned);
        game->click({2,110});
        CHECK(game->landing.text.empty());
        // LS 206 no envía la ofrenda hasta indicar al destinatario.
        t.idol=true;
        game->cabin.page=3;
        game->click({165,174});
        CHECK(t.offering()&&t.idol&&!game->landing.selectedItem);
        game->key('g');
        game->click({165,174});
        CHECK(t.offering()&&t.idol&&game->landing.selectedItem==738);
        game->click({2,110});
        CHECK(t.offering()&&game->landing.selectedItem==738);
        game->click({445-game->screen.camera,116});
        CHECK(t.accepted&&!t.idol&&!game->landing.selectedItem);
    }
    // LS 202, 207 y 208. Opción 4, vuelta al menú, entrada y salida
    // del mono de tres cabezas con la siguiente ofrenda.
    {
        auto game=create(destinations[OfferingStart]);
        auto& t=game->landing.atlas.tribe;
        game->hero.path.clear();game->hero.pos={405,138};game->hero.facing=Right;
        t.begin(VillageVisit::Choose);
        game->key('4');
        CHECK(t.phase==VillageVisit::Trick);
        std::vector<int> X;
        for(int i=0;i<1400&&t.phase==VillageVisit::Trick;++i){
            game->step();
            int x=game->hero.pos.x;
            if(X.empty()||x!=X.back())X.push_back(x);
        }
        CHECK((X==std::vector<int>{405,397,389,381,373,365,372,380,388,396,404,405}));
        CHECK(t.choosing()&&!t.offering()&&t.visitorTime==0&&t.options().size()==4);
        for(int i=0;i<=294;++i){
            auto actor=t.visitor();
            CHECK(bool(actor)==(i>=63));
            if(i==63)CHECK((actor->pos==Point{582,137}&&actor->facing==Left));
            if(i>=81){
                CHECK((actor->pos==Point{540,143}&&actor->path.empty()));
                CHECK(actor->pose==(i>=207&&i<294?6:3));
            }
            if(i==70||i==217)game->draw();
            game->step();
        }
        CHECK(t.gestureWait>=isla::ScriptClock::delay(200)&&t.gestureWait<=isla::ScriptClock::delay(400));
        game->key('1');
        bool first=false;
        for(int i=0;i<2000&&!t.offering();++i){
            const auto& text=game->landing.text;
            if(!text.empty()&&text.current().text==lines.at("villageReply06B2").front())first=true;
            game->step();
        }
        CHECK(first&&t.offering()&&t.questionTicks>0&&game->landing.text.empty());
        game->draw();
        game->cabin.page=3;
        game->key('g');game->click({165,174});
        CHECK(t.questionTicks&&game->landing.selectedItem==738);
        game->click({445-game->screen.camera,116});
        CHECK(t.phase==VillageVisit::PassIdol&&t.accepted&&!t.idol);
        for(int i=0;i<30;++i)game->step();
        CHECK(t.phase==VillageVisit::Thanks&&!t.questionTicks);
        CHECK((t.visitor()&&t.visitor()->pos==Point{547,142}));
        for(int i=0;i<27;++i)game->step();
        CHECK(!t.visitorActive()&&!t.visitor());
    }
    for(int count=1;count<=6;++count){
        auto game=create(destinations[CaughtStart]);
        auto& t=game->landing.atlas.tribe;
        t.encounters=count;t.west=false;t.begin(VillageVisit::March);
        game->hero.path.clear();game->hero.pos=village::approach303;
        for(int i=0;i<160&&t.phase!=VillageVisit::EnterHut;++i)game->step();
        CHECK(t.phase==VillageVisit::EnterHut&&saveGame(*game).empty());
        auto landing=game->hero.pos;
        for(int i=0;i<6;++i){game->draw();CHECK(game->hero.pos==landing);game->step();}
        for(int i=0;i<160&&t.phase!=VillageVisit::LockDoor;++i)game->step();
        CHECK(t.phase==VillageVisit::LockDoor&&saveGame(*game).empty());
        for(int i=0;i<15;++i){game->draw();CHECK(game->landing.text.empty());game->step();}
        if(count<=4){
            for(int i=0;i<21;++i){CHECK(game->landing.text.empty());game->step();}
            game->draw();
            CHECK(game->screen.camera==0);
            phrase(game->landing.text,"villageLocked",5);
            for(int i=0;i<60;++i){CHECK(t.busy());game->step();}
        }
        CHECK(game->landing.text.empty()&&game->location==Location::Hut&&!t.busy());
    }
    {
        auto game=create(destinations[CliffStart]);
        auto& land=game->landing;
        auto& caves=land.atlas.caves;
        auto& nav=land.atlas.navigatorTalk;
        auto head=[&](Verb verb){item(*game,verb,3,4);};
        head(Verb::Open);phrase(land.text,"navigatorOpen",0);
        CHECK(caves.equipped&&!caves.handlingGuide());
        for(auto verb:{Verb::Pull,Verb::Push}){
            head(verb);phrase(land.text,"navigatorPush",0);
            CHECK(caves.equipped);
        }
        head(Verb::Close);
        for(int i=0;i<35;++i)game->step();
        CHECK(!caves.equipped&&!caves.handlingGuide());
        head(Verb::Close);
        CHECK(!caves.equipped&&land.text.empty()&&!caves.handlingGuide());
        nav.memory=nav.Met|nav.Asked;nav.pleas=4;nav.worn=true;
        // SC 107, 006F–00AE. Primero termina el giro 245 y después se imprime el aviso.
        const int wait=game->hero.facing==Left?0:game->hero.facing==Right?3:6;
        head(Verb::Use);
        CHECK(caves.turnTicks==wait);
        for(int i=0;i<wait;++i){
            CHECK(land.text.empty()&&caves.collarWarning&&!caves.equipped);
            game->step();
        }
        CHECK(!nav.worn&&nav.collarExplained&&caves.collarWarning&&!caves.equipped&&saveGame(*game).empty());
        phrase(land.text,"navigatorCollar",0);
        game->step();
        CHECK(caves.equipped&&caves.searchPose()==10);
        for(int i=0;i<12;++i)game->step();
        CHECK(caves.equipped&&!caves.handlingGuide());
        auto state=saveGame(*game);
        CHECK(state.find(" RETURNEDCOLLAR ")!=std::string::npos);
        auto restored=loadGame(state);
        CHECK(restored&&saveGame(*restored)==state);
        auto& atlas=restored->landing.atlas;
        atlas.caves.putAway();atlas.navigatorTalk.worn=true;
        item(*restored,Verb::Open,3,4);
        CHECK(restored->landing.text.empty()&&atlas.caves.handlingGuide()&&!atlas.navigatorTalk.worn);
        for(int i=0;i<35;++i){
            restored->step();
            CHECK(restored->landing.text.empty());
        }
        CHECK(atlas.caves.equipped&&!atlas.caves.handlingGuide());
        state.erase(state.find(" RETURNEDCOLLAR "),15);
        auto legacy=loadGame(state);
        CHECK(legacy&&!legacy->landing.atlas.navigatorTalk.collarExplained);
    }
    // Antes, la ruta por defecto iniciaba la preparación de la cabeza en
    // la grieta. El contador de la mano nunca se actualiza con el traje 79.
    for(auto verb:{Verb::Walk,Verb::Take,Verb::Give,Verb::TurnOn,Verb::TurnOff}){
        auto game=create(destinations[CrackStart]);
        auto& land=game->landing;
        land.atlas.tribe.guide=true;
        item(*game,verb,3,4);
        CHECK(!land.atlas.caves.handlingGuide()&&!land.atlas.caves.equipped);
        if(verb==Verb::Give)CHECK(land.selectedItem==311&&land.text.empty());
        else if(verb==Verb::Walk)CHECK(land.text.empty());
        else{
            CHECK(!land.text.empty());
            CHECK(land.text.current().text==replies::lines.at(verb==Verb::Take?"take":"other").front());
            land.text.advance();
        }
        game->key('u');
        CHECK(!land.busy()&&game->actions.selected==Verb::Use&&!land.selectedItem);
    }
    for(auto scene:{CrackStart,GhostStart,BunksStart,HullStart,CaptainStart}){
        auto game=create(destinations[scene]);
        auto& atlas=game->landing.atlas;
        atlas.tribe.guide=true;
        auto worn=atlas.navigatorTalk.worn;
        for(auto verb:{Verb::Use,Verb::Open}){
            item(*game,verb,3,4);
            phrase(game->landing.text,"navigatorUnavailable",0);
            CHECK(!atlas.caves.handlingGuide()&&atlas.navigatorTalk.worn==worn);
        }
    }
    for(auto scene:{EarStart,GateStart}){
        auto game=create(destinations[scene]);
        game->landing.atlas.tribe.guide=true;
        item(*game,Verb::Use,3,4);
        CHECK(!game->landing.selectedItem&&game->landing.atlas.caves.handlingGuide());
    }
    {
        auto game=create(destinations[JungleStart]);
        auto& land=game->landing;
        land.atlas.enter(game->hero,game->location,Location::Fort,Atlas::Foot,{225,127},land.visit);
        game->key('u');CHECK(game->actions.selected==Verb::Walk);
        for(int i=0;i<3;++i){CHECK(land.text.empty()&&land.busy());game->step();}
        phrase(land.text,"fortPath",0);
        auto state=saveGame(*game);
        CHECK(state.find(" FORTSEEN ")!=std::string::npos);
        for(bool old:{false,true}){
            if(old)state.erase(state.find(" FORTSEEN "),9);
            auto copy=loadGame(state);
            CHECK(copy);
            auto& again=copy->landing;
            again.atlas.enter(copy->hero,copy->location,Location::Jungle,Atlas::Foot,{119,59},again.visit);
            again.atlas.enter(copy->hero,copy->location,Location::Fort,Atlas::Foot,{225,127},again.visit);
            for(int i=0;i<6;++i)copy->step();
            CHECK(again.text.empty()&&!again.atlas.fortHint);
        }
    }
}
