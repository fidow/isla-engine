// Reconstruye las celdas que ocupa el traje 68 para comparar con el vídeo.
#include "game/cinematics/playa.hpp"
#include <iostream>
using namespace lookout;
using namespace lookout::departure;
int main(){
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    int id, x, y, direction, pose, frame;
    while(std::cin>>id>>x>>y>>direction>>pose>>frame){
        auto& room=*findRoom(id);
        Point pos{x,y};
        const auto& area=room.map.areas.at(nearest(room.map,pos).area);
        int scale=room.actorScale(area,y);
        Screen screen(room.colors,room.mask,font);
        // Recoger 163 y 295 sustituye los píxeles y la máscara de la roca.
        if(id==int(Location::River))RiverState{}.draw(screen,Location::River,0,false,true);
        screen.pixels.fill(0);
        Dialogue text;
        using M=Atlas::ReadMemo;
        if(pose==4)M::say(text,U"Comprobación de la lectura",Direction(direction),false);
        else M::gesture(text,pose==6?M::Unfold:M::Fold,Direction(direction));
        for(int i=0;i<frame*M::cycle;++i)text.step();
        auto actor=M::actor(text,pos);
        actor.render(screen,0,scale,area.depth,true);
        std::cout<<scale;
        for(int j=0;j<320*144;++j)if(screen.pixels[j])
            std::cout<<' '<<j<<' '<<screen.pixels[j];
        std::cout<<'\n';
    }
}
