#include "game/partida.hpp"
#include <cstdlib>
#include <iomanip>
#include <iostream>
using namespace lookout;
#define CHECK(test) do{if(!(test)){std::cerr<<"Error "<<__LINE__<<" "<<#test<<"\n";std::exit(1);}}while(0)

#include "pintado.hpp"

// Inspeccionar la salida compuesta por Coast, con su cámara y los actores.
// --rgb imprime recortes para contrastarlos con BM, OI y PA de los discos.
static bool trace=false;
static int sample(Coast& game,int object,int step,Point origin,Bitmap image,bool present=true){
    game.draw();
    auto& screen=game.screen;
    const auto& room=*findRoom(int(game.location));
    int changed=0,visible=0;
    if(trace)std::cout<<int(game.location)<<' '<<object<<' '<<step<<' '<<screen.camera<<' '<<std::hex<<std::setfill('0');
    for(int y=0;y<image.height;++y)for(int x=0;x<image.width;++x){
        const int u=x+origin.x,v=y+origin.y;
        CHECK(u>=screen.camera&&u<screen.camera+320);
        auto pixel=screen.pixels[v*320+u-screen.camera];
        auto bg=room.colors[room.background.pixels[v*room.background.width+u]];
        auto tile=room.colors[image.pixels[y*image.width+x]];
        if(trace)std::cout<<std::setw(6)<<(pixel&0xffffff);
        if(bg!=tile){
            ++changed;
            visible+=pixel==(present?bg:tile);
        }
    }
    if(trace)std::cout<<std::dec<<'\n';
    CHECK(changed>0);
    return visible;
}

static void crossing(){
    for(bool seated:{false,true}){
        auto world=std::make_unique<Coast>();
        auto& g=*world;
        g.location=Location::Bar;
        if(seated)g.barTalk.memory.trials.fill(tavern::Progress::Acquired);
        auto& s=g.screen;
        s.camera=320;s.palette=bar::palette;s.mask=bar::foreground;
        const auto& guest=seated?g.seated:g.town.pirates;
        for(int y:{110,guest.pos.y,140}){
            g.hero.pos={guest.pos.x,y};g.hero.facing=Front;
            int zone=nearest(bar::scene.map,g.hero.pos).area;
            int depth=bar::scene.map.areas.at(zone).depth;
            auto drawHero=[&]{g.hero.render(s,0,255,depth);};
            // Las dos ramas se comparan con su pose de entrada, al margen
            // del reloj de la conversación posterior del cocinero.
            auto drawGuest=[&]{
                if(seated)guest.render(s,0,255,0,false,nullptr,7);
                // La máscara 1 recorta las piernas de los tres piratas tras la mesa.
                else guest.render(s,0,255,1,false,nullptr,1,0,Actor::OverlayTime::script(0));
            };
            s.pixels.fill(0);
            g.drawTownActors(bar::scene,false,drawHero);
            auto actual=std::make_unique<decltype(s.pixels)>(s.pixels);
            if(trace){
                std::cout<<28<<' '<<(seated?6:3)<<' '<<y<<' '<<s.camera<<' '<<std::hex<<std::setfill('0');
                for(int i=0;i<320*144;++i)std::cout<<std::setw(6)<<(s.pixels[i]&0xffffff);
                std::cout<<std::dec<<'\n';
            }
            s.pixels.fill(0);
            if(y<=guest.pos.y){drawHero();drawGuest();}else{drawGuest();drawHero();}
            CHECK(s.pixels==*actual);
            s.pixels.fill(0);
            if(y<=guest.pos.y){drawGuest();drawHero();}else{drawHero();drawGuest();}
            CHECK(s.pixels!=*actual);
        }
    }
}

static void kitchen(){
    auto world=std::make_unique<Coast>();
    auto& game=*world;
    game.key('v');
    game.location=Location::Kitchen;
    game.hero.pos={156,126};
    game.food.outside=true;
    for(const auto& item:galley::scene.objects){
        const int slot=Kitchen::item(item.id);
        if(slot<0)continue;
        auto& image=galley::tiles.at(item.id);
        int expected=slot==Kitchen::Meat?96:slot==Kitchen::Pan?102:53;
        CHECK(sample(game,item.id,0,item.origin,image)==expected);
        game.food.place[slot]=Kitchen::Bag;
        CHECK(sample(game,item.id,1,item.origin,image,false)==expected);
        game.food.place[slot]=Kitchen::Counter;
    }
}

static void office(){
    using O=estate::Office;
    auto world=std::make_unique<Coast>();
    auto& game=*world;
    game.key('v');
    game.location=Location::Foyer;
    game.screen.camera=128;
    auto& scene=game.office;
    scene.start();
    while(O::sequence[scene.index].beat!=O::Crash)++scene.index;
    scene.begin(game.estateState,game.hero,game.screen,game.effects);
    for(int t=0;t<=93;++t){
        CHECK(game.estateState.raided==(t==93));
        CHECK((O::sequence[scene.index].beat==O::Crash)==(t<93));
        if(t<93&&t%3==0){
            int visible=sample(game,996,t,{248,32},estate::foyer::img996,false);
            // Al inicio el traje 122 reconstruye la pared sobre la imagen 996.
            if(!t)CHECK(visible==0);
            if(t>=45)CHECK(visible>0);
        }
        if(t<39)CHECK(!game.effects.playing(sounds::effect0034));
        if(t==39)CHECK(game.effects.playing(sounds::effect0034));
        if(t==93)CHECK(sample(game,885,t,{248,32},estate::foyer::img885,false)>0);
        game.step();
    }
}

static void altar(){
    using W=departure::Wedding;
    auto world=std::make_unique<Coast>();
    auto& g=*world;
    g.key('v');
    g.location=Location::Altar;
    g.hero.pos=W::heroGoal;
    g.hero.facing=Right;
    auto& w=g.landing.atlas.wedding;
    auto& d=g.landing.text;
    w.revealed=true;
    w.start(W::Dress);
    for(int t=0;t<234;++t){
        CHECK(w.phase==W::Dress&&w.tick==t&&d.empty());
        if(t%3==0||t==200||t==233){
            int visible=sample(g,967,t,{112,88},departure::altar::img967,t<201);
            if(t>=201)CHECK(visible>0);
        }
        g.step();
    }
    CHECK(w.phase==W::Escape&&!d.empty());
    CHECK(d.current().text==departure::lines.at("altar0734").front());
    CHECK(sample(g,967,234,{112,88},departure::altar::img967,false)>0);
    for(int i=0;i<30;++i)g.step();
    CHECK(w.tick==0&&!d.empty());
    w.skip(g.hero,d);
    CHECK(w.phase==W::Ending);
    CHECK(sample(g,967,264,{112,88},departure::altar::img967,false)>0);
}

static void chase(bool report){
    using W=departure::Wedding;
    W scene;
    Actor hero{guybrush,W::heroGoal,Right,{}};
    Location where=Location::Altar;
    Dialogue text;
    scene.revealed=true;
    scene.start(W::Escape);
    for(int t=1;t<=450&&scene.phase!=W::Ending;++t){
        text.clear();
        scene.step(hero,where,text);
        if(report){
            auto& walker=scene.leaving;
            std::cout<<t<<' '<<int(scene.phase-W::Escape)<<' '
                     <<hero.pos.x<<' '<<hero.pos.y<<' '<<int(hero.facing)<<' '
                     <<walker.feet.x<<' '<<walker.feet.y<<' '<<int(walker.facing)<<'\n';
        }
    }
    CHECK(scene.phase==W::Ending);
    CHECK((hero.pos==Point{136,132})&&hero.facing==Right&&hero.path.empty());
    CHECK((scene.leaving.feet==Point{340,105}));
}

static void robberies(bool report){
    using O=estate::Office;
    for(int variant=0;variant<3;variant++){
        auto g=std::make_unique<Coast>();
        g->key('v');
        g->location=Location::Foyer;
        g->screen.camera=8;
        g->hero.pos={170,97};g->hero.facing=Right;
        auto& yard=g->estateState;
        yard.vase=variant==1;yard.vaseGone=variant==2;
        yard.study=true;
        auto& scene=g->office;
        scene.start();
        int t=0,last=-1,commands=0,fall=-1;
        while(scene.active()){
            CHECK(t<7000);
            auto beat=O::sequence[scene.index].beat;
            bool walking=beat==O::Enter||beat==O::Patrol||beat==O::Follow||beat==O::Vase||beat==O::Reach||
                         beat==O::Return||beat==O::Away||beat==O::WalkBooks||beat==O::WalkBack;
            if(scene.index!=last){
                g->draw();
                CHECK(saveGame(*g).empty());
                commands+=beat==O::Order;
                if(beat==O::Crash)fall=t;
                if(variant==2)CHECK(beat!=O::Vase&&beat!=O::Return&&beat!=O::Reach);
                if(report)std::cout<<"room "<<variant<<' '<<scene.index<<' '<<t<<' '<<g->screen.camera<<' '<<scene.fx.noisy<<' '<<O::sequence[scene.index].text<<'\n';
            }
            last=scene.index;
            g->step();
            ++t;
            if(report&&variant==0&&walking&&t%3==0){
                auto& actor=scene.walk.actor;
                std::cout<<"path "<<last<<' '<<actor.pos.x<<' '<<actor.pos.y<<' '<<int(actor.facing)<<'\n';
            }
            if(fall>=0)CHECK(yard.raided==(t-fall>=93));
        }
        CHECK(commands==18&&yard.raided&&!yard.vase&&yard.vaseGone==(variant!=1));
        CHECK(g->screen.camera==320&&!scene.fx.noisy);
        if(variant)continue;
        g->talk.pages.clear();g->prison.file=true;
        g->screen.camera=152;
        g->hero.pos={316,126};g->hero.facing=Back;
        auto& theft=g->theft;
        theft.start();
        int frames=0,visible=0;
        for(int i=0;theft.active();++i){
            CHECK(i<3000);
            if(theft.index==estate::Theft::windowIndex){
                ++frames;
                visible+=theft.fx.pose==13;
            }
            if(!theft.tick)g->draw();
            g->step();
        }
        CHECK(frames==105&&visible==18&&g->meeting.active()&&g->prison.idol&&!g->prison.file);
    }
}

// Entrada de la sonda de los discos. Cada fila usa dos registros iniciales
// conocidos para poder detectar un sorteo omitido o desplazado de ciclo.
static void dispatch(){
    int script,value;
    unsigned first,second;
    while(std::cin>>script>>first>>second>>value){
        estate::OfficeEffects fx;
        audio::Effects audio;
        fx.rolls={first,second};
        if(script==218){
            estate::OfficeOrder order;
            int t=0;
            while(!order.step(fx,value)){
                if(order.left==1)std::cout<<t+1<<' ';
                CHECK(++t<220);
            }
        }else if(script==219||script==207){
            if(script==219)fx.burst(8,value);
            else {fx.start();fx.noisy=false;fx.step(value,audio);}
            std::cout<<fx.pose<<' '<<fx.pos.x<<' '<<fx.pos.y<<' '<<fx.ticks<<' '<<fx.gap<<' ';
        }else if(script==208){
            for(int t=0;t<200;++t){
                const int before=fx.sound;
                fx.stepSound(audio);
                if(fx.playing)audio.stop(*fx.playing);
                if(before!=fx.sound){
                    std::cout<<t<<' '<<fx.sound<<' ';
                    if(!fx.sound){std::cout<<fx.soundTicks<<' ';break;}
                }
            }
        }else if(script==220){
            int camera=int(first);
            for(int t=1;;++t){
                CHECK(t<400);
                int before=camera;
                if(fx.pan(t,value,camera,audio)){std::cout<<t<<' ';break;}
                if(camera!=before)std::cout<<camera<<' ';
            }
        }else CHECK(false);
        std::cout<<fx.rolls.first<<' '<<fx.rolls.second<<'\n';
    }
}

static void forestDoors(bool report){
    auto g=std::make_unique<Coast>();
    int visits=0;
    for(int number=201;number<=220;++number){
        for(int id:{666,668,669}){
            g->forest.eastBank=number==207&&id==668;
            g->forest.ravineOpen=number==209&&id==668;
            const auto& room=*g->forest.get(number).room;
            for(const auto& object:room.objects){
                if(object.id!=id)continue;
                ++visits;
                auto& actor=g->hero;
                auto& walk=g->forestPath;
                walk.enter(actor,room,object);
                auto sample=[&](int t){
                    if(report)std::cout<<number<<' '<<id<<' '<<t<<' '<<actor.pos.x<<' '
                        <<actor.pos.y<<' '<<int(actor.facing)<<' '<<walk.area(actor,room)<<'\n';
                };
                sample(0);
                CHECK(actor.facing==Direction(object.facing^1));
                if(id==666){CHECK(actor.path.empty());continue;}
                const int cycles=id==668?4:6;
                for(int i=1;i<=cycles;++i){
                    auto before=actor.pos;
                    for(int t=0;t<2;++t){
                        walk.step(actor,room);
                        CHECK(actor.pos==before);
                    }
                    walk.step(actor,room);
                    sample(i);
                    CHECK(actor.pos.y==before.y);
                }
                CHECK(actor.path.empty());
                CHECK(actor.pos.x==(id==668?294:27));
            }
        }
    }
    CHECK(visits==47);
}

static void sceneOrders(){
    auto g=std::make_unique<Coast>();
    g->actions.selected=g->pendingAction=g->landing.order=Verb::Use;
    g->food.selected=g->food.usingItem=333;
    g->spadeSelected=g->usingSpade=true;
    g->entryObject=669;
    g->skip();
    CHECK(g->location==Location::Chapter&&g->previousRoom==Location::Lookout);
    CHECK(g->actions.selected==Verb::Walk&&g->pendingAction==Verb::Walk&&g->landing.order==Verb::Walk);
    CHECK(!g->pending&&!g->entryObject&&!g->spadeSelected&&!g->usingSpade);
    CHECK(g->food.selected==-1&&g->food.usingItem==-1);
}

int main(int argc,char** argv){
    if(argc==2&&std::string_view(argv[1])=="--planos")return tracePlanes();
    if(argc==2&&std::string_view(argv[1])=="--bosque"){forestDoors(true);return 0;}
    sceneOrders();
    forestDoors(false);
    if(argc==2&&std::string_view(argv[1])=="--dispatch"){dispatch();return 0;}
    chase(argc==2&&std::string_view(argv[1])=="--chase");
    robberies(argc==2&&std::string_view(argv[1])=="--robberies");
    trace=argc==2&&std::string_view(argv[1])=="--rgb";
    crossing();
    kitchen();
    office();
    altar();
}
