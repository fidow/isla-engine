// Protocolo para research/panoramas.py. El programa solo usa los recursos del motor.
#include "game/debug.hpp"
#include <iostream>
#include <sstream>

using namespace isla;
using namespace lookout;
constexpr int period=ScriptClock::cycles(1);

static bool rehearse(FootTraffic& t){
    std::stringstream save;
    t.write(save);
    FootTraffic copy;
    if(!copy.read(save,t.highStreet,t.avoidAlley))return false;
    std::ostringstream saved;
    copy.write(saved);
    if(save.str()!=saved.str())return false;
    for(int i=0;i<5;++i){
        auto& p=t.walkers[i];auto& r=copy.walkers[i];
        if(p.phase!=r.phase)return false;
        if(!p.active())continue;
        if(p.actor.pos!=r.actor.pos||p.actor.facing!=r.actor.facing||p.actor.walkFrame!=r.actor.walkFrame
           ||p.scale!=r.scale||p.depth!=r.depth||p.tick!=r.tick)return false;
    }
    return true;
}

static bool rotations(bool high,bool occupied){
    FootTraffic traffic;
    auto step=[&]{traffic.advance(true,high,occupied);};
    step();
    for(int turn=0;turn<200;++turn){
        int delay=traffic.delay;
        auto& p=traffic.walkers[turn%5];
        for(int i=0;i<delay;++i){
            if(i%97==0&&!rehearse(traffic))return false;
            step();
        }
        if(!p.active()||p.age||!rehearse(traffic))return false;
        std::cout<<delay<<' '<<p.source<<' '<<p.target<<' '<<p.variant<<' '
                 <<p.shirt<<' '<<p.trousers<<' '<<p.hair<<' '<<traffic.rolls.first
                 <<' '<<traffic.rolls.second<<' ';
    }
    std::cout<<'\n';
    if(!high){
        auto state=traffic.rolls;
        for(int i=0;i<500;++i){
            traffic.step(true,true);
            if(traffic.next||traffic.delay||!traffic.interrupted||traffic.rolls!=state||!rehearse(traffic))return false;
        }
        step();
        if(traffic.next||traffic.delay<303||traffic.interrupted||!rehearse(traffic))return false;
    }
    return true;
}

static void walk(const Room& room,Actor& actor,RoomWalk& path){
    std::cout<<actor.pos.x<<' '<<actor.pos.y<<' '<<path.area(actor,room)<<' '<<int(actor.facing)<<' ';
    for(int t=0;t<512&&path.moving(actor);++t){
        for(int i=0;i<period;++i)path.step(actor,room);
        std::cout<<actor.pos.x<<' '<<actor.pos.y<<' '<<int(actor.facing)<<' '
                 <<path.area(actor,room)<<' '<<path.moving(actor)<<' ';
    }
    std::cout<<'\n';
}
int main(){
    std::cin.tie(nullptr);
    Screen screen(high::scene.colors,high::scene.mask,font);
    char group;int a,b;
    while(std::cin>>group>>a>>b){
        Actor actor{guybrush,{437,108},Front};
        if(group=='O'){
            auto game=debug::create(debug::destinations[debug::DockStart]);
            if(!game)return 6;
            game->hero.pos={715,132};
            game->screen.camera=a;
            game->doorOpen=b;
            game->draw();
            int matched=0;
            for(int y=56;y<88;++y)for(int x=408;x<504;++x){
                auto index=dock::background.pixels[y*dock::background.width+x];
                if(game->screen.pixels[y*320+x-a]==dock::palette[index])++matched;
            }
            std::cout<<matched<<'\n';
        }else if(group=='E'){
            for(auto& obj:high::scene.objects)if(obj.id==a){
                auto p=walkTarget(high::walkmap,obj.approach);
                std::cout<<p.point.x<<' '<<p.point.y<<' '<<p.area<<'\n';
            }
        }else if(group=='T'){
            if(!rotations(a,b))return 1;
        }else if(group=='A'){
            StreetAccess slope;
            slope.begin(StreetAccess::Route(a),actor);
            for(int t=0;t<120&&slope.route;++t){
                if(t%period==0)std::cout<<actor.pos.x<<' '<<actor.pos.y<<' '<<slope.scale<<' ';
                slope.step(actor);
            }
            if(slope.route)return 2;
            std::cout<<'\n';
        }else if(group=='P'){
            Town town;
            town.target=b;
            town.source=b==453?454:453;
            town.passage=1;
            screen.camera=a;
            for(int t=0;t<=100&&town.busy();++t){
                if(t%period==0)std::cout<<screen.camera<<' '<<town.passage<<' ';
                town.transition(actor,screen);
            }
            if(town.busy()||screen.camera%8)return 3;
            std::cout<<'\n';
        }else if(group=='B'){
            HighArch arch;
            actor.pos=a?Point{413,110}:Point{233,98};
            actor.facing=a?Left:Right;
            arch.enter(actor.pos.x,screen);
            screen.camera=b;
            arch.cross(actor,a);
            FollowCamera camera;
            for(int i=0;i<70;++i){
                for(int t=0;t<period;++t){
                    if(arch.moving)arch.step(actor);
                    arch.follow(camera,screen.camera,actor.pos.x);
                }
                std::cout<<screen.camera<<' '<<arch.moving<<' ';
            }
            std::cout<<'\n';
        }else if(group=='D'){
            DockPasser p;
            p.start(dock::scene,a,true);
            walk(dock::scene,p.walker.actor,p.walker.path);
        }else if(group=='W'){
            RoomWalk path;
            actor.pos=walkTarget(street::walkmap,Town::approach(a)).point;
            path.reset(actor,street::scene);
            path.go(actor,street::scene,Town::approach(b));
            walk(street::scene,actor,path);
        }else if(group=='H'||group=='L'){
            FootTraffic::Passer p;
            p.upper=group=='H';
            p.source=a;p.target=b;p.begin();
            // Esta sonda empieza justo antes del primer avance de la marcha.
            // LS 208 lo aplica al cerrar la puerta, dentro del mismo ciclo.
            if(!p.upper&&p.doorAt(a))p.cross();
            for(int t=0;t<128&&p.phase!=FootTraffic::Passer::Crossing;++t)p.step();
            if(p.phase!=FootTraffic::Passer::Crossing)return 4;
            walk(p.upper?high::scene:street::scene,p.actor,p.path);
        }else return 5;
    }
}
