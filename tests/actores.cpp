// Compilar con el recursos.hpp de tests/animaciones.py --cxx.
#include "game/prueba_salas.hpp"
#include <cstdio>
#include <memory>

int main(){
    using namespace lookout::workshop;
    auto preview=std::make_unique<Preview>();
    auto entry=std::find_if(rooms.begin(),rooms.end(),[](auto& r){return r.first.ends_with(U" Escenario");});
    if(entry==rooms.end())return 1;
    const int room=int(entry-rooms.begin());
    preview->open(room);
    const auto& cast=actors.at(room);
    if(cast.size()!=3||cast[0].action!=161||cast[0].pos!=isla::Point{160,120}
       ||cast[0].costume!=cast[1].costume||cast[0].costume!=cast[2].costume)return 2;
    const auto& suit=*cast[0].costume;
    auto reference=std::make_unique<Preview>();
    reference->open(room);
    preview->hero.pos=reference->hero.pos={50,100};
    for(int tick=0;tick<=10;++tick){
        if(preview->ticks!=tick)return 3;
        preview->draw();
        auto& screen=reference->screen;
        auto& scene=reference->room();
        screen.palette=scene.colors;screen.mask=scene.mask;screen.background(scene.background,0);
        // Acción 161 sustituye la capa inferior. Las otras dos proceden de la base.
        int first=tick>=5&&tick<10?12:7;
        for(int frame:{first,1,2})screen.draw(suit.atlas,suit.cells.at(frame),{160,120},false,255,0,0);
        int ink=0;
        for(int y=42;y<140;++y)for(int x=116;x<206;++x){
            int pos=y*320+x;
            if(preview->screen.pixels[pos]!=screen.pixels[pos])return 4;
            if(screen.pixels[pos]!=scene.colors[scene.background.pixels[y*scene.background.width+x]])++ink;
        }
        if(ink<50)return 5;
        preview->step();
    }
    preview->open(room);
    if(preview->ticks)return 6;
    std::puts("OK F7, tres actores, capas, cambio de cuadro, repetición y reinicio");
}
