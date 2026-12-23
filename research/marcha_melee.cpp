// Sonda para marcha_melee.py. Emite una muestra al terminar cada ciclo.
#include "game/rooms/carla.hpp"
#include "game/rooms/circo.hpp"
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
    Screen screen(duel::carla::closeColors,{},lookout::font);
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

int main(){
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
            flies.enter(218);
            auto& light=flies.insects[0];
            light.pos=from;light.goal=target;light.speed=mode;
            light.leg.begin(from,target,{mode,mode});
            for(int i=1;i<=30&&!light.finished();++i){
                flies.step({0,0});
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
