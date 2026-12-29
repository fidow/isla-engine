// Sonda para marcha_melee.py. Emite una muestra al terminar cada ciclo.
#include "game/rooms/carla.hpp"
#include "game/rooms/circo.hpp"
#include "game/rooms/puente.hpp"
#include "game/rooms/gimnasio.hpp"
#include "game/rooms/luciernagas.hpp"
#include <iostream>

using namespace isla;
using namespace lookout;

static void put(Point p,int zone=-1,int facing=-1){
    std::cout<<p.x<<' '<<p.y<<' '<<zone<<' '<<facing<<' ';
}

// Toma las pistas de cada actor de la misma forma en que las ve el dibujante.
static void layers(int suit,int pose,int blade,int face,int count){
    circus::Show show;
    gym::Training gym;
    Page line{Voice::Other,U"",300,face?3:4,0,300};
    for(int age=0;age<count*3;++age){
        line.duration=line.initial-age;
        auto frame=[&](){
            if(suit==27)return show.brotherFrame(face?3:4,&line);
            if(suit==68){
                using Visit=duel::carla::Visit;
                Visit visit;
                visit.note=pose==6?Visit::Note::Show:Visit::Note::Fold;
                visit.elapsed=age+(pose==7?Visit::cycle:0);
                return visit.noteFrame();
            }
            if(suit==40){
                Actor gesture{circus::stunt,{},Direction(face),{},age,pose};
                return circus::Show::helmetFrame(gesture);
            }
            auto attack=suit==44?gym.pupil:gym.device;
            attack.pose=pose;
            gym.age=age;
            attack.tick=gym.exchangeTick();
            return attack;
        }();
        auto cells=frame.sampleLayers(suit==68?pier::reader:frame.costume,0,false,blade);
        for(int i=0;i<16;++i)if(cells[i]>=0)std::cout<<i<<' '<<cells[i]<<' ';
        std::cout<<-1<<' ';
    }
    std::cout<<"\n";
}

static void portrait(int branch,int stage,int mode,int speed){
    using Visit=duel::carla::Visit;
    Screen screen(duel::carla::closeColors,{},lookout::font,prologue::smallFont,prologue::smallHeight);
    Visit visit;
    visit.portraitMode4=mode==4;
    visit.met=branch==1;
    while(TextSpeed::level()!=speed)TextSpeed::change(speed-TextSpeed::level());
    visit.begin(true,true,branch==2,true);
    if(stage>=2)visit.pages.advance();
    if(stage==3)visit.pages.advance();
    if(stage)visit.elapsed=Visit::beforeGreeting;
    visit.drawGreeting(screen);
    std::cout<<(stage==0||stage==3?0:visit.pages.current().duration)<<' ';
    constexpr auto digits="0123456789abcdef";
    for(int i=0;i<320*144;++i)
        for(int shift=20;shift>=0;shift-=4)std::cout<<digits[(screen.pixels[i]>>shift)&15];
    std::cout<<"\n";
}

// Recibe una situación del guion y el identificador de la página.
// Las coordenadas de las cláusulas Pos las elige el código del juego.
static int voices(){
    std::array<Color,256> indices{};
    for(int i=0;i<256;++i)indices[i]=i;
    Screen screen(indices.data(),{},lookout::font,prologue::smallFont,prologue::smallHeight);
    std::string name;
    int room,script,actor,ink,index;
    Point feet;
    while(std::cin>>room>>script>>actor>>feet.x>>feet.y>>screen.camera>>ink>>name>>index){
        Dialogue pages;
        Voice voice=actor==1?Voice::Player:Voice::Other;
        Point anchor{screen.actorSpeechCenter(feet),std::max(1,feet.y-80)};
        screen.pixels.fill(254);
        if(room==51&&actor==0){
            auto& text=circus::script.at(circus::Cue(std::stoi(name))).front();
            screen.paragraph(prologue::dizzyFont,text,feet,320,prologue::dizzyHeight,ink,false);
            std::cout<<0;
        }else{
            if(room==51){
                auto cue=circus::Cue(std::stoi(name));
                circus::Show show;
                if(actor==3)show.alfredo.pos=feet;
                if(actor==4)show.bill.pos=feet;
                if(auto fixed=show.fixed(cue,actor);fixed.x)anchor=fixed;
                if(actor==255)anchor={160,8};
                show.say(cue,actor);
                pages=std::move(show.lines);
            }else if(room==57){
                bridge::Toll toll;
                anchor=toll.anchor;
                toll.say(bridge::Cue(std::stoi(name)));
                pages=std::move(toll.pages);
            }else if(room==43){
                gym::Training gym;
                if(actor==255)anchor={180,10};
                int pose=actor==255?793:feet.y==123?feet.x==194?2:1:0;
                gym.say(gym::Cue(std::stoi(name)),actor==1,pose);
                pages=std::move(gym.pages);
            }else if(room==61){
                using Visit=duel::carla::Visit;
                Visit visit;
                visit.won=script==61||script==136;
                if(actor==255){visit.phase=Visit::Phase::Greeting;anchor={240,8};}
                else if(script==113&&feet.y==123){
                    visit.phase=Visit::Phase::Reward;
                    visit.battle.shift=feet.x-184;
                    anchor.x=screen.actorSpeechCenter(visit.duellist(voice));
                }else if(script==113)visit.phase=Visit::Phase::Defeat;
                else if(feet.x==153){visit.note=Visit::Note::Question;visit.readerPos=feet;}
                if(script==121){
                    for(auto& text:duel::carla::lines.at(name))
                        pages.sayWrapped(voice,text,prologue::smallFont,screen.actorSpeechWidth(feet));
                }else{
                    visit.say(name,voice,0,2);
                    pages=std::move(visit.pages);
                }
            }else{
                duel::Encounter encounter;
                encounter.shift=feet.x-(actor==1?134:184);
                anchor.x=screen.actorSpeechCenter(encounter.speaker(voice));
                encounter.say(name,voice);
                pages=std::move(encounter.pages);
            }
            while(index-->0&&!pages.empty())pages.advance();
            if(pages.empty())return 2;
            auto& line=pages.current();
            screen.fixedSpeech(line.text,anchor.x,anchor.y,ink);
            std::cout<<line.duration;
        }
        for(size_t i=0;i<screen.pixels.size();++i)
            if(screen.pixels[i]!=254)std::cout<<' '<<i<<' '<<screen.pixels[i];
        std::cout<<'\n';
    }
    return 0;
}

int main(int argc,char** argv){
    if(argc==2&&std::string_view(argv[1])=="--voces")return voices();
    int room,zone,face,mode;
    Point from,target;
    while(std::cin>>room>>from.x>>from.y>>zone>>target.x>>target.y>>face>>mode){
        Actor actor{guybrush,from,Direction(face),{}};
        if(room==62){
            portrait(from.x,from.y,mode,zone);
            continue;
        }
        if(room==0){
            layers(from.x,from.y,zone,face,mode);
            continue;
        }
        if(room==52&&mode){
            clearing::Flags flags;
            for(int cycle=0;cycle<mode;++cycle){
                std::cout<<cycle;
                flags.write(std::cout);
                std::cout<<"\n";
                for(int i=0;i<3;++i)flags.step();
            }
            continue;
        }
        if(room==52){
            clearing::Trail trail;
            trail.reset(actor);
            trail.go(actor,target);
            for(int i=1;i<=1536&&!actor.path.empty();++i){
                trail.step(actor);
                if(i%3==0)put(actor.pos,trail.area(actor),actor.facing);
            }
        }else if(room==85){
            island::HousePath house;
            if(mode){
                house.begin(actor,island::HousePath::Phase(mode));
                while(house.pause)house.step(actor);
            }else{
                house.path.reset(actor,island::scene);
                house.path.trail.current=house.path.trail.destination=zone;
                house.path.go(actor,island::scene,target);
            }
            for(int i=1;i<=1536&&!actor.path.empty();++i){
                if(mode)house.step(actor);
                else house.path.step(actor,island::scene);
                if(i%3==0)put(actor.pos,house.path.area(actor,island::scene),actor.facing);
            }
        }else if(room==43){
            gym::Training coach;
            audio::Effects effects;
            Purse purse;
            coach.menu=gym::Training::Menu::StepAside;
            actor.walk(gym::scene.map,gym::Training::aside);
            for(int i=1;i<=90&&!actor.path.empty();++i){
                coach.step(actor,effects,purse);
                if(i%3==0)put(actor.pos);
            }
        }else if(room==58){
            woods::Fireflies flies;
            ScriptRandom random;
            flies.enter(random);
            auto& light=flies.insects[0];
            light.pos=from;light.goal=target;light.speed=mode;light.elapsed=0;light.ticks=11;
            light.leg.begin(from,target,{mode,mode});
            for(int i=1;i<=30&&!light.finished();++i){
                flies.step({0,0},random);
                if(i%3==0)put(light.pos);
            }
        }else if(room==61||room==44){
            using Visit=duel::carla::Visit;
            Visit carla;
            carla.readerPos=from;
            carla.note=room==61?Visit::Note::Door:target.x==153?Visit::Note::Approach:Visit::Note::Leave;
            for(int i=1;i<=mode*3&&carla.readerPos!=target;++i){
                carla.elapsed=i;
                carla.walkCarla(target);
                if(i%3==0)put(carla.readerPos);
            }
        }else return 2;
        std::cout<<"\n";
    }
    return 0;
}
