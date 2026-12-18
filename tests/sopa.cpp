#include "game/debug.hpp"
#include <iostream>
using namespace lookout;
using namespace lookout::departure;
#define CHECK(test) do{if(!(test)){std::cerr<<__LINE__<<" "<<#test<<"\n";return 1;}}while(false)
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
    CHECK(!g.cargoList);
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
    CHECK(!g.cargoList);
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
    CHECK(!copy->cargoList);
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
    for(int t=0;t<20;++t)g.step();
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
int main(){
    if(checkCargo()||checkCargoSave()||checkLandedBag()||checkHermanMints()||checkPotPetal())return 1;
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
        for(auto bad:{"","0000000000000","1000000000000","0006000000000",
                      "0010000000000","0000100000000","010000000000x","01000000000000"})
            CHECK(!ship.decode(legacy+"1@"+bad,true));
    }
    for(bool first:{true,true,true,false,false,false,true,true,true,false,false,false}){
        stock.stepGalley();
        CHECK(stock.firstGalleyFrame()==first);
    }
    {
        isla::Screen surface{departure::galley::palette,departure::galley::foreground,font};
        isla::Actor hero{guybrush,{197,136},isla::Front};
        PassageScene scene;
        scene.start(hero);
        constexpr int fills[]={2,10,15,2},zeros[]={0,2,10,0};
        for(int frame=0;frame<4;++frame){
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
        auto normal=surface.pixels;
        scene.reduceFlashes=true;
        scene.draw(surface,hero,stock);
        CHECK(surface.pixels==normal);
        scene.start(hero);
        scene.reduceFlashes=false;
        scene.advance(true,stock);
        CHECK(stock.galleyTick==0);
        scene.draw(surface,hero,stock);
        CHECK(scene.stage==PassageScene::Sleeping&&surface.palette==departure::galley::palette);
        stock.galleyTick=3;
        scene.enter(PassageScene::Sea);
        for(int i=0;i<30;++i){
            CHECK(scene.text.empty());
            scene.draw(surface,hero,stock);
            for(int y=62;y<68;++y)for(int x=164;x<174;++x)
                CHECK(surface.pixels[y*320+x]==sea::scene.colors[sea::scene.background.pixels[y*320+x]]);
            scene.step(hero,surface,stock);
        }
        CHECK(!scene.text.empty()&&scene.text.current().text==departure::lines.at("faint").front());
        scene.draw(surface,hero,stock);
        CHECK(std::count(surface.pixels.begin()+320*20,surface.pixels.begin()+320*35,sea::scene.colors[14])>60);
        while(!scene.text.empty())scene.advance(false,stock);
        scene.step(hero,surface,stock);
        CHECK(scene.stage==PassageScene::Days);
        for(int i=0;i<15;++i){CHECK(scene.text.empty());scene.step(hero,surface,stock);}
        for(int i=0;i<119;++i){
            CHECK(!scene.text.empty()&&scene.text.current().duration==120-i);
            scene.advance(false,stock);scene.step(hero,surface,stock);
        }
        scene.step(hero,surface,stock);
        CHECK(scene.stage==PassageScene::Sleeping&&stock.galleyTick==0);
        CHECK(!scene.hidesVerbs()&&!scene.waking());
        isla::ScriptRandom expected;
        int next=15;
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
            next=scene.tick+60+8*expected(16);
            CHECK(scene.nextSound==next&&scene.random==expected);
        }
        scene.advance(false,stock);
        CHECK(scene.waking()&&!scene.hidesVerbs());
        for(int t=1;t<=46;++t){
            scene.step(hero,surface,stock);
            CHECK(scene.text.empty()==(t<46));
            CHECK(scene.random==expected);
        }
        CHECK(scene.stage==PassageScene::Awake);
        scene.advance(false,stock);scene.step(hero,surface,stock);
        CHECK(!scene.busy());
        scene.sight(hero);surface.camera=0;
        CHECK(scene.hidesVerbs()&&hero.path.empty());
        for(int t=1;t<=3;++t){
            scene.step(hero,surface,stock);
            CHECK(surface.camera==(t==3?4:0));
        }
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
    for(unsigned code=0;code<131072;++code){
        Stew value;
        auto accepts=[&](Location room){return value.restore(code,room,stock,true,true,true);};
        const bool finished=(code&255)==255;
        const bool sighted=code&512;
        const bool valid=(!(code&(255|2048|4096|0x1e000))||(code&1024))&&(!sighted||finished);
        CHECK(accepts(Location::Galley)==valid);
        CHECK(accepts(Location::Deck)==(valid&&(!finished||sighted)));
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
        CHECK(!restored.restore(extras.encode(),Location::Galley,lost,true,true,true));
    }
    CHECK(std::string_view(extras.mix(95,true))=="fibre");
    CHECK(std::string_view(extras.mix(951,true))=="hot");
    CHECK(std::string_view(extras.mix(449,true))=="keepMap"&&extras.keptMap);
    CHECK(!extras.restore(131072,Location::Galley,stock,true,true,true));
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
    std::cout<<count<<" órdenes y 131072 estados en tres salas verificados\n";
}
