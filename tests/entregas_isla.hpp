// SC 93, LS 203, OC 972, SC 102 y OC 311 de los discos 7 y 8.
// Entradas reales de inventario. Los puntos de depuración preparan cada caso.
static void checkIslandGifts(){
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
        phrase(game->landing.text,"villageWaiting",0);
        CHECK(t.offering()&&!t.warned);
        game->click({2,110});
        phrase(game->landing.text,"villageBlock",5);
        CHECK(t.warned);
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
