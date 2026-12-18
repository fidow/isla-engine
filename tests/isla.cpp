#include "game/partida.hpp"
#include "game/debug.hpp"
#include "game/cinematics/buitres.hpp"
#include "game/cinematics/prologo.hpp"
#include "game/cinematics/sala90.hpp"
#include <iostream>
#include <sstream>
#include <cstdlib>
using namespace lookout;
#define CHECK(x) do { if(!(x)){std::cerr<<"Error linea "<<__LINE__<<" "<<#x<<"\n";std::exit(1);} } while(0)

static void walk(Coast& game,Point target,Location expected,int steps=560){
    game.click(target);
    for(int tick=0;tick<steps;++tick){
        game.step();
        if(tick%8==0)game.draw();
    }
    game.draw();
    std::cout<<"room "<<int(game.location)<<" at "<<game.hero.pos.x<<","<<game.hero.pos.y<<" camera "<<game.screen.camera<<"\n";
    CHECK(game.location==expected);
    CHECK(game.hero.path.empty());
    CHECK(!game.pending);
    CHECK(!game.missingRoom);
}
static void checkSave(Coast& game){
    auto encoded=saveGame(game);
    CHECK(!encoded.empty());
    auto restored=loadGame(encoded);
    CHECK(restored&&saveGame(*restored)==encoded);
    restored->draw();
}
static void checkClearingFlags(Coast& game){
    auto saved=saveGame(game);
    auto flags=saved.find(" @FLAGS "),camera=saved.find(" @CLEARING ");
    CHECK(flags<camera&&camera!=std::string::npos);
    auto replace=[&](const std::string& value){
        return loadGame(saved.substr(0,flags)+value+saved.substr(camera));
    };
    auto legacy=replace("");
    CHECK(legacy&&legacy->flags==clearing::Flags{}&&legacy->screen.camera==game.screen.camera);
    CHECK(saveGame(*legacy).find(" @FLAGS ")==std::string::npos);
    // Las dos primeras esperas son de seis y doce pasos, incluido el ciclo inicial.
    for(int t=0;t<3;++t)legacy->step();
    CHECK(saveGame(*legacy).find(" @FLAGS 0 3 0 9 3728078728 2663895483 ")!=std::string::npos);
    for(int t=0;t<6;++t)legacy->step();
    CHECK(saveGame(*legacy).find(" @FLAGS 1 9 0 3 905414852 4197935314 ")!=std::string::npos);
    CHECK(replace(" @FLAGS 3 6 0 1 4294967295 1"));
    for(auto fields:{"-1 1 0 1 1 1","4 1 0 1 1 1","0 1 4 1 1 1","0 0 0 1 1 1",
                     "0 1 0 13 1 1","0 1 0 1 0 1","0 1 0 1 1 0","0 1 0 1 1 4294967296",
                     "0 1 0 1 -1 1","0 1 0 1 1"})
        CHECK(!replace(std::string(" @FLAGS ")+fields));
    auto copy=loadGame(saved);
    CHECK(copy&&copy->flags==game.flags);
    constexpr isla::Bitmap top[]={clearing::flag624,clearing::flag625,clearing::flag626,clearing::flag625};
    constexpr isla::Bitmap side[]={clearing::flag627,clearing::flag628,clearing::flag629,clearing::flag628};
    int seenTop=0,seenSide=0;
    for(int tick=0;tick<150;++tick){
        auto record=saveGame(game);
        auto marker=record.find(" @FLAGS ");
        CHECK(marker!=record.npos);
        std::istringstream input(record.substr(marker+8));
        int high,low,waitHigh,waitLow;
        CHECK(input>>high>>waitHigh>>low>>waitLow);
        CHECK(high>=0&&high<4&&low>=0&&low<4);
        CHECK(waitHigh>=1&&waitHigh<=12&&waitLow>=1&&waitLow<=12);
        if(tick==5||tick==32||tick==74||tick==149){
            copy=loadGame(record);
            CHECK(copy&&saveGame(*copy)==record);
        }
        CHECK(copy->screen.camera==game.screen.camera&&copy->flags==game.flags);
        game.draw();copy->draw();
        auto pixels=[&](isla::Bitmap image,int x,int y){
            for(int j=0;j<image.height;++j)for(int i=0;i<image.width;++i){
                int col=x+i-game.screen.camera;
                if(col<0||col>=320)continue;
                auto at=320*(y+j)+col;
                auto color=game.screen.palette[image.pixels[j*image.width+i]];
                CHECK(game.screen.pixels[at]==color&&copy->screen.pixels[at]==color);
            }
        };
        pixels(top[high],72,0);
        pixels(side[low],136,16);
        if(!game.screen.camera){seenTop|=1<<high;seenSide|=1<<low;}
        game.step();copy->step();
    }
    CHECK(seenTop==15&&seenSide==15&&game.screen.camera==0);
}
static void checkCrackEntrance(){
    auto visit=debug::create(debug::destinations[debug::JungleStart]);
    CHECK(visit&&visit->location==Location::Jungle);
    auto travel=[&](Point point,Location dest){
        visit->draw();
        visit->click(point);
        for(int i=0;i<180&&visit->location!=dest;++i)visit->step();
        CHECK(visit->location==dest&&visit->landing.text.empty());
    };
    auto enter=[&]{travel({148,100},Location::Crack);};
    auto leave=[&]{travel({16,137},Location::Jungle);};
    // EN 18 solo consulta el bit 562 en modo 4. La entrada VGA no lo consume.
    CHECK(!visit->landing.gap.mode4&&!visit->landing.gap.visited);
    enter();
    for(int i=0;i<30;++i){
        visit->step();
        CHECK(visit->landing.text.empty()&&!visit->landing.gap.visited);
    }
    leave();
    debug::grant(*visit,6);
    CHECK(visit->landing.gap.mode4);
    auto before=saveGame(*visit);
    CHECK(before.find(" 2 ATLAS ")!=std::string::npos);
    visit=loadGame(before);
    CHECK(visit&&visit->landing.gap.mode4&&!visit->landing.gap.visited);
    enter();
    visit->step();
    auto& lines=departure::lines.at("crackFirst");
    CHECK(lines.size()==1&&visit->landing.gap.visited);
    CHECK(visit->landing.text.remainingPages()==1);
    CHECK(visit->landing.text.current().text==lines.front());
    CHECK(visit->landing.text.current().voice==Voice::Player);
    visit->click({12,12});
    for(int i=0;i<30;++i){
        visit->step();
        CHECK(visit->landing.text.empty());
    }
    leave();
    auto seen=saveGame(*visit);
    auto at=seen.find(" 3 ATLAS ");
    CHECK(at!=std::string::npos&&seen.find(" GAP ")<at);
    visit=loadGame(seen);
    CHECK(visit&&visit->landing.gap.visited&&visit->landing.gap.mode4);
    enter();
    for(int i=0;i<30;++i){
        visit->step();
        CHECK(visit->landing.text.empty());
    }
    auto restore=[&](const std::string& value){
        auto data=seen;
        data.replace(at,2,value);
        return loadGame(data);
    };
    auto legacy=restore("");
    CHECK(legacy&&!legacy->landing.gap.mode4&&!legacy->landing.gap.visited);
    for(int flags=0;flags<4;++flags){
        auto copy=restore(" "+std::to_string(flags));
        CHECK(copy&&copy->landing.gap.visited==bool(flags&1)&&copy->landing.gap.mode4==bool(flags&2));
    }
    for(auto invalid:{" -1"," 4"," 99"," x"," 1 1"})CHECK(!restore(invalid));
}
static void checkIslandList(){
    auto visit=debug::create(debug::destinations[debug::AloneStart]);
    CHECK(visit&&visit->landing.heldFruit()==31&&!visit->islandList);
    auto& g=*visit;
    g.key('q');
    CHECK(g.islandList&&!g.islandScroll);
    auto first=g.inventorySlots();
    CHECK(first.size()==6);
    for(int i=0;i<6;++i){
        CHECK(first[i].origin.x==176&&first[i].origin.y==152+8*i);
        if(i<5)CHECK(first[i].id==departure::GroveVisit::bananas[i]);
    }
    g.key('a');
    auto shifted=g.inventorySlots();
    CHECK(g.islandScroll==1&&shifted.size()==6);
    for(int i=0;i<5;++i)CHECK(shifted[i].id==first[i+1].id);
    auto saved=saveGame(g);
    CHECK(saved.find(" @ISLANDLIST 1")!=std::string::npos);
    auto copy=loadGame(saved);
    CHECK(copy&&copy->islandList&&copy->islandScroll==1);
    auto restored=copy->inventorySlots();
    CHECK(restored.size()==6);
    for(int i=0;i<6;++i)CHECK(restored[i].id==shifted[i].id);
    copy->key('q');
    CHECK(copy->islandScroll==0&&copy->inventorySlots().front().id==273);
    copy->click({20,193});
    CHECK(!copy->islandList);
    auto paged=saveGame(*copy);
    CHECK(!paged.empty()&&paged.find(" @ISLANDLIST ")==std::string::npos);
    copy->click({20,193});
    CHECK(copy->islandList);
    // OC 163. Encender la presa con la brújula aunque la roca ya no se vea.
    auto river=debug::create(debug::destinations[debug::RiverStart]);
    CHECK(river&&river->yard.compass);
    auto& atlas=river->landing.atlas;
    atlas.notes|=16;
    atlas.visitor.fortReady=atlas.powder=true;
    river->key('q');
    auto locate=[&](int id,char direction){
        for(int i=0;i<48;++i){
            for(auto& row:river->inventorySlots())if(row.id==id)return row.origin;
            auto before=river->islandScroll;
            river->key(direction);
            if(before==river->islandScroll)break;
        }
        return Point{};
    };
    auto powder=locate(845,'a');
    CHECK(powder.x==176&&river->islandScroll>0);
    checkSave(*river);
    river->draw();
    river->key('u');
    river->click(powder);
    CHECK(river->landing.selectedItem==845);
    river->click({200-river->screen.camera,114});
    for(int i=0;i<180&&!atlas.water.primed;++i)river->step();
    CHECK(atlas.water.primed&&!atlas.powder&&river->islandList);
    auto rock=locate(163,'q');
    CHECK(rock.x==176);
    river->key('u');
    river->click(rock);
    CHECK(river->landing.selectedItem==163);
    auto offset=river->islandScroll;
    auto compass=locate(800,'q');
    CHECK(compass.x==176&&river->islandScroll<offset&&river->landing.selectedItem==163);
    for(auto& row:river->inventorySlots())CHECK(row.id!=163);
    river->click(compass);
    CHECK(atlas.water.busy());
    for(int i=0;i<300&&atlas.water.busy();++i)river->step();
    CHECK(!atlas.water.busy()&&atlas.water.flowing&&!atlas.water.primed&&river->location==Location::Center);
}
static void checkIslandOrder(){
    auto visit=debug::create(debug::destinations[debug::FortStart]);
    CHECK(visit&&visit->location==Location::Fort);
    auto& g=*visit;
    auto act=[&](Point where,Location destination){
        g.draw();
        g.click(where);
        for(int i=0;i<800;++i){
            g.step();
            if(!g.landing.busy()&&g.hero.path.empty()&&!g.landing.pending)break;
        }
        CHECK(g.location==destination&&!g.landing.busy()&&g.hero.path.empty());
    };
    g.key('q');
    CHECK(g.islandList&&!g.islandScroll);
    g.key('s');
    act({202,109},Location::Fort);
    CHECK(g.landing.atlas.spilled());
    // OC 846 primero, y OC 848 entrega después el objeto 845.
    g.key('p');
    act({196,132},Location::Fort);
    auto rows=g.inventorySlots();
    CHECK(g.landing.atlas.cannonball&&rows.size()==6&&rows[5].id==846);
    auto firstOffset=g.islandScroll;
    g.key('p');
    act({182,123},Location::Fort);
    auto ordered=[](Coast& scene){
        auto items=scene.inventorySlots();
        return items.size()==6&&items[4].id==846&&items[5].id==845;
    };
    CHECK(g.landing.atlas.powder&&g.islandScroll==firstOffset+1&&ordered(g));
    auto saved=saveGame(g);
    const std::string order=" @ISLANDORDER 2 846 845";
    CHECK(saved.find(" @ISLANDLIST "+std::to_string(g.islandScroll)+order+" MONO ")!=std::string::npos);
    auto copy=loadGame(saved);
    CHECK(copy&&copy->islandList&&copy->islandScroll==g.islandScroll&&ordered(*copy));
    copy->click({20,193});
    auto paged=saveGame(*copy);
    CHECK(paged.find(" @ISLANDLIST ")==std::string::npos&&paged.find(order+" MONO ")!=std::string::npos);
    copy=loadGame(paged);
    CHECK(copy&&!copy->islandList);
    copy->key('q');
    for(int i=0;i<g.islandScroll;++i)copy->key('a');
    CHECK(ordered(*copy));
    auto replaceOrder=[&](const std::string& value){
        auto data=saved;
        data.replace(data.find(order),order.size(),value);
        return loadGame(data);
    };
    auto legacy=replaceOrder("");
    CHECK(legacy&&legacy->landing.atlas.powder&&legacy->landing.atlas.cannonball);
    CHECK(saveGame(*legacy).find(" @ISLANDORDER ")==std::string::npos);
    for(auto invalid:{" @ISLANDORDER 2 846 846"," @ISLANDORDER 2 846 9999"," @ISLANDORDER 2 846 843"})
        CHECK(!replaceOrder(invalid));
    // Tras usar la pólvora en la presa solo se conserva la bala.
    act({315,120},Location::West);
    act({316,123},Location::Center);
    act({116,131},Location::River);
    if(!g.islandList)g.key('q');
    for(int i=0;i<40&&!ordered(g);++i)g.key('a');
    CHECK(ordered(g));
    g.key('u');
    g.click(g.inventorySlots()[5].origin);
    CHECK(g.landing.selectedItem==845);
    g.draw();
    act({200-g.screen.camera,114},Location::River);
    CHECK(g.landing.atlas.water.primed&&!g.landing.atlas.powder);
    auto used=saveGame(g);
    CHECK(used.find(" @ISLANDORDER 1 846 MONO ")!=std::string::npos);
    copy=loadGame(used);
    CHECK(copy&&copy->islandList&&copy->landing.atlas.cannonball&&!copy->landing.atlas.powder);
    rows=copy->inventorySlots();
    CHECK(rows.size()==6&&rows[5].id==846);
    for(auto& row:rows)CHECK(row.id!=845);
}
static void checkRoadPursuit(){
    auto scene=std::make_unique<Coast>();
    auto& game=*scene;
    game.key('v');
    game.location=Location::Island;
    game.hero.pos=island::approach866;
    game.road.count=1;
    auto& pirate=game.road.walkers[0].actor;
    pirate.pos={58,65};
    // El tramo interpolado queda a más de dos píxeles de la ruta del jugador.
    auto goal=nearest(island::walkmap,pirate.pos).point;
    CHECK(distance2(goal,pirate.pos)>=4);
    game.click({58,62});
    CHECK(game.road.following==0&&!game.hero.path.empty());
    for(int tick=0;tick<800&&!game.road.active();++tick)game.step();
    CHECK(game.hero.pos==goal&&game.road.following==-1);
    CHECK(game.road.phase==duel::Encounter::Phase::Talk&&!game.road.pages.empty());
}
static void checkRoadCoins(){
    auto visit=[](bool unlocked,bool bought){
        auto scene=std::make_unique<Coast>();
        auto& game=*scene;
        game.key('v');
        game.location=Location::Island;
        game.hero.pos=island::approach866;
        game.purse.balance=0;
        game.shop.mintUnlocked=unlocked;
        game.shop.mintBought=bought;
        for(int i=1;i<=3;++i){
            game.enterRoad();
            CHECK(game.road.visits==i&&!game.road.count);
        }
        game.enterRoad();
        CHECK(game.road.visits==4&&game.road.count==1&&!game.road.trained);
        return scene;
    };
    auto reload=[](Coast& game){
        const auto data=saveGame(game);
        CHECK(!data.empty());
        auto restored=loadGame(data);
        CHECK(restored&&restored->location==Location::Island&&restored->hero.pos==game.hero.pos);
        CHECK(restored->purse.balance==game.purse.balance);
        const auto& a=game.road;
        const auto& b=restored->road;
        CHECK(a.visits==b.visits&&a.meetings==b.meetings&&a.opponent==b.opponent);
        CHECK(a.askedSpeech==b.askedSpeech&&a.count==1&&b.count==1);
        CHECK(a.nameTicks==b.nameTicks);
        if(a.nameTicks){
            auto pos=data.find("/N:");
            CHECK(pos!=std::string::npos);
            auto plain=data;
            plain.erase(pos,data.find(' ',pos)-pos);
            auto older=loadGame(plain);
            CHECK(older&&!older->road.nameTicks);
            for(auto bad:{"/N:0","/N:61","/N:-1","/N:1/N:2"}){
                auto invalid=plain;
                invalid.insert(pos,bad);
                CHECK(!loadGame(invalid));
            }
        }
        const auto& before=a.walkers[0];
        const auto& after=b.walkers[0];
        CHECK(before.name==after.name&&before.color==after.color&&before.wait==after.wait);
        CHECK(before.actor.pos==after.actor.pos&&before.actor.path==after.actor.path);
        CHECK(saveGame(*restored)==data);
        const auto offset=data.find("/R:");
        CHECK(offset!=std::string::npos);
        for(auto bad:{"/R:3:0:-1:0:1","/R:4:2:-1:1:0","/R:4:0:-1:0:1:0:0:3:320:80:0:1:0",
                      "/R:4:0:-1:0:1:0:0:3:72:86:0:1:99999","/R:4:0:-1:0:1:64:0:3:72:86:0:1:0"}){
            auto malformed=data;
            malformed.replace(offset,data.find(' ',offset)-offset,bad);
            CHECK(!loadGame(malformed));
        }
        return restored;
    };
    auto meet=[](Coast& game){
        auto& traveller=game.road.walkers[0];
        traveller.wait=0;
        traveller.actor.pos=game.hero.pos;
        traveller.actor.path.clear();
        game.step();
        CHECK(game.road.phase==duel::Encounter::Phase::Talk&&!game.road.pages.empty());
        CHECK(!game.road.count&&game.road.following==-1&&!game.road.nameTicks);
        CHECK(game.music()!=&islandMusic);
        game.skip();
        CHECK(game.road.ready()&&game.road.opponent>=0);
    };
    auto menu=[](const Coast& game,std::vector<std::string> expected){
        CHECK(game.road.ready()&&game.road.topics()==expected);
    };
    auto line=[](const Coast& game,const char* key,Voice voice){
        CHECK(!game.road.pages.empty());
        const auto& page=game.road.pages.current();
        CHECK(page.voice==voice&&page.text==duel::road::lines.at(key).front());
        CHECK(game.purse.balance==0);
    };
    // LS 200. La pregunta sobre el habla pirata se agota para los demás encuentros.
    auto scene=visit(true,false);
    scene->step();
    CHECK(!scene->road.walkers[0].actor.path.empty());
    scene=reload(*scene);
    auto& game=*scene;
    meet(game);
    menu(game,{"night","coins","sorry"});
    game.key('1');game.skip();
    menu(game,{"speech","coins","sorry"});
    game.key('1');game.skip();
    menu(game,{"coins","sorry"});
    CHECK(game.road.askedSpeech&&game.road.meetings==1);
    game.key('1');
    line(game,"coins",Voice::Player);
    game.click({100,70});line(game,"spare",Voice::Player);
    game.click({100,70});line(game,"mints",Voice::Player);
    game.click({100,70});line(game,"obvious",Voice::Other);
    game.click({100,70});
    CHECK(!game.road.active()&&game.location==Location::Island&&game.purse.balance==2);
    CHECK(game.road.nameTicks==60&&game.music()==&islandMusic);
    CHECK(game.road.askedSpeech&&game.road.meetings==1&&game.road.opponent>=0);
    auto next=reload(game);
    meet(*next);
    menu(*next,{"night","sorry"});
    next->key('1');next->skip();
    menu(*next,{"sorry"});
    next->key('1');next->skip();
    CHECK(!next->road.active()&&next->purse.balance==2&&next->road.meetings==2);

    auto stranger=visit(false,false);
    meet(*stranger);
    menu(*stranger,{"night","coins","sorry"});
    stranger->key('2');
    stranger->click({100,70});line(*stranger,"spare",Voice::Player);
    stranger->click({100,70});
    CHECK(!stranger->road.pages.empty());
    const auto& refusal=stranger->road.pages.current();
    bool excuse=false;
    for(auto key:{"liar","never","apprentice","lastCoin"})
        excuse|=refusal.text==duel::road::lines.at(key).front();
    CHECK(excuse&&refusal.voice==Voice::Other);
    stranger->skip();
    CHECK(!stranger->road.active()&&stranger->purse.balance==0);
    auto stocked=visit(true,true);
    meet(*stocked);
    menu(*stocked,{"night","sorry"});
}
static void checkFireflies(Screen& screen){
    using woods::Glow;
    woods::Fireflies swarm;
    swarm.enter(201);
    auto& insects=swarm.insects;
    CHECK(insects.size()==2);
    auto initial=insects;
    for(const auto& bug:initial){
        if(bug.glow==Glow::Hidden)CHECK(bug.ticks>=1&&bug.ticks<=30);
        else CHECK(bug.glow==Glow::Bright&&bug.ticks==6);
    }
    bool moved[2]{},turned[2]{};
    for(int tick=0;tick<600;++tick){
        swarm.step({160,110});
        for(int i=0;i<2;++i){
            const auto& bug=insects[i];
            CHECK(bug.speed>=6&&bug.speed<=9);
            moved[i]|=bug.pos!=initial[i].pos;
            turned[i]|=bug.goal!=initial[i].goal;
        }
    }
    CHECK(moved[0]&&moved[1]&&turned[0]&&turned[1]);
    for(auto& bug:insects){
        bug.glow=Glow::Bright;
        bug.ticks=6;
        for(int tick=0;tick<16;++tick){
            swarm.step(bug.pos);
            CHECK(bug.glow==Glow::Bright);
        }
        swarm.draw(screen);
        auto away=[&]{swarm.step({bug.pos.x+100,bug.pos.y});};
        away();
        CHECK(bug.glow==Glow::Dim);
        for(int tick=0;tick<5;++tick){
            away();
            CHECK(bug.glow==Glow::Flash);
        }
        away();
        CHECK(bug.glow==Glow::Fade);
        for(int tick=0;tick<6;++tick){
            away();
            CHECK(bug.glow==Glow::Hidden);
        }
    }
    for(auto& bug:insects){bug.glow=Glow::Flash;bug.ticks=1;}
    swarm.enter(201);
    for(int i=0;i<2;++i){
        CHECK(insects[i].glow==initial[i].glow&&insects[i].ticks==initial[i].ticks);
        CHECK(insects[i].pos==initial[i].pos&&insects[i].goal==initial[i].goal);
        CHECK(insects[i].speed==initial[i].speed);
    }
}
static void checkSkyShow(){
    using F=departure::Finale;
    using Sky=departure::SkyShow;
    F story;
    Dialogue text;
    audio::Effects audio;
    auto& show=story.sky;
    CHECK(departure::narrationFont.glyphs.count(U'™'));
    story.start(F::Replay);
    for(int t=0;t<85;++t){
        CHECK(story.stage==F::Replay);
        CHECK(story.captionVisible()==(t>=30&&t!=40&&t!=51&&t!=62&&t!=73&&t!=84));
        story.step(text);
    }
    CHECK(story.stage==F::Spray&&story.tick==50);
    story.start(F::Aerial);
    for(int t=1;t<=138;++t){
        story.step(text);
        CHECK(story.captionVisible()==(t>=2&&t<65&&t!=17&&t!=33&&t!=49));
        CHECK(show.sound==(t==66?20:0));
    }
    CHECK(story.stage==F::Fireworks);
    int last=-1,bursts=0;
    for(int t=1;t<=216;++t){
        story.step(text);
        if(t<66){
            int pose=t<15?0:t<22?6:t<32?7:t<40?9:t<51?8:0;
            CHECK(show.pose==pose);
            if(pose){
                Point origin=t<32?Point{190,50}:t<40?Point{200,45}:Point{180,60};
                CHECK(show.at==origin&&show.green==(pose==9)&&!show.left);
            }
            CHECK(show.sound==(t==22?20:t==32?17:t==40?19:0));
        }else if(t<216){
            if(show.sound){
                CHECK(show.sound>=17&&show.sound<=20&&show.age==0);
                CHECK(show.pose>=7&&show.pose<=9&&show.at.x>=0&&show.at.x<=320&&show.at.y>=0&&show.at.y<=50);
                CHECK(last<0?t==66:t-last>=26&&t-last<=41);
                last=t;++bursts;
            }
            CHECK(bool(show.pose)==(t-last<11));
        }
        show.play(audio);
        if(t==22)CHECK(audio.playing(sounds::effect0020));
        if(t==32)CHECK(audio.playing(sounds::effect0017));
        if(t==40)CHECK(audio.playing(sounds::effect0019));
    }
    CHECK(bursts>=4&&story.stage==F::Reunion&&show.mode==Sky::Offscreen);
    text.say(Voice::Other,U"…");
    int count=0;
    for(int i=0;i<120;++i){story.step(text);if(show.sound)++count;}
    CHECK(count>=2&&story.tick==0);
    story.start(F::Offer);story.step(text);
    CHECK(show.mode==Sky::Visible&&show.sound);
    story.start(F::StanCut);story.step(text);
    CHECK(show.mode==Sky::Offscreen&&show.sound);
    story.start(F::HermanCut);story.step(text);
    CHECK(show.mode==Sky::Quiet&&!show.sound&&!show.pose);
    story.start(F::Lesson);story.step(text);
    CHECK(show.mode==Sky::Visible&&show.sound);
    story.start(F::Credits);story.step(text);
    CHECK(show.mode==Sky::Quiet&&!show.sound&&!show.pose);
}
static void checkPortrait(Screen& screen){
    Purse purse;
    using Lights=departure::PortraitLights;
    using F=departure::Finale;
    auto original=departure::portraitEnd::scene.colors;
    Lights light;
    unsigned phases=0;
    for(int t=0;t<600;++t){
        light.step(true);
        auto colors=light.colors(original);
        CHECK(colors[9]==original[9]&&colors[255]==original[255]);
        if(light.age>=light.hold){
            CHECK(colors[10]==original[6]&&colors[3]==original[12]&&colors[11]==original[7]);
            phases|=1;
        }else{
            int ink=light.age==0?light.base:light.age>=2&&light.white?15:light.base+8;
            CHECK(colors[10]==original[ink]&&colors[3]==original[ink]&&colors[11]==original[ink]);
            phases|=1u<<ink;
        }
    }
    for(int i:{0,2,3,10,11,15})CHECK(phases&(1u<<i));
    for(int t=-1;t<=12;++t)CHECK(Lights::blink(285,t)==(t<0||t==12?0:t==0||t==11?285:286));
    for(int y=0;y<200;++y){
        CHECK(Lights::answer(false,y)==(y<171||y>=191?-1:y<181?0:1));
        CHECK(Lights::answer(true,y)==(y<161?-1:y<181?0:y<191?1:2));
    }
    for(int y:{161,171,181,191}){
        F end;
        Dialogue text;
        end.start(F::Lesson);
        end.click({319,y},false,screen,text,purse);
        CHECK(end.stage==F::LastWords);
        CHECK(text.current().text==F::line(y==161?"end04C3":y==171?"end0535":y==181?"end059D":"end05F4"));
        CHECK(text.current().cue==F::Answer);
        text.advance();
        CHECK(text.current().text.empty()&&text.current().duration==1);
        text.step();
        CHECK(text.current().text==F::line(y<181?"end0669":y==181?"end06CD":"end06F7"));
        text.clear();
        int delay=y<181?60:30;
        for(int i=1;i<delay;++i){end.step(text);CHECK(text.empty());}
        end.step(text);
        if(y==181)CHECK(end.stage==F::Credits);
        else CHECK(text.current().text==F::line(y==191?"end071B":"end06A4"));
    }
    F end;
    Dialogue text;
    end.start(F::Offer);
    end.click({0,191},false,screen,text,purse);
    CHECK(text.empty()&&end.prompt());
    end.click({0,181},false,screen,text,purse);
    CHECK(text.current().text==F::line("end0263")&&!end.prompt()&&!end.resting());
    text.clear();
    for(int i=0;i<28;++i)end.step(text);
    CHECK(text.current().text==F::line("end0362")&&end.stage==F::Offer);
    text.clear();end.step(text);
    CHECK(end.stage==F::StanCut);
}
static void checkSeaBirds(){
    using L=Location;
    struct Zone {L room;int left,right,top,bottom;};
    constexpr Zone zones[]={
        {L::Beach,0,500,0,32},{L::WestBeach,0,320,0,32},
        {L::EastBeach,0,320,0,32},{L::NorthBeach,0,320,0,32},
        {L::Summit,0,450,35,88},{L::River,243,334,16,53},{L::Fort,20,300,25,66}
    };
    for(auto [room,left,right,top,bottom]:zones){
        departure::SeaBirds sky;
        Actor hero{guybrush,{160,120},Right,{}};
        auto inside=[&](Point p){return p.x>=left&&p.x<=right&&p.y>=top&&p.y<=bottom;};
        // SC 45 sortea la posición y el primer destino de cada actor antes de moverlo.
        auto draws=sky.random;
        sky.step(room,hero);
        CHECK(sky.previous==room);
        for(const auto& bird:sky.birds){
            Point start{left+draws(1+std::min(250,right-left)),top+draws(1+bottom-top)};
            CHECK(bird.pos==start&&bird.path.size()==1);
            draws(51);draws(7);
        }
        CHECK(sky.random==draws);
        // La presa es la única zona donde la cámara no atrae a las aves.
        departure::SeaBirds other;
        hero.pos.x=450;
        other.step(room,hero);
        if(room==L::River||room==L::Beach||room==L::Summit){
            CHECK(sky.birds[1].pos==other.birds[1].pos&&other.birds[1].path.size()==1);
            CHECK(other.birds[1].path.front().x-sky.birds[1].path.front().x==(room==L::River?0:20));
        }
        int moved[2]={};
        for(int tick=1;tick<=1800;++tick){
            Point before[]={sky.birds[0].pos,sky.birds[1].pos};
            bool walking[]={!sky.birds[0].path.empty(),!sky.birds[1].path.empty()};
            hero.pos.x=tick%600<300?450:80;
            sky.step(room,hero);
            for(int i=0;i<2;++i){
                const auto& bird=sky.birds[i];
                CHECK(inside(bird.pos));
                for(auto goal:bird.path)CHECK(inside(goal));
                int distance=std::max(std::abs(bird.pos.x-before[i].x),std::abs(bird.pos.y-before[i].y));
                CHECK(distance==(tick%3==0&&walking[i]?1:0));
                moved[i]+=distance;
            }
        }
        CHECK(moved[0]>300&&moved[1]>300);
        auto after=sky.random;
        sky.step(L::Jungle,hero);
        CHECK(sky.previous==L::Jungle&&sky.random==after);
        for(const auto& bird:sky.birds)CHECK(bird.pos==Point{}&&bird.path.empty());
    }
}
static void checkVultures(){
    departure::Vultures flock;
    const Point hero{160,100};
    const auto& a=flock.birds[0];
    const auto& b=flock.birds[1];
    auto advance=[&](int count,bool onMap=true){
        while(count-->0)flock.step(hero,onMap);
        CHECK(flock.valid(onMap));
    };
    // SC 1 asigna tres pasos a cada breakHere. Los delay siguen su propio reloj.
    auto frames=[&](int count){advance(3*count);};
    // SC 40 sigue contando fuera del mapa. SC 41 espera a la siguiente entrada.
    flock.enter(hero);
    CHECK(flock.stage==0&&flock.wait==300&&!a.visible&&!b.visible);
    advance(100);
    flock.leave();
    advance(199,false);
    CHECK(flock.stage==0&&flock.wait==1);
    flock.enter(hero);
    advance(1);
    CHECK(flock.stage==1&&!a.visible&&!b.visible);
    advance(60);
    CHECK(flock.stage==1&&!a.visible&&!b.visible);
    flock.leave();
    flock.enter(hero);
    CHECK(flock.elapsed==0&&a.visible&&!b.visible);
    CHECK((a.pos==Point{171,234}&&a.pose==6&&a.costume==5));
    // SC 38. Las dos pasadas en diagonal comienzan con 60 pasos de diferencia.
    advance(2);
    CHECK((a.pos==Point{171,234}));
    advance(1);
    CHECK((a.pos==Point{162,228}));
    advance(56);
    CHECK(!b.visible);
    advance(1);
    CHECK((b.visible&&b.pos==Point{261,234}&&b.pose==6&&b.costume==5));
    auto interrupted=flock;
    interrupted.leave();
    CHECK(interrupted.stage==1&&interrupted.valid(false)&&!interrupted.birds[1].visible);
    interrupted.enter(hero);
    CHECK((interrupted.birds[0].pos==Point{171,234}&&!interrupted.birds[1].visible));
    // SC 39 entrega el vuelo a SC 37 al alcanzar la cota 57.
    advance(210);
    CHECK((a.pos==Point{486,219}&&a.pose==6));
    frames(26);
    CHECK((a.pos==Point{252,63}));
    frames(1);
    CHECK((a.pos==Point{234,51}&&a.pose==11&&a.scale==255&&!a.small));
    frames(1);
    CHECK((a.pos==Point{221,39}&&a.scale==250));
    advance(27);
    CHECK((b.pos==Point{234,51}&&b.pose==11&&b.scale==255&&!b.small));
    advance(5);
    CHECK(flock.stage==1);
    advance(1);
    CHECK(flock.stage==2);
    frames(38);
    CHECK(!a.small&&a.scale==5);
    frames(1);
    CHECK(a.small&&a.pose==27&&a.scale==255&&a.costume==5&&!b.small);
    advance(30);
    CHECK(b.small&&b.pose==27&&b.costume==5);
    flock.leave();
    CHECK(flock.stage==2&&!a.visible&&!b.visible);
    flock.enter(hero);
    advance(2);
    CHECK(!a.visible&&!b.visible);
    // SC 96. La tabla de 64 posiciones no es simétrica en los extremos.
    advance(1);
    CHECK((a.visible&&a.small&&a.costume==17&&a.pose==27&&a.pos==Point{176,89}));
    advance(29);
    CHECK(!b.visible);
    advance(1);
    CHECK((a.pos==Point{160,81}));
    CHECK((b.visible&&b.small&&b.costume==17&&b.pose==27&&b.pos==Point{176,89}));
    frames(16);
    CHECK((a.pos==Point{141,100}));
    frames(16);
    CHECK((a.pos==Point{160,119}));
    frames(16);
    CHECK((a.pos==Point{180,100}));
    frames(6);
    CHECK((a.pos==Point{176,89}));
    auto second=b.pos;
    frames(8*64);
    CHECK((a.pos==Point{176,89}&&b.pos==second));
    // Cada posición se calcula antes de acercar el centro un píxel por eje.
    const Point moved{165,95};
    for(int tick=0;tick<2;++tick){
        flock.step(moved,true);
        CHECK((a.pos==Point{176,89}&&flock.lastHero==hero));
    }
    flock.step(moved,true);
    CHECK((a.pos==Point{175,88}&&flock.centers[0]==hero&&flock.lastHero==moved));
    for(int tick=0;tick<3;++tick)flock.step(moved,true);
    CHECK((a.pos==Point{175,85}&&flock.centers[0]==Point{161,99}));
    CHECK(flock.valid(true)&&!flock.valid(false));
    auto invalid=flock;
    invalid.centers[0].x=320;
    CHECK(!invalid.valid(true));
    invalid=flock;
    invalid.wait=1;
    CHECK(!invalid.valid(true));
    invalid=flock;
    invalid.stage=1;
    CHECK(!invalid.valid(true));
}
static void checkBeachVisit(){
    using V=departure::HermanVisit;
    using A=departure::Atlas;
    using L=Location;
    for(auto room:{L::WestBeach,L::EastBeach,L::NorthBeach})for(bool lost:{false,true}){
        V visitor;
        Dialogue text;
        departure::VillageVisit tribe;
        auto& map=A::mask(room,A::Foot);
        Actor hero{guybrush,{105,100},Right,{}};
        auto step=[&]{return visitor.step(room,hero,text,tribe,false,&map,lost);};
        visitor.talk.encounters=1;
        CHECK(!step()&&visitor.delay<0);
        hero.path={{140,90}};
        CHECK(!step()&&visitor.delay==90);
        hero.path.clear();
        for(int i=1;i<90;++i)CHECK(!step()&&!visitor.beachSeen);
        CHECK(step()&&visitor.beachSeen&&visitor.pos==V::shoreEntry);
        for(int i=0;i<130&&!visitor.talk.active;++i)CHECK(step());
        CHECK(visitor.talk.active&&!text.empty()&&(visitor.pos==Point{135,100}));
        auto read=[&](const char* key){
            for(auto& line:departure::lines.at(key)){
                CHECK(!text.empty()&&text.current().text==line);text.advance();
            }
        };
        if(lost||room==L::NorthBeach)read("herman02A0");
        else{read("herman025B");read("herman0286");}
        read("herman02D5");
        CHECK(text.empty()&&visitor.talk.options().size()==3);
        visitor.talk.choose(lost?1:0,text);
        if(lost){read("herman06BE");read("herman0A36");read("herman0A48");}
        else{read("herman0673");read("herman0935");read("herman0977");}
        text.clear();visitor.talk.choose(3,text);text.clear();step();
        for(int i=0;i<130&&visitor.busy();++i)step();
        CHECK(!visitor.busy()&&visitor.pos==V::shoreEntry);
        hero.path={{138,89}};
        for(auto other:{L::WestBeach,L::EastBeach,L::NorthBeach}){
            visitor.exit();
            CHECK(!visitor.step(other,hero,text,tribe,false)&&visitor.delay<0);
        }
    }
}
static void checkOpticRooms(){
    using namespace departure;
    using L=Location;
    auto scene=debug::create(debug::destinations[debug::RiverStart]);
    CHECK(scene);
    auto& land=scene->landing;
    auto& atlas=land.atlas;
    auto& hero=scene->hero;
    auto& text=land.text;
    atlas.optic=Atlas::Spyglass;
    scene->cabin.page=6;
    for(auto verb:{Verb::Look,Verb::Use}){
        scene->actions.selected=verb;
        scene->click({170,156});
        CHECK(text.remainingPages()==1);
        CHECK(text.current().text==replies::lines.at(verb==Verb::Look?"look":"other")[0]);
        text.clear();
    }
    // El mismo instrumento cambia de comportamiento al pasar de un sitio a otro.
    for(auto room:{L::Summit,L::Terrace}){
        atlas.examineOptic(room,Verb::Look,hero,text);
        CHECK(atlas.telescope.busy()&&atlas.telescope.summitView==(room==L::Summit));
        atlas.telescope.skip(hero,text);
        atlas.examineOptic(L::Fort,Verb::Use,hero,text);
        CHECK(!atlas.telescope.busy()&&text.current().text==departure::lines.at("opticUse")[0]);
        text.clear();
    }
    atlas.examineOptic(L::River,Verb::Open,hero,text);
    CHECK(atlas.optic==Atlas::Lens);text.clear();
    for(auto room:{L::River,L::Terrace,L::Summit,L::Fort}){
        atlas.examineOptic(room,Verb::Look,hero,text);
        CHECK(text.current().text==departure::lines.at("lensLook")[0]);
        text.clear();
        atlas.useLens(room,room==L::River?191:194,hero,text);
        CHECK(!atlas.water.busy()&&!atlas.telescope.busy());
        CHECK(text.current().text==replies::lines.at("other")[0]);
        text.clear();
    }
    for(int x:{79,80,249,250,255,260,261}){
        hero.pos={x,136};
        atlas.useLens(L::River,194,hero,text);
        CHECK(atlas.water.onDam==(x>=250&&x<=260));
        int duration=x<80?6:45;
        for(int tick=0;tick<duration;++tick){
            CHECK(atlas.water.busy()&&atlas.water.elapsed==tick&&hero.pose==10);
            CHECK(text.empty()&&hero.facing==Left);
            atlas.water.step(hero,text);
        }
        CHECK(!atlas.water.busy()&&!hero.pose&&atlas.optic==Atlas::Lens);
        CHECK(text.empty()==(x>=80));
        if(x<80)CHECK(text.current().text==departure::lines.at("focusShade")[0]);
        text.clear();
    }
}
static void checkIdolGesture(){
    using namespace departure;
    for(int id:{734,735,736,737,738,739,740,741,743}){
        for(auto verb:{Verb::Take,Verb::Push,Verb::Pull,Verb::Look,Verb::Talk,Verb::Walk}){
            auto scene=debug::create(debug::destinations[debug::IdolStart]);
            CHECK(scene&&scene->location==Location::Sanctuary);
            auto& land=scene->landing;
            auto& hero=scene->hero;
            auto& gate=land.atlas.gate;
            const auto& objects=sanctuary::scene.objects;
            auto obj=std::find_if(objects.begin(),objects.end(),[&](const auto& o){return o.id==id;});
            CHECK(obj!=objects.end());
            hero.pos=obj->approach;
            land.pending=id;land.order=verb;
            scene->step();
            bool gesture=verb==Verb::Take||((verb==Verb::Push||verb==Verb::Pull)&&id!=740&&id!=743);
            CHECK(hero.facing==Direction(obj->facing));
            if(gesture){
                for(int tick=0;tick<10;++tick){
                    CHECK(gate.busy()&&hero.pose==11&&gate.frame==tick&&land.pending==id);
                    CHECK(land.text.empty()&&!land.atlas.tribe.idol);
                    if(tick==4){
                        CHECK(saveGame(*scene).empty());
                        scene->click({12,115});
                        CHECK(land.pending==id&&land.order==verb);
                    }
                    scene->step();
                }
            }
            CHECK(!gate.busy()&&!land.pending&&hero.pose==0);
            CHECK(land.text.empty()==(verb==Verb::Walk));
            CHECK(land.atlas.tribe.idol==(id==738&&verb==Verb::Take));
            if(gesture&&id==738)
                CHECK(land.text.current().text==departure::lines.at("sanctuarySmall")[verb==Verb::Take?2:3]);
        }
    }
}
static void checkSanctuary(){
    using namespace departure;
    auto scene=debug::create(debug::destinations[debug::EarStart]);
    CHECK(scene&&scene->landing.atlas.tribe.key);
    auto& land=scene->landing;
    auto& atlas=land.atlas;
    auto& text=land.text;
    auto response=[&](int id,Verb verb,int item=0){
        text.clear();land.pending=id;land.order=verb;land.gateItem=item;
        land.finish(scene->hero,scene->location);
        CHECK(!land.gateItem&&!atlas.gate.opened&&atlas.tribe.key&&!text.empty());
        return text.current().text;
    };
    CHECK(response(744,Verb::Use,800)==replies::lines.at("other").front());
    CHECK(response(744,Verb::Look)==departure::lines.at("sanctuaryEar")[0]&&text.remainingPages()==3);
    CHECK(response(742,Verb::Use,277)==departure::lines.at("sanctuaryHead")[1]);
    CHECK(response(742,Verb::Use,800)==replies::lines.at("other").front());
    CHECK(response(742,Verb::Take)==replies::lines.at("take").front());
    CHECK(response(744,Verb::Talk)==departure::lines.at("pondHello")[0]&&atlas.water.talks==1);
    CHECK(response(738,Verb::Talk)==departure::lines.at("pondHello")[0]&&atlas.water.talks==2);
    atlas.tribe.accepted=false;
    CHECK(response(738,Verb::Look)==departure::lines.at("sanctuarySmall")[0]&&text.remainingPages()==2);
    text.advance();
    CHECK(text.current().text==departure::lines.at("sanctuarySmall")[1]);
    for(auto verb:{Verb::Pull,Verb::Push}){
        CHECK(response(738,verb)==departure::lines.at("sanctuarySmall")[3]&&!atlas.tribe.idol);
        for(int id:{734,735,736,737,739,741})
            CHECK(response(id,verb)==departure::lines.at("sanctuaryMove")[0]&&text.remainingPages()==2);
        for(int id:{740,743})CHECK(response(id,verb)==replies::lines.at("move")[0]);
    }
    CHECK(response(738,Verb::Take)==departure::lines.at("sanctuarySmall")[2]&&atlas.tribe.idol);
    scene->location=Location::Plaza;
    CHECK(response(149,Verb::Use,277)==replies::lines.at("other").front());
    for(int rope:{582,842})CHECK(response(149,Verb::Use,rope)==departure::lines.at("plazaNose")[2]);
    CHECK(response(62,Verb::Talk)==departure::lines.at("pondHello")[0]&&atlas.water.talks==8);
    CHECK(text.remainingPages()==5);
    text.advance();text.advance();
    for(int i=1;i<=3;++i){
        CHECK(text.current().voice==Voice::Other&&text.current().text==departure::lines.at("plazaMonkey")[i]);
        text.advance();
    }
    CHECK(response(159,Verb::Talk)==departure::lines.at("pondHello")[0]);
    text.advance();
    CHECK(text.current().text==departure::lines.at("pondHurry")[0]&&text.remainingPages()==2);
}
static void checkPlazaNames(){
    departure::Pinchos pinchos;
    CHECK(pinchos.look(156)==-1&&pinchos.look(160)==-1&&!pinchos.first);
    auto start=debug::create(debug::destinations[debug::AloneStart]);
    CHECK(start&&start->location==Location::Plaza);
    auto original=saveGame(*start);
    CHECK(!original.empty()&&original.find(" PINCHOS ")==std::string::npos);
    const auto& names=departure::lines.at("plazaNames");
    // LS 206 asigna Moruno al primero que se mira y los otros dos por id ascendente.
    constexpr int expected[][3]={{0,1,2},{1,0,2},{1,2,0}};
    for(int first:{157,158,159}){
        auto scene=loadGame(original);
        CHECK(scene&&scene->landing.atlas.gate.pinchos.first==0);
        auto interact=[&](int id,Verb verb){
            auto& atlas=scene->landing.atlas;
            auto& text=scene->landing.text;
            atlas.gate.interact(id,verb,scene->hero,text,atlas.tribe);
            if(verb==Verb::Look){
                CHECK(text.remainingPages()==1&&text.current().voice==Voice::Player);
                CHECK(text.current().text==names.at(expected[first-157][id-157]));
                CHECK(atlas.gate.pinchos.first==first);
                text.advance();
            }else{
                CHECK(!atlas.gate.pinchos.first);
                CHECK(text.remainingPages()==1&&text.current().text==replies::lines.at("take").front());
                text.advance();
            }
        };
        interact(first==159?157:first+1,Verb::Take);
        interact(first,Verb::Look);
        auto data=saveGame(*scene);
        auto at=data.find(" PINCHOS "+std::to_string(first)+" HEAD ");
        CHECK(at!=std::string::npos);
        for(auto bad:{"0","156","160"}){
            auto invalid=data;
            invalid.replace(at+std::string(" PINCHOS ").size(),3,bad);
            CHECK(!loadGame(invalid));
        }
        scene=loadGame(data);
        CHECK(scene&&scene->landing.atlas.gate.pinchos.first==first);
        for(int id:{159,158,157,first})interact(id,Verb::Look);
        CHECK(saveGame(*scene)==data);
    }
}
static void checkPlazaVisit(){
    using V=departure::HermanVisit;
    using H=departure::HermanTalk;
    for(int x:{684,700,721}){
        V visitor;
        departure::VillageVisit tribe;
        Dialogue text;
        int pending=144;
        Actor hero{guybrush,{556,132},Right,{}};
        auto start=[&]{return visitor.plazaEntry(hero,text,pending);};
        auto step=[&]{visitor.step(Location::Plaza,hero,text,tribe,false);};
        CHECK(!start()&&!visitor.nearHead);
        hero.pos.x=557;CHECK(!start()&&visitor.nearHead);
        hero.pos.x=683;CHECK(!start()&&!visitor.plazaSeen);
        hero.pos.x=x;hero.path.push_back({745,134});
        CHECK(start()&&visitor.plazaSeen&&!visitor.nearHead&&!pending);
        CHECK((visitor.pos==Point{x-180,90}));
        visitor.talk.encounters=1;
        for(int i=0;i<100&&!visitor.talk.active;++i)step();
        CHECK(visitor.talk.active&&hero.path.empty());
        if(x>700)CHECK((hero.pos==Point{693,127}&&visitor.pos==Point{660,127}));
        else CHECK(visitor.pos.x==x-30&&hero.pos.x==x);
        CHECK(text.current().text==departure::lines.at("herman0155").front());
        text.advance();CHECK(text.current().text==departure::lines.at("herman0184").front());
        text.clear();visitor.talk.choose(x==700?1:0,text);
        CHECK(visitor.talk.menu==H::Introduction);
        text.advance();
        CHECK(text.current().text==departure::lines.at(x==700?"herman0A36":"herman0898").front());
        text.clear();visitor.talk.choose(3,text);text.clear();step();
        CHECK(visitor.phase==V::Leaving);
        for(int i=0;i<120&&visitor.busy();++i)step();
        CHECK(!visitor.busy()&&hero.pos.x-visitor.pos.x>180&&!start());
        visitor.exit();CHECK(visitor.plazaSeen&&!start());
    }
}
static void checkHerman(){
    using V=departure::HermanVisit;
    using H=departure::HermanTalk;
    for(bool pond:{false,true}){
        V visitor;
        Dialogue text;
        departure::VillageVisit tribe;
        Actor hero{guybrush,{182,132},Right,{}};
        for(int pass=0;pass<2;++pass){
            auto room=pond?Location::Pond:Location::Summit;
            auto step=[&]{return visitor.step(room,hero,text,tribe,false);};
            for(int i=0;i<100;++i)CHECK(!step());
            hero.path={{190,132}};
            CHECK(!step()&&visitor.delay==60);
            for(int i=0;i<65;++i)CHECK(!step());
            hero.path.clear();
            CHECK(visitor.step(room,hero,text,tribe,true)==false);
            for(int i=0;i<150&&!visitor.talk.active;++i)CHECK(step());
            CHECK(visitor.talk.active&&visitor.talk.options().size()==3);
            CHECK(text.current().text==departure::lines.at(pond?"herman00D7":"herman0050").front());
            text.clear();visitor.talk.choose(0,text);
            CHECK(visitor.talk.encounters==pass+1);
            if(pass){
                CHECK(visitor.talk.menu==H::Introduction&&visitor.talk.options().size()==4);
                text.clear();visitor.talk.choose(1,text);
            }
            text.clear();
            for(int i=0;i<150&&visitor.busy();++i)step();
            CHECK(visitor.phase==V::Waiting);
            visitor.exit();
            hero.path={{182,132}};
            CHECK(!step()&&visitor.delay==-1);
            hero.path.clear();pond=!pond;
        }
        CHECK(visitor.summitSeen&&visitor.pondSeen);
        tribe.picker=tribe.accepted=true;
        visitor.pos={120,131};
        visitor.begin(hero,text,Location::Summit,tribe);
        auto pick=[&](const std::string& id){
            text.clear();
            auto ids=visitor.talk.topics();
            auto at=std::find(ids.begin(),ids.end(),id);
            CHECK(at!=ids.end());
            visitor.talk.choose(int(at-ids.begin()),text);
        };
        pick("0350");pick("0F18");pick("0F6C");pick("10B0");
        text.clear();visitor.step(Location::Summit,hero,text,tribe,false);
        CHECK(tribe.key&&!tribe.picker);
        pick("11D1");text.clear();
        for(int i=0;i<=450;++i)visitor.step(Location::Summit,hero,text,tribe,false);
        CHECK(visitor.phase==V::Return);
    }
}
static void checkFlights(Screen& screen){
    Purse purse;
    using F=departure::Finale;
    using Flight=departure::MapFlight;
    auto& chase=departure::IslandChase::sequence();
    CHECK(chase.debrisEnd==40);
    CHECK((Flight::debris(0).pos==Point{76,123}&&Flight::debris(0).scale==12));
    CHECK((Flight::debris(34).pos==Point{280,21}&&Flight::debris(34).scale==250));
    CHECK((Flight::debris(39).pos==Point{330,-4}&&Flight::debris(39).scale==250));
    CHECK(chase.pursuit==std::max(40,int(chase.first.size()))+15);
    CHECK(chase.powAt==chase.pursuit+int(chase.first.size())+30);
    CHECK(chase.biffAt==chase.powAt+2*int(chase.second.size())+30);
    for(int a:{32,43,59,83})for(int b:{32,43,59,83}){
        auto p=F::venue(a).map,q=F::venue(b).map;
        auto frames=Flight::route(p,q);
        CHECK(frames.front().scale==15&&frames.back().scale==5);
        if(p==q)CHECK(frames.size()==50&&frames[24].scale==255);
        else CHECK(Flight::distance(frames.back().pos,q)<=5);
        for(auto frame:frames){
            CHECK(frame.scale>=5&&frame.scale<=255);
            CHECK(Flight::distance(p,frame.pos)<=8);
            p=frame.pos;
        }
    }
    F end;
    Dialogue text;
    Actions actions;
    end.start(F::Map);
    for(int i=0;i<chase.end;++i){
        CHECK(end.stage==F::Map);
        end.draw(screen,actions,text,i);
        end.step(text);
    }
    CHECK(end.stage==F::Crash);
    end.start(F::Ready);
    end.tick=218;
    end.verb=Verb::Look;
    end.click({106,89},false,screen,text,purse);
    for(int i=218;i<272;++i){
        CHECK(!text.empty()&&end.stage==F::Ready&&end.tick==i);
        text.step();end.step(text);
    }
    CHECK(end.stage==F::Retry);
    for(int i=0;i<5;++i){CHECK(!text.empty());end.step(text);}
    CHECK(text.empty()&&end.tick==5);
}
static void checkRetries(Screen& screen){
    Purse purse;
    using F=departure::Finale;
    Dialogue text;
    Actions actions;
    for(int room:{59,32,43,83}){
        F end;
        end.beer=true;
        end.destination=room;
        end.start(F::Retry);
        int duration=end.retryLength();
        for(int i=0;i<duration;++i){
            CHECK(end.stage==F::Retry);
            end.draw(screen,actions,text,i);
            end.step(text);
        }
        CHECK(end.stage==F::Ready&&end.site==room&&end.beer);
        auto& here=F::venue(room);
        CHECK(end.opponent()==(room==59?Point{243,104}:here.rival));
        for(auto& obj:here.scene->objects)if(obj.id==here.target){
            Point p{obj.origin.x+8-here.camera(),obj.origin.y+8};
            end.verb=Verb::Look;
            end.click(p,false,screen,text,purse);
            CHECK(!text.empty()&&text.current().text==F::line(here.description));
            text.clear();
            end.click(p,true,screen,text,purse);
        }
        CHECK(end.stage==F::Spray);
    }
    F end;
    end.site=43;end.initialYard=false;
    for(int n=0;n<40;++n){end.retry();CHECK(end.destination==59);}
    end.beer=true;
    int seen=0;
    for(int n=0;n<100;++n){
        end.retry();
        seen|=end.destination==59?1:end.destination==32?2:end.destination==43?4:end.destination==83?8:0;
    }
    CHECK(seen==15);
}
static void checkChurchExit(){
    using W=departure::Wedding;
    W w;
    Actor hero{guybrush,{145,142},Back,{}};
    Location room=Location::Church;
    Dialogue text;
    hero.pos=departure::church::approach819;
    hero.walk(departure::church::scene.map,{145,142});
    w.start(W::ChurchEntry);
    for(int i=0;i<22&&w.phase==W::ChurchEntry;++i){
        CHECK(text.empty()&&w.options().empty()&&!w.guestExit.visible());
        w.step(hero,room,text);
    }
    CHECK(w.phase==W::Ceremony&&!text.empty()&&hero.facing==Back);
    CHECK((hero.pos==Point{145,142}));
    w.step(hero,room,text);
    CHECK(!w.guestExit.visible());
    w.skip(hero,text);
    w.step(hero,room,text);
    CHECK(w.guestExit.visible()&&w.guestExit.pos==departure::church::approach820);
    CHECK(w.options().size()==4);
    w.choose(1,text);
    for(int i=1;i<=23;++i){
        auto prev=w.guestExit.pos;
        w.step(hero,room,text);
        CHECK(!text.empty()&&w.phase==W::Objection);
        CHECK(prev.x>w.guestExit.pos.x&&prev.x-w.guestExit.pos.x<=16);
        CHECK(w.guestExit.pos.y==143&&w.guestExit.visible()==(i<23));
    }
    CHECK(w.guestExit.pos==departure::church::approach819);
    w.start(W::Ceremony);
    text.clear();
    for(int i=1;i<=299;++i)w.step(hero,room,text);
    CHECK(w.phase==W::Ceremony&&w.guestExit.age==23);
    w.step(hero,room,text);
    CHECK(w.phase==W::Objection&&!text.empty());
    w.skip(hero,text);
    for(int i=0;i<10;++i){
        w.step(hero,room,text);
        CHECK(room==Location::Church&&w.phase==W::Objection&&text.empty());
    }
    CHECK((hero.pos==Point{145,122}&&hero.facing==Back));
    w.step(hero,room,text);
    CHECK(room==Location::Altar&&w.phase==W::AltarEntry);
    CHECK((hero.pos==Point{140,160}&&w.groomPos==Point{184,105}));
    for(int i=0;i<20&&w.phase==W::AltarEntry;++i){
        CHECK(w.options().empty()&&text.empty());
        w.step(hero,room,text);
        if(!i)CHECK(hero.pos.y<160&&w.groomPos.y>105);
    }
    CHECK(w.phase==W::Challenge&&hero.pos==W::heroGoal&&hero.facing==Right);
    CHECK(w.groomPos==W::groomGoal&&w.approachingGroom().facing==Left);
    CHECK(!text.empty()&&text.current().pose==9);
}
static void checkBobIdle(){
    using namespace departure;
    const auto& room=cliff::scene;
    auto game=std::make_unique<Coast>();
    auto& screen=game->screen;
    screen.camera=0;screen.palette=room.colors;screen.mask=room.mask;
    auto model=std::make_unique<Screen>(room.colors,room.mask,screen.font);
    // Traje 54. En reposo hay dos capas. La acción 7 sustituye ambas
    // por las celdas completas 39 a 47, una por paso.
    for(int tick=0;tick<=198;++tick){
        const int phase=tick%99;
        if(phase<90&&phase!=0&&phase!=89)continue;
        screen.background(room.background,0);
        model->background(room.background,0);
        BobIdle::draw(screen,tick);
        auto layer=[&](int index){
            model->draw(sailor.atlas,sailor.cells.at(index),{158,99},false,255,0,0);
        };
        if(phase<90){layer(0);layer(1);}
        else layer(39+phase-90);
        CHECK(screen.pixels==model->pixels);
    }
    // LS 204 ordena el gesto al saludar, sin esperar al ciclo de LS 202.
    auto& home=game->landing.atlas.home;
    auto& text=game->landing.text;
    home.greetBob(game->hero,text);
    for(int i=0;i<9;++i){
        CHECK(RootReturn::headFrame(text)==i);
        text.step();
    }
    CHECK(RootReturn::headFrame(text)==-1);
}
static void checkReturnTitles(){
    using Home=departure::RootReturn;
    for(bool rowing:{false,true}){
        auto game=std::make_unique<Coast>();
        auto& home=game->landing.atlas.home;
        auto& text=game->landing.text;
        auto& screen=game->screen;
        game->location=rowing?Location::Village:Location::Cliff;
        home.bottle=rowing;
        home.title(rowing,text);
        auto title=rowing?Home::RowTitle:Home::WalkTitle;
        for(int i=0;i<15;++i){
            game->draw();
            CHECK(home.phase==title&&text.empty()&&screen.camera==0);
            CHECK(std::all_of(screen.pixels.begin(),screen.pixels.end(),[](auto p){return p==0xff000000;}));
            game->step();
        }
        game->draw();
        const auto& line=departure::lines.at(rowing?"returnRow":"returnWalk").front();
        CHECK(home.phase==title&&!text.empty()&&text.current().text==line);
        auto expected=std::make_unique<Screen>(screen.palette,screen.mask,screen.font);
        expected->pixels.fill(0xff000000);
        drawNarration(*expected,line,{5,5},rowing?12:10);
        CHECK(screen.pixels==expected->pixels);
        CHECK(std::count(screen.pixels.begin(),screen.pixels.end(),screen.palette[rowing?12:10])>0);
        if(rowing)game->click({160,100});
        else{
            for(int n=text.current().duration-1;n>0;--n)game->step();
            CHECK(home.phase==title&&!text.empty());
        }
        game->step();
        CHECK(home.phase==(rowing?Home::Greeting:Home::Meet));
        CHECK(game->location==(rowing?Location::Cliff:Location::Village));
    }

    // SC 128. Todas las filas de la sala 95 sustituyen a la escena y al inventario.
    auto game=std::make_unique<Coast>();
    auto& home=game->landing.atlas.home;
    game->location=Location::Cliff;
    home.start(Home::PartFour);
    game->screen.camera=80;
    game->draw();
    const auto& card=departure::partFour::scene;
    CHECK(game->screen.camera==0&&card.background.width==320&&card.background.height==200);
    for(size_t i=0;i<game->screen.pixels.size();++i)
        CHECK(game->screen.pixels[i]==card.colors[card.background.pixels[i]]);
    CHECK(game->music()==&returnMusic);
    for(int i=1;i*returnMusic.rate<30*returnMusic.length;++i)game->step();
    CHECK(home.phase==Home::PartFour);
    game->step();
    CHECK(home.phase==Home::Arrival&&game->location==Location::ReturnDock);
    CHECK(!game->landing.text.empty());
}
static void checkEndingMusic(Coast& game){
    using F=departure::Finale;
    auto previous=game.location;
    game.location=Location::LastYard;
    auto& end=game.landing.atlas.wedding.finale;
    Dialogue text;
    end.start(F::Portrait);
    end.tick=56;end.step(text);
    CHECK(!game.music());
    while(!text.empty()&&text.current().cue!=F::Romantic)text.advance();
    CHECK(!text.empty());
    end.step(text);
    CHECK(game.music()==&endingMusic&&game.musicOffset()==0);
    for(int i=1;i<pier::PierMusic::loopAt;++i)end.step(text);
    CHECK(game.music()==&endingMusic&&game.musicOffset()==1975*1470);
    end.step(text);
    CHECK(game.music()==&creditsMusic&&game.musicOffset()==0);
    end.step(text);
    CHECK(game.musicOffset()==1470);
    text.clear();
    end.start(F::LastWords);end.lesson=1;
    for(int i=0;i<30;++i)end.step(text);
    CHECK(end.stage==F::Credits&&end.tick==-15);
    int expected=15;
    for(int i=0;i<int(departure::cards.size())-1;++i){
        int frames=departure::cards[i].ticks+15;
        if(!i)frames+=15;
        CHECK(game.music()==(i<int(departure::cards.size())-4?&creditsMusic:&shipMusic));
        for(int j=0;j<frames;++j)end.step(text);
        expected+=departure::cards[i].ticks+15;
    }
    CHECK(expected==2940&&end.stage==F::Complete&&game.music()==&shipMusic);
    for(int t=0;t<91;++t){
        end.endDraw(game.screen,game.actions,text,t);
        bool message=std::any_of(game.screen.pixels.begin(),game.screen.pixels.end(),[](auto p){return p!=0xff000000;});
        CHECK(message==(t%90<30));
        end.step(text);
    }
    game.location=previous;
    end=F{};
}
static void checkHistoricalPage(){
    namespace p=lookout::sala90;
    p::Page page;
    CHECK(!page.active()&&!page.input()&&!page.waiting());
    auto screen=std::make_unique<Screen>(p::palette,p::foreground,font);
    auto model=std::make_unique<Screen>(p::palette,p::foreground,font);
    page.start();
    CHECK(page.active()&&!page.input()&&!page.waiting());
    const auto& greetings=p::lines.at("greetings");
    CHECK(greetings.size()==3);
    for(int tick=0;tick<9;++tick){
        page.draw(*screen);
        CHECK(std::all_of(screen->pixels.begin(),screen->pixels.end(),[](auto v){return v==p::palette[0];}));
        page.step();
    }
    for(int i=0;i<3;++i){
        page.draw(*screen);
        CHECK(std::any_of(screen->pixels.begin(),screen->pixels.end(),[](auto v){return v==p::palette[11];}));
        for(int tick=0;tick<30+2*int(greetings[i].size());++tick){
            CHECK(page.greeting==i&&!page.waiting());
            page.step();
        }
    }
    auto waitForEnter=[&](){
        for(int tick=0;tick<11;++tick){
            page.key(13);
            CHECK(page.waiting()&&!page.input());
            page.step();
        }
    };
    waitForEnter();
    page.key('7');
    CHECK(page.waiting()&&page.digits.empty());
    page.key(13);
    CHECK(page.input()&&page.digits.empty());
    CHECK(page.upper>=985&&page.upper<=993&&page.lower>=976&&page.lower<=984);
    // Las mitades se unen en y=88 aunque difieran el ancho y la altura.
    screen->camera=320;
    page.draw(*screen);
    CHECK(screen->camera==0);
    for(int id:{page.upper,page.lower}){
        const auto& face=p::faces.at(id);
        CHECK(id==page.upper?face.at.y+face.image.height==88:face.at.y==88);
        model->tile(face.image,face.at,0);
        for(int y=face.at.y;y<face.at.y+face.image.height;++y)
            for(int x=face.at.x;x<face.at.x+face.image.width;++x)
                CHECK(screen->pixels[y*320+x]==model->pixels[y*320+x]);
    }
    auto empty=std::make_unique<Screen>(*screen);
    page.key('A');page.key('0');page.key('2');
    CHECK(page.digits==U"02");
    page.draw(*screen);
    CHECK(screen->pixels!=empty->pixels);
    page.key(8);
    CHECK(page.input()&&page.digits.empty());
    page.draw(*screen);
    CHECK(screen->pixels==empty->pixels);
    page.key('3');
    for(int i=0;i<30;++i)page.step();
    CHECK(page.input()&&page.digits==U"3");
    page.stop();
    CHECK(!page.active());
    page.start();page.key(27);
    waitForEnter();
    page.key(10);
    CHECK(page.input()&&page.digits.empty());
    for(char digit:std::string("1990"))page.key(digit);
    CHECK(page.digits==U"1990"&&!page.input()&&!page.waiting());
    for(int i=1;i<15;++i){page.step();CHECK(page.active());}
    page.step();
    CHECK(!page.active());
}
static void checkPrologue(){
    namespace p=lookout::prologue;
    p::Opening intro;
    auto s=std::make_unique<isla::Screen>(p::palette,p::foreground,font);
    CHECK(!intro.active()&&p::theme.length==91661&&p::Opening::length==2750);
    CHECK(p::cards.size()==17&&p::cards.at(4).variants.size()==3);
    std::set<int> seen;
    intro.start();
    for(int tick=0;tick<p::Opening::length;++tick){
        CHECK(intro.active()&&intro.tick==tick);
        if(tick==p::cameraAt-1){
            intro.draw(*s,false);
            CHECK(std::all_of(s->pixels.begin(),s->pixels.end(),[](auto v){return v==0xff000000;}));
        }
        if(tick==p::cameraAt||tick==p::islandAt){
            intro.draw(*s,false);
            CHECK(s->camera==(tick==p::cameraAt?320:0));
        }
        if(tick==p::logoAt+25){
            intro.draw(*s,true);
            auto plain=std::make_unique<isla::Screen>(*s);
            intro.draw(*s,false);
            CHECK(plain->pixels!=s->pixels);
        }
        if(tick==p::islandAt+60)CHECK(intro.current()==0);
        if(tick==p::islandAt+120)CHECK(intro.current()==1);
        if(tick==p::titleAt)CHECK(intro.current()==2);
        if(tick==p::musicTick(247))CHECK(intro.current()==16);
        int card=intro.current();
        if(card>=0&&seen.insert(card).second){
            intro.draw(*s,false);
            for(const auto& text:p::cards[card].variants)
                CHECK(p::Opening::lettering(*s,p::cards[card],text)<=200);
        }
        intro.step();
    }
    CHECK(!intro.active()&&seen.size()==17);
    intro.start();intro.stop();CHECK(!intro.active());
}
static void houseClock(bool trace){
    for(bool menu:{false,true}){
        hook::House::Animation animation;
        isla::ScriptRandom draw;
        for(int t=0;t<360;++t){
            int last=animation.image;
            animation.step(draw,menu,!menu);
            CHECK((last!=animation.image)==(t%3==0));
            if(t%3)continue;
            if(trace)std::cout<<animation.image<<' '<<(menu?0:animation.birdImage())<<' '
                              <<draw.first<<' '<<draw.second<<'\n';
            if(t==0)CHECK((animation.image==493&&draw==isla::ScriptRandom{905414852u,4197935314u}));
            if(!menu){
                if(t==72||t==84)CHECK(animation.birdImage()==490);
                if(t>=75&&t<84)CHECK(animation.birdImage()==486);
                if(t==357)CHECK((draw==isla::ScriptRandom{2576271529u,870716600u}));
            }
        }
    }
}
static void checkHandle(bool trace){
    using House=hook::House;
    using Stage=House::JoinStep;
    auto screen=std::make_unique<Screen>(hook::scene.colors,hook::scene.mask,font);
    for(bool advance:{true,false}){
        House h;
        Actor hero{guybrush,{374,129},Back,{}};
        h.phase=House::Phase::Bird;
        h.birdDoor.pos.y=76;
        h.host.pos={137,139};
        isla::ScriptRandom draw;
        h.animate(draw);
        h.interact(486,Verb::Use,hero);
        int sounds=0,steps=0,walking=0;
        while(h.join!=Stage::Talk&&steps<600){
            auto before=h.join;
            if(before<Stage::Handle){
                bool speaking=h.speaking();
                h.skip();
                CHECK(h.phase==House::Phase::Join&&h.join==before&&!h.skipFarewell);
                CHECK(h.speaking()==speaking);
            }else{
                auto copy=h;
                auto player=hero;
                copy.skip();
                CHECK(copy.step(player,*screen,true)&&copy.recruited&&copy.named&&copy.tattoo);
            }
            if(advance&&h.speaking())h.pages.advance();
            h.step(hero,*screen,true);
            h.animate(draw);
            ++steps;
            CHECK((h.animation.birdWait>0)==(h.join<Stage::Close));
            if(h.cageSound)++sounds;
            if(before==Stage::Approach||before==Stage::Handle){
                if(++walking%3==0&&trace&&advance)
                    std::cout<<h.host.pos.x<<' '<<h.host.pos.y<<' '<<int(h.host.facing)<<'\n';
            }
            if(h.join==Stage::Close){
                CHECK((h.host.pos==Point{299,130}));
                CHECK(h.birdDoor.pos.y==std::max(76,75+h.tick/3));
            }
        }
        CHECK(walking==66&&h.join==Stage::Talk&&sounds==26&&h.birdDoor.pos.y==100);
        CHECK(h.speaking()&&h.pages.current().text==hook::lines.at("bold").front());
        for(auto stage:{House::Phase::Join,House::Phase::Promise,House::Phase::RunOff,
                        House::Phase::ReturnToDoor,House::Phase::Teach,House::Phase::LastWord}){
            auto copy=h;
            auto player=hero;
            copy.phase=stage;
            copy.skip();
            CHECK(copy.step(player,*screen,true)&&copy.recruited&&copy.named&&copy.tattoo);
        }
        h.pages.clear();h.phase=House::Phase::LastWord;
        for(int i=1;i<=6;++i)CHECK(h.step(hero,*screen,true)==(i==6));
    }
}
static void monkeyFeeding(bool trace){
    auto game=debug::create(debug::destinations[debug::GroveStart]);
    debug::grant(*game,2);
    auto& land=game->landing;
    auto& m=land.visit;
    CHECK(land.heldFruit()==31&&game->yard.compass);
    for(int row:{-1,4,0,3,1,2}){
        bool fruit=row>=0;
        int item=fruit?m.bananas[row]:800;
        unsigned before=land.heldFruit();
        int fed=m.fed;
        game->cabin.page=0;
        bool detailed=fruit&&land.fruit()>1;
        if(detailed)game->click({166,156});
        game->key('g');
        game->click({166,156+(detailed?row:fruit?0:1)*9});
        game->click({m.ape.pos.x,m.ape.pos.y-9});
        CHECK(m.motion==m.Waiting);
        for(int i=0;i<100&&m.motion==m.Waiting;++i){
            CHECK(land.heldFruit()==before);
            game->step();
        }
        CHECK(m.motion==(fruit?m.Eat:m.Refuse));
        CHECK(m.fed==fed+int(fruit));
        CHECK(land.heldFruit()==(fruit?before&~(1u<<row):before));
        CHECK(game->yard.compass);
        for(int tick=0;tick<=105;++tick){
            if(trace&&tick%3==0)
                std::cout<<item<<' '<<tick/3<<' '<<game->hero.pose<<' '<<m.ape.pose<<' '
                         <<m.fed<<' '<<m.following<<' '<<!land.text.empty()<<' '<<!m.locked()<<'\n';
            if(!m.locked()){
                CHECK(tick==(fruit?105:9));
                break;
            }
            CHECK(saveGame(*game).empty());
            game->step();
        }
        CHECK(!m.locked()&&land.text.empty()==fruit);
        if(!fruit){
            CHECK(land.text.current().text==departure::lines.at("monkeyRefuse").front());
            game->skip();
        }
        CHECK(!saveGame(*game).empty());
    }
    CHECK(m.fed==5&&m.following&&!land.heldFruit());
}
static void monkeyClimb(bool trace){
    auto game=debug::create(debug::destinations[debug::GroveStart]);
    auto& m=game->landing.visit;
    auto checkSave=[&]{
        auto data=saveGame(*game);
        auto at=data.find(" TREE ");
        CHECK(at!=std::string::npos);
        auto end=data.find(" GAP ",at);
        CHECK(end!=std::string::npos&&loadGame(data.substr(0,at)+data.substr(end)));
        auto copy=loadGame(data);
        CHECK(copy&&saveGame(*copy)==data);
        auto& next=copy->landing.visit;
        for(int i=0;i<110;++i){
            CHECK(next.motion==m.motion&&next.pause==m.pause&&next.ape.pos==m.ape.pos);
            if(m.motion==m.Climb){
                game->draw();copy->draw();
                CHECK(std::equal(game->screen.pixels.begin(),game->screen.pixels.begin()+320*144,
                                 copy->screen.pixels.begin()));
            }
            CHECK(next.ape.tick==m.ape.tick&&next.ape.pose==m.ape.pose&&next.ape.facing==m.ape.facing);
            CHECK(next.ape.path==m.ape.path&&next.climbPose()==m.climbPose()&&next.elevation()==m.elevation());
            CHECK(game->landing.atlas.caves.random==copy->landing.atlas.caves.random);
            copy->step();game->step();
        }
    };
    if(!trace)checkSave();
    for(int i=0;i<4000&&m.motion!=m.ToTree;++i)game->step();
    CHECK(m.motion==m.ToTree);
    if(!trace){
        auto copy=loadGame(saveGame(*game));
        CHECK(copy&&copy->landing.visit.ape.path==m.ape.path);
    }
    for(int i=0;i<100&&m.motion==m.ToTree;++i)game->step();
    CHECK(m.motion==m.Climb&&m.frame==0);
    for(int tick=0;tick<=m.climbTicks;++tick){
        if(tick%3==0&&trace)std::cout<<tick/3<<' '<<m.climbPose()<<' '<<m.elevation()<<'\n';
        if(tick==49){
            CHECK(m.elevation()==40&&m.hit({m.ape.pos.x,m.ape.pos.y-48}));
            auto data=saveGame(*game);
            auto at=data.find(" TREE 2 49 ");
            CHECK(at!=std::string::npos);
            for(auto bad:{" TREE 2 96 "," TREE 3 49 "," TREE 2 -1 "}){
                auto invalid=data;
                invalid.replace(at,11,bad);
                CHECK(!loadGame(invalid));
            }
            auto copy=loadGame(data);
            CHECK(copy&&copy->landing.visit.frame==49);
            if(!trace){checkSave();return;}
        }
        if(tick<m.climbTicks)game->step();
    }
    CHECK(m.motion==m.Roam);
}
static void monkeyMapSave(){
    auto game=debug::create(debug::destinations[debug::JungleStart]);
    for(int tick=0;tick<120;++tick){
        game->step();
        auto& m=game->landing.visit;
        if(tick==0||tick==16){
            auto data=saveGame(*game);
            CHECK(data.find(" ROAM ")!=std::string::npos);
            auto copy=loadGame(data);
            CHECK(copy&&saveGame(*copy)==data);
            auto other=loadGame(data);
            for(int i=0;i<60;++i){
                game->step();copy->step();
                auto& n=copy->landing.visit;
                CHECK(n.pause==m.pause&&n.tiny.pos==m.tiny.pos&&n.tiny.path==m.tiny.path);
                CHECK(copy->landing.atlas.caves.random==game->landing.atlas.caves.random);
            }
            game=std::move(other);
        }
    }
}
static void islandRandom(bool trace){
    auto game=debug::create(debug::destinations[debug::JungleStart]);
    auto& land=game->landing;
    auto& rng=land.atlas.caves.random;
    auto& water=land.atlas.water;
    auto& visit=land.visit;
    for(int count:{0,1,6,7,8,9,32767,32768,65535}){
        for(int id:{62,138,141,142,143,144,157,158,159,572,584,734,735,736,737,738,739,740,741,742,743,744}){
            game->location=Location::Jungle;
            land.pending=2;land.order=Verb::Walk;
            land.finish(game->hero,game->location);
            CHECK(game->location==Location::Grove);
            visit.pause=0;
            land.step(game->hero,game->location);
            int action=visit.motion==visit.ToTree?201:visit.ape.pose==8?244+int(visit.ape.facing):0;
            game->location=id>=734?Location::Sanctuary:id>=572?Location::Pond:Location::Plaza;
            land.text.clear();water.talks=count;
            land.pending=id;land.order=Verb::Talk;
            land.finish(game->hero,game->location);
            CHECK(!land.text.empty()&&land.text.current().text==departure::lines.at("pondHello")[0]);
            land.text.advance();
            int choice=-1;
            for(int i=0;i<6;++i)
                if(land.text.current().text==departure::lines.at("pondTalk"+std::to_string(i))[0])choice=i;
            if(land.text.current().text==departure::lines.at("pondHurry")[0])choice=6;
            CHECK(choice>=0&&water.talks==(id==62?8:(count+1)&0xffff));
            if(trace)std::cout<<id<<' '<<count<<' '<<visit.variant<<' '<<action<<' '<<choice<<' '
                              <<water.talks<<' '<<rng.first<<' '<<rng.second<<'\n';
            land.text.clear();
        }
    }
}
static void villageGestures(bool trace){
    auto game=debug::create(debug::destinations[debug::GuideStart]);
    std::unique_ptr<Coast> copy;
    for(int tick=0;tick<3600;++tick){
        game->step();
        auto& atlas=game->landing.atlas;
        auto& t=atlas.tribe;
        auto& rng=atlas.caves.random;
        CHECK(t.gesturing>=0&&t.gesturing<3);
        if(tick==17){
            auto data=saveGame(*game);
            auto first=data.find(" GESTURE "),last=data.find(" PLAZA ");
            CHECK(first!=std::string::npos&&last!=std::string::npos&&last>first);
            auto old=data.substr(0,first),tail=data.substr(last);
            CHECK(loadGame(old+tail));
            for(auto bad:{" 3 1"," -1 1"," 0 0"," 0 154"})
                CHECK(!loadGame(old+" GESTURE"+bad+tail));
            copy=loadGame(data);
            CHECK(copy&&saveGame(*copy)==data);
        }else if(copy){
            copy->step();
            auto& restored=copy->landing.atlas;
            CHECK(restored.tribe.gesturing==t.gesturing&&restored.tribe.gestureTicks==t.gestureTicks);
            CHECK(restored.caves.random==rng);
        }
        if(trace&&tick%3==0)
            std::cout<<tick/3<<' '<<5-t.gesturing<<' '<<t.hostPose(t.gesturing,false,true)<<' '
                     <<(t.gestureTicks-3)*2<<' '<<rng.first<<' '<<rng.second<<'\n';
    }
    auto& a=game->landing.atlas;
    auto random=a.caves.random;
    a.tribe.leaveVillage();
    CHECK(a.tribe.gesturing==-1&&!a.tribe.gestureTicks);
    game->step();
    random(4);
    CHECK(a.tribe.gesturing==2&&a.caves.random==random);
}
static void villageEntries(bool trace){
    for(bool welcome:{false,true}){
        auto game=debug::create(debug::destinations[debug::VillageStart]);
        auto& land=game->landing;
        auto& hero=game->hero;
        auto& tribe=land.atlas.tribe;
        tribe.accepted=welcome;
        game->location=Location::North;
        land.pending=78;land.order=Verb::Walk;
        land.finish(hero,game->location);
        CHECK(game->location==Location::Village&&land.atlas.entryWalk);
        int tick=0;
        for(;tick<300;++tick){
            if(trace&&tick%3==0)
                std::cout<<78<<' '<<tick<<' '<<hero.pos.x<<' '<<hero.pos.y<<' '<<int(hero.facing)<<std::endl;
            if(welcome){
                CHECK(land.text.empty()==(tick<66));
                if(tick==66)CHECK(tribe.phase==tribe.Favor&&!hero.path.empty());
                if(trace&&tick%3==0&&tick>=3){
                    for(int i=0;i<3;++i){
                        auto p=tribe.hostPosition(i);
                        std::cout<<5-i<<' '<<tick<<' '<<p.x<<' '<<p.y<<' '<<!land.text.empty()<<std::endl;
                    }
                }
            }
            if(!land.atlas.entryWalk)break;
            land.step(hero,game->location);
        }
        CHECK(!land.atlas.entryWalk&&hero.path.empty());
        CHECK((hero.pos==(welcome?Point{437,136}:Point{506,133})));
        CHECK(tick==(welcome?102:81));
        if(welcome){
            CHECK(tribe.phase==tribe.Favor&&!land.text.empty());
        }else{
            game->location=Location::North;
            land.pending=78;land.order=Verb::Walk;
            land.finish(hero,game->location);
            for(int t=0;t<3;++t)land.step(hero,game->location);
            CHECK(land.atlas.entryWalk&&hero.walkFrame>=0);
            const auto before=hero.pos;
            land.click({128,132},false,hero,game->actions,320,game->location);
            CHECK(!land.atlas.entryWalk&&hero.walkFrame==-1&&hero.pos==before);
        }
    }
}
static void plazaEntries(bool trace){
    for(int id:{64,733}){
        auto game=debug::create(debug::destinations[debug::EarStart]);
        auto& land=game->landing;
        auto& hero=game->hero;
        game->location=id==64?Location::East:Location::Sanctuary;
        land.atlas.visitor.plazaSeen=true;
        land.atlas.gate.latched=id==733;
        land.pending=id;land.order=Verb::Walk;
        land.finish(hero,game->location);
        CHECK(game->location==Location::Plaza&&land.atlas.entryWalk);
        CHECK((hero.pos==(id==64?Point{167,126}:Point{813,85})));
        int tick=0;
        for(;tick<150;++tick){
            if(trace&&tick%3==0)
                std::cout<<id<<' '<<tick<<' '<<hero.pos.x<<' '<<hero.pos.y<<' '<<int(hero.facing)<<std::endl;
            if(!land.atlas.entryWalk)break;
            land.step(hero,game->location);
        }
        CHECK(tick==(id==64?21:48));
        CHECK(!land.atlas.entryWalk&&hero.path.empty());
        CHECK((hero.pos==(id==64?Point{224,136}:Point{790,104})));
        game->location=id==64?Location::East:Location::Sanctuary;
        land.pending=id;land.order=Verb::Walk;
        land.finish(hero,game->location);
        for(int t=0;t<3;++t)land.step(hero,game->location);
        CHECK(land.atlas.entryWalk&&hero.walkFrame>=0);
        const auto before=hero.pos;
        land.click({190,132},false,hero,game->actions,id==64?0:640,game->location);
        CHECK(!land.atlas.entryWalk&&hero.walkFrame==-1&&hero.pos==before);
    }
}
int main(int argc,char** argv){
    if(argc==2&&std::string_view(argv[1])=="--entradas-plaza"){plazaEntries(true);return 0;}
    if(argc==2&&std::string_view(argv[1])=="--entradas-aldea"){villageEntries(true);return 0;}
    if(argc==2&&std::string_view(argv[1])=="--gestos-aldea"){villageGestures(true);return 0;}
    if(argc==2&&std::string_view(argv[1])=="--azar-isla"){islandRandom(true);return 0;}
    if(argc==2&&std::string_view(argv[1])=="--trepa"){monkeyClimb(true);return 0;}
    if(argc==2&&std::string_view(argv[1])=="--alimentar"){monkeyFeeding(true);return 0;}
    monkeyFeeding(false);
    monkeyClimb(false);
    monkeyMapSave();
    islandRandom(false);
    villageGestures(false);
    villageEntries(false);
    plazaEntries(false);
    if(argc==2&&std::string_view(argv[1])=="--manija"){checkHandle(true);return 0;}
    checkHandle(false);
    if(argc==2&&std::string_view(argv[1])=="--reloj-meathook"){houseClock(true);return 0;}
    houseClock(false);
    checkCrackEntrance();
    checkIslandList();
    checkIslandOrder();
    checkHistoricalPage();
    checkPrologue();
    checkBobIdle();
    checkReturnTitles();
    checkRoadPursuit();
    checkRoadCoins();
    checkSkyShow();
    checkChurchExit();
    using enum Location;
    Coast game;
    checkFireflies(game.screen);
    checkEndingMusic(game);
    checkSeaBirds();
    checkVultures();
    checkBeachVisit();
    checkOpticRooms();
    checkIdolGesture();
    checkSanctuary();
    checkPlazaNames();
    checkPlazaVisit();
    checkHerman();
    checkFlights(game.screen);
    checkRetries(game.screen);
    checkPortrait(game.screen);
    game.key('v');
    auto old=saveGame(game);
    auto endStew=old.size()-1;
    for(int i=0;i<172;++i)endStew=old.rfind(' ',endStew-1);
    auto startStew=old.rfind(' ',endStew-1);
    old.erase(startStew,endStew-startStew);
    old.replace(5,2,"22");
    CHECK(loadGame(old));
    auto endShip=old.size()-1;
    for(int i=0;i<171;++i)endShip=old.rfind(' ',endShip-1);
    auto startShip=old.rfind(' ',endShip-1);
    old.erase(startShip,endShip-startShip);
    old.replace(5,2,"21");
    CHECK(loadGame(old));
    auto endCabin=old.size()-1;
    for(int i=0;i<164;++i)endCabin=old.rfind(' ',endCabin-1);
    auto startCabin=endCabin;
    for(int i=0;i<7;++i)startCabin=old.rfind(' ',startCabin-1);
    old.erase(startCabin,endCabin-startCabin);
    old.replace(5,2,"20");
    CHECK(loadGame(old));
    auto endStan=old.size()-1;
    for(int i=0;i<149;++i)endStan=old.rfind(' ',endStan-1);
    auto startStan=endStan;
    for(int i=0;i<15;++i)startStan=old.rfind(' ',startStan-1);
    old.erase(startStan,endStan-startStan);
    old.replace(5,2,"19");
    CHECK(loadGame(old));
    auto endCredit=old.size()-1;
    for(int i=0;i<139;++i)endCredit=old.rfind(' ',endCredit-1);
    auto startCredit=endCredit;
    for(int i=0;i<10;++i)startCredit=old.rfind(' ',startCredit-1);
    old.erase(startCredit,endCredit-startCredit);
    old.replace(5,2,"18");
    CHECK(loadGame(old));
    auto endHouse=old.size()-1;
    for(int i=0;i<116;++i)endHouse=old.rfind(' ',endHouse-1);
    auto startHouse=endHouse;
    for(int i=0;i<23;++i)startHouse=old.rfind(' ',startHouse-1);
    old.erase(startHouse,endHouse-startHouse);
    old.replace(5,2,"17");
    CHECK(loadGame(old));
    auto endGrog=old.size()-1;
    for(int i=0;i<106;++i)endGrog=old.rfind(' ',endGrog-1);
    auto startGrog=endGrog;
    for(int i=0;i<10;++i)startGrog=old.rfind(' ',startGrog-1);
    old.erase(startGrog,endGrog-startGrog);
    old.replace(5,2,"16");
    CHECK(loadGame(old));
    auto endCrew=old.size()-1;
    for(int i=0;i<104;++i)endCrew=old.rfind(' ',endCrew-1);
    auto startCrew=old.rfind(' ',old.rfind(' ',endCrew-1)-1);
    auto invalidCrew=old;
    invalidCrew[startCrew+1]='1';
    CHECK(!loadGame(invalidCrew));
    old.erase(startCrew,endCrew-startCrew);
    old.replace(5,2,"15");
    CHECK(loadGame(old));
    auto endLetter=old.size()-1;
    for(int i=0;i<103;++i)endLetter=old.rfind(' ',endLetter-1);
    auto startLetter=old.rfind(' ',endLetter-1);
    auto forged=old;
    forged[startLetter+1]='1';
    CHECK(!loadGame(forged));
    old.erase(startLetter,endLetter-startLetter);
    old.replace(5,2,"14");
    CHECK(loadGame(old));
    auto endMeeting=old.size()-1;
    for(int i=0;i<102;++i)endMeeting=old.rfind(' ',endMeeting-1);
    auto startMeeting=old.rfind(' ',endMeeting-1);
    old.erase(startMeeting,endMeeting-startMeeting);
    old.replace(5,2,"13");
    CHECK(loadGame(old));
    auto endJail=old.size()-1;
    for(int i=0;i<92;++i)endJail=old.rfind(' ',endJail-1);
    auto startJail=endJail;
    for(int i=0;i<10;++i)startJail=old.rfind(' ',startJail-1);
    old.erase(startJail,endJail-startJail);
    old.replace(5,2,"12");
    CHECK(loadGame(old));
    auto endOffice=old.size()-1;
    for(int i=0;i<90;++i)endOffice=old.rfind(' ',endOffice-1);
    auto startOffice=old.rfind(' ',old.rfind(' ',endOffice-1)-1);
    old.erase(startOffice,endOffice-startOffice);
    old.replace(5,2,"11");
    CHECK(loadGame(old));
    auto afterYard=old.size()-1;
    for(int i=0;i<83;++i)afterYard=old.rfind(' ',afterYard-1);
    auto beforeYard=afterYard;
    for(int i=0;i<7;++i)beforeYard=old.rfind(' ',beforeYard-1);
    old.erase(beforeYard,afterYard-beforeYard);
    old.replace(5,2,"10");
    CHECK(loadGame(old));
    auto afterCarla=old.size()-1;
    for(int i=0;i<78;++i)afterCarla=old.rfind(' ',afterCarla-1);
    auto beforeCarla=afterCarla;
    for(int i=0;i<5;++i)beforeCarla=old.rfind(' ',beforeCarla-1);
    old.erase(beforeCarla,afterCarla-beforeCarla);
    old.replace(5,2,"9");
    CHECK(loadGame(old));
    auto afterRecord=old.size()-1;
    for(int i=0;i<60;++i)afterRecord=old.rfind(' ',afterRecord-1);
    auto beforeRecord=afterRecord;
    for(int i=0;i<5;++i)beforeRecord=old.rfind(' ',beforeRecord-1);
    auto invalid=old;
    invalid.replace(beforeRecord,afterRecord-beforeRecord," 1 0 0 0 0");
    CHECK(!loadGame(invalid));
    old.erase(beforeRecord,afterRecord-beforeRecord);
    old[5]='8';
    CHECK(loadGame(old));
    auto stop=old.size()-1;
    for(int i=0;i<48;++i)stop=old.rfind(' ',stop-1);
    auto before=stop;
    for(int i=0;i<12;++i)before=old.rfind(' ',before-1);
    old.erase(before,stop-before);
    old[5]='7';
    CHECK(loadGame(old));
    auto end=old.size()-1;
    for(int i=0;i<40;++i)end=old.rfind(' ',end-1);
    auto tail=old.substr(end);
    old.erase(end);
    for(int i=0;i<8;++i)old.erase(old.rfind(' '));
    old[5]='6';
    CHECK(loadGame(old+tail));
    for(int i=0;i<5;++i)old.erase(old.rfind(' '));
    old[5]='5';
    CHECK(loadGame(old+tail));
    for(int i=0;i<8;++i)old.erase(old.rfind(' '));
    old[5]='4';
    old+=tail;
    CHECK(loadGame(old));
    auto kitchenData=old.substr(old.size()-25);
    for(int i=0;i<40;++i)old.erase(old.rfind(' '));
    old[5]='3';
    CHECK(loadGame(old+kitchenData));
    for(int i=0;i<9;++i)old.erase(old.rfind(' '));
    old[5]='2';
    CHECK(loadGame(old));
    old[5]='1';
    for(int i=0;i<2;++i)old.erase(old.rfind(' '));
    CHECK(loadGame(old));
    walk(game,{300,72},Island);
    CHECK(game.hero.pos==island::approach868);
    CHECK(nearest(island::walkmap,{92,51}).area<43);
    CHECK(!island::landmark({92,51}));
    {
        auto shortcut=loadGame(saveGame(game));
        CHECK(shortcut&&!shortcut->housePath.discovered);
        shortcut->hero.pos=island::approach866;
        shortcut->housePath.discovered=true;
        shortcut=loadGame(saveGame(*shortcut));
        CHECK(shortcut&&shortcut->housePath.discovered);
        CHECK(island::landmark({94,47},true)->id==island::HiddenTrail);
        auto& map=island::HousePath::openMap();
        for(int i=43;i<=45;++i)CHECK(!map.areas[i].blocked()&&island::walkmap.areas[i].blocked());
        shortcut->click({94,47});
        for(int i=0;i<20&&!shortcut->housePath.moving();++i)shortcut->step();
        CHECK(shortcut->housePath.moving()&&saveGame(*shortcut).empty());
        auto path=shortcut->hero.path;
        shortcut->click({134,86});shortcut->skip();
        CHECK(shortcut->hero.path==path);
        for(int i=0;i<60&&shortcut->location==Island;++i)shortcut->step();
        CHECK(shortcut->location==Master&&!shortcut->trail.room());
        for(int i=0;i<60;++i)shortcut->step();
        CHECK(shortcut->hero.path.empty());
        checkSave(*shortcut);
        walk(*shortcut,{10,110},Island,120);
        CHECK(shortcut->hero.pos==island::approach866);
        checkSave(*shortcut);
        shortcut->trail.start();
        shortcut->click({94,47});
        for(int i=0;i<100&&shortcut->location==Island;++i)shortcut->step();
        CHECK(shortcut->location==Master&&shortcut->trail.room()==61);
        shortcut->step();
        CHECK(shortcut->visitAtHouse.blocking());
    }
    checkSave(game);
    walk(game,{135,86},Clearing);
    CHECK(!game.circusDiscovered&&game.screen.camera==176);
    checkSave(game);
    {
        auto route=loadGame(saveGame(game));
        CHECK(route);
        route->click({8,118});
        for(int i=0;i<300&&!route->hero.path.empty();++i)route->step();
        auto foot=route->hero.pos;
        CHECK(foot.x>200&&foot.x<215&&nearest(clearing::scene.map,foot).area==6);
        CHECK(route->circusDiscovered&&!route->pending&&route->screen.camera>0&&route->screen.camera<176);
        auto record=saveGame(*route);
        auto tag=record.find(" @CLEARING ");
        CHECK(tag!=std::string::npos&&!loadGame(record.substr(0,tag)+" @CLEARING 177 0"));
        CHECK(!loadGame(record.substr(0,tag)+" @CLEARING 30 176"));
        auto resumed=loadGame(record);
        CHECK(resumed&&resumed->hero.pos==foot&&saveGame(*resumed)==record);
        auto flagsRun=loadGame(record);
        CHECK(flagsRun);
        checkClearingFlags(*flagsRun);
        for(int i=0;i<32;++i){
            route->step();resumed->step();
            CHECK(resumed->screen.camera==route->screen.camera&&resumed->hero.pos==foot);
        }
        CHECK(resumed->screen.camera==0);
        walk(*resumed,{184,118},Clearing);
        CHECK(resumed->hero.pos.x==184);
        walk(*resumed,{310,94},Clearing);
        CHECK(resumed->hero.pos.x>228&&resumed->screen.camera==176);
        walk(*resumed,{300,115},Island);
        CHECK(saveGame(*resumed).find(" @FLAGS ")==std::string::npos);
        resumed->click({135,86});
        for(int i=0;i<560&&resumed->location==Island;++i)resumed->step();
        clearing::Flags start;
        start.step();
        CHECK(resumed->location==Clearing&&resumed->flags==start);
        CHECK(clearing::cameraTarget(228,176)==176&&clearing::cameraTarget(228,0)==0);
    }
    walk(game,{39,118},Clearing);
    CHECK(game.circusDiscovered&&game.screen.camera==0);
    // El extremo x=215 aún pertenece a la zona 4. La primera petición de
    // mirar la carpa se cancela al cruzar la curva, la siguiente se ejecuta.
    CHECK(game.hero.pos.x==215);
    game.key('l');
    walk(game,{93,60},Clearing,130);
    CHECK(game.talk.pages.empty()&&game.hero.pos.x>200&&game.hero.pos.x<215);
    CHECK(game.actions.selected==Verb::Walk&&!game.pending);
    game.key('l');
    walk(game,{93,60},Clearing,130);
    CHECK(!game.talk.pages.empty()&&game.talk.pages.current().text==U"Creo que está pasando algo allí dentro.");
    game.talk.pages.clear();
    walk(game,{310,94},Clearing);
    CHECK(game.screen.camera==176);
    walk(game,{300,115},Island);
    CHECK(game.circusDiscovered);
    checkSave(game);
    walk(game,{230,14},Shore);
    CHECK((game.hero.pos==Point{22,134}));
    game.key('l');
    walk(game,{70,48},Shore,2);
    CHECK(game.talk.pages.current().text==U"Recargado, pero de forma alegre.");
    game.talk.pages.clear();
    walk(game,{265,94},Shore);
    CHECK(game.pole.phase==shore::Pole::Phase::Perched);
    checkSave(game);
    walk(game,{264,122},Shore);
    CHECK(game.pole.phase==shore::Pole::Phase::Ground);
    walk(game,{8,138},Island);
    CHECK(game.hero.pos==island::approach865);
    walk(game,{75,118},Lookout);
    checkSave(game);
    walk(game,{300,72},Island);
    walk(game,{66,124},Dock);
    CHECK((game.hero.pos==Point{307,133}));
    {
        fortune::Shop seer;
        auto& screen=game.screen;screen.camera=0;
        screen.palette=fortune::scene.colors;
        screen.background(fortune::background,0);
        auto before=screen.pixels[122*320+249];
        seer.draw(screen,false);
        CHECK(screen.pixels[122*320+249]==before);
        seer.interact(391,Verb::Take);
        seer.draw(screen,false);
        CHECK(seer.chicken&&screen.pixels[122*320+249]!=before);
        seer.pages.clear();seer.start(false,false);
        auto choose=[&](BranchDialogue& dialog,const std::string& key){
            dialog.pages.clear();
            auto it=std::find(dialog.menu.begin(),dialog.menu.end(),key);
            CHECK(it!=dialog.menu.end());
            int choice=int(it-dialog.menu.begin());
            if(&dialog==&seer)seer.choose(choice);
            else static_cast<hook::House&>(dialog).choose(choice);
        };
        choose(seer,"intro");choose(seer,"luck");choose(seer,"palm");choose(seer,"refuse");
        choose(seer,"voyage");choose(seer,"yes");CHECK(seer.vision==1);
        seer.pages.clear();seer.start(false,false);choose(seer,"hello");
        CHECK(seer.vision==1&&seer.menu.empty());
        seer.pages.clear();seer.start(true,true);choose(seer,"back");
        CHECK(seer.vision==2&&seer.menu.empty());
        // LS 210: primera visita, regreso y dos visiones en una sola visita.
        using Shop=fortune::Shop;
        isla::ScriptRandom seerDraw;
        {
            // LS 202 y 210 en paralelo. research/reloj_adivina.py
            Shop idle;
            isla::ScriptRandom rng;
            idle.enter(false,rng);
            idle.menu={"intro","leave"};
            for(int t=0;t<=306;++t){
                idle.step(screen,game.hero,false,false,true,rng);
                if(t==0)CHECK((rng==isla::ScriptRandom{3728078728u,2663895483u}));
                if(t==150)CHECK((rng==isla::ScriptRandom{3204830099u,1693390681u}));
                if(t==153)CHECK((rng==isla::ScriptRandom{3549659676u,1701415375u}));
                if(t==306)CHECK((rng==isla::ScriptRandom{308203850u,1257739557u}));
            }
        }
        auto checkVision=[&](bool first,bool trials){
            Shop v;v.trials=trials;v.inside=true;v.predict(first);
            auto original=fortune::scene.colors;
            int rise=0,sink=0,appear=0,vanish=0,steps=0;
            while(v.active()&&++steps<10000){
                auto e=v.effect();
                int left=v.pages.current().duration;
                int index=-1,zero=-1;
                if(e==Shop::Rise||e==Shop::Sink){
                    ++(e==Shop::Rise?rise:sink);
                    int t=24-left;
                    CHECK(v.water.pos.y==(e==Shop::Rise?124-std::min(t,19):105+std::min(t,19)));
                    if((t>=6&&t<10)||(t>=14&&t<18)){
                        constexpr int ink[]={1,9,3,1},black[]={0,1,9,0};
                        index=ink[(t-6)%8];zero=black[(t-6)%8];
                    }
                }else if(e==Shop::Return||e==Shop::Vanish){
                    ++(e==Shop::Return?appear:vanish);
                    int t=(e==Shop::Return?4:19)-left;
                    CHECK(v.visible==(e==Shop::Return?t>=2:t<2));
                    if(t>=0&&t<4){
                        constexpr int ink[]={2,10,15,2},black[]={0,2,10,0};
                        index=ink[t];zero=black[t];
                    }
                }
                auto colors=v.palette(original);
                if(index<0)CHECK(colors==original);
                else CHECK(colors[0]==original[zero]&&colors[1]==original[index]&&colors[255]==original[index]);
                v.step(screen,game.hero,trials,false,true,seerDraw);
            }
            CHECK(!v.active()&&rise==24&&sink==24&&appear==(first?0:64)&&vanish==19);
            CHECK(!v.visible&&v.water.pos.y==124&&v.vision==(trials?2:1));
        };
        checkVision(true,false);checkVision(false,true);checkVision(true,true);
        seer.inside=true;
        for(int i=0;i<2000&&seer.palette(fortune::scene.colors)==fortune::scene.colors;++i)
            seer.step(screen,game.hero,true,true,true,seerDraw);
        CHECK(seer.effect()==Shop::Return);
        seer.skip();
        CHECK(!seer.active()&&seer.palette(fortune::scene.colors)==fortune::scene.colors&&!seer.visible);
        hook::House h;
        h.greet(false);choose(h,"sign");choose(h,"pirate");choose(h,"sorry");choose(h,"laugh");choose(h,"show");
        CHECK(h.tattoo&&h.named&&h.sign);
        choose(h,"tattoo");choose(h,"mistake");CHECK(h.phase==hook::House::Phase::Exit);
        for(auto plan:{"ideas","wait","gather","surrender"}){
            hook::House recruit;
            recruit.news=true;recruit.greet(false);choose(recruit,"news");choose(recruit,plan);
            CHECK(!recruit.recruited&&recruit.phase==hook::House::Phase::Challenge);
        }
    }
    std::cout<<"OK island\n";
}
