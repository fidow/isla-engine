// Sonda para camara_trajes.py. Conserva el seguimiento entre ciclos de marcha.
#include "game/rooms/marcha_muelle.hpp"
#include "game/rooms/arco.hpp"
#include <iostream>

using namespace isla;

int main(){
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    std::array<Color,256> indices{};
    for(int i=0;i<256;++i)indices[i]=i;
    int number,area,face;
    Point start,end;
    while(std::cin>>number>>start.x>>start.y>>area>>face>>end.x>>end.y){
        if(number<33||number>35)return 1;
        const auto& room=number==33?lookout::dock::scene:
                         number==34?lookout::high::scene:lookout::street::scene;
        Screen screen(indices.data(),room.mask,lookout::font);
        Actor actor{lookout::guybrush,start,Direction(face)};
        FollowCamera camera;
        lookout::HighArch arch;
        lookout::DockWalk dock;
        RoomWalk street;
        screen.camera=FollowCamera::initial(start.x,room.background.width);
        if(number==34)arch.enter(start.x,screen);
        auto travel=[&](auto& movement){
            movement.trail.current=movement.trail.destination=area;
            movement.go(actor,room,end);
            int idle=0;
            for(int cycle=0;cycle<512;++cycle){
                for(int tick=0;tick<ScriptClock::cycles(1);++tick){
                    movement.step(actor,room);
                    if(number==34)arch.follow(camera,screen.camera,actor.pos.x);
                    else camera.step(screen.camera,actor.pos.x,room.background.width);
                }
                int zone=movement.area(actor,room);
                const auto& floor=room.map.areas.at(zone);
                int scale=room.actorScale(floor,actor.pos.y);
                screen.pixels.fill(254);
                actor.render(screen,0,scale,floor.depth);
                std::cout<<actor.pos.x<<' '<<actor.pos.y<<' '<<int(actor.facing)<<' '
                         <<zone<<' '<<movement.moving(actor)<<' '<<screen.camera<<' '
                         <<scale<<' '<<floor.depth;
                for(int i=0;i<320*144;++i)if(screen.pixels[i]!=254)
                    std::cout<<' '<<i<<' '<<screen.pixels[i];
                std::cout<<'\n';
                if(!movement.moving(actor)&&++idle==17)return true;
            }
            return false;
        };
        if(!(number==33?travel(dock):number==34?travel(arch.path):travel(street)))return 2;
    }
}
