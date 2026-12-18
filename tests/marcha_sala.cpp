#include "engine/animation/room_walk.hpp"
#include <recursos.hpp>
#include <iostream>

int main(int argc,char** argv){
    const bool pixels=argc==2&&std::string_view(argv[1])=="--pixeles";
    using namespace isla;
    const auto& room=lookout::dock::scene;
    const auto& costume=lookout::guybrush;
    Font font{};
    std::array<Color,256> indices{};
    for(int i=0;i<256;++i)indices[i]=i;
    Screen screen(indices.data(),room.mask,font);
    Point start,end;
    int area,face,interrupt;
    while(std::cin>>start.x>>start.y>>area>>face>>end.x>>end.y>>interrupt){
        Actor actor{costume,start,Direction(face)};
        RoomWalk movement;
        movement.trail.current=movement.trail.destination=area;
        movement.go(actor,room,end);
        if(interrupt){
            for(int i=0;i<interrupt;++i)movement.step(actor,room);
            if(!movement.moving(actor)||!(std::cin>>end.x>>end.y))return 3;
            movement.go(actor,room,end);
        }
        int ticks=0;
        do{
            if(++ticks>512)return 2;
            for(int j=interrupt%3;j<3;++j)movement.step(actor,room);
            interrupt=0;
            if(pixels){
                int zone=movement.area(actor,room);
                auto& floor=room.map.areas.at(zone);
                int scale=room.actorScale(floor,actor.pos.y);
                screen.camera=std::clamp(actor.pos.x/8*8-160,0,688);
                screen.pixels.fill(254);
                actor.render(screen,0,scale,floor.depth);
                int hidden=0;
                if(floor.depth){
                    auto visible=screen.pixels;
                    actor.render(screen,0,scale,0);
                    for(int i=0;i<320*144;++i)if(visible[i]!=screen.pixels[i])++hidden;
                    screen.pixels=visible;
                }
                std::cout<<zone<<' '<<hidden<<' '<<scale<<' '<<floor.depth<<' ';
                for(int i=0;i<320*144;++i)if(screen.pixels[i]!=254)
                    std::cout<<i<<' '<<screen.pixels[i]<<' ';
                std::cout<<-1<<' ';
                continue;
            }
            std::cout<<actor.pos.x<<' '<<actor.pos.y<<' '<<int(actor.facing)<<' '<<!actor.path.empty()<<' ';
            auto cells=actor.sampleLayers(costume);
            for(int i=0;i<16;++i)if(cells[i]>=0)std::cout<<i<<' '<<cells[i]<<' ';
            std::cout<<-1<<' ';
        }while(!actor.path.empty());
        std::cout<<'\n';
    }
}
